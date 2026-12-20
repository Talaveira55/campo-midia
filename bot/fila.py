"""Publica o que está na fila na hora marcada.
Cada item é um arquivo fila/*.json:
{"tipo": "reel" | "imagem" | "story", "arquivo": "midia/2026-12-20/video.mp4",
 "legenda": "...", "quando": "2026-12-20T15:00:00-04:00", "colaboradores": ["usuario"]}
Depois de publicar, o item vai para fila/feito/ com o id do post.
"""
import os, sys, json, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get('GITHUB_REPOSITORY', '')
RAW = f'https://raw.githubusercontent.com/{REPO}/main/'


def main():
    if not os.environ.get('IG_TOKEN'):
        print('Sem IG_TOKEN ainda: nada publicado.'); return
    agora = datetime.datetime.now(datetime.timezone.utc)
    erros = 0
    for f in sorted(glob.glob(os.path.join(BASE, 'fila', '*.json'))):
        item = json.load(open(f))
        quando = datetime.datetime.fromisoformat(item['quando'])
        if quando > agora:
            continue
        try:
            pid = ig.publicar(item['tipo'], RAW + item['arquivo'], item.get('legenda', ''),
                              item.get('colaboradores'))
            item['publicado'] = {'id': pid, 'em': agora.isoformat()}
            print('publicado', f, pid)
        except Exception as e:
            erros += 1
            item.setdefault('erros', []).append(f'{agora.isoformat()}: {e}')
            print('ERRO', f, e)
            if len(item['erros']) < 3:
                json.dump(item, open(f, 'w'), ensure_ascii=False, indent=1)
                continue
        destino = os.path.join(BASE, 'fila', 'feito', os.path.basename(f))
        json.dump(item, open(destino, 'w'), ensure_ascii=False, indent=1)
        os.remove(f)
    if erros:
        sys.exit(1)


if __name__ == '__main__':
    main()
