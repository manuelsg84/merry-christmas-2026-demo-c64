#!/usr/bin/env python3
"""Paquete para descargar: dist/feliz-navidad-2026-c64.zip"""
import os, zipfile
os.makedirs("dist", exist_ok=True); out = "dist/feliz-navidad-2026-c64.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for a, b in (("build/navidad26_dos.d64", "navidad26.d64"), ("build/navidad26_dos_turbo.tap", "navidad26_turbo.tap"),
                 ("build/navidad26_dos.prg", "navidad26.prg"), ("LEEME.txt", "LEEME.txt"), ("LICENSE", "LICENSE.txt")):
        z.write(a, "feliz-navidad-2026-c64/"+b)
print(out, os.path.getsize(out), "bytes")
