#!/usr/bin/env python3
"""Segunda escena (lago helado, tren, pinos y casitas) -> bitmap multicolor.
En las celdas por donde pasan sprites "por detras" los pixeles tapadores usan las ranuras
2/3 y el resto 0/1: asi el VIC oculta trenes en los tuneles y patinadores tras la valla.
Uso: render_lago.py carpeta_salida [previa.png]"""
import sys, itertools
import numpy as np
from PIL import Image
from c64 import PAL
from lago_geo import *
OUT = sys.argv[1]; PREV = sys.argv[2] if len(sys.argv) > 2 else None
W, H = 160, 200; rng = np.random.RandomState(7)

def ln(a): return np.sqrt((a*a).sum(1))
def box(p, c, b, r=0.):
    q = np.abs(p-np.array(c))-np.array(b)+r
    return ln(np.maximum(q, 0))+np.minimum(q.max(1), 0)-r
def cone(p, c, r, h):
    q = p-np.array(c); d = np.hypot(q[:, 0], q[:, 2])
    return np.maximum((d*h+(q[:, 1]-h)*r)/np.hypot(r, h), -q[:, 1])
def local(p, o, ang):
    q = p-np.array(o); c, s = np.cos(ang), np.sin(ang)
    return np.stack([q[:, 0]*c-q[:, 2]*s, q[:, 1], q[:, 0]*s+q[:, 2]*c], 1)
def tun(p, m, d):                       # u = hacia dentro, r = radio
    x, z = p[:, 0]-m[0], p[:, 2]-m[1]
    return x*d[0]+z*d[1], np.hypot(x*d[1]-z*d[0], p[:, 1]-.05)
def hills(x, z): return 3.0*np.exp(-((z-43)/6.)**2)*(1+.3*np.sin(x*.21+1)+.16*np.sin(x*.57))

GROUND, MOUND, STONE, FENCE, TREE, WALL, ROOF, SKY = range(8)
PINES = [(-8.3,24,3.2),(-5.0,27.5,3.0),(.6,28.5,3.7),(5.1,26.6,3.1),(-11.6,20.5,3.0),(10.4,24.5,3.6),(-13.5,28,3.6),(13.8,29,3.8),(9.6,16.4,2.2)]
HOUSES = [(-2.2,30,1.75,.5),(3.2,31.5,1.7,-.45),(8.0,31,1.9,.45),(-9.0,32,1.9,-.4),(-14.8,34,1.9,.5),(14.5,35,1.9,-.4)]
MND = [(M1+D1*1.9, 1.95), (M2+D2*1.9, 2.2)]
POSTS = [(LC[0]+LA*1.09*np.cos(a), LC[1]+LB*1.11*np.sin(a)) for a in np.arange(30)*2*np.pi/30]

def scene(p):
    ds, ms = [], []
    def add(d, m): ds.append(d); ms.append(m)
    x, y, z = p.T
    add((y-hills(x, z))*.75, GROUND)
    for (m, d), (c, r) in zip(((M1, D1), (M2, D2)), MND):
        u, rr = tun(p, m, d)
        hole = np.maximum(rr-.80, np.maximum(-.6-u, u-4.5))
        add(np.maximum((ln((p-np.array([c[0], 0, c[1]]))/r)-1)*r, -hole), MOUND)
        add(np.maximum(np.maximum(np.abs(rr-.93)-.13, np.abs(u-.02)-.16), -y), STONE)
    qx, qz = (x-LC[0])/(LA*1.09), (z-LC[1])/(LB*1.11); k = np.hypot(qx, qz)+1e-6
    e = (k-1)*k/np.hypot(qx/(LA*1.09), qz/(LB*1.11))
    add((np.minimum(np.hypot(e, y-.26), np.hypot(e, y-.50))-.05)*.8, FENCE)
    d = 1e9
    for a, b in POSTS: d = np.minimum(d, np.maximum(np.hypot(x-a, z-b)-.085, np.abs(y-.33)-.36))
    add(d, FENCE)
    for a, b, h in PINES:
        t = np.minimum(np.minimum(cone(p, (a, h*.10, b), h*.36, h*.46), cone(p, (a, h*.34, b), h*.28, h*.40)), cone(p, (a, h*.58, b), h*.19, h*.42))
        add(t*.85, TREE)
    for a, b, s, g in HOUSES:
        l = local(p, (a, 0, b), g)/s; n = .70711
        add(np.minimum(box(l, (0, .45, 0), (.72, .5, .8)), np.maximum(np.maximum((np.abs(l[:, 0])+l[:, 1]-1.62)*n, .9-l[:, 1]), np.abs(l[:, 2])-.8))*s, WALL)
        ax = np.abs(l[:, 0])
        add(np.maximum(np.maximum(np.abs((ax+l[:, 1]-1.72)*n)-.09, np.abs(l[:, 2])-.95), ax-.86)*s, ROOF)
    return np.array(ds), np.array(ms)
def dist(p): return scene(p)[0].min(0)

X, Y = np.meshgrid(np.arange(W)*2+1., np.arange(H)+.5)
dx = (X.ravel()-160)/F; dy = (100-Y.ravel())/F
D = np.stack([dx, dy*CP-SP, dy*SP+CP], 1); D /= ln(D)[:, None]
N = W*H; t = np.full(N, 7.); act = np.arange(N); hit = np.zeros(N, bool)
for i in range(170):
    d = dist(EYE+D[act]*t[act, None]); t[act] += d; h = d < .0012*t[act]; hit[act[h]] = True
    act = act[~h & (t[act] < 62)]
    if not len(act): break
hi = np.where(hit)[0]; P = EYE+D*t[:, None]; ph = P[hi]
a, b = scene(ph); mat = np.full(N, SKY); mat[hi] = b[a.argmin(0)]
nn = np.stack([dist(ph+o)-dist(ph-o) for o in np.eye(3)*.012], 1); nn /= ln(nn)[:, None]+1e-9
L = unit((1, 1)); L = np.array([-.55, .68, -.48]); L /= np.sqrt(L@L)
sh = np.ones(len(hi)); tt = np.full(len(hi), .08)
for i in range(32):
    d = dist(ph+nn*.03+L*tt[:, None]); sh = np.minimum(sh, np.clip(8*d/tt, 0, 1)); tt += np.clip(d, .05, .7)
sd = np.zeros(N); sd[hi] = .22+.78*np.clip(nn@L, 0, 1)*(.25+.75*sh)

BAY = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.+1/32.
bay = np.tile(BAY, (H//4, W//4)).ravel(); col = np.zeros(N, int)
def ramp(I, r, v):
    r = np.array(r); v = np.clip(v, 0, .9999)*(len(r)-1); b = v.astype(int)
    col[I] = np.where(v-b > bay[I], r[np.minimum(b+1, len(r)-1)], r[b])
x, y, z = P.T; yy = Y.ravel()
I = mat == SKY; ramp(I, [0, 6, 6, 14], (yy[I]+4)/62)
I = mat == GROUND; ramp(I, [6, 14, 3, 1, 1], np.where(z[I] > 36, sd[I]*.50, sd[I]*.90))
el = np.hypot((x-LC[0])/LA, (z-LC[1])/LB)
ice = I & (el < 1)
v = .60+.25*np.sin(x*1.1+z*.8)+.18*np.sin(x*2.3-z*2.1)
for k, ph_ in ((.80, 0), (.52, 1), (.3, 2)): v = np.where(np.abs(el-k-.05*np.sin(3*np.arctan2(z-LC[1], x-LC[0])+ph_)) < .012, .05, v)
ramp(ice, [14, 3], v[ice]); col[I & (np.abs(el-1.0) < .022)] = 6
q, tg, s1, s2, st = track()                      # via: traviesas y railes
ii = np.where(I & (z < 24) & (el > 1.1))[0]; best = np.full(len(ii), 9.); arc = np.zeros(len(ii)); lat = np.zeros(len(ii))
for k in range(0, len(q), 2):
    ax, az = x[ii]-q[k, 0], z[ii]-q[k, 1]; d = np.hypot(ax, az); m = d < best
    best[m] = d[m]; lat[m] = (ax*tg[k, 1]-az*tg[k, 0])[m]; arc[m] = k*st+(ax*tg[k, 0]+az*tg[k, 1])[m]
c = col[ii]; c[(np.abs(lat) < .36) & (best < .4) & ((arc/.34) % 1 < .42)] = 9
c[(best < .4) & (np.abs(np.abs(lat)-.21) < .05)] = 11; col[ii] = c
I = mat == MOUND; ramp(I, [14, 3, 1, 1], sd[I]*1.1)
I = mat == STONE; ramp(I, [11, 12, 15], sd[I]*1.1)
hole = np.zeros(N, bool)
for m, d in ((M1, D1), (M2, D2)):
    u, rr = tun(P, m, d); hole |= hit & (u > .1) & (u < 4.6) & (rr < .84) & (mat != STONE)
col[hole] = 0
I = mat == FENCE; col[I] = np.where((y[I] > .62) | ((y[I] > .52) & (nn[np.searchsorted(hi, np.where(I)[0]), 1] > .5)), 1, 9)
I = mat == TREE; ramp(I, [6, 5, 5, 13], sd[I]*1.05+.12*np.sin(y[I]*13+x[I]*9)); 
c = col[I]; c[(nn[np.searchsorted(hi, np.where(I)[0]), 1] > .3) & (sd[I] > .5) & ((y[I]*2.7) % 1 < .3)] = 1; col[I] = c
I = mat == ROOF; ramp(I, [14, 3, 1, 1], sd[I]*1.1)
I = mat == WALL; ramp(I, [9, 8, 8], sd[I]*1.2); pi = P[I]; c = col[I]
for a, b, s, g in HOUSES:
    l = local(pi, (a, 0, b), g)/s; n_ = (np.abs(l[:, 0]) < 1) & (np.abs(l[:, 2]) < 1) & (np.abs(l[:, 1]-.55) < .2)
    c[n_ & (np.abs(np.abs(l[:, 0])-.36) < .18) & (l[:, 2] < -.7)] = 7
    c[n_ & (np.abs(np.abs(l[:, 2])-.4) < .19) & (np.abs(l[:, 0]) > .7)] = 7
col[I] = c
img = col.reshape(H, W); M = mat.reshape(H, W); sky = M == SKY
r = np.hypot(X-52, Y-20); mo = (r < 13) & (np.hypot(X-59, Y-17) > 11) & sky; img[mo] = 7
for i in range(60):
    a, b = rng.randint(W), rng.randint(46)
    if sky[b, a] and r[b, a] > 16: img[b, a] = 1

# ------------------------------------------------ luces de los pinos y las casas
def vis(pts, tol=.25):
    sx, sy, dz = project(np.array(pts)); tz = (t*(D@np.array([0, -SP, CP]))).reshape(H, W); o = []
    for a, b, c in zip(sx/2, sy, dz):
        a, b = int(np.floor(a)), int(np.floor(b))
        if 0 <= a < W and 0 <= b < H and c < tz[b, a]+tol: o.append((a, b))
    return o
def cells(cx0, cy0, w=24, h=21): return {(i, j) for i in range(int(cx0)//8, int(cx0+w-1)//8+1) for j in range(int(cy0)//8, int(cy0+h-1)//8+1) if 0 <= i < 40 and 0 <= j < 25}
con = set()                                       # celdas con profundidad
tx, ty, _ = project(np.stack([q[:, 0], 0*q[:, 0], q[:, 1]], 1)); s = np.arange(len(q))*st
for a, b, k in zip(tx, ty, s):
    if k < s1+1.3 or k > s2-1.3: con |= cells(a-12, b-16)
for k in (.92, .8, .66, .52, .32, .12):      # .92 = limite del jugador
    ox, oy, _ = orbit(k)
    for a, b in zip(ox, oy): con |= cells(a-9, b-19, 18, 20)
used = {}
for a, b, h in PINES:
    n = 0
    for k in range(26):
        f = k/26.; yy_ = h*(.14+.78*f); rad = h*max(.36*(1-(yy_/h-.10)/.46), .28*(1-(yy_/h-.34)/.40)*(yy_/h > .34), .19*(1-(yy_/h-.58)/.42)*(yy_/h > .58))
        an = -np.pi/2+1.15*np.sin(k*2.4)
        for px, py in vis([(a+rad*np.cos(an), yy_, b+rad*np.sin(an))]):
            ce = (px//4, py//8)
            if ce in used or ce in con: continue
            used[ce] = (min(px, ce[0]*4+2), min(py, ce[1]*8+6), n % 4); n += 1

# ------------------------------------------------ conversion a celdas
BG = 14; dist2 = ((PAL[:, None]-PAL[None])**2*np.array([.3, .59, .11])).sum(-1)
bmp = bytearray(8000); scr = bytearray(1000); cram = bytearray(1000); fl = bytearray(1000); out = np.zeros((H, W), int); ll = []
cover = np.isin(M, [MOUND, STONE]) & ~hole.reshape(H, W) | ((M == FENCE) & (z.reshape(H, W) < LC[1]+.4))
# piedra o monticulo que en realidad queda DETRAS del recorrido del tren (pilar del fondo): no lo tapa
def paso(p):                                      # distancia al hueco que barre el tren
    d2 = ((p[:, None, [0, 2]]-via[None])**2).sum(2)
    return np.maximum(np.sqrt(d2.min(1))-.27, np.maximum(p[:, 1]-.70, .02-p[:, 1]))
via = q[::6]; cand = np.where(cover.ravel() & (M.ravel() != FENCE) & (x < -3) & (z < 17))[0]   # solo el tunel izquierdo
tp = np.full(len(cand), 7.); act = np.arange(len(cand)); toca = np.zeros(len(cand), bool)
for i in range(120):
    d = paso(EYE+D[cand[act]]*tp[act, None]); tp[act] += d*.9; toca[act[d < .01]] = True
    act = act[(d >= .01) & (tp[act] < 30)]
    if not len(act): break
detras = np.zeros(N, bool); detras[cand[toca & (tp < t[cand])]] = True; detras = detras.reshape(H, W); cover &= ~detras
def pick(cnt, base, k):
    pres = [c for c in range(16) if cnt[c] > 0 and c not in base]; bst = None
    for cb in itertools.combinations(pres, min(k, len(pres))):
        cs = base+list(cb)
        e = (cnt*dist2[:, cs].min(1)).sum() if cs else 0
        if bst is None or e < bst[0]: bst = (e, list(cb))
    return bst[1]
for cy in range(25):
    for cx in range(40):
        sl = (slice(cy*8, cy*8+8), slice(cx*4, cx*4+4)); blk = img[sl]; o = cy*40+cx; lt = used.get((cx, cy))
        bc = lambda m: np.bincount(blk[m], minlength=16).astype(float)
        if (cx, cy) in con:
            cv = cover[sl]; pil = detras[sl] & (M[sl] == STONE)   # el pilar del fondo conserva su gris
            op = ([int(np.bincount(blk[pil]).argmax())] if pil.sum() > 5 else pick(bc(~cv), [BG], 1)) or [3]; co = pick(bc(cv), [], 2); co += [1]*(2-len(co))
            pal = [BG]+op+co
            idx = np.where(cv, 2+dist2[blk][:, :, co].argmin(2), dist2[blk][:, :, pal[:2]].argmin(2))
            if pil.sum() > 5: idx[pil | (~cv & np.isin(blk, [0, 11, 12]))] = 1
        else:
            cs = pick(bc(np.ones((8, 4), bool)), [BG], 2 if lt else 3)
            if not lt and 1 not in cs:
                if len(cs) < 3: cs += [1]
                elif sky[sl].any(): cs = pick(bc(np.ones((8, 4), bool)), [BG, 1], 2)+[1]
            cs += [0]*((2 if lt else 3)-len(cs)); pal = [BG]+cs+([7] if lt else [])
            idx = dist2[blk][:, :, pal[:3 if lt else 4]].argmin(2)
            if lt: idx[lt[1]-cy*8:lt[1]-cy*8+2, lt[0]-cx*4:lt[0]-cx*4+2] = 3; ll.append((o, lt[2]))
        for j in range(8): bmp[o*8+j] = int(idx[j, 0] << 6 | idx[j, 1] << 4 | idx[j, 2] << 2 | idx[j, 3])
        scr[o] = pal[1] << 4 | pal[2]; cram[o] = pal[3]
        near = np.isin(M[sl], [TREE, WALL]).mean() > .3
        fl[o] = pal.index(1) if 1 in pal and not lt and not near else 0
        out[sl] = np.array(pal)[idx]
for nm, d in (("bitmap", bmp), ("screen", scr), ("colram", cram), ("flakecell", fl)): open("%s/%s.bin" % (OUT, nm), "wb").write(d)
with open(OUT+"/lights.asm", "w") as f:
    f.write("NLIGHTS = %d\n" % len(ll))
    for nm, g in (("lo", lambda e: e[0] & 255), ("hi", lambda e: (e[0]+0xd800) >> 8), ("gr", lambda e: e[1])): f.write("light_%s .byte %s\n" % (nm, ",".join(str(g(e)) for e in ll)))
if PREV: Image.fromarray(PAL[out].astype(np.uint8)).resize((960, 600), 0).save(PREV)
print("lago: luces", len(ll), "celdas con profundidad", len(con))
