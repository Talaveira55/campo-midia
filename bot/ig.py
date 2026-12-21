"""Publicação no Instagram (API com login do Instagram, graph.instagram.com).
Variáveis de ambiente: IG_TOKEN (token de longa duração), IG_USER_ID (opcional; descoberto pelo token).
"""
import os, time, json, urllib.request, urllib.parse

IG_ID_PADRAO = '17841463232478806'  # @farialimadoagro


def _api():
    # Token do Facebook (EAA...) usa graph.facebook.com; token do Instagram (IG...) usa graph.instagram.com
    return 'https://graph.facebook.com/v21.0' if os.environ.get('IG_TOKEN', '').strip().startswith('EAA') else 'https://graph.instagram.com/v21.0'


def _req(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method='POST' if body else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'Instagram respondeu {e.code}: {e.read().decode()[:500]}')


def token():
    t = os.environ.get('IG_TOKEN', '').strip()
    if not t:
        raise SystemExit('Falta o segredo IG_TOKEN no GitHub.')
    return t


def user_id():
    uid = os.environ.get('IG_USER_ID', '').strip()
    if uid:
        return uid
    if token().startswith('EAA'):
        return IG_ID_PADRAO
    return _req(f'{_api()}/me?fields=user_id,username&access_token={token()}')['user_id']


def _wait(cid, tries=60):
    for _ in range(tries):
        st = _req(f'{_api()}/{cid}?fields=status_code,status&access_token={token()}')
        if st.get('status_code') == 'FINISHED':
            return
        if st.get('status_code') == 'ERROR':
            raise RuntimeError(f'Instagram recusou a mídia: {st}')
        time.sleep(10)
    raise RuntimeError('Instagram demorou demais para processar a mídia.')


def _publish(cid):
    return _req(f'{_api()}/{user_id()}/media_publish', {'creation_id': cid, 'access_token': token()})['id']


def publicar(tipo, url, legenda='', colaboradores=None):
    """tipo: story | imagem | reel. url: link público do arquivo."""
    d = {'access_token': token()}
    if tipo == 'story':
        d['media_type'] = 'STORIES'
        d['video_url' if url.endswith('.mp4') else 'image_url'] = url
    elif tipo == 'reel':
        d.update(media_type='REELS', video_url=url, caption=legenda, share_to_feed='true')
    else:
        d.update(image_url=url, caption=legenda)
    if colaboradores:
        d['collaborators'] = json.dumps(colaboradores)
    cid = _req(f'{_api()}/{user_id()}/media', d)['id']
    _wait(cid)
    return _publish(cid)


def renovar_token():
    """Renova o token de longa duração (vale 60 dias). Devolve o token novo."""
    if token().startswith('EAA'):
        raise SystemExit('Token do Facebook: renovação automática não se aplica; gere outro no painel da Meta quando vencer.')
    r = _req(f'https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={token()}')
    return r['access_token']
