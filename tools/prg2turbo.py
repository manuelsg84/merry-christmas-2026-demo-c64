#!/usr/bin/env python3
"""Cinta turbo: cargador en formato KERNAL + programa en turbo.
Uso: prg2turbo.py cargador.prg programa.prg salida.tap "NOMBRE" """
import re
import struct
import sys
from prg2tap import GAP, kernal, save
SHORT, LONG = 0x1c, 0x38                # 224 y 448 ciclos


def turbo(data):
    return b''.join(bytes(LONG if b >> i & 1 else SHORT for i in range(7, -1, -1)) for b in data)


loader, prg = (open(p, 'rb').read() for p in sys.argv[1:3])
start, data = struct.unpack('<H', prg[:2])[0], prg[2:]
run = int(re.match(rb'\x9e\s*(\d+)', data[4:]).group(1))     # direccion del SYS
chk = 0
for b in data:
    chk ^= b
stream = (bytes([2]) * 1500 + bytes(range(9, 0, -1)) + struct.pack('<HHH', start, start + len(data), run)
          + data + bytes([chk]) + bytes(20))
save(sys.argv[3], kernal(loader, sys.argv[4]) + turbo(stream) + GAP, 4)
