# -*- coding: utf-8 -*-
"""Extrae textos completos de especificaciones 2025 y contenido actual 2026."""
from docx import Document

# --- 2025: full spec table bodies ---
doc25 = Document(r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2025.docx")
print("=" * 80)
print("2025 — SPEC TABLES (full body)")
print("=" * 80)
for i, tbl in enumerate(doc25.tables):
    if len(tbl.rows) == 2 and len(tbl.columns) == 1:
        title = " ".join(tbl.rows[0].cells[0].text.split())
        body = " ".join(tbl.rows[1].cells[0].text.split())
        if title.lower().startswith("especificaci") or "diagrama" in title.lower():
            print(f"\n--- TABLE {i:03d} ---")
            print("TITLE:", title[:200])
            print("BODY:", body)
            print()

# also dump longer antecedentes/objetivos style from 2025
print("\n" + "=" * 80)
print("2025 — KEY PARAGRAPHS (antecedentes/objetivos/alcance style)")
print("=" * 80)
for i, p in enumerate(doc25.paragraphs[127:155]):
    t = " ".join((p.text or "").split())
    if t:
        print(f"P{127+i} [{p.style.name}] {t[:400]}")

# --- 2026 current ---
doc26 = Document(r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx")
print("\n" + "=" * 80)
print("2026 CURRENT — ALL PARAGRAPHS (for preserve objectives/alcance)")
print("=" * 80)
for i, p in enumerate(doc26.paragraphs):
    t = " ".join((p.text or "").split())
    if t:
        style = p.style.name if p.style else ""
        print(f"P{i:03d} [{style}] {t[:250]}")

print("\n" + "=" * 80)
print("2026 CURRENT — SPEC TABLES")
print("=" * 80)
for i, tbl in enumerate(doc26.tables):
    if len(tbl.rows) == 2 and len(tbl.columns) == 1:
        title = " ".join(tbl.rows[0].cells[0].text.split())
        body = " ".join(tbl.rows[1].cells[0].text.split())
        print(f"\n--- T{i:03d} ---")
        print("TITLE:", title[:180])
        print("BODY:", body[:500])
