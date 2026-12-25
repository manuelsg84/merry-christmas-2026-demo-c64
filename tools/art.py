"""Lienzo vectorial que se reduce a sprites de 24x21."""
import numpy as np
from PIL import Image, ImageDraw
K = 8


class Art:
    """lienzo con indices de capa; 0 = transparente"""
    def __init__(s, w=24, h=21, scale=1., ax=12, ay=20):
        s.w, s.h, s.k, s.ax, s.ay = w, h, scale, ax, ay
        s.im = Image.new('L', (w * K, h * K), 0)
        s.d = ImageDraw.Draw(s.im)

    def p(s, pts):
        return [((s.ax + (x - s.ax) * s.k) * K, (s.ay + (y - s.ay) * s.k) * K) for x, y in pts]

    def poly(s, c, *pts): s.d.polygon(s.p(pts), fill=c)

    def line(s, c, w, *pts):
        w = max(w * s.k, .9) * K
        q = s.p(pts)
        s.d.line(q, fill=c, width=int(w))
        for x, y in q:
            s.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=c)

    def ell(s, c, x, y, rx, ry=None):
        ry = ry or rx
        (a, b), = s.p([(x, y)])
        s.d.ellipse([a - rx * s.k * K, b - ry * s.k * K, a + rx * s.k * K, b + ry * s.k * K], fill=c)

    def get(s, mc, th=.45):
        px = 2 if mc else 1
        a = np.array(s.im).reshape(s.h, K, s.w // px, K * px)
        cov = np.stack([(a == c).mean((1, 3)) for c in range(4)])
        best = cov[1:].argmax(0) + 1
        return np.where(cov[1:].sum(0) >= th, best, 0)
