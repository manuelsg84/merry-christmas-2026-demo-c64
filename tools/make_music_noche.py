#!/usr/bin/env python3
"""Noche de Paz (F. X. Gruber, 1818, dominio publico). Arreglo propio, ambiente suave.
Compas de 6/8: 12 pasos por compas (corchea = 2).  Uso: make_music_noche.py salida.asm"""
import sys
SEMI = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
BELL, SBASS, SLEAD, SMAJ = 1, 11, 12, 14
SPEED = 9


def note(s):
    return SEMI[s[0]] + 12 * int(s[-1])


intro = "R:12 | R:12 | G5:3 A5:1 G5:2 E5:6 | R:12"
verse = """G4:3 A4:1 G4:2 E4:6 | G4:3 A4:1 G4:2 E4:6 | D5:4 D5:2 B4:6 | C5:4 C5:2 G4:6 |
A4:4 A4:2 C5:3 B4:1 A4:2 | G4:3 A4:1 G4:2 E4:6 | A4:4 A4:2 C5:3 B4:1 A4:2 | G4:3 A4:1 G4:2 E4:6 |
D5:4 D5:2 F5:3 D5:1 B4:2 | C5:6 E5:6 | C5:3 G4:1 E4:2 G4:3 F4:1 D4:2 | C4:10 R:2"""
outro = "R:12 | G5:3 A5:1 G5:2 E5:6 | R:12 | C6:10 R:2"
VC = "C C G C F C F C G C C/G C"
# melodia, acordes, instrumento, octava, acompanamiento de cada compas (h=arpa, b=brillo)
PARTS = [(intro, "C F C G", BELL, 0, "bbhh"),
         (verse, VC, SLEAD, 0, "h" * 12),
         (verse, VC, SLEAD, 12, "bhbhbhbhbhhb"),
         (outro, "F C G C", BELL, 0, "bhbb")]
v = [[], [], []]
bar = 0
for mel, chords, inst, octv, acc in PARTS:
    mb, ch = mel.split('|'), chords.split()
    assert len(mb) == len(ch) == len(acc)
    for b, c, a in zip(mb, ch, acc):
        ev = [(e.split(':')[0], int(e.split(':')[1])) for e in b.split()]
        assert sum(d for _, d in ev) == 12, b
        v[0] += [(inst, None if n == 'R' else note(n) + octv, d) for n, d in ev]
        c1, c2 = c.split('/')[0], c.split('/')[-1]
        for half, x in enumerate((c1, c2)):
            r = SEMI[x]
            r4 = r + (36 if r > 4 else 48)
            if a == 'h':
                v[1] += [(BELL, r4 + o, 2) for o in ((0, 4, 7) if half == 0 or c1 != c2 else (12, 7, 4))]
            elif half == 0 or c1 != c2:
                v[1].append((SMAJ, r4, 12 if c1 == c2 else 6))
            lo = r + (12 if r > 4 else 24)
            v[2] += [(SBASS, lo + (7 if half and c1 == c2 else 0), 4), (SBASS, lo + 12, 2)]
        bar += 1
L = [sum(e[2] for e in x) for x in v]
assert L[0] == L[1] == L[2], L
with open(sys.argv[1], 'w') as f:
    f.write("; generado por make_music_noche.py (Noche de Paz, dominio publico)\n")
    f.write("SPEED = %d\nSTEPB = 6\nFILT = 1\n" % SPEED)
    fr = [min(65535, int(round(440 * 2 ** ((n - 57) / 12.) * 16777216 / 985248))) for n in range(96)]
    for nm, sh in (("freqlo", 0), ("freqhi", 8)):
        f.write(nm + "\n .byte " + ",".join(str(x >> sh & 255) for x in fr) + "\n")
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
print("noche de paz: %d compases, %d bytes, %.0f s" % (bar, tot, L[0] * SPEED / 50.1))
