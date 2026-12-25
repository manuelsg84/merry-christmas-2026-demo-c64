#!/usr/bin/env python3
"""Swing navideno ORIGINAL para la escena del lago (blues de 12 compases, 3 voces SID). Genera music_data.asm para 64tass.
12 pasos por compas (tresillos de corchea).  'C5:3' = nota:duracion, 'R' = silencio."""
import sys
SEMI = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
LEAD, BELL, BRASS, MAJ, MIN, DOM, DIM, BASS, KICK, SNARE, HAT = range(11)


def note(s):
    n = SEMI[s[0]] + (1 if '#' in s else 0)
    return n + 12 * int(s[-1])


def bars(txt, steps=12):
    out = []
    for b in txt.strip().split('|'):
        ev = [(e.split(':')[0], int(e.split(':')[1])) for e in b.split()]
        assert sum(d for _, d in ev) == steps, (b, sum(d for _, d in ev))
        out.append(ev)
    return out


intro = "G5:2 A5:1 G5:3 E5:2 G5:1 C5:3 | G5:2 A5:1 G5:3 E5:2 G5:1 C5:3 | F5:3 D5:3 B4:3 D5:3 | G5:6 R:6"
a = """E5:3 G5:2 A5:1 R:2 G5:1 E5:3 | C5:3 D#5:2 E5:1 G4:6 | E5:3 G5:2 A5:1 R:2 C6:1 A5:3 | G5:9 R:3 |
A5:3 C6:2 A5:1 R:2 G5:1 F5:3 | D#5:2 F5:1 D#5:3 C5:6 | E5:3 G5:2 A5:1 R:2 G5:1 E5:3 | C#5:3 E5:2 G5:1 A5:6 |
F5:3 A5:2 F5:1 D5:3 F5:3 | B4:3 D5:2 F5:1 A5:3 G5:3 | E5:3 C5:2 E5:1 G5:3 A5:3 | G5:3 F5:2 D5:1 B4:3 R:3"""
b = """C6:2 C6:1 R:3 A5:2 G5:1 R:3 | E5:3 G5:3 C5:3 R:3 | C6:2 C6:1 R:3 A5:2 G5:1 R:3 | A#5:6 G5:3 E5:3 |
A5:2 A5:1 R:3 F5:2 D#5:1 R:3 | C5:3 F5:3 A5:3 R:3 | G5:2 G5:1 R:3 E5:2 C5:1 R:3 | E5:3 C#5:3 A4:6 |
D5:3 F5:3 A5:3 C6:3 | B5:6 G5:3 F5:3 | E5:3 G5:2 E5:1 C5:3 A4:3 | C5:6 R:6"""
# acordes: (bajo, tipo) por medio compas
IC = "C C G7 G7"
BL = "C C C C7 F7 F7 C A7 Dm G7 C/A7 G7"
BE = "C C C C7 F7 F7 C A7 Dm G7 C/A7 C"
TYPES = {'': MAJ, 'm': MIN, '7': DOM, 'o': DIM}
TRI = {MAJ: (0, 4, 7), MIN: (0, 3, 7), DOM: (0, 4, 10), DIM: (0, 3, 6)}


def chord(c):
    r = c[0] + ('#' if '#' in c else '')
    return note(r + '0'), TYPES[c[len(r):]]


def halves(s):
    for c in s.split():
        p = c.split('/')
        yield chord(p[0]), chord(p[-1])


v = [[], [], []]                                  # (instrumento, nota|None, dur)


def section(mel, chords, inst, bells=False):
    for bar in bars(mel):
        for n, d in bar:
            v[0].append((inst, None if n == 'R' else note(n), d))
    hs = list(halves(chords))
    for bi, (h1, h2) in enumerate(hs):
        for (root, ty) in (h1, h2):               # voz 2: acordes a contratiempo
            r = root + 48 if root < 7 else root + 36
            if bells:
                t = TRI[ty]
                v[1] += [(BELL, r + 24 + t[2], 2), (BELL, r + 24 + t[1], 1), (ty, r, 3)]
            else:
                v[1] += [(HAT, 60, 2), (HAT, 60, 1), (ty, r, 2), (ty, r, 1)]
        (r1, t1), (r2, t2) = h1, h2               # voz 3: bajo caminante + bateria
        r1 += 24 if r1 > 4 else 36
        r2 += 24 if r2 > 4 else 36
        nxt = hs[(bi + 1) % len(hs)][0][0]
        nxt += 24 if nxt > 4 else 36
        third, fifth = TRI[t1][1], (6 if t1 == DIM else 7)
        if h1 == h2:
            w = [r1, r1 + third, r1 + fifth, nxt + (1 if nxt < r1 + fifth else -1)]
        else:
            w = [r1, r1 + third, r2, r2 + TRI[t2][1]]
        v[2] += [(KICK, w[0], 3), (SNARE, w[1], 3), (KICK, w[2], 3)]
        v[2] += [(SNARE, w[3], 2), (SNARE if bi % 4 == 3 else BASS, w[3], 1)]


section(intro, IC, BRASS)
section(a, BL, LEAD)
section(b, BE, BRASS)
section(a, BL, LEAD, True)
section(b, BE, BRASS)
L = [sum(e[2] for e in x) for x in v]
assert L[0] == L[1] == L[2], L

with open(sys.argv[1], 'w') as f:
    f.write("; generado por make_music.py (swing original)\nSPEED = 7\nSTEPB = 3\nFILT = 0\n")
    fr = [int(round(440 * 2 ** ((n - 57) / 12.) * 16777216 / 985248)) for n in range(96)]
    fr = [min(x, 65535) for x in fr]
    for nm, fn in (("freqlo", lambda x: x & 255), ("freqhi", lambda x: x >> 8)):
        f.write(nm + "\n")
        for i in range(0, 96, 12):
            f.write(" .byte " + ",".join(str(fn(x)) for x in fr[i:i + 12]) + "\n")
    tot = 0
    for k, x in enumerate(v):
        by, cur = [], None
        for ins, n, d in x:
            if n is None:
                by += [0x7f, d]
                continue
            assert 0 <= n < 96
            if ins != cur:
                by.append(0x80 + ins)
                cur = ins
            by += [n, d]
        by.append(0xff)
        tot += len(by)
        f.write("track%d\n" % (k + 1))
        for i in range(0, len(by), 20):
            f.write(" .byte " + ",".join(map(str, by[i:i + 20])) + "\n")
print("musica: %d compases, %d bytes" % (L[0] // 12, tot))
