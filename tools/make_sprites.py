#!/usr/bin/env python3
"""Sprites dibujados con vectores y reducidos a 24x21. Uso: make_sprites.py salida.bin [previa.png]"""
import sys
import math
import numpy as np
from PIL import Image
from art import Art
bank = []       # (matriz 21x24 de valores, multicolor?, colores previa)


def add(m, mc, cols):
    n = 12 if mc else 24
    for x in range(0, m.shape[1], n):
        bank.append((m[:, x:x + n], mc, cols))
    return m


# --- 0,1: copos cercanos
for r, cx in ((4.2, 12), (2.8, 12)):
    a = Art()
    for i in range(3):
        t = i * math.pi / 3 + .52
        a.line(1, .9, (cx - r * math.cos(t), 10 - r * math.sin(t)), (cx + r * math.cos(t), 10 + r * math.sin(t)))
    a.ell(1, cx, 10, 1.3)
    add(a.get(0, .4), 0, [1])

# --- 2,3 capa dorada (hires) y 4,5 capa multicolor: trineo de Santa mirando a la derecha
g = Art(48)
g.line(1, 1.1, (3, 19.4), (36, 19.4), (40, 18), (41.5, 15.5), (40, 14))
for x in (10, 20, 30):
    g.line(1, 1, (x, 16), (x, 19))
g.line(1, 1.1, (3, 9.5), (8, 11.5), (22, 11.5))
g.ell(1, 10, 6.5, 5.2, 5)
g.ell(1, 11, 1.8, 2, 1.4)
g.line(1, .8, (31, 9.5), (47, 8.5))
add(g.get(0), 0, [7])
m = Art(48)                                  # 1=$d025 blanco 2=rojo propio 3=$d026 piel
m.poly(2, (3, 9), (7, 11), (31, 11), (37, 9), (39, 12), (35, 17), (7, 17))
m.poly(1, (6, 13.2), (35, 13.2), (34, 14.6), (7, 14.6))
m.poly(2, (17, 12), (19, 5.5), (26, 5.5), (28.5, 12))
m.line(2, 3, (24, 7.5), (30, 9.5))
m.ell(1, 31, 9.5, 1.6)
m.poly(3, (22, 3), (28, 3), (29, 5), (28, 7), (22, 7))
m.poly(1, (21, 5.2), (24, 5.2), (25, 7), (29, 7), (27, 11), (23, 11))
m.poly(2, (19.5, 2.6), (22, 0), (25, 0), (27.5, 2.6))
m.line(2, 1.6, (21, 1), (17.5, 2.6))
m.ell(1, 17, 3.3, 1.4)
m.line(1, 1.3, (20.5, 2.9), (27.5, 2.9))
add(m.get(1), 1, [1, 2, 10])

# --- 6-9 reno al galope
for f in range(4):
    a = Art()
    t = f * math.pi / 2
    b = .6 * math.sin(t)
    a.ell(1, 10, 11 + b, 6.2, 2.7)
    a.line(1, 2.6, (15, 10 + b), (18, 6 + b))
    a.line(1, 2.4, (18, 5.5 + b), (21.5, 6.6 + b))
    a.line(1, .9, (17.4, 4.5 + b), (16, 1.5 + b), (17.4, .6 + b))
    a.line(1, .9, (16.4, 2.8 + b), (14, 1.6 + b))
    a.line(1, .9, (18.4, 4 + b), (19.4, 1.2 + b))
    a.line(1, 1.2, (4, 10 + b), (2.4, 8.4 + b))
    for x, ph in ((14.6, 0), (13.4, .9), (6, math.pi), (5, math.pi + .9)):
        s = math.sin(t + ph)
        kx = x + 2.3 * s
        a.line(1, 1.2, (x, 12 + b), (kx, 15.5 + b), (kx + 2.4 * math.cos(t + ph) - 1, 19 + b))
    add(a.get(0, .42), 0, [8])

# --- 10-17 estrella 3D girando sobre su eje vertical
for f in range(8):
    a = Art()
    c = math.cos(f * math.pi / 8)
    c = c if abs(c) > .14 else .14
    pts = []
    for i in range(10):
        t = -math.pi / 2 + i * math.pi / 5
        r = 9.5 if i % 2 == 0 else 4.1
        pts.append((12 + r * math.cos(t) * c, 10.5 + r * math.sin(t)))
    a.poly(1, *pts)
    add(a.get(0), 0, [7])

# --- 18-21 humo
for f in range(4):
    a = Art()
    r = 1.6 + f * 1.25
    a.ell(1, 12, 10, r)
    a.ell(1, 12 + r * .8, 10 + r * .4, r * .7)
    a.ell(1, 12 - r * .9, 10 + r * .3, r * .6)
    m = a.get(0)
    if f >= 2:
        y, x = np.indices(m.shape)
        m = m * (((x + y) % 2 == 0) if f == 3 else ((x % 2 + y % 2) != 2))
    add(m, 0, [15])

# --- 22-37 nino en trineo: 4 tamanos x (derecha,izquierda) x (contorno hires, multicolor)
for s in (.42, .6, .8, 1.):
    o = Art(scale=s)
    o.line(1, 1.3, (2, 19.4), (19, 19.4), (22, 17.4), (22.4, 15.4))
    o.line(1, 1.6, (4, 16), (20, 16))
    o.line(1, 1, (6, 16), (6, 19))
    o.line(1, 1, (16, 16), (16, 19))
    o.line(1, 2.2, (18.4, 14.8), (19.4, 12.6))
    if s > .7:
        o.ell(1, 14.2, 5.6, .6)
    o.line(1, .7, (16.5, 11), (21.5, 15.4))
    c = Art(scale=s)                         # 1=$d025 verde 2=rojo propio 3=$d026 piel
    c.poly(2, (6, 15.4), (7, 8.6), (12.5, 8), (14, 15.4))
    c.line(2, 2.8, (9, 14), (17.6, 14))
    c.line(2, 2.4, (11.6, 9.8), (16, 11.4))
    c.ell(3, 12, 5, 3.4)
    c.poly(1, (8, 4), (9, 1), (12, 0), (15.4, 3.6))
    c.line(1, 2.1, (7.6, 8), (14, 8))
    c.line(1, 1.6, (8, 8), (3, 6.6))
    H_, C_ = o.get(0, .4), c.get(1, .4)
    for flip in (0, 1):
        add(H_[:, ::-1] if flip else H_, 0, [9])
        add(C_[:, ::-1] if flip else C_, 1, [5, 2, 10])

out = bytearray()
for m, mc, _ in bank:
    for r in m:
        bits = ''.join(('{:02b}'.format([0, 1, 2, 3][v]) if mc else str(int(v))) for v in r)
        out += bytes(int(bits[i:i + 8], 2) for i in (0, 8, 16))
    out.append(0)
open(sys.argv[1], 'wb').write(out)
print("sprites:", len(bank))
if len(sys.argv) > 2:
    from c64 import PAL
    im = np.zeros((5 * 22, 8 * 25, 3), np.uint8) + 60
    for i, (m, mc, cols) in enumerate(bank):
        y, x = i // 8 * 22, i % 8 * 25
        big = np.repeat(m, 2 if mc else 1, 1)
        for v, c in enumerate(cols):
            im[y:y + 21, x:x + 24][big == v + 1] = PAL[c]
    Image.fromarray(im).resize((1200, 660), 0).save(sys.argv[2])
