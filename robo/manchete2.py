"""Manchete estilo 2 (referência Canal Rural): foto cheia, degradê embaixo,
título centralizado em branco com destaque dourado, logo centralizada e barra dourada.
Uso: python3 manchete2.py foto.jpg saida.png "TAG" "Título com *destaque*" "Fonte: X" [focox] [focoy] [zoom]
"""
import sys
import os
from PIL import Image, ImageDraw, ImageFont
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

W, H = 1080, 1350
GOLD = (212, 175, 55)
DARK = (8, 32, 22)
F8 = os.path.join(BASE, 'fonts', 'inter800.ttf')
F6 = os.path.join(BASE, 'fonts', 'inter600.ttf')
LOGO = os.path.join(BASE, 'assets', 'logo_t3.png')


def cover(path, fx, fy, zoom):
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height) * zoom
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int(min(max(im.width * fx - W / 2, 0), im.width - W))
    y = int(min(max(im.height * fy - H / 2, 0), im.height - H))
    return im.crop((x, y, x + W, y + H))


def grad(img, y0, y1, a1):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(y0, H):
        t = min(1, (y - y0) / max(1, y1 - y0))
        d.line([(0, y), (W, y)], fill=DARK + (int(255 * a1 * t ** 1.4),))
    img.paste(Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB'))


def words(title):
    out, gold = [], False
    for part in title.split('*'):
        for w in part.split():
            out.append((w, gold))
        gold = not gold
    return out


def lines_for(d, ws, font, maxw):
    lines, cur = [], []
    for w in ws:
        test = ' '.join(x for x, _ in cur + [w])
        if cur and d.textlength(test, font=font) > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines


def render(foto, out, tag, titulo, fonte, fx=0.5, fy=0.5, zoom=1.0):
    img = cover(foto, fx, fy, zoom)
    grad(img, 560, 1060, 0.96)
    d = ImageDraw.Draw(img)
    ws = words(titulo)
    for size in (70, 66, 62, 58, 54):
        font = ImageFont.truetype(F8, size)
        ls = lines_for(d, ws, font, 940)
        if len(ls) <= 3: break
    lh = int(size * 1.18)
    logo = Image.open(LOGO).convert('RGBA')
    lw = 230; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    bottom = H - 34 - logo.height - 26
    ffont = ImageFont.truetype(F6, 24)
    fy_ = bottom - 30
    ty = fy_ - 26 - len(ls) * lh
    # tag acima do título
    tfont = ImageFont.truetype(F8, 24)
    tw = d.textlength(tag, font=tfont)
    px, py = (W - tw) / 2 - 18, ty - 62
    d.rounded_rectangle([px, py, px + tw + 36, py + 42], 8, fill=GOLD)
    d.text((W / 2, py + 21), tag, font=tfont, fill=DARK, anchor='mm')
    for i, l in enumerate(ls):
        total = d.textlength(' '.join(x for x, _ in l), font=font)
        x = (W - total) / 2; y = ty + i * lh
        for j, (w, g) in enumerate(l):
            txt = w + (' ' if j < len(l) - 1 else '')
            d.text((x + 3, y + 3), txt, font=font, fill=(0, 0, 0))
            d.text((x, y), txt, font=font, fill=GOLD if g else (255, 255, 255))
            x += d.textlength(txt, font=font)
    d.text((W / 2, fy_), fonte, font=ffont, fill=(215, 222, 215), anchor='mm')
    img.paste(logo, ((W - lw) // 2, bottom + 12), logo)
    d.rectangle([0, H - 12, W, H], fill=GOLD)
    img.save(out)


if __name__ == '__main__':
    a = sys.argv
    render(a[1], a[2], a[3], a[4], a[5], *[float(x) for x in a[6:9]])
