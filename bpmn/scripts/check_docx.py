# -*- coding: utf-8 -*-
from docx import Document
from docx.oxml.ns import qn

doc = Document(r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx")
imgs = sum(1 for rel in doc.part.rels.values() if "image" in rel.reltype)
print("images in docx:", imgs)
print("tables:", len(doc.tables))
print("paragraphs:", len(doc.paragraphs))

for i, p in enumerate(doc.paragraphs):
    if p.style and p.style.name.startswith("Heading") and p.text.strip().startswith("4."):
        has_img = False
        for j in range(i + 1, min(i + 4, len(doc.paragraphs))):
            if doc.paragraphs[j]._p.findall(".//" + qn("w:drawing")):
                has_img = True
                break
        print(("IMG" if has_img else "---"), p.text.strip()[:70])
