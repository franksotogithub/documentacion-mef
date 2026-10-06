# -*- coding: utf-8 -*-
"""Extrae imágenes del DOCX 2025 para usarlas como referencia de estilo Bizagi."""
import os
from docx import Document
from docx.oxml.ns import qn

SRC = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2025.docx"
OUT = r"D:\proyectos\catastro_back\docs\bpmn\ref_bizagi"
os.makedirs(OUT, exist_ok=True)

doc = Document(SRC)
n = 0
for rel in doc.part.rels.values():
    if "image" not in rel.reltype:
        continue
    n += 1
    part = rel.target_part
    ext = os.path.splitext(part.partname)[1] or ".png"
    path = os.path.join(OUT, f"ref_{n:02d}{ext}")
    with open(path, "wb") as f:
        f.write(part.blob)
    print(f"IMG {n:02d} -> {path} ({len(part.blob)} bytes)")
print("total", n)
