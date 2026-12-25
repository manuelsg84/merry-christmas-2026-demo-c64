#!/usr/bin/env python3
"""Textos de la pantalla de creditos (F1).  Uso: make_creditos.py salida.asm
Cada linea: (fila, color, texto); se centra sola.  Admite tildes y enye."""
import sys
BLANCO, CIAN, VERDE, AMARILLO, GRIS, AZUL, ROSA = 1, 3, 13, 7, 15, 14, 10
LINEAS = [
    (3, AMARILLO, "FELIZ NAVIDAD 2026"),
    (5, AZUL, "UNA DEMO PARA COMMODORE 64"),
    (7, VERDE, "DESARROLLADA POR"),
    (8, BLANCO, "MANUEL SÁNCHEZ"),
    (9, GRIS, "CON LA AYUDA DE CLAUDE"),
    (10, GRIS, "DICIEMBRE DE 2026"),
    (12, VERDE, "MÚSICA"),
    (13, BLANCO, "NOCHE DE PAZ - F. X. GRUBER, 1818"),
    (14, BLANCO, "LOS PATINADORES - WALDTEUFEL, 1882"),
    (16, VERDE, "¿SABÍAS QUE...?"),
    (17, CIAN, "TODO CABE EN %d KB DE MEMORIA"),
    (18, CIAN, "CADA COPO SE DIBUJA PUNTO A PUNTO"),
    (19, CIAN, "SOLO 3 VOCES HACEN TODA LA MÚSICA"),
    (21, ROSA, "F1 PARA VOLVER"),
]
KB = 57
G = {'Á': "0C183C667E666600", 'É': "0C187E6078607E00", 'Í': "0C18003C18183C00", 'Ó': "0C183C6666663C00", 'Ú': "0C66666666663C00",
     'Ñ': "3C0066767E6E6600", '¿': "1800183060663C00", '*': "18183C7E7E7E3C18"}          # * = bombilla
COD = {c: 27+i if i < 5 else 30+i for i, c in enumerate(G)}                              # 27-31 y 35-37
def cod(c):
    if c in COD: return COD[c]
    if 'A' <= c <= 'Z': return ord(c)-64
    assert ' ' <= c <= '?', c
    return ord(c)
f = open(sys.argv[1], "w"); f.write("; generado por make_creditos.py\n")
hexs = lambda b: " .byte "+",".join(str(v) for v in b)+"\n"
f.write("NGLIF = %d\nBOMB = %d\nglif\n" % (len(G), COD['*']))
for c, h in G.items(): f.write(" .byte %d\n" % COD[c]+hexs(bytes.fromhex(h)))
f.write("textos\n")
for fila, col, t in LINEAS:
    t = t % KB if '%d' in t else t; assert len(t) <= 38, t
    a = fila*40+(40-len(t))//2
    f.write(" .byte %d,%d,%d,%d\n" % (a & 255, a >> 8, len(t), col)+hexs([cod(c) for c in t]))
    if fila == 3: f.write("TITULO = %d\nTLARGO = %d\n" % (a, len(t)))
f.write(" .byte 0,255\n")
