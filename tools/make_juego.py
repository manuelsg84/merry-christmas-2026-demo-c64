#!/usr/bin/env python3
"""Datos del minijuego del lago: letras, dibujos de regalos, limites del hielo y sitios
donde pueden aparecer regalos.   Uso: make_juego.py carpeta_lago juego.asm"""
import sys
import numpy as np
from lago_geo import *
bmp = open(sys.argv[1]+"/bitmap.bin", "rb").read(); fl = open(sys.argv[1]+"/flakecell.bin", "rb").read()
f = open(sys.argv[2], "w"); f.write("; generado por make_juego.py\n")
def tab(nm, a):
    a = [int(v) for v in a]; assert all(0 <= v < 256 for v in a), (nm, min(a), max(a))
    f.write(nm+"\n"+"".join(" .byte "+",".join(map(str, a[i:i+24]))+"\n" for i in range(0, len(a), 24)))
# --- letras de 3x7 pixeles gordos (11 = letra, 01 = negro)
F = {
 '0': "### #.# #.# #.# #.# #.# ###", '1': ".#. ##. .#. .#. .#. .#. ###", '2': "### ..# ..# ### #.. #.. ###",
 '3': "### ..# ..# ### ..# ..# ###", '4': "#.# #.# #.# ### ..# ..# ..#", '5': "### #.. #.. ### ..# ..# ###",
 '6': "### #.. #.. ### #.# #.# ###", '7': "### ..# ..# ..# .#. .#. .#.", '8': "### #.# #.# ### #.# #.# ###",
 '9': "### #.# #.# ### ..# ..# ###", ' ': "... ... ... ... ... ... ...", 'P': "### #.# #.# ### #.. #.. #..",
 'U': "#.# #.# #.# #.# #.# #.# ###", 'N': "##. #.# #.# #.# #.# #.# #.#", 'T': "### .#. .#. .#. .#. .#. .#.",
 'O': ".#. #.# #.# #.# #.# #.# .#.", 'S': ".## #.. #.. .#. ..# ..# ##.", 'I': "### .#. .#. .#. .#. .#. ###",
 'E': "### #.. #.. ##. #.. #.. ###", 'M': "#.# ### ### #.# #.# #.# #.#", 'R': "##. #.# #.# ##. #.# #.# #.#",
 'C': ".## #.. #.. #.. #.. #.. .##", 'D': "##. #.# #.# #.# #.# #.# ##."}
ch = "0123456789 "+"PUNTOSIEMRCD"
o = []
for c in ch:
    for r in F[c].split(): o.append(int("".join("11" if v == '#' else "01" for v in r)+"01", 2))
    o.append(0x55)
tab("font", o)
txt = " PUNTOS 000    TIEMPO 60     RECORD 000 "; assert len(txt) == 40
tab("htxt0", [ch.index(c) for c in txt])
c0, c1, c2 = txt.index("000"), txt.index("60"), txt.rindex("000")
tab("dcol", [c0, c0+1, c0+2, c1, c1+1, c2, c2+1, c2+2]); f.write("RECCOL = %d\n" % c2)
# --- regalos 8x16 pixeles gordos (2 = caja, 3 = lazo)
A = """........|........|........|.33..33.|..3333..|22233222|22233222|.223322.|.223322.|.223322.|.333333.|.223322.|.223322.|.223322.|.223322.|........
........|.33..33.|..3333..|.223322.|.223322.|..2332..|..2332..|..2332..|..2332..|..3333..|..2332..|..2332..|..2332..|..2332..|..2332..|........
........|........|........|........|........|..3..3..|...33...|22233222|22233222|22233222|33333333|22233222|22233222|22233222|........|........""".split("\n")
bits, mask = [], []
for g in A:
    m = np.array([[int(v) if v != '.' else 0 for v in r] for r in g.split("|")]); assert m.shape == (16, 8)
    for cy in (0, 1):
        for cx in (0, 1):
            for r in m[cy*8:cy*8+8, cx*4:cx*4+4]:
                bits.append(int("".join("{:02b}".format(v) for v in r), 2)); mask.append(int("".join("00" if v else "11" for v in r), 2))
tab("gbits", bits); tab("gmask", mask)
# --- limites del hielo para el jugador, por linea (coordenadas s_x, s_y de los patinadores)
a, b, _ = orbit(.92, 2048); a = a-28; b = b+30; y0, y1 = int(np.ceil(b.min())), int(np.floor(b.max())); L, R = [], []
for y in range(y0, y1+1):
    e = a[np.abs(b-y) < .6]; L.append(np.ceil(e.min())); R.append(np.floor(e.max()))
f.write("YMIN = %d\nYMAX = %d\n" % (y0, y1)); tab("bxl", L); tab("bxr", R)
# --- sitios para los regalos: 2x2 celdas de hielo puro (solo ranuras 0/1)
P = []
for cy in range(25):
    for cx in range(39):
        gx, gy = cx*8-20, cy*8+43
        if not y0+3 <= gy <= y1-3 or not L[gy-y0]+4 <= gx <= R[gy-y0]-4: continue
        cs = [cy*40+cx+k for k in (0, 1, 40, 41)]
        if any(bmp[c*8+j] & 0xaa for c in cs for j in range(8)): continue
        P.append((cx, cy, gx, gy))
print("limites Y", y0, y1, "X", min(L), max(R), "sitios validos", len(P), P)
P = [p for p in P if (p[0]+p[1]) % 2 == 0]
if len(P) > 32: P = [P[i] for i in np.linspace(0, len(P)-1, 32).astype(int)]
f.write("NPOS = %d\n" % len(P))
tab("tgx", [p[2] for p in P]); tab("tgy", [p[3] for p in P]); of = [p[1]*40+p[0] for p in P]
tab("tcl", [v & 255 for v in of]); tab("tch", [v >> 8 for v in of]); tab("tol", [v*8 & 255 for v in of]); tab("toh", [v*8 >> 8 for v in of])
