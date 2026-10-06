# -*- coding: utf-8 -*-
"""Inserta/reemplaza PNG BPMN en el DOCX bajo cada macroproceso."""
import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

DOCX = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx"
PNG_DIR = r"D:\proyectos\catastro_back\docs\bpmn\png"

MAP = {
    "4.2 S01 Gestión de Usuarios": "S01_gestion_usuarios.png",
    "4.3 S02 Gestor de Predios": "S02_gestion_predios.png",
    "4.4 S03 Gestor Cartográfico": "S03_gestion_cartografico.png",
    "4.5 S04 Geovisor": "S04_geovisor.png",
    "4.6 S05 Inspección de Predios": "S05_inspeccion_predios.png",
    "4.7 S06 Valores Arancelarios": "S06_valores_arancelarios.png",
    "4.8 S07 Gestor de Reportes": "S07_gestion_reportes.png",
    "4.9 S08 Asistencia Técnica": "S08_asistencia_tecnica.png",
    "4.10 S09 Sincronización": "S09_sincronizacion.png",
}


def insert_paragraph_after(paragraph):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    return Paragraph(new_p, paragraph._parent)


def delete_paragraph(paragraph):
    p = paragraph._element
    p.getparent().remove(p)
    paragraph._p = paragraph._element = None


def remove_following_figure(heading):
    """Elimina párrafos de imagen/caption justo después del heading."""
    node = heading._p.getnext()
    removed = 0
    while node is not None and removed < 4:
        # solo párrafos, no tablas
        if node.tag != qn("w:p"):
            break
        has_draw = bool(node.findall(".//" + qn("w:drawing")))
        text = ""
        for t in node.findall(".//" + qn("w:t")):
            text += t.text or ""
        is_caption = "Figura." in text or text.strip().startswith("Figura")
        if has_draw or is_caption:
            nxt = node.getnext()
            node.getparent().remove(node)
            node = nxt
            removed += 1
        else:
            break
    return removed


def add_image_after_heading(doc, heading_text, png_path):
    if not os.path.exists(png_path):
        print("FALTA PNG:", png_path)
        return False
    target = None
    for p in doc.paragraphs:
        if p.style and p.style.name.startswith("Heading") and p.text.strip() == heading_text:
            target = p
            break
    if not target:
        print("NO ENCONTRADO:", heading_text)
        return False

    remove_following_figure(target)

    p_img = insert_paragraph_after(target)
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    run = p_img.add_run()
    run.add_picture(png_path, width=Inches(6.0))

    p_cap = insert_paragraph_after(p_img)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_cap.add_run("Figura. " + heading_text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    print("OK:", heading_text)
    return True


def main():
    doc = Document(DOCX)
    ok = 0
    for heading, png_name in MAP.items():
        if add_image_after_heading(doc, heading, os.path.join(PNG_DIR, png_name)):
            ok += 1
    tmp = DOCX + ".tmp.docx"
    doc.save(tmp)
    try:
        os.replace(tmp, DOCX)
        print("DOCX actualizado:", DOCX)
    except PermissionError:
        alt = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026_con_bpmn.docx"
        os.replace(tmp, alt)
        print("Word bloqueado. Guardado en:", alt)
    print("Insertados:", ok, "/", len(MAP))


if __name__ == "__main__":
    main()
