# -*- coding: utf-8 -*-
"""
build-docx.py
Genera ANEXO N° 7 MANUAL DE USUARIO_VF2026v3.docx:
1) Copia el VF2026v2 completo (texto + 249 imágenes) como base
2) Añade al final el bloque de módulos regenerados con Playwright
3) Nota de UI pendiente para planos arancelarios

NO sobrescribe el VF2026v2.
"""
from __future__ import annotations

import os
import re
import shutil

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = r"D:\proyectos\documentacion"
SRC_V2 = os.path.join(BASE, "informes", "ANEXO N° 7 MANUAL DE USUARIO_VF2026v2.docx")
OUT = os.path.join(BASE, "informes", "ANEXO N° 7 MANUAL DE USUARIO_VF2026v3.docx")
MANUAL_MD = os.path.join(BASE, "manual-generator", "output", "manual.md")
SCREEN = os.path.join(BASE, "manual-generator", "screenshots")


def add_para(doc, text, style=None, bold=False, size=None, align=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if align:
        p.alignment = align
    return p


def insert_manual_modules(doc):
    """Añade capítulos de módulos desde manual.md al documento."""
    if not os.path.exists(MANUAL_MD):
        add_para(doc, "No se encontró output/manual.md; ejecutar generate:manual.", size=9)
        return

    md = open(MANUAL_MD, encoding="utf-8").read()
    lines = md.splitlines()

    doc.add_page_break()
    doc.add_heading("ACTUALIZACIÓN 2026 — MÓDULOS (EVIDENCIAS PLAYWRIGHT)", level=1)
    add_para(
        doc,
        "Los capítulos siguientes se generaron a partir de flujos Playwright sobre el "
        "frontend local. El cuerpo 1–5 y el detalle histórico del manual se conservan "
        "en las secciones anteriores de este documento (VF2026v2).",
        size=10,
    )
    add_para(
        doc,
        "Nota: Planos arancelarios — UI pendiente en el frontend. El backend ya expone "
        "la API de exportación y descarga PDF/ZIP por distrito.",
        size=10,
    )
    add_para(doc, "")

    # Recorrer manual.md a partir de capítulos de módulos
    in_modules = False
    for ln in lines:
        if ln.startswith("## ") and not ln.startswith("## Contenido"):
            # skip intro del md
            if "Manual de Usuario" in ln:
                continue
            in_modules = True
            title = ln[3:].strip()
            # no renumerar si ya trae número
            doc.add_heading(title, level=2)
        elif not in_modules:
            continue
        elif ln.startswith("### "):
            doc.add_heading(ln[4:].strip(), level=3)
        elif ln.startswith("> "):
            p = add_para(doc, ln[2:].strip(), size=9)
            for r in p.runs:
                r.italic = True
        elif ln.strip() in ("---", ""):
            continue
        else:
            m = re.search(r"!\[.*?\]\((.+?)\)", ln)
            if m:
                rel = m.group(1).replace("../screenshots/", "")
                img = os.path.join(SCREEN, rel)
                if os.path.exists(img):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    try:
                        p.add_run().add_picture(img, width=Inches(5.5))
                    except Exception as e:
                        add_para(doc, f"[Imagen no insertable: {rel}: {e}]", size=8)
                else:
                    add_para(doc, f"[Captura pendiente: {rel}]", size=8)
            elif re.match(r"^\d+\.\s", ln.strip()):
                add_para(doc, ln.strip())
            elif ln.startswith("- "):
                add_para(doc, "• " + ln[2:].strip())
            else:
                add_para(doc, ln.strip())


def main():
    if not os.path.exists(SRC_V2):
        raise SystemExit(f"No existe el base: {SRC_V2}")

    print("Copiando VF2026v2 -> VF2026v3 ...")
    shutil.copy2(SRC_V2, OUT)

    doc = Document(OUT)
    insert_manual_modules(doc)
    doc.save(OUT)

    imgs = sum(1 for rel in doc.part.rels.values() if "image" in rel.reltype)
    print("DOCX:", OUT)
    print("Tamaño:", os.path.getsize(OUT), "bytes")
    print("Imágenes:", imgs)
    print("Parágrafos:", len(doc.paragraphs))


if __name__ == "__main__":
    main()
