"""Comentários do @farialimadoagro.
python -m bot.comentarios listar     -> grava comentarios/pendentes.json (comentários sem resposta nossa)
python -m bot.comentarios responder  -> publica as respostas de comentarios/respostas.json e move para enviadas.json
"""
import sys, json, os, urllib.parse
from bot.ig import _api, _req, token, user_id

DIR = 'comentarios'
NOSSO = 'farialimadoagro'


def listar(n_media=20):
    base = _api(); t = token()
    med = _req(f'{base}/{user_id()}/media?fields=id,caption,permalink,timestamp,media_type&limit={n_media}&access_token={t}')['data']
    out = []
    for m in med:
        url = (f"{base}/{m['id']}/comments?fields=id,text,username,timestamp,like_count,"
               f"replies{{username,text}}&limit=50&access_token={t}")
        try:
            cs = _req(url).get('data', [])
        except RuntimeError as e:
            print('erro', m['id'], e); continue
        for c in cs:
            if c.get('username') == NOSSO:
                continue
            reps = (c.get('replies') or {}).get('data', [])
            if any(r.get('username') == NOSSO for r in reps):
                continue
            out.append({'comment_id': c['id'], 'post': m.get('permalink'), 'legenda': (m.get('caption') or '')[:90],
                        'usuario': c.get('username'), 'texto': c.get('text'), 'data': c.get('timestamp')})
    os.makedirs(DIR, exist_ok=True)
    json.dump(out, open(f'{DIR}/pendentes.json', 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'comentários sem resposta')


def responder():
    p = f'{DIR}/respostas.json'
    if not os.path.exists(p):
        print('sem respostas.json'); return
    rs = json.load(open(p)); env = []
    env_p = f'{DIR}/enviadas.json'
    antigas = json.load(open(env_p)) if os.path.exists(env_p) else []
    feitas = {x['comment_id'] for x in antigas}
    for r in rs:
        if r['comment_id'] in feitas:
            continue
        res = _req(f"{_api()}/{r['comment_id']}/replies", {'message': r['texto'], 'access_token': token()})
        r['reply_id'] = res.get('id'); env.append(r); print('respondido', r['comment_id'])
    json.dump(antigas + env, open(env_p, 'w'), ensure_ascii=False, indent=1)
    json.dump([], open(p, 'w'))


if __name__ == '__main__':
    {'listar': listar, 'responder': responder}[sys.argv[1]]()
