#!/usr/bin/env python3
"""Proyecta el recorrido 3D del nino a pantalla y genera path.asm (posicion, tamano, direccion)
mas los anclajes de estrella y chimenea.  Uso: make_path.py anchors.txt path.asm"""
import sys
import numpy as np
from c64 import boy_path, ground, project
stx, sty, chx, chy = map(int, open(sys.argv[1]).read().split())
p = boy_path()
w = np.stack([p[:, 0], ground(p[:, 0], p[:, 1]), p[:, 1]], 1)
sx, sy, z = project(w)
# por encima de esta linea los sprites pertenecen a la zona de Santa
ok = np.argmax(sy + 30 >= sty + 38 - 7 + 5)
sx, sy, z = sx[ok:], sy[ok:], z[ok:]
# velocidad en pantalla: arranca despacio y acelera segun baja (y segun se acerca)
seg = np.hypot(np.diff(sx), np.diff(sy))
s = np.concatenate([[0], np.cumsum(seg)])
pos, v, fr = 0., .35, []
while pos < s[-1]:
    fr.append((np.interp(pos, s, sx), np.interp(pos, s, sy), np.interp(pos, s, z)))
    v = min(v + .006, 1.7)
    pos += v
fr = np.array(fr)
size = np.digitize(-fr[:, 2], [-13.6, -11.6, -9.6])
dx = np.convolve(np.pad(np.gradient(fr[:, 0]), 4, 'edge'), np.ones(9) / 9, 'valid')
left = (dx < 0).astype(int)
X = np.clip(np.round(fr[:, 0] + 24 - 12).astype(int), 0, 511)
Y = np.round(fr[:, 1] + 50 - 20).astype(int)
fl = (X >> 8) | left << 1 | size << 2
with open(sys.argv[2], 'w') as f:
    f.write("; generado por make_path.py\nNPATH = %d\nSTARX = %d\nSTARY = %d\nCHX = %d\nCHY = %d\n"
            % (len(X), stx + 24 - 12, sty + 50 - 12, chx + 24 - 12, chy + 50 - 11))
    for nm, a in (("path_x", X & 255), ("path_y", Y), ("path_f", fl)):
        f.write(nm + "\n")
        for i in range(0, len(a), 24):
            f.write(" .byte " + ",".join(str(int(q)) for q in a[i:i + 24]) + "\n")
print("recorrido: %d fotogramas, y %d-%d, estrella y=%d chimenea y=%d" % (len(X), Y.min(), Y.max(), sty, chy))
