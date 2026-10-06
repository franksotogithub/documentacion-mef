# -*- coding: utf-8 -*-
"""Limpia todas las figuras BPMN del DOCX y deja solo 9 (una por macroproceso)."""
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

DOCX = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx"
PNG_DIR = r"D:\proyectos\catastro_back\docs\bpmn\png"

MAP = [
    ("4.2 S01 Gestión de Usuarios", "S01_gestion_usuarios.png"),
    ("4.3 S02 Gestor de Predios", "S02_gestion_predios.png"),
    ("4.4 S03 Gestor Cartográfico", "S03_gestion_cartografico.png"),
    ("4.5 S04 Geovisor", "S04_geovisor.png"),
    ("4.6 S05 Inspección de Predios", "S05_inspeccion_predios.png"),
    ("4.7 S06 Valores Arancelarios", "S06_valores_arancelarios.png"),
    ("4.8 S07 Gestor de Reportes", "S07_gestion_reportes.png"),
    ("4.9 S08 Asistencia Técnica", "S08_asistencia_tecnica.png"),
    ("4.10 S09 Sincronización", "S09_sincronizacion.png"),
]


def insert_paragraph_after(paragraph):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    return Paragraph(new_p, paragraph._parent)


def strip_all_drawings_and_figura_caps(doc):
    """Elimina párrafos con imagen o pie 'Figura.' en todo el documento."""
    to_remove = []
    for p in doc.paragraphs:
        has_draw = bool(p._p.findall(".//" + qn("w:drawing")))
        text = (p.text or "").strip()
        if has_draw or text.startswith("Figura."):
            to_remove.append(p)
    for p in to_remove:
        el = p._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)
    return len(to_remove)


def main():
    doc = Document(DOCX)
    removed = strip_all_drawings_and_figura_caps(doc)
    print("Eliminados párrafos de figura:", removed)

    for heading, png_name in MAP:
        png_path = os.path.join(PNG_DIR, png_name)
        if not os.path.exists(png_path):
            print("FALTA", png_name)
            continue
        target = None
        for p in doc.paragraphs:
            if p.style and p.style.name.startswith("Heading") and p.text.strip() == heading:
                target = p
                break
        if not target:
            print("SIN HEADING", heading)
            continue
        p_img = insert_paragraph_after(target)
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(png_path, width=Inches(6.0))
        p_cap = insert_paragraph_after(p_img)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figura. " + heading)
        r.italic = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        print("INSERT", heading)

    imgs = sum(1 for rel in doc.part.rels.values() if "image" in rel.reltype)
    print("imagenes finales:", imgs)

    tmp = DOCX + ".tmp.docx"
    doc.save(tmp)
    try:
        os.replace(tmp, DOCX)
        print("DOCX OK:", DOCX)
    except PermissionError:
        alt = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026_con_bpmn.docx"
        os.replace(tmp, alt)
        print("Word bloqueado ->", alt)


if __name__ == "__main__":
    main()
