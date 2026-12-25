#!/usr/bin/env python3
"""Sprites del lago (tren renderizado en 3D por tramos de via + patinadores) y sus recorridos.
Uso: make_sprites_lago.py sprites2.bin rutas.asm [previa.png]"""
import sys
import numpy as np
from art import Art
from lago_geo import *
STEP = .048                       # avance del tren por fotograma
q, tg, s1, s2, st = track(STEP)
n = len(q); s = np.arange(n)*st
px, py, pz = project(np.stack([q[:, 0], 0*s, q[:, 1]], 1)); ang = np.arctan2(tg[:, 1], tg[:, 0])
# tramos: nuevo dibujo cuando cambian bastante el angulo o el tamano
view = np.unwrap(ang+np.arctan2(q[:, 0], q[:, 1])); feat = np.abs(np.diff(view))/.20+np.abs(np.diff(np.log(pz)))/.10
cum = np.r_[0, np.cumsum(feat)]; NK = min(16, int(np.ceil(cum[-1]))); key = np.minimum((cum/cum[-1]*NK).astype(int), NK-1)

def bx(p, c, b): d = np.abs(p-np.array(c))-np.array(b); return np.sqrt((np.maximum(d, 0)**2).sum(1))+np.minimum(d.max(1), 0)
def model(p, loco):               # 1 negro, 2 color propio, 3 ventanas
    x, y, z = p.T
    if loco:
        parts = [(bx(p, (0, .10, 0), (.46, .10, .15)), 1),
                 (np.maximum(np.hypot(y-.32, z)-.16, np.abs(x-.13)-.33), 2),
                 (np.maximum(np.hypot(y-.32, z)-.165, np.abs(x-.44)-.035), 1),
                 (bx(p, (-.27, .37, 0), (.18, .21, .21)), 2), (bx(p, (-.27, .60, 0), (.23, .04, .25)), 1),
                 (np.maximum(np.hypot(x-.30, z)-.075, np.abs(y-.52)-.12), 1)]
    else:
        parts = [(bx(p, (0, .10, 0), (.44, .09, .16)), 1), (bx(p, (0, .40, 0), (.45, .22, .21)), 2), (bx(p, (0, .64, 0), (.47, .04, .24)), 1)]
    d = np.array([a for a, _ in parts]); return d.min(0), np.array([b for _, b in parts])[d.argmin(0)]
def sprite(i, loco):
    ss = 4; X, Y = np.meshgrid((np.arange(24*ss)+.5)/ss+round(px[i])-12, (np.arange(21*ss)+.5)/ss+round(py[i])-16)
    dx, dy = (X.ravel()-160)/F, (100-Y.ravel())/F; D = np.stack([dx, dy*CP-SP, dy*SP+CP], 1); D /= np.sqrt((D**2).sum(1))[:, None]
    ca, sa = np.cos(ang[i]), np.sin(ang[i])
    loc = lambda p: np.stack([(p[:, 0]-q[i, 0])*ca+(p[:, 2]-q[i, 1])*sa, p[:, 1], -(p[:, 0]-q[i, 0])*sa+(p[:, 2]-q[i, 1])*ca], 1)
    t = np.full(len(D), pz[i]-1.5)
    for _ in range(50): t += model(loc(EYE+D*t[:, None]), loco)[0]
    p = loc(EYE+D*t[:, None]); d, m = model(p, loco); m = np.where(d < .02, m, 0)
    if loco: w = (np.abs(p[:, 0]+.27) < .10) & (np.abs(p[:, 1]-.43) < .09)
    else: w = (np.abs(np.abs(p[:, 0]-.0)-.22) < .11) & (np.abs(p[:, 1]-.44) < .10)
    m = np.where((m == 2) & w & (np.abs(p[:, 2]) > .17), 3, m).reshape(21, ss, 12, 2*ss)
    c = np.stack([(m == k).mean((1, 3)) for k in range(4)]); return np.where(c[1:].sum(0) >= .45, c[1:].argmax(0)+1, 0)
bank = []
for loco in (1, 0):
    for k in range(NK): j = np.where(key == k)[0]; bank.append(sprite(j[len(j)//2], loco))

def skater(size, frame):          # 1 negro 2 propio 3 piel; mira a la derecha
    a = Art(scale=size)
    if frame:
        a.line(1, 1.9, (11, 12), (7, 15.5), (2.5, 16)); a.line(1, 1.9, (12, 12), (13.5, 16), (12, 19))
        a.line(1, 1.1, (9, 19.8), (16, 19.8)); a.line(1, 1.1, (1.6, 14), (2, 18)); a.line(2, 2, (13, 8), (18.5, 10)); a.line(2, 2, (11, 8), (5.5, 9))
    else:
        a.line(1, 1.9, (11, 12), (8.5, 15.5), (7, 19)); a.line(1, 1.9, (12, 12), (14, 15.5), (13.5, 19))
        a.line(1, 1.1, (4.5, 19.8), (10, 19.8)); a.line(1, 1.1, (12, 19.8), (17.5, 19.8)); a.line(2, 2, (13, 8), (16.5, 11)); a.line(2, 2, (11, 8), (8, 11.5))
    a.poly(2, (9.4, 13), (10.4, 6.6), (14.6, 6.6), (14, 13)); a.ell(3, 13.6, 4.4, 2.5); a.poly(2, (10.6, 3.6), (11.4, .6), (15, .6), (16.4, 3.4))
    return a.get(1, .42)
for size in (.74, .95):
    for f in (0, 1):
        m = skater(size, f); bank += [m, m[:, ::-1]]
for size, f in [(k, f) for k in (.86, .74) for f in range(4)]:   # pirueta cerca y lejos: frente, perfil, espalda, perfil
    a = Art(scale=size); w = (7, 3, 7, 3)[f]
    a.line(1, 2, (12, 12), (12, 19)); a.line(1, 1.1, (9.5, 19.8), (14.5, 19.8)); a.line(1, 1.8, (12, 14), (12+w*.6*(1 if f < 2 else -1), 16))
    a.poly(2, (9.6, 13.4), (10, 7), (14, 7), (14.4, 13.4)); a.line(2, 1.8, (12, 8), (12-w, 4.5)); a.line(2, 1.8, (12, 8), (12+w, 4.5))
    a.ell(2 if f == 2 else 3, 12, 4.6, 2.5); a.poly(2, (9.2, 3.6), (10.4, .6), (13.6, .6), (14.8, 3.6)); m = a.get(1, .42)
    if size < .8: rb = np.where(m.any(1))[0].max(); m[rb-3:rb, 6] = 1        # pierna de apoyo hasta el patin
    bank.append(m)
o = bytearray()
for m in bank:
    for r in m:
        b = ''.join('{:02b}'.format(int(v)) for v in r); o += bytes(int(b[i:i+8], 2) for i in (0, 8, 16))
    o.append(0)
open(sys.argv[1], 'wb').write(o)
X = np.round(px).astype(int)+12; Y = np.round(py).astype(int)+34; prio = (s < s1+1.2) | (s > s2-1.2)
vis = (X > 0) & (X < 344); Y = np.where(vis, Y, 0); X = np.clip(X, 0, 511)
with open(sys.argv[2], 'w') as f:
    f.write("; generado por make_sprites_lago.py\nNT = %d\nNK = %d\nLAG = %d\n" % (n, NK, round(1.08/STEP)))
    # la chimenea va .3 por delante: solo echa humo entre las bocas de los dos tuneles
    f.write("HUMO0 = %d\nHUMO1 = %d\n" % (np.ceil((s1-.1)/st), (s2-.45)/st))
    def tab(nm, a): f.write(nm+"\n"+"".join(" .byte "+",".join(str(int(v)) for v in a[i:i+24])+"\n" for i in range(0, len(a), 24)))
    tab("tr_x", X & 255); tab("tr_y", Y); tab("tr_f", (X >> 8) | prio*2 | key*4)
    for i, k in enumerate((.8, .52)):
        a, b, _ = orbit(k); a = np.round(a)+12-40; assert a.min() >= 0 and a.max() < 256, (a.min(), a.max())
        tab("ox%d" % (i+1), a); tab("oy%d" % (i+1), np.round(b)+30)
    a, b, _ = orbit(0, 1); f.write("SPX = %d\nSPY = %d\nYBIG = %d\n" % (a[0]+12-40, b[0]+30, b[0]+30))
print("tren: %d pasos, %d dibujos por vagon; sprites %d" % (n, NK, len(bank)))
if len(sys.argv) > 3:
    from PIL import Image
    from c64 import PAL
    im = np.full((-(-len(bank)//11)*22, 11*25, 3), 150, np.uint8)
    for i, m in enumerate(bank):
        b = np.repeat(m, 2, 1); z = im[i//11*22:i//11*22+21, i % 11*25:i % 11*25+24]
        for v, c in ((1, 0), (2, 2), (3, 10)): z[b == v] = PAL[c]
    Image.fromarray(im).resize((im.shape[1]*4, im.shape[0]*4), 0).save(sys.argv[3])
