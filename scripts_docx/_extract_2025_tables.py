# -*- coding: utf-8 -*-
"""Dump completo de tablas y parrafos clave del docx 2025."""
from docx import Document

path = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2025.docx"
doc = Document(path)

# Full dump of key tables
for i, tbl in enumerate(doc.tables):
    print(f"\n{'='*80}")
    print(f"TABLE {i:03d}  rows={len(tbl.rows)} cols={len(tbl.columns)}")
    print("=" * 80)
    for r_i, row in enumerate(tbl.rows):
        cells = []
        for cell in row.cells:
            t = " ".join((cell.text or "").split())
            cells.append(t[:220])
        print(f"R{r_i:02d}: " + " || ".join(cells))

# Dump cover + historial + TOC fully
print("\n\n" + "=" * 80)
print("PARAGRAPHS 0-160 (cover, historial, TOC)")
print("=" * 80)
for i, p in enumerate(doc.paragraphs[:160]):
    t = (p.text or "").strip()
    if t:
        print(f"P{i:04d} [{p.style.name}] {t[:250]}")
