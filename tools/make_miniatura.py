#!/usr/bin/env python3
"""Miniatura de YouTube (1280x720) a partir de una captura de VICE de 384x272.
Uso: make_miniatura.py captura.png salida.png"""
import sys
from PIL import Image
L = {'C': "01111 11000 11000 11000 11000 11000 01111", 'O': "01110 11011 11011 11011 11011 11011 01110",
     'M': "10001 11011 11111 11111 10101 10001 10001", 'D': "11110 11011 11011 11011 11011 11011 11110",
     'R': "11110 11011 11011 11110 11110 11011 11011", 'E': "11111 11000 11000 11110 11000 11000 11111",
     '6': "01110 11000 11000 11110 11011 11011 01110", '4': "11011 11011 11011 11111 00011 00011 00011"}
im = Image.open(sys.argv[1]).convert("RGB"); assert im.size == (384, 272), im.size
im = im.crop((32, 39, 352, 219)).resize((1280, 720), 0)
def texto(s, x, y, k, color):
    pix = [(x+(i*6+a)*k, y+b*k, color(b)) for i, c in enumerate(s) for b, f in enumerate(L[c].split()) for a, v in enumerate(f) if v == '1']
    g = max(8, k//4)
    for a, b, _ in pix: im.paste((0, 0, 0), (a-g, b-g, a+k+g, b+k+g+g//2))
    for a, b, c in pix: im.paste(c, (a, b, a+k, b+k))
franjas = [(200, 60, 60), (230, 130, 50), (245, 220, 80), (120, 210, 90), (90, 200, 220), (90, 110, 235), (170, 90, 220)]
texto("COMMODORE", 28, 352, 8, lambda b: (255, 255, 255))
texto("64", 28, 440, 36, lambda b: franjas[b])
im.save(sys.argv[2])
