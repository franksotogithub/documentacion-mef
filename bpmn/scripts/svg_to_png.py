# -*- coding: utf-8 -*-
"""Convierte SVG de docs/bpmn/diagramas a PNG para insertar en el DOCX."""
import os
import cairosvg

BASE = r"D:\proyectos\catastro_back\docs\bpmn"
SVG_DIR = os.path.join(BASE, "diagramas")
PNG_DIR = os.path.join(BASE, "png")
os.makedirs(PNG_DIR, exist_ok=True)

files = sorted(f for f in os.listdir(SVG_DIR) if f.endswith(".svg"))
print("SVG:", len(files))
for f in files:
    src = os.path.join(SVG_DIR, f)
    dst = os.path.join(PNG_DIR, f.replace(".svg", ".png"))
    # ancho ~1200px para Word
    cairosvg.svg2png(url=src, write_to=dst, output_width=1200)
    print("OK", os.path.basename(dst), os.path.getsize(dst), "bytes")
