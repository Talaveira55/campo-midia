"""Story diário "Bom dia, produtor": busca cotações do dia, gera a arte e publica.
Se faltar dado (site fora do ar), não publica nada com dado velho e falha o job.
"""
import os, sys, json, datetime, urllib.request, re
from html.parser import HTMLParser

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, 'robo'))
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/124 Safari/537.36'}
DIAS = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto',
         'setembro', 'outubro', 'novembro', 'dezembro']


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode('utf-8', 'ignore')


class Tabelas(HTMLParser):
    """Guarda cada <table class="cot-fisicas"> com o último título (h2/h3/texto forte) antes dela."""
    def __init__(self):
        super().__init__(); self.tabs = []; self.tit = ''; self._buf = None
        self._in_t = False; self._row = None; self._cell = None; self._hdr = False

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag in ('h2', 'h3', 'h4'):
            self._hdr = True; self._buf = ''
        if tag == 'table' and 'cot-fisicas' in (a.get('class') or ''):
            self._in_t = True; self.tabs.append({'titulo': self.tit, 'linhas': []})
        if self._in_t and tag == 'tr':
            self._row = []
        if self._in_t and tag in ('td', 'th'):
            self._cell = ''

    def handle_endtag(self, tag):
        if tag in ('h2', 'h3', 'h4') and self._hdr:
            self._hdr = False; self.tit = (self._buf or '').strip()
        if self._in_t and tag in ('td', 'th') and self._cell is not None:
            self._row.append(self._cell.strip()); self._cell = None
        if self._in_t and tag == 'tr' and self._row:
            self.tabs[-1]['linhas'].append(self._row); self._row = None
        if tag == 'table' and self._in_t:
            self._in_t = False

    def handle_data(self, d):
        if self._hdr: self._buf += d
        if self._cell is not None: self._cell += d


_CACHE = None


def _cache():
    # cotacoes/AAAA-MM-DD.json: tabelas coletadas pelo Chrome (o site bloqueia servidores do GitHub)
    global _CACHE
    if _CACHE is None:
        f = os.path.join(BASE, 'cotacoes', datetime.date.today().isoformat() + '.json')
        _CACHE = json.load(open(f)) if os.path.exists(f) else {}
    return _CACHE


def tabelas(url):
    k = {'boi-gordo': 'boi', 'soja': 'soja', 'milho': 'milho'}[url.rstrip('/').split('/')[-1]]
    if k in _cache():
        return _cache()[k]
    p = Tabelas(); p.feed(get(url)); return p.tabs


def num(s):
    return float(s.replace('.', '').replace(',', '.').replace('%', '').replace('+', ''))


def linha_dados(tab, chave=None):
    for l in tab['linhas']:
        if len(l) >= 2 and re.match(r'\d{2}/\d{2}/\d{4}', l[0]) and not chave:
            return l
        if chave and chave.lower() in l[0].lower():
            return l
    return None


def cepea(ind):
    """Primeira tabela do indicador Cepea: [data, valor, var/dia, ...]. O site do Cepea abre nos servidores do GitHub."""
    h = get(f'https://www.cepea.org.br/br/indicador/{ind}.aspx')
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', h, re.S):
        cs = [re.sub(r'<[^>]+>|&nbsp;', ' ', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
        cs = [' '.join(c.split()) for c in cs]
        if len(cs) >= 3 and re.match(r'\d{2}/\d{2}/\d{4}$', cs[0]):
            return cs
    raise SystemExit(f'Cepea {ind}: tabela não encontrada')


def dolar():
    """Dólar PTAX do Banco Central (abre no GitHub); se falhar, tenta a AwesomeAPI."""
    try:
        f = datetime.date.today(); i = f - datetime.timedelta(days=10)
        u = ("https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoDolarPeriodo(dataInicial=@i,dataFinalCotacao=@f)"
             f"?@i='{i:%m-%d-%Y}'&@f='{f:%m-%d-%Y}'&$format=json")
        v = json.loads(get(u))['value']
        a, b = v[-2]['cotacaoVenda'], v[-1]['cotacaoVenda']
        return {'bid': b, 'pctChange': (b / a - 1) * 100}
    except Exception:
        return json.loads(get('https://economia.awesomeapi.com.br/json/last/USD-BRL'))['USDBRL']


def cotacoes_cepea():
    hoje = datetime.date.today()
    c, b, soja, milho = cepea('boi-gordo'), cepea('bezerro'), cepea('soja'), cepea('milho')
    for d in (c[0], b[0], soja[0], milho[0]):
        if (hoje - datetime.datetime.strptime(d, '%d/%m/%Y').date()).days > 4:
            raise SystemExit(f'Dado velho ({d}); story não publicado.')
    fx = dolar()
    brl = lambda v: 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    var = lambda s: s if s.startswith(('-', '+')) else '+' + s
    out = [('Boi gordo Cepea', brl(num(c[1])), var(c[2])),
           ('Bezerro MS', brl(num(b[1])), var(b[2])),
           ('Soja Paranaguá', brl(num(soja[1])), var(soja[2])),
           ('Milho Cepea', brl(num(milho[1])), var(milho[2]))]
    pct = float(fx['pctChange'])
    out.append(('Dólar', brl(float(fx['bid'])), f'{pct:+.2f}%'.replace('.', ',')))
    return out, c[0]


def cotacoes():
    if not _cache():
        return cotacoes_cepea()
    hoje = datetime.date.today()
    out = []
    boi = tabelas('https://www.noticiasagricolas.com.br/cotacoes/boi-gordo')
    t_cepea = next(t for t in boi if 'Indicador do Boi Gordo' in t['titulo'])
    t_bez = next(t for t in boi if 'Bezerro' in t['titulo'] and 'MS' in t['titulo'])
    t_scot = next(t for t in boi if 'Scot' in t['titulo'] and 'Mercado F' in t['titulo'])
    ms = linha_dados(t_scot, 'MS C. Grande')
    c = linha_dados(t_cepea); b = linha_dados(t_bez)
    soja = linha_dados(tabelas('https://www.noticiasagricolas.com.br/cotacoes/soja')[0])
    milho = linha_dados(tabelas('https://www.noticiasagricolas.com.br/cotacoes/milho')[0])
    datas = [c[0], b[0], soja[0], milho[0]]
    for d in datas:
        dd = datetime.datetime.strptime(d, '%d/%m/%Y').date()
        if (hoje - dd).days > 4:
            raise SystemExit(f'Dado velho ({d}); story não publicado.')
    fx = _cache().get('fx') or json.loads(get('https://economia.awesomeapi.com.br/json/last/USD-BRL'))['USDBRL']
    brl = lambda v: 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    var = lambda s: s if s.startswith(('-', '+')) else '+' + s
    out.append(('Boi gordo MS', brl(num(ms[1])), ''))
    out.append(('Boi Cepea SP', brl(num(c[1])), var(c[2])))
    out.append(('Bezerro MS', brl(num(b[1])), var(b[2])))
    out.append(('Soja Paranaguá', brl(num(soja[1])), var(soja[2])))
    out.append(('Milho Cepea', brl(num(milho[1])), var(milho[2])))
    fx = fx.get('USDBRL', fx)
    pct = float(fx['pctChange'])
    out.append(('Dólar', brl(float(fx['bid'])), f'{pct:+.2f}%'.replace('.', ',')))
    return out, c[0]


def main():
    import estaticos
    hoje = datetime.date.today()
    linhas, data_ref = cotacoes()
    dr = datetime.datetime.strptime(data_ref, '%d/%m/%Y').date()
    dias_sem = ['na segunda', 'na terça', 'na quarta', 'na quinta', 'na sexta', 'no sábado', 'no domingo']
    quando = 'ontem' if (hoje - dr).days == 1 else f'{dias_sem[dr.weekday()]} ({dr.strftime("%d/%m")})'
    nome = f'midia/stories/{hoje.isoformat()}.png'
    os.makedirs(os.path.join(BASE, 'midia/stories'), exist_ok=True)
    estaticos.story({'foto': os.path.join(BASE, 'assets/fundo_story.jpg'),
                     'dia': f'{DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month-1]}',
                     'titulo': 'Bom dia, *produtor*', 'intro': f'Como o mercado fechou {quando}:',
                     'linhas': linhas, 'rodape': 'Bom dia e boa lida!',
                     'fonte': ('Fontes: Cepea/Esalq, Scot Consultoria e AwesomeAPI' if _cache() else 'Fontes: Cepea/Esalq e Banco Central')},
                    os.path.join(BASE, nome))
    from PIL import Image
    jpg = nome.replace('.png', '.jpg')
    Image.open(os.path.join(BASE, nome)).convert('RGB').save(os.path.join(BASE, jpg), quality=92)
    os.remove(os.path.join(BASE, nome))
    print(jpg)


if __name__ == '__main__':
    main()
