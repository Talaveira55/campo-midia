"""Faria Lima do Agro — modelos estáticos (feed 1080x1350 e story 1080x1920).
Texto com *asteriscos* fica dourado (ex.: 'O boi nunca valeu tanto: *R$ 398,20* a arroba')."""
import os
from brand import *

NB = ' '


def segs(markup, base=WHITE):
    out = []
    for i, part in enumerate(markup.split('*')):
        if not part.strip():
            continue
        if i % 2:
            out.append((part.strip().replace(' ', NB), 'gold'))
        else:
            out.append((part.strip(), base))
    return out


def plain(markup):
    return markup.replace('*', '')


def footer(img, src, dark=True):
    d = ImageDraw.Draw(img)
    W, H = img.size
    d.text((60, H - 58), src, font=F(I4, 24), fill=(200, 214, 205) if dark else GREY, anchor='lm')
    d.text((W - 60, H - 58), HANDLE, font=F(I6, 24), fill=GOLD if dark else GREEN2, anchor='rm')


def header(img, y=70, dark=True):
    logo(img, 60, y + 14, 0.95, color=WHITE if dark else GREEN)
    ImageDraw.Draw(img).text((img.width - 60, y), 'MERCADO • BOI • GRÃOS', font=F(I6, 20), fill=GOLD if dark else GOLDD, anchor='rm')


def fit_rich(img, markup, maxw, sizes, max_lines, base=WHITE):
    d = ImageDraw.Draw(img)
    for s in sizes:
        if len(rich_lines(d, segs(markup, base), F(PF, s), maxw)) <= max_lines:
            return s
    return sizes[-1]


def foto_bg(path, W, H, focus=(0.5, 0.4)):
    return cover(path, W, H, focus=focus, zoom=1.05)


# ---------------- MANCHETE ----------------
def manchete(spec, out):
    W, H = 1080, 1350
    img = foto_bg(spec['foto'], W, H, tuple(spec.get('foco', (0.5, 0.35))))
    overlay_grad(img, GREEN3, 0.0, 0.97, 0.28, 0.76, 1.3)
    overlay_grad(img, (0, 0, 0), 0.55, 0.0, 0.0, 0.18)
    header(img)
    d = ImageDraw.Draw(img)
    s = fit_rich(img, spec['titulo'], 960, [76, 70, 64, 58], 3)
    sub = wrap(d, spec.get('texto', ''), F(I4, 33), 950) if spec.get('texto') else []
    nlines = len(rich_lines(d, segs(spec['titulo']), F(PF, s), 960))
    block = 78 + nlines * int(s * 1.16) + 22 + len(sub) * 46
    y = min(760, H - 130 - block)
    pill(img, 60, y, spec.get('tag', 'NOTÍCIA').upper(), F(I8, 24))
    y += 78
    y = draw_rich(img, 60, y, segs(spec['titulo']), F(PF, s), 960, int(s * 1.16))
    y += 22
    for ln in sub:
        d.text((60, y), ln, font=F(I4, 33), fill=(225, 233, 228)); y += 46
    d.line([(60, H - 100), (W - 60, H - 100)], fill=(60, 95, 80), width=2)
    footer(img, spec['fonte'])
    img.save(out)


# ---------------- COTAÇÃO ----------------
def cotacao(spec, out):
    W, H = 1080, 1350
    img = Image.new('RGB', (W, H), GREEN)
    ov, m = vgrad(W, H, GREEN2, 0.55, 0.0, 0.0, 0.7); img.paste(ov, (0, 0), m)
    header(img)
    d = ImageDraw.Draw(img)
    d.text((60, 190), 'FECHAMENTO DO DIA', font=F(I8, 28), fill=GOLD)
    d.text((60, 232), spec['data_extenso'], font=F(PF, 58), fill=WHITE)
    y = 340
    for r in spec['linhas']:
        d.rounded_rectangle([60, y, W - 60, y + 150], radius=26, fill=(16, 62, 46), outline=(40, 100, 78), width=2)
        d.text((100, y + 52), r['nome'], font=F(I8, 42), fill=WHITE, anchor='lm')
        d.text((100, y + 104), r['detalhe'], font=F(I4, 24), fill=(170, 196, 182), anchor='lm')
        gold_text(img, (W - 300, y + 78), r['valor'], F(PF, 58), anchor='rm', shadow=False)
        var = r['var']; up = var > 0; flat = abs(var) < 0.005
        col = (120, 140, 130) if flat else (UP if up else DOWN)
        bx0, bx1 = W - 250, W - 92
        d.rounded_rectangle([bx0, y + 50, bx1, y + 106], radius=16, fill=col)
        if not flat: arrow(d, bx0 + 16, y + 69, up, 18, WHITE)
        sign = '' if flat else ('+' if up else '−')
        d.text((bx1 - 14, y + 78), f"{sign}{abs(var):.2f}%".replace('.', ','), font=F(I8, 27), fill=WHITE, anchor='rm')
        y += 162
    if spec.get('ms'):
        ms = spec['ms']
        d.rounded_rectangle([60, y + 6, W - 60, y + 120], radius=26, fill=CREAM)
        d.text((100, y + 46), 'Em MS', font=F(I8, 26), fill=GOLDD, anchor='lm')
        d.text((100, y + 86), ms['nome'], font=F(I6, 28), fill=GREEN, anchor='lm')
        d.text((W - 100, y + 64), ms['valor'], font=F(PF, 42), fill=GREEN, anchor='rm')
        y += 132
    pat = spec.get('patrocinio')
    d.text((W / 2, y + 22), 'OFERECIDO POR', font=F(I6, 20), fill=(150, 180, 165), anchor='mm')
    d.rounded_rectangle([W / 2 - 230, y + 44, W / 2 + 230, y + 104], radius=14, outline=GOLD, width=2)
    d.text((W / 2, y + 74), pat or 'sua marca aqui', font=F(I6, 26), fill=GOLD, anchor='mm')
    footer(img, spec['fonte'])
    img.save(out)


# ---------------- CARROSSEL ----------------
def _base(n, total, dark=False):
    W, H = 1080, 1350
    img = Image.new('RGB', (W, H), GREEN if dark else CREAM)
    header(img, dark=dark)
    d = ImageDraw.Draw(img)
    d.text((W - 60, H - 58), f'{n}/{total}', font=F(I6, 24), fill=GOLD if dark else GOLDD, anchor='rm')
    d.text((60, H - 58), HANDLE, font=F(I6, 24), fill=GOLD if dark else GREEN2, anchor='lm')
    return img, d


def _kicker(d, y, text, dark):
    d.text((60, y), text.upper(), font=F(I8, 26), fill=GOLD if dark else GOLDD)
    d.line([(60, y + 44), (150, y + 44)], fill=GOLD, width=4)


def _body(d, y, text, dark=False, size=40, lh=58):
    for ln in wrap(d, text, F(I4, size), 960):
        d.text((60, y), ln, font=F(I4, size), fill=(220, 230, 224) if dark else INK); y += lh
    return y


def _title(img, d, y, text, dark, sizes=(92, 84, 76, 68)):
    for s in sizes:
        if d.textlength(plain(text), font=F(PF, s)) <= 960: break
    if '*' in text:
        draw_rich(img, 60, y, segs(text, WHITE if dark else GREEN), F(PF, s), 960, int(s * 1.1))
    else:
        d.text((60, y), text, font=F(PF, s), fill=WHITE if dark else GREEN)
    return y + int(s * 1.35)


def _chart(img, d, y, pts, unidade):
    W = 1080
    cx0, cx1, cy0, cy1 = 120, 990, y + 50, y + 420
    vals = [v for _, v in pts]
    lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.25 or 1
    vmin, vmax = lo - pad, hi + pad
    d.rounded_rectangle([60, cy0 - 50, W - 60, cy1 + 80], radius=24, fill=WHITE)
    for k in range(3):
        v = vmin + (vmax - vmin) * (k + 0.5) / 3
        yy = cy1 - (v - vmin) / (vmax - vmin) * (cy1 - cy0)
        d.line([(cx0, yy), (cx1, yy)], fill=(230, 226, 214), width=2)
        d.text((cx0 - 10, yy), f'{v:.0f}', font=F(I4, 20), fill=GREY, anchor='rm')
    xy = [(cx0 + i * (cx1 - cx0) / max(1, len(pts) - 1), cy1 - (v - vmin) / (vmax - vmin) * (cy1 - cy0)) for i, (_, v) in enumerate(pts)]
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon(xy + [(cx1, cy1), (cx0, cy1)], fill=(217, 174, 72, 60))
    img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img)
    d.line(xy, fill=GREEN2, width=7, joint='curve')
    for i, ((lab, v), (x, yv)) in enumerate(zip(pts, xy)):
        d.ellipse([x - 9, yv - 9, x + 9, yv + 9], fill=GOLD if i == len(pts) - 1 else GREEN2, outline=WHITE, width=3)
        d.text((x, cy1 + 34), lab, font=F(I4, 20), fill=GREY, anchor='mm')
    d.text((xy[-1][0] - 14, xy[-1][1] - 40), f'{pts[-1][1]:.2f}'.replace('.', ','), font=F(I8, 28), fill=GREEN, anchor='rm')
    d.text((60, cy1 + 100), unidade, font=F(I4, 22), fill=GREY)
    return d, cy1 + 140


def _bars(img, d, y, bars, dark, fmt):
    vals = [b[1] for b in bars]
    lo = min(vals) * (0.9 if min(vals) > 0 else 1); hi = max(vals)
    if max(vals) / max(1e-6, min(vals)) < 1.3:  # valores próximos: base perto do menor
        lo = min(vals) - (hi - min(vals)) * 1.5
    lw = max(d.textlength(b[0], font=F(I6, 28)) for b in bars) + 90
    maxw = 960 - lw
    for i, b in enumerate(bars):
        lab, v = b[0], b[1]
        txt = b[2] if len(b) > 2 else fmt(v)
        wbar = max(180, (v - lo) / (hi - lo) * maxw) if hi > lo else maxw
        yy = y + i * 110
        d.text((60, yy + 36), lab, font=F(I6, 28), fill=WHITE if dark else INK, anchor='lm')
        col = (GOLD if i == len(bars) - 1 else (60, 110, 90)) if dark else (GOLDD if i == 0 else GREEN2)
        d.rounded_rectangle([60 + lw, yy + 6, 60 + lw + wbar, yy + 66], radius=14, fill=col)
        tc = GREEN3 if (dark and i == len(bars) - 1) else WHITE
        d.text((60 + lw + wbar - 16, yy + 36), txt, font=F(I8, 26), fill=tc, anchor='rm')
    return y + len(bars) * 110


def brl(v): return ('R$ ' + f'{v:,.2f}').replace(',', 'X').replace('.', ',').replace('X', '.')


def carrossel(slides, outdir, prefixo):
    T = len(slides)
    paths = []
    for n, s in enumerate(slides, 1):
        tp = s['tipo']; W, H = 1080, 1350
        if tp == 'capa':
            img = foto_bg(s['foto'], W, H, tuple(s.get('foco', (0.5, 0.4))))
            overlay_grad(img, GREEN3, 0.05, 0.96, 0.3, 0.8, 1.2)
            overlay_grad(img, (0, 0, 0), 0.55, 0.0, 0.0, 0.18)
            header(img); d = ImageDraw.Draw(img)
            sz = fit_rich(img, s['titulo'], 960, [104, 96, 88, 80], 3)
            pill(img, 60, 700 if sz >= 96 else 740, s.get('tag', 'ENTENDA').upper(), F(I8, 24))
            y = draw_rich(img, 60, 780 if sz >= 96 else 820, segs(s['titulo']), F(PF, sz), 960, int(sz * 1.12))
            if s.get('sub'): d.text((60, y + 20), s['sub'], font=F(I4, 36), fill=(225, 233, 228))
            d.text((W - 90, H - 58), 'ARRASTE', font=F(I8, 24), fill=GOLD, anchor='rm')
            d.polygon([(W - 80, H - 70), (W - 60, H - 58), (W - 80, H - 46)], fill=GOLD)
            d.text((60, H - 58), HANDLE, font=F(I6, 24), fill=(200, 214, 205), anchor='lm')
        elif tp == 'final':
            img, d = _base(n, T, dark=True)
            d.text((W / 2, 330), s.get('l1', 'Quer o preço do agro'), font=F(PF, 74), fill=WHITE, anchor='mm')
            d.text((W / 2, 420), s.get('l2', 'todo dia?'), font=F(PF, 74), fill=WHITE, anchor='mm')
            y = 540
            for a, b in [('SIGA', HANDLE), ('SALVE', 'para consultar depois'), ('ENVIE', s.get('envie', 'para quem vive do agro'))]:
                d.rounded_rectangle([140, y, W - 140, y + 120], radius=60, fill=(16, 62, 46), outline=GOLD, width=2)
                d.text((200, y + 60), a, font=F(I8, 34), fill=GOLD, anchor='lm')
                d.text((380, y + 60), b, font=F(I6, 32), fill=WHITE, anchor='lm'); y += 150
            for i, ln in enumerate(wrap(d, 'Conteúdo informativo. Não é recomendação de compra ou venda de ativos.', F(I4, 24), 800)):
                d.text((W / 2, 1100 + i * 34), ln, font=F(I4, 24), fill=(150, 180, 165), anchor='mm')
        else:
            dark = s.get('escuro', False)
            img, d = _base(n, T, dark)
            _kicker(d, 190, s['kicker'], dark)
            y = 270
            if s.get('grande'):
                gold_text(img, (60, 270), s['grande'], F(PF, 170), shadow=False) if dark else d.text((60, 270), s['grande'], font=F(PF, 120), fill=GREEN)
                y = 480 if dark else 430
            elif s.get('titulo'):
                y = _title(img, d, 270, s['titulo'], dark)
            for p in s.get('paragrafos', []):
                y = _body(d, y, p, dark) + 20
            if s.get('grafico'):
                d, y = _chart(img, d, y + 10, s['grafico']['pontos'], s['grafico']['unidade'])
            if s.get('barras'):
                y = _bars(img, d, y + 30, s['barras'], dark, s.get('fmt') == 'brl' and brl or (lambda v: f'{v:g}'.replace('.', ','))) + 20
            if s.get('valor'):
                d.rounded_rectangle([60, y + 10, W - 60, y + 210], radius=24, fill=GREEN)
                gold_text(img, (W / 2, y + 110), s['valor'], F(PF, 104), anchor='mm', shadow=False); y += 250
            for p in s.get('paragrafos2', []):
                y = _body(d, y, p, dark) + 20
            if s.get('caixa'):
                cx = s['caixa']; lines = wrap(d, cx['texto'], F(I6, 32), 860)
                h = 90 + len(lines) * 44
                d.rounded_rectangle([60, y + 20, W - 60, y + 20 + h], radius=24, fill=CREAM if dark else GREEN)
                d.text((100, y + 62), cx.get('titulo', 'Resumindo'), font=F(I8, 28), fill=GOLDD if dark else GOLD, anchor='lm')
                for i, ln in enumerate(lines):
                    d.text((100, y + 108 + i * 44), ln, font=F(I6, 32), fill=GREEN if dark else WHITE, anchor='lm')
                y += 40 + h
            if s.get('fonte'):
                d.text((60, max(y + 10, 1200)), s['fonte'], font=F(I4, 22), fill=(150, 180, 165) if dark else GREY)
        p = os.path.join(outdir, f'{prefixo}_{n}.png'); img.save(p); paths.append(p)
    return paths


# ---------------- STORY (resumo da manhã) ----------------
def story(spec, out):
    W, H = 1080, 1920
    img = cover(spec['foto'], W, H, focus=(0.5, 0.5))
    overlay_grad(img, GREEN3, 0.55, 0.95, 0.0, 0.6)
    header(img, y=120)
    d = ImageDraw.Draw(img)
    d.text((70, 270), spec['dia'].upper(), font=F(I8, 30), fill=GOLD)
    draw_rich(img, 70, 320, segs(spec.get('titulo', 'O que mexe no *seu bolso* hoje')), F(PF, 96), 940, 110)
    y = 620
    d.text((70, y), spec.get('intro', 'Como o mercado fechou:'), font=F(I6, 36), fill=(225, 233, 228)); y += 70
    for a, b, c in spec['linhas']:
        up = c.strip().startswith('+')
        d.rounded_rectangle([70, y, W - 70, y + 120], radius=24, fill=WHITE)
        d.text((110, y + 60), a, font=F(I6, 34), fill=GREEN, anchor='lm')
        d.text((W - 300, y + 60), b, font=F(I8, 36), fill=INK, anchor='rm')
        d.text((W - 110, y + 60), c, font=F(I8, 34), fill=UP if up else DOWN, anchor='rm')
        y += 140
    if spec.get('radar'):
        y += 30
        d.text((70, y), 'NO RADAR HOJE', font=F(I8, 28), fill=GOLD); y += 56
        for item in spec['radar']:
            for i, ln in enumerate(wrap(d, item, F(I6, 34), 880)):
                d.text((70 if i == 0 else 110, y), ('•  ' if i == 0 else '') + ln, font=F(I6, 34), fill=WHITE); y += 48
            y += 10
    d.text((W / 2, H - 150), spec.get('rodape', 'Fechamento do dia às 18h30, aqui.'), font=F(I6, 34), fill=WHITE, anchor='mm')
    d.text((W / 2, H - 95), spec['fonte'], font=F(I4, 24), fill=(190, 205, 196), anchor='mm')
    img.save(out)


# ---------------- CAPA DE REELS ----------------
def capa_reels(spec, out):
    W, H = 1080, 1920
    img = cover(spec['foto'], W, H, focus=(0.5, 0.5))
    overlay_grad(img, GREEN3, 0.30, 0.95, 0.18, 0.62, 1.0)
    overlay_grad(img, (0, 0, 0), 0.6, 0.0, 0.0, 0.15)
    header(img, y=110)
    d = ImageDraw.Draw(img)
    tag = spec.get('tag', '').upper()
    if tag:
        tw = d.textlength(tag, font=F(I8, 26)); pill(img, W / 2 - tw / 2 - 22, 610, tag, F(I8, 26))
    for i, ln in enumerate(spec['linhas']):
        d.text((W / 2, 760 + i * 110), ln, font=F(PF, 96), fill=WHITE, anchor='mm')
    gold_text(img, (W / 2, 1080), spec['numero'], F(PF, 200 if len(spec['numero']) > 6 else 230), anchor='mm')
    d.text((W / 2, 1250), spec.get('sub', 'entenda em 30 segundos'), font=F(I6, 40), fill=(225, 233, 228), anchor='mm')
    d.text((W / 2, H - 90), spec['fonte'], font=F(I4, 24), fill=(190, 205, 196), anchor='mm')
    img.save(out)
