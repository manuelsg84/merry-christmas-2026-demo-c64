#!/usr/bin/env python3
"""PRG -> TAP v1 con el formato estandar del KERNAL (cabecera y datos, dos copias).
Uso: prg2tap.py entrada.prg salida.tap "NOMBRE" """
import struct
import sys
S, M, L = 0x30, 0x42, 0x56              # pulsos corto, medio y largo (ciclos/8)


def byte(b):
    out, par = [L, M], 1
    for i in range(8):                  # bit menos significativo primero
        bit = b >> i & 1
        par ^= bit
        out += [M, S] if bit else [S, M]
    return bytes(out + ([M, S] if par else [S, M]))


def block(data, pilot):
    chk = 0
    for b in data:
        chk ^= b
    body = b''.join(map(byte, bytes(data) + bytes([chk]))) + bytes([L, S])
    out = b''
    for first, lead in ((0x89, pilot), (0x09, 0x4f)):
        out += bytes([S]) * lead + b''.join(byte(first - i) for i in range(9)) + body
    return out + bytes([S]) * 0x4e


def silence(cycles):
    return b'\0' + struct.pack('<I', cycles)[:3]


GAP = silence(300000)


def kernal(prg, name):
    """fichero completo en formato KERNAL"""
    start, data = struct.unpack('<H', prg[:2])[0], prg[2:]
    header = (struct.pack('<BHH', 1, start, start + len(data)) + name.upper().encode('ascii')[:16].ljust(16)).ljust(192)
    return GAP + block(header, 0x6a00) + GAP + block(data, 0x1a00) + GAP


def save(path, tape, gaps=3):
    with open(path, 'wb') as f:
        f.write(b'C64-TAPE-RAW\x01\0\0\0' + struct.pack('<I', len(tape)) + tape)
    n = (sum(tape) * 8 + gaps * 300000) / 985248.
    print("%s: %d bytes, %d min %02d s de cinta" % (path, len(tape) + 20, n // 60, n % 60))


if __name__ == '__main__':
    save(sys.argv[2], kernal(open(sys.argv[1], 'rb').read(), sys.argv[3]))
