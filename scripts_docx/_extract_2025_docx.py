# -*- coding: utf-8 -*-
"""Extrae texto y estructura del docx de analisis 2025."""
import sys
from docx import Document
from docx.oxml.ns import qn

path = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2025.docx"
doc = Document(path)

print("=== CORES / STYLES count ===", len(doc.styles))
print("=== SECTIONS ===", len(doc.sections))
print("=== PARAGRAPHS total ===", len(doc.paragraphs))
print("=== TABLES total ===", len(doc.tables))
print()

# Count images
img_count = 0
for rel in doc.part.rels.values():
    if "image" in rel.reltype:
        img_count += 1
print("=== IMAGES in package ===", img_count)
print()

# Walk body elements in order
body = doc.element.body
idx_p = 0
idx_t = 0
for child in body.iterchildren():
    if child.tag == qn("w:p"):
        p = doc.paragraphs[idx_p] if idx_p < len(doc.paragraphs) else None
        idx_p += 1
        if p is None:
            continue
        text = (p.text or "").strip()
        style = p.style.name if p.style else ""
        has_drawing = bool(child.findall(".//" + qn("w:drawing"))) or bool(
            child.findall(".//" + qn("w:pict"))
        )
        if has_drawing:
            print(f"[P{idx_p:04d}] STYLE={style!r} [IMAGE/DRAWING] {text[:80]!r}")
        elif text:
            print(f"[P{idx_p:04d}] STYLE={style!r} {text[:200]}")
    elif child.tag == qn("w:tbl"):
        tbl = doc.tables[idx_t] if idx_t < len(doc.tables) else None
        idx_t += 1
        rows = len(tbl.rows) if tbl is not None else 0
        cols = len(tbl.columns) if tbl is not None else 0
        preview = ""
        if tbl is not None and rows > 0:
            cells = [c.text.strip().replace("\n", " ")[:40] for c in tbl.rows[0].cells]
            preview = " | ".join(cells)
        print(f"[TABLE {idx_t:03d}] {rows}x{cols} first_row={preview[:160]!r}")
