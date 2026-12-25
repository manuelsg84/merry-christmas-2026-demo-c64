#!/usr/bin/env python3
"""El vals de los patinadores (E. Waldteufel, op. 183, 1882, dominio publico).
Armonia y arreglo propios para 3 voces SID.  3/4: 12 pasos por compas (negra = 4).
Uso: make_music_vals.py salida.asm"""
import sys
SEMI = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
LEAD, BELL, BRASS, MAJ, MIN, DOM, KICK, HAT, SLEAD = 0, 1, 2, 3, 4, 5, 8, 10, 12
SPEED = 4


def note(s):
    return SEMI[s[0]] + ('#' in s) + 12 * int(s[-1])


frase = """B4:12 D5:8 E5:4 E5:24 C5:12 E5:8 F#5:4 F#5:24 A5:12 G5:8 B4:4 D5:12 C5:8 B4:4 B4:12 A4:12 """
tema = frase + "G4:4 E5:4 D5:4 C5:4 B4:4 A4:4 " + frase + "G4:20 R:4"
giro = "D5:2 G5:2 E5:2 G5:2 D5:2 G5:2 E5:2 G5:2 D5:2 G5:2 E5:2 G5:2 "
salto = "D5:4 F#5:2 R:2 F#5:2 R:2 " * 2
giro2 = "D5:2 A5:2 E5:2 A5:2 D5:2 A5:2 E5:2 A5:2 D5:2 A5:2 E5:2 A5:2 "
salto2 = "D5:4 G5:2 R:2 G5:2 R:2 " * 2
puente = (giro + salto + giro2 + salto2 + giro + salto + "F#5:3 R:1 " * 12
          + giro + salto + giro2 + salto2 + "G4:4 A4:4 G4:4 A4:4 G4:4 A4:4 " * 2
          + "B4:2 D5:2 " * 3 + "C5:2 D5:2 " * 3 + "B4:2 D5:2 " * 3 + "G5:4 R:8")
intro = "D5:4 G5:4 B5:4 D6:12 C6:4 A5:4 F#5:4 D5:12"
TA = "G G C C Am D7 Bm Bm Em Em Am Am G D7 G D7 G G C C Am D7 Bm Bm Em Em Am Am G D7 G G"
PB = "G G D7 D7 D7 D7 G G G G Bm Bm F# F# Bm D7 G G D7 D7 D7 D7 G G G7 G7 C Cm G D7 G G"
PARTS = [(intro, "G G D7 D7", BELL, 0), (tema, TA, SLEAD, 0), (puente, PB, LEAD, 0), (tema, TA, BRASS, 1)]
KIND = {'': (MAJ, (0, 4, 7)), 'm': (MIN, (0, 3, 7)), '7': (DOM, (4, 7, 10))}
v = [[], [], []]
nb = 0
for mel, chords, inst, bells in PARTS:
    ev = [(e.split(':')[0], int(e.split(':')[1])) for e in mel.split()]
    ch = chords.split()
    assert sum(d for _, d in ev) == 12 * len(ch), (sum(d for _, d in ev) / 12., len(ch))
    v[0] += [(inst, None if n == 'R' else note(n), d) for n, d in ev]
    for i, c in enumerate(ch):
        k = 2 if c[1:2] == '#' else 1
        root = note(c[:k] + '0')
        ty, tri = KIND[c[k:]]
        r4 = root + (36 if root > 4 else 48)
        if bells:                                   # campanas en el primer tiempo
            v[1] += [(BELL, r4 + 12 + tri[i % 3], 4)]
        else:
            v[1] += [(ty, None, 4)]
        v[1] += [(ty, r4, 2), (ty, None, 2), (ty, r4, 2), (ty, None, 2)]
        bass = root + (12 if root > 6 else 24)
        if i and ch[i - 1] == c:                    # acorde repetido: baja a la quinta
            bass += 7 if bass < 24 else -5
        v[2] += [(KICK, bass, 4), (HAT, 60, 2), (HAT, None, 2), (HAT, 60, 2), (HAT, None, 2)]
        nb += 1
L = [sum(e[2] for e in x) for x in v]
assert L[0] == L[1] == L[2], L
with open(sys.argv[1], 'w') as f:
    f.write("; generado por make_music_vals.py (Waldteufel, 1882, dominio publico)\n")
    f.write("SPEED = %d\nSTEPB = 12\nFILT = 0\n" % SPEED)
    tot = 0
    for k, x in enumerate(v):
        by, cur = [], None
        for ins, n, d in x:
            if n is None:
                by += [0x7f, d]
                continue
            if ins != cur:
                by.append(0x80 + ins)
                cur = ins
            by += [n, d]
        by.append(0xff)
        tot += len(by)
        f.write("track%d\n" % (k + 1))
        for i in range(0, len(by), 24):
            f.write(" .byte " + ",".join(map(str, by[i:i + 24])) + "\n")
print("vals: %d compases, %d bytes, %.0f s" % (nb, tot, L[0] * SPEED / 50.1))
