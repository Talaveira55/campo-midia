"""Identidade visual Faria Lima do Agro — helpers PIL compartilhados (cards e Reels)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np

import os as _os
FD = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fonts') + '/'
PF, I4, I6, I8 = FD + 'pf800.ttf', FD + 'inter400.ttf', FD + 'inter600.ttf', FD + 'inter800.ttf'
_fc = {}
def F(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

GREEN = (11, 46, 34); GREEN2 = (20, 82, 59); GREEN3 = (6, 28, 21)
GOLD = (217, 174, 72); GOLDL = (251, 227, 160); GOLDD = (156, 116, 32)
CREAM = (246, 241, 230); INK = (24, 36, 30); GREY = (110, 120, 114)
WHITE = (255, 255, 255); UP = (46, 184, 110); DOWN = (226, 77, 66)
HANDLE = '@farialimadoagro'


def gold_fill(size):
    w, h = size
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    t = np.clip(0.65 * y + 0.35 * x, 0, 1)
    stops = [(0, (251, 227, 160)), (0.5, (217, 174, 72)), (1, (156, 116, 32))]
    out = np.zeros((h, w, 3))
    for c in range(3):
        out[..., c] = np.interp(t, [s[0] for s in stops], [s[1][c] for s in stops])
    return Image.fromarray(out.astype('uint8'), 'RGB')


def text_size(text, font):
    b = font.getbbox(text)
    return b[2] - b[0], b[3] - b[1]


def gold_text(img, xy, text, font, anchor='la', shadow=True):
    d = ImageDraw.Draw(img)
    bbox = d.textbbox(xy, text, font=font, anchor=anchor)
    x0, y0, x1, y1 = [int(v) for v in bbox]
    x0 -= 4; y0 -= 4; x1 += 4; y1 += 4
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).text(xy, text, font=font, anchor=anchor, fill=255)
    if shadow:
        sh = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55))
        img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), ImageChops_offset(sh, 0, 8))
    g = gold_fill((max(1, x1 - x0), max(1, y1 - y0)))
    layer = Image.new('RGB', img.size); layer.paste(g, (x0, y0))
    img.paste(layer, (0, 0), m)
    return bbox


def ImageChops_offset(im, dx, dy):
    from PIL import ImageChops
    return ImageChops.offset(im, dx, dy)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def rich_lines(d, segs, font, maxw):
    """segs: list of (text, color_or_'gold'). Returns list of lines; each line list of (word, color)."""
    words = []
    for t, c in segs:
        for w in t.split():
            words.append((w, c))
    lines, cur, cw = [], [], 0
    sp = d.textlength(' ', font=font)
    for w, c in words:
        wl = d.textlength(w, font=font)
        if cur and cw + sp + wl > maxw:
            lines.append(cur); cur, cw = [], 0
        cur.append((w, c)); cw += (sp if len(cur) > 1 else 0) + wl
    if cur: lines.append(cur)
    return lines


def draw_rich(img, x, y, segs, font, maxw, lh, align='left', stroke=0):
    d = ImageDraw.Draw(img)
    lines = rich_lines(d, segs, font, maxw)
    sp = d.textlength(' ', font=font)
    for ln in lines:
        lw = sum(d.textlength(w, font=font) for w, _ in ln) + sp * (len(ln) - 1)
        cx = x if align == 'left' else x + (maxw - lw) / 2
        for w, c in ln:
            if c == 'gold':
                gold_text(img, (cx, y), w, font, shadow=False)
            else:
                d.text((cx, y), w, font=font, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0) if stroke else None)
            cx += d.textlength(w, font=font) + sp
        y += lh
    return y


def cover(path, w, h, focus=(0.5, 0.5), zoom=1.0):
    im = Image.open(path).convert('RGB') if isinstance(path, str) else path
    sw, sh = im.size
    s = max(w / sw, h / sh) * zoom
    nw, nh = int(sw * s + 0.5), int(sh * s + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * focus[0]); y = int((nh - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def vgrad(w, h, c, a0, a1, p0=0.0, p1=1.0, power=1.0):
    t = np.clip((np.linspace(0, 1, h) - p0) / max(1e-6, p1 - p0), 0, 1) ** power
    a = (a0 + (a1 - a0) * t) * 255
    m = Image.fromarray(np.repeat(a.astype('uint8')[:, None], w, 1), 'L')
    return Image.new('RGB', (w, h), c), m


def overlay_grad(img, c, a0, a1, p0, p1, power=1.0):
    col, m = vgrad(img.width, img.height, c, a0, a1, p0, p1, power)
    img.paste(col, (0, 0), m)


def logo(img, x, y, size=1.0, anchor='l', color=WHITE):
    """Logotipo horizontal: 'Faria Lima do' + AGRO dourado."""
    d = ImageDraw.Draw(img)
    f1 = F(PF, int(30 * size)); f2 = F(PF, int(40 * size))
    t1 = 'Faria Lima do '
    w1 = d.textlength(t1, font=f1); w2 = d.textlength('AGRO', font=f2)
    tw = w1 + w2
    x0 = x if anchor == 'l' else (x - tw / 2 if anchor == 'm' else x - tw)
    d.text((x0, y), t1, font=f1, fill=color, anchor='ls')
    gold_text(img, (x0 + w1, y + 1), 'AGRO', f2, anchor='ls', shadow=False)
    return tw


def pill(img, x, y, text, font, bg=GOLD, fg=GREEN3, padx=22, pady=12, r=None):
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=font)
    asc, desc = font.getmetrics()
    h = asc + desc + 2 * pady - 8
    r = r if r is not None else h // 2
    d.rounded_rectangle([x, y, x + tw + 2 * padx, y + h], radius=r, fill=bg)
    d.text((x + padx, y + h / 2), text, font=font, fill=fg, anchor='lm')
    return x + tw + 2 * padx, y + h


def arrow(d, x, y, up, s=18, col=None):
    col = col or (UP if up else DOWN)
    if up: d.polygon([(x, y + s), (x + s, y + s), (x + s / 2, y)], fill=col)
    else: d.polygon([(x, y), (x + s, y), (x + s / 2, y + s)], fill=col)
