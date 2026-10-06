# -*- coding: utf-8 -*-
"""Genera ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx como documento NUEVO (v01)."""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GRAF = r"D:\proyectos\catastro_back\docs\graficos_2026"
OUT = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx"
doc = Document()

for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.15

for i in range(1, 4):
    hs = doc.styles[f"Heading {i}"]
    hs.font.name = "Calibri"
    hs.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)
    hs.font.bold = True
    hs.font.size = Pt(16 if i == 1 else 13 if i == 2 else 11)

def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)

def add_para(text, style_name="Normal", bold=False, size=None, align=None, space_after=None):
    p = doc.add_paragraph(style=style_name)
    run = p.add_run(text)
    run.bold = bold
    if size: run.font.size = Pt(size)
    if align: p.alignment = align
    if space_after is not None: p.paragraph_format.space_after = Pt(space_after)
    return p

def add_image(path, width=6.0):
    if not os.path.exists(path):
        add_para("[Imagen no encontrada: %s]" % path)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))

def add_spec_table(title, body):
    table = doc.add_table(rows=2, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0 = table.rows[0].cells[0]
    c0.text = title
    for p in c0.paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.size = Pt(10)
    set_cell_shading(c0, "D6E3F0")
    c1 = table.rows[1].cells[0]
    c1.text = body
    for p in c1.paragraphs:
        for r in p.runs:
            r.font.size = Pt(9.5)
    doc.add_paragraph()
    return table

def add_req_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = h
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(9)
                r.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "1F4E79")
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = str(val)
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.5)
    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)
    doc.add_paragraph()
    return table

# PORTADA
for _ in range(6):
    doc.add_paragraph()
add_para("ANÁLISIS DE REQUERIMIENTO – TOBE", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Plataforma de Catastro Fiscal", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
add_para("2026", bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Ministerio de Economía y Finanzas", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Dirección de Políticas Tributarias y de Fiscalización Sectorial", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
for _ in range(4):
    doc.add_paragraph()
add_para("2026", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# HISTORIAL (solo version 01)
add_para("HISTORIAL DE REVISIÓN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
hist = doc.add_table(rows=2, cols=4)
hist.style = "Table Grid"
for j, h in enumerate(["Fecha", "Versión", "Descripción", "Autor"]):
    hist.rows[0].cells[j].text = h
    for p in hist.rows[0].cells[j].paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(255, 255, 255)
    set_cell_shading(hist.rows[0].cells[j], "1F4E79")
row = ["2026", "01", "Elaboración del Análisis de Requerimiento TOBE de la Plataforma de Catastro Fiscal", "Proyecto Catastro Fiscal"]
for j, val in enumerate(row):
    hist.rows[1].cells[j].text = val
    for p in hist.rows[1].cells[j].paragraphs:
        for r in p.runs:
            r.font.size = Pt(9)
doc.add_page_break()

# TOC
add_para("Tabla de contenido", bold=True, size=14)
for item in [
    "1. Antecedentes",
    "2. Objetivo General",
    "   2.1 Generales",
    "   2.2 Específicos",
    "3. Alcance y limitaciones",
    "4. Diagrama del Proceso del Negocio",
    "   4.1 Diagrama de Macroprocesos",
    "   4.2 S01 Gestión de Usuarios y Seguridad",
    "   4.3 S02 Gestión de Predios",
    "   4.4 S03 Gestión Cartográfica",
    "   4.5 S04 Campañas Arancelarias e Inspección",
    "   4.6 S05 Cálculo de Valores Arancelarios (VATU)",
    "   4.7 S06 Planos Arancelarios",
    "   4.8 S07 Integraciones y Sincronizaciones",
    "   4.9 S08 Reportes y Tableros",
    "   4.10 S09 Asistencia Técnica",
    "   4.11 S10 Valorización y Rentas Municipales",
    "5. Arquitectura Técnica",
    "6. Requerimientos Funcionales",
    "7. Especificaciones Funcionales",
    "8. Conclusiones",
]:
    add_para(item, size=10.5, space_after=2)
doc.add_page_break()

# 1. ANTECEDENTES
doc.add_heading("1. Antecedentes", level=1)
add_para("A partir del levantamiento y análisis de la información realizada, se determinó la necesidad de identificar todos los requerimientos funcionales para la creación de la Plataforma Digital para la Gestión del Catastro Fiscal y su integración con el Sistema de Recaudación Tributaria Municipal (SRTM). El objetivo es describir de manera ordenada los procesos de negocio, los requerimientos funcionales y las especificaciones que soportan dicha plataforma.")
add_para("Las características actuales del Sistema de Recaudación Tributaria Municipal (SRTM): se analizaron las funcionalidades y limitaciones del SRTM para asegurar que la plataforma de Catastro Fiscal sea compatible y pueda integrarse de manera eficiente.")
add_para("Las necesidades manifestadas por la muestra o relación de municipalidades en los pilotos de gestión cartográfica: se recopilaron y evaluaron las necesidades específicas de las municipalidades participantes, asegurando que la plataforma cubra los casos de uso reales de registro y consulta predial.")
add_para("La necesidad de las municipalidades de contar con una herramienta de información catastral: se identificó la importancia de disponer de una herramienta que permita medir el potencial tributario de la jurisdicción y orientar los procesos de fiscalización mediante valores arancelarios, inspecciones y planos prediales.")
add_para("El marco operativo del Servicio de Registro de Predios en la Plataforma de Catastro Fiscal (MEF / DPDF) define el alcance funcional de la plataforma: gestión de predios urbanos y rurales, mantenimiento cartográfico, campañas de inspección arancelaria, cálculo de valores de arancel y generación de planos prediales.")

# 2. OBJETIVO GENERAL
doc.add_heading("2. Objetivo General", level=1)
doc.add_heading("2.1 Generales", level=2)
add_para("El objetivo general es contar con un documento que recopile los requerimientos y necesidades para la Plataforma Digital para la Gestión del Catastro Fiscal y su integración con el Sistema de Recaudación Tributaria Municipal (SRTM). Esto se logrará mediante la descripción de los procesos de negocio, los flujos de información y los requerimientos funcionales que definen el alcance de la plataforma.")
doc.add_heading("2.2 Específicos", level=2)
for t in [
    "Brindar una propuesta para la vinculación de la información cartográfica existente en las municipalidades al Sistema de Recaudación Tributaria Municipal (SRTM).",
    "Permitir la creación de un repositorio de información cartográfica accesible para todos los gobiernos municipales, mejorando así las acciones de Recaudación Tributaria.",
    "Documentar el registro y consulta de predios urbanos y rurales, incluyendo titularidad, Declaraciones Juradas y cargas masivas.",
    "Describir los procesos de campañas arancelarias, inspección ocular y cálculo de valores de arancel (VATU).",
    "Especificar la generación y descarga de planos arancelarios por distrito y lámina.",
    "Definir las interfaces de integración con SRTM, ArcGIS y los servicios de almacenamiento de archivos.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# 3. ALCANCE
doc.add_heading("3. Alcance y limitaciones", level=1)
add_para("El presente informe tiene como alcance realizar el análisis funcional para la plataforma de Catastro Fiscal, identificando las necesidades del usuario y plasmándolas en flujos de procesos. Además, se identificarán los requerimientos funcionales necesarios y las especificaciones que permitan el desarrollo, validación y puesta en operación de la plataforma.")
add_para("Limitaciones:", bold=True)
for t in [
    "El alcance se limita a los procesos de la Plataforma de Catastro Fiscal y su articulación con el SRTM; no incluye sistemas municipales ajenos.",
    "Los diagramas son representaciones funcionales del modelo de procesos; pueden ser sustituidos por notación BPMN oficial cuando corresponda.",
    "No se incluyen credenciales, datos sensibles ni configuraciones de seguridad de producción.",
    "Las integraciones con sistemas externos (SRTM, ArcGIS, Laserfiche) se describen a nivel funcional, no de implementación técnica detallada.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# 4. DIAGRAMAS
doc.add_page_break()
doc.add_heading("4. Diagrama del Proceso del Negocio", level=1)
add_para("Según el análisis de requerimientos se ha diseñado el Diagrama de Macroprocesos de la Plataforma de Catastro Fiscal. El modelo comprende diez (10) macroprocesos que articulan la gestión de seguridad, predios, cartografía, campañas arancelarias, cálculo de valores de arancel, planos, integraciones, reportes, asistencia técnica y valorización.")

doc.add_heading("4.1 Diagrama de Macroprocesos", level=2)
add_image(os.path.join(GRAF, "01_macroprocesos.png"), width=6.3)
add_spec_table(
    "Especificación del diagrama: Plataforma Digital para la Gestión del Catastro Fiscal.",
    "El Modelo de Procesos de la Plataforma Digital para la Gestión del Catastro Fiscal comprende diez (10) macroprocesos que se articulan para cumplir su finalidad: S01 Gestión de Usuarios y Seguridad; S02 Gestión de Predios; S03 Gestión Cartográfica; S04 Campañas Arancelarias e Inspección; S05 Cálculo de Valores Arancelarios (VATU); S06 Planos Arancelarios; S07 Integraciones y Sincronizaciones; S08 Reportes y Tableros; S09 Asistencia Técnica; S10 Valorización y Rentas Municipales. Cada macroproceso se desagrega en procesos y subprocesos que se detallan en las secciones siguientes.")

doc.add_heading("4.2 S01 Gestión de Usuarios y Seguridad", level=2)
add_para("El Macroproceso S01 comprende 3 Procesos. El Proceso 1.1 Mantenimiento de Usuarios permite crear, actualizar y eliminar usuarios, asignando roles y permisos a los módulos que podrá visualizar y a las acciones que podrá ejecutar dentro de la plataforma.")
add_spec_table(
    "Especificación del diagrama: S01 Gestión de Usuarios y Seguridad.",
    "El Macroproceso S01 comprende 3 Procesos: P1.1 Mantenimiento de Usuarios (registro, actualización y eliminación de usuarios con rol y ámbito geográfico); P1.2 Mantenimiento de Roles y Permisos (definición de roles según actividades de la plataforma y asignación de permisos por módulo); P1.3 Monitoreo de Usuarios (historial de accesos, acciones por usuario y monitoreo de servicios de la plataforma). La autenticación se realiza mediante credenciales con token de acceso.")

doc.add_heading("4.3 S02 Gestión de Predios", level=2)
add_image(os.path.join(GRAF, "02_s02_predios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S02 Gestión de Predios.",
    "El Macroproceso S02 comprende procesos para la consulta, registro y mantenimiento de la información predial: P2.1 Consulta de Predios Registrados (búsqueda por propietario, CPU o ubicación, con detalle de titularidad y Declaraciones Juradas); P2.2 Registro de Predios (alta de contribuyentes y predios georreferenciados sobre cartografía existente o imagen satelital); P2.3 Carga Masiva de Información (importación de planillas con control de consistencia y seguimiento de errores); P2.4 Gestor Cartográfico (reasignación de ubicación, acumulación, subdivisión, independización e inactivación de predios); P2.5 Consulta de Declaraciones Juradas e integración con el SRTM; P2.6 Aranceles Base (consulta de arancel histórico y valor arancelario por características de vía).")

doc.add_heading("4.4 S03 Gestión Cartográfica", level=2)
add_para("El Macroproceso S03 comprende procesos esenciales para la administración y actualización de la información cartográfica de la plataforma: repositorio cartográfico, carga de capas base, mantenimiento de la base de datos geoespacial, gestión de metadatos, geovisor y servicios interoperables.")
add_spec_table(
    "Especificación del diagrama: S03 Gestión Cartográfica.",
    "Procesos: P3.1 Gestión y Carga de Cartografía Base (importación de capas en formato SHP/ZIP a la geodatabase del Catastro Fiscal); P3.2 Mantenimiento de la Base de Datos (actualización de capas y validación de nuevos predios sobre cartografía); P3.3 Gestión de Metadatos (catálogo de categorías, servicios y capas disponibles); P3.4 Geovisor (visualización, consulta espacial, medición e impresión de mapas); P3.5 Servicios Interoperables (servicios de mapas y capas expuestos para consulta externa).")

doc.add_heading("4.5 S04 Campañas Arancelarias e Inspección", level=2)
add_image(os.path.join(GRAF, "03_s04_campanas_inspeccion.png"), width=6.0)
add_image(os.path.join(GRAF, "09_etapas_solicitud.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S04 Campañas Arancelarias e Inspección Ocular.",
    "El Macroproceso S04 comprende el ciclo de las campañas de valuación arancelaria: P4.1 Alta de Campaña y Solicitud de Inspección (una solicitud activa por campaña y distrito); P4.2 Gestión de Etapas (desde registro hasta aprobación o suspensión); P4.3 Inducción de inspectores y participantes; P4.4 Registro de Recorridos sobre plano (cuadrante, lámina y aranceles de los frentes); P4.5 Gestión de Documentos y hoja de ruta; P4.6 Programación de inspecciones; P4.7 Inspección Ocular y captura de muestras; P4.8 Trabajo de Gabinete y aprobación de resultados; P4.9 Conciliación de aranceles entre la cartografía y las muestras de campo.")

doc.add_heading("4.6 S05 Cálculo de Valores Arancelarios (VATU)", level=2)
add_image(os.path.join(GRAF, "04_s05_vatu.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S05 Cálculo de Valores Arancelarios (VATU).",
    "El Macroproceso S05 describe el cálculo del Valor Arancelario de Terrenos Urbanos a partir de las muestras levantadas en campo: P5.1 Registro y Validación de Muestras (fotografías, factores de ubicación y características); P5.2 Aplicación de Catálogos y Normas (grupos arancelarios, VOH, estratos, zonificación y equipamiento); P5.3 Cálculo del Arancel (motor con componentes VOH, K, Z, ESE, CD, HU y FM); P5.4 Aprobación y Publicación de Resultados; P5.5 Exportación y Conciliación de Muestras. El resultado se expone como valor arancelario por superficie (soles/m²).")

doc.add_heading("4.7 S06 Planos Arancelarios", level=2)
add_image(os.path.join(GRAF, "05_s06_planos.png"), width=6.0)
add_image(os.path.join(GRAF, "08_ciclo_solicitud_plano.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S06 Planos Arancelarios.",
    "El Macroproceso S06 describe la generación y descarga de los planos prediales arancelarios: P6.1 Solicitud de Generación de Plano (por distrito o desde una solicitud de inspección); P6.2 Procesamiento de Etiquetas Arancelarias (cálculo de posiciones óptimas de etiquetas sobre los frentes de manzana a partir de la información del SDE); P6.3 Exportación de Láminas (generación de planos PDF por cuadrante/lámina); P6.4 Publicación y Descarga (almacenamiento en el servidor de archivos y descarga por el usuario). El resultado se organiza por distrito (ubigeo) y lámina, e incluye la resolución y vigencia aplicable.")

doc.add_heading("4.8 S07 Integraciones y Sincronizaciones", level=2)
add_image(os.path.join(GRAF, "06_s07_integraciones.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S07 Integraciones y Sincronizaciones.",
    "El Macroproceso S07 agrupa las interfaces con sistemas y servicios externos: P7.1 Sincronización de Padrón Predial (origen cartográfico a base operativa de predios, en horarios programados); P7.2 Integración con SRTM / NSRTM (consulta y reproceso de Declaraciones Juradas); P7.3 Servicios ArcGIS (consulta y edición de capas del Catastro Fiscal); P7.4 Almacenamiento de Archivos (documentos de solicitud y planos en el servidor de archivos de la entidad); P7.5 Sistemas de Respaldo y Soporte (Laserfiche para sustentos de mantenimiento).")

doc.add_heading("4.9 S08 Reportes y Tableros", level=2)
add_para("El Macroproceso S08 comprende el conjunto de actividades destinadas a la generación, organización y análisis de reportes estratégicos, con el objetivo de monitorear el estado del catastro fiscal y los resultados de las campañas arancelarias.")
add_spec_table(
    "Especificación del diagrama: S08 Reportes y Tableros.",
    "Procesos: P8.1 Tableros de Control (indicadores nacionales y por jurisdicción); P8.2 Reportes Cartográficos y Situacionales; P8.3 Indicadores Municipales (rentas y recaudación); P8.4 Reportes Operativos de Campaña (muestras, conciliaciones y actas de recorrido).")

doc.add_heading("4.10 S09 Asistencia Técnica", level=2)
add_para("El Macroproceso S09 comprende el repositorio de ayuda para los usuarios de la plataforma: manuales, guías y respuestas a preguntas frecuentes.")
add_spec_table(
    "Especificación del diagrama: S09 Gestor de Asistencia Técnica.",
    "Procesos: P9.1 Gestor de Manuales (publicación y consulta de manuales en formato PDF); P9.2 Gestor de Preguntas Frecuentes (banco de consultas y respuestas); P9.3 Recursos de Orientación al Usuario (material de apoyo para los procesos de la plataforma).")

doc.add_heading("4.11 S10 Valorización y Rentas Municipales", level=2)
add_para("El Macroproceso S10 reúne la consulta de información de valorización predial y de rentas tributarias municipales, que complementan la toma de decisiones sobre valores arancelarios y potencial tributario.")
add_spec_table(
    "Especificación del diagrama: S10 Valorización y Rentas Municipales.",
    "Procesos: P10.1 Visualización de Capas de Valorización (valores arancelarios por año); P10.2 Descarga de Información Valorizada; P10.3 Consulta de Rentas Municipales (contribuyente, arancel, deuda, recaudación, emisión y alicuota).")

# 5. ARQUITECTURA
doc.add_page_break()
doc.add_heading("5. Arquitectura Técnica", level=1)
add_para("La Plataforma de Catastro Fiscal se implementa como un sistema distribuido compuesto por una capa de servicios (API), una aplicación web de usuario y servicios especializados de procesamiento de información cartográfica y arancelaria.")
add_image(os.path.join(GRAF, "07_arquitectura.png"), width=6.2)
add_para("La capa de servicios centraliza el acceso a la información predial, cartográfica y arancelaria. La capa de presentación permite a los usuarios de la entidad y de las municipalidades ejecutar los procesos documentados en este informe. Los servicios de procesamiento (cálculo arancelario y generación de planos) operan de forma asíncrona, publicando resultados en la base de datos y en el servidor de archivos.")
add_image(os.path.join(GRAF, "10_cobertura_funcional.png"), width=5.8)
add_para("El gráfico de cobertura funcional resume la distribución de interfaces y servicios identificados por dominio dentro de la plataforma, y sirve como referencia para la planificación de pruebas y transferencia de conocimiento.")

# 6. REQUERIMIENTOS FUNCIONALES
doc.add_page_break()
doc.add_heading("6. Requerimientos Funcionales", level=1)
add_para("A continuación se presentan los requerimientos funcionales por macroproceso. Prioridad Alta: funcionalidad esencial para el cumplimiento del objeto de la plataforma. Prioridad Media: funcionalidad de soporte o complementaria.")

doc.add_heading("6.1 S01 Gestión de Usuarios y Seguridad", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-01", "Interfaz de acceso al sistema", "Permite a los usuarios registrados ingresar con credenciales y obtener un token de sesión", "Pantalla de login con validación y manejo de sesión", "Alta"],
        ["RF-02", "Módulo de gestión de usuarios", "Permite buscar, crear, actualizar y eliminar usuarios de la plataforma", "Listado con filtros, alta y edición de usuarios con rol y ámbito", "Alta"],
        ["RF-03", "Gestión de roles y permisos", "Permite definir roles y asignar permisos por módulo y acción", "Interfaz de administración de roles y permisos", "Alta"],
        ["RF-04", "Monitoreo de usuarios", "Permite revisar accesos y acciones realizadas por los usuarios", "Historial de login y de operaciones, con exportación", "Alta"],
        ["RF-05", "Control de acceso por ámbito", "Restringe la consulta de información según la jurisdicción asignada al usuario", "Filtro automático por distrito o ámbito geográfico", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.2 S02 Gestión de Predios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-06", "Consulta de predios registrados", "Permite buscar y visualizar predios por propietario, CPU o ubicación", "Listado, filtros y detalle del predio con titularidad", "Alta"],
        ["RF-07", "Registro de contribuyentes", "Permite registrar y actualizar personas naturales o jurídicas titulares de predios", "Alta y edición de contribuyentes", "Alta"],
        ["RF-08", "Registro de nuevos predios", "Permite registrar un predio y ubicarlo cartográficamente sobre cartografía existente o imagen satelital", "Formulario de registro con selección en mapa y generación de códigos", "Alta"],
        ["RF-09", "Carga masiva de información", "Permite importar planillas de predios y propietarios con control de errores", "Carga de archivos, seguimiento de estado y descarga de inconsistencias", "Alta"],
        ["RF-10", "Gestor cartográfico de predios", "Permite acumular, subdividir, independizar, reasignar ubicación e inactivar predios", "Solicitudes de mantenimiento con soporte documental y resultados", "Alta"],
        ["RF-11", "Consulta de Declaraciones Juradas", "Permite consultar y reprocesar DJs asociadas a predios y contribuyentes", "Interfaz de consulta y reproceso hacia el SRTM", "Alta"],
        ["RF-12", "Registro de predios rurales", "Permite registrar predios rurales con su valor arancelario según región, grupo de tierra y calidad", "Formulario rural y consulta de aranceles rurales", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.3 S03 Gestión Cartográfica", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-13", "Geovisor de la plataforma", "Permite visualizar las capas cartográficas del Catastro Fiscal y fuentes externas", "Visor con consulta espacial, medición e impresión", "Alta"],
        ["RF-14", "Carga de cartografía base", "Permite cargar capas en formato SHP o ZIP a la base geoespacial", "Interfaz de carga y seguimiento de capas", "Alta"],
        ["RF-15", "Actualización de datos cartográficos", "Permite actualizar en línea las capas del Catastro Fiscal", "Edición de geometrías y atributos de capas", "Alta"],
        ["RF-16", "Gestión de metadatos", "Permite consultar el catálogo de categorías, servicios y capas", "Interfaz de metadatos GIS", "Media"],
        ["RF-17", "Servicios interoperables", "Permite acceder a servicios de mapas y capas expuestos por la plataforma", "Consulta de servicios y capas disponibles", "Media"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.4 S04 Campañas Arancelarias e Inspección", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-18", "Gestión de campañas arancelarias", "Permite crear y cerrar campañas con la norma y el año aplicables", "Alta, consulta y cierre de campaña", "Alta"],
        ["RF-19", "Solicitud de inspección", "Permite registrar solicitudes por distrito dentro de una campaña", "Alta y edición con validación de unicidad activa", "Alta"],
        ["RF-20", "Gestión de etapas", "Permite seguir el avance de la solicitud desde el registro hasta la aprobación", "Cierre y apertura de etapas con trazabilidad", "Alta"],
        ["RF-21", "Inducción de personal", "Permite programar inducciones y registrar participantes y actas", "Módulo de inducción y actas", "Alta"],
        ["RF-22", "Registro de recorridos", "Permite definir recorridos sobre plano con cuadrante, lámina y aranceles", "Alta de recorridos y sitios de interés en el mapa", "Alta"],
        ["RF-23", "Gestión de documentos", "Permite cargar y consultar documentos de la solicitud y su hoja de ruta", "Carga de archivos y control de espera de documentos", "Alta"],
        ["RF-24", "Programación de inspecciones", "Permite asignar fechas, inspectores y recursos a las inspecciones", "Programación con validación de fechas", "Alta"],
        ["RF-25", "Inspección ocular y muestras", "Permite capturar muestras de campo con evidencia fotográfica", "Registro de muestras vinculadas al recorrido", "Alta"],
        ["RF-26", "Trabajo de gabinete y aprobación", "Permite revisar, calcular y aprobar resultados de muestras", "Flujo de cálculo y aprobación masiva", "Alta"],
        ["RF-27", "Conciliación de aranceles", "Permite conciliar los aranceles de la cartografía con las muestras de campo", "Acciones de conciliación por recorrido", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.5 S05 Cálculo de Valores Arancelarios (VATU)", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-28", "Registro de muestras", "Permite registrar muestras con factores de cálculo y evidencia", "Alta de muestras por recorrido y campaña", "Alta"],
        ["RF-29", "Cálculo del valor arancelario", "Permite calcular el VATU aplicando la norma y los catálogos vigentes", "Motor de cálculo y resultado por muestra", "Alta"],
        ["RF-30", "Aprobación de resultados", "Permite aprobar muestras individual o masivamente", "Aprobación y cambio de estado de muestras", "Alta"],
        ["RF-31", "Recálculo de muestras", "Permite volver a calcular una muestra o un recorrido completo", "Recálculo con trazabilidad del proceso", "Alta"],
        ["RF-32", "Equipamiento de predios", "Permite registrar factores de equipamiento mediante formulario con enlace", "Catálogo y formulario de equipamiento", "Media"],
        ["RF-33", "Exportación de muestras", "Permite descargar el listado de muestras de una campaña", "Exportación a planilla de cálculo", "Media"],
        ["RF-34", "Trabajo de gabinete", "Permite visualizar el resumen de avance del cálculo por solicitud", "Panel de trabajo de gabinete", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.6 S06 Planos Arancelarios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-35", "Solicitud de plano por distrito", "Permite solicitar la generación del plano arancelario de un distrito", "Registro de la solicitud con distrito y tipo de proceso", "Alta"],
        ["RF-36", "Seguimiento de la generación", "Permite consultar el estado del proceso de generación del plano", "Consulta de estado y notificación de resultado", "Alta"],
        ["RF-37", "Listado de láminas", "Permite identificar las láminas disponibles del plano generado", "Inventario de láminas por distrito", "Alta"],
        ["RF-38", "Descarga de planos", "Permite descargar la lámina individual o el conjunto completo del distrito", "Descarga de archivos PDF o archivo comprimido", "Alta"],
        ["RF-39", "Plano desde solicitud de inspección", "Permite generar el plano vinculado a una solicitud de inspección", "Generación automática del plano del distrito de la solicitud", "Alta"],
        ["RF-40", "Procesamiento de etiquetas arancelarias", "Permite calcular y publicar las posiciones de las etiquetas de valor sobre el plano", "Proceso de etiquetado y publicación de resultados", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.7 S07 Integraciones", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-41", "Sincronización del padrón predial", "Permite mantener actualizada la información de predios desde el origen cartográfico", "Proceso programado de sincronización diaria", "Alta"],
        ["RF-42", "Integración con SRTM", "Permite consultar y reprocesar Declaraciones Juradas", "Interfaz de consulta y reproceso", "Alta"],
        ["RF-43", "Servicios ArcGIS", "Permite consultar y editar capas del Catastro Fiscal", "Integración con servicios de mapas de la entidad", "Alta"],
        ["RF-44", "Servidor de archivos", "Permite almacenar y recuperar documentos y planos", "Almacenamiento centralizado de archivos", "Alta"],
        ["RF-45", "Respaldo documental", "Permite custodiar los sustentos de las solicitudes de mantenimiento", "Archivo digital de respaldos documentales", "Media"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.8 S08–S10 Reportes, Asistencia y Valorización", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-46", "Tableros de control", "Permite visualizar indicadores nacionales y por jurisdicción", "Módulo de tableros y reportes", "Alta"],
        ["RF-47", "Reportes de campaña", "Permite generar actas y reportes de las campañas arancelarias", "Exportación de actas y reportes operativos", "Alta"],
        ["RF-48", "Gestor de manuales y FAQ", "Permite consultar y descargar la ayuda de la plataforma", "Repositorio de asistencia técnica", "Media"],
        ["RF-49", "Capas de valorización", "Permite visualizar valores arancelarios históricos por año", "Visor de valorización", "Alta"],
        ["RF-50", "Consulta de rentas municipales", "Permite consultar información de contribuyentes, deudas y recaudación", "Módulo de rentas tributarias municipales", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

# 7. ESPECIFICACIONES FUNCIONALES
doc.add_page_break()
doc.add_heading("7. Especificaciones Funcionales", level=1)
add_para("Tipo: 3 = Proyecto (desarrollo/plataforma). Solicitado por: Proyecto o Necesidad operativa.")

doc.add_heading("7.1 Gestión de la seguridad", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-01", "Interfaz para el login de acceso del sistema", "Permite acceder al sistema con un usuario registrado", "3", "Proyecto"],
        ["RF-02", "Módulo de gestión de usuarios", "Registra a los usuarios y les asigna roles y permisos", "3", "Proyecto"],
        ["RF-03", "Módulo de gestión de roles y permisos", "Gestiona los roles de los usuarios registrados", "3", "Proyecto"],
        ["RF-04", "Parámetros de seguridad según normativa", "Aplicar el marco normativo de seguridad de la entidad", "3", "Proyecto"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.2 Gestión de Predios", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-05", "Interfaz de submódulos de gestión de predios", "Permite seleccionar registros cargados, carga de datos, mantenimiento y registro", "3", "Proyecto"],
        ["RF-06", "Búsqueda de dirección con geocodificación", "Permite ubicar una dirección en el mapa y visualizar la cartografía existente", "3", "Proyecto"],
        ["RF-07", "Búsqueda y registro de contribuyentes", "Permite consultar y registrar titulares de predios", "3", "Proyecto"],
        ["RF-08", "Registro y modificación de predios", "Permite registrar predios georreferenciados y reasignar su ubicación cartográfica", "3", "Proyecto"],
        ["RF-09", "Gestor cartográfico de predios", "Permite acumular, subdividir, independizar, reasignar e inactivar predios", "3", "Necesidad operativa"],
        ["RF-10", "Sincronización de padrón predial", "Permite mantener actualizada la base de predios desde el origen cartográfico", "3", "Proyecto"],
        ["RF-11", "Integración con SRTM para DJ", "Permite consultar y reprocesar Declaraciones Juradas", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.3 Gestión de campañas, inspección y arancel", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-12", "Campañas arancelarias con norma y año VOH", "Marco normativo de solicitudes y muestras", "3", "Necesidad operativa"],
        ["RF-13", "Flujo de etapas de solicitud de inspección", "Ciclo completo de inducción a aprobación", "3", "Necesidad operativa"],
        ["RF-14", "Recorridos GIS y conciliación de aranceles", "Alineación de capas con muestras de campo", "3", "Necesidad operativa"],
        ["RF-15", "Motor de cálculo VATU", "Cálculo versionado y aprobación de muestras", "3", "Necesidad operativa"],
        ["RF-16", "Generación y descarga de planos arancelarios", "Plano por distrito y lámina, descargable por el usuario", "3", "Necesidad operativa"],
        ["RF-17", "Vínculo solicitud e inspección con plano", "Un plano generado queda asociado a la solicitud de inspección", "3", "Proyecto"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.4 Cartografía, reportes, asistencia y valorización", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-18", "Geovisor y carga de cartografía", "Visualización, edición y metadatos GIS", "3", "Proyecto"],
        ["RF-19", "Tableros y reportes", "Indicadores nacionales y reportes operativos", "3", "Proyecto"],
        ["RF-20", "Asistencia técnica (manuales y FAQ)", "Repositorio de ayuda al usuario", "3", "Proyecto"],
        ["RF-21", "Valorización y rentas municipales", "Capas de valor y consulta de rentas", "3", "Necesidad operativa"],
        ["RF-22", "Aplicación móvil de inspección", "Captura en campo de muestras y recorridos", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

# 8. CONCLUSIONES
doc.add_heading("8. Conclusiones", level=1)
for t in [
    "La Plataforma de Catastro Fiscal constituye un sistema integral para la gestión del catastro fiscal municipal, que articula la seguridad, el registro predial, la cartografía, las campañas arancelarias, el cálculo de valores de arancel y la generación de planos prediales.",
    "El modelo de macroprocesos descrito en este documento permite visualizar de manera ordenada los flujos de negocio y las interfaces entre módulos, usuarios y sistemas externos.",
    "La integración con el SRTM, los servicios ArcGIS y el servidor de archivos es transversal y crítica para el ciclo predial y arancelario.",
    "Los requerimientos funcionales y especificaciones aquí recogidos definen la línea base funcional de la plataforma para su desarrollo, validación y puesta en operación.",
    "Se recomienda mantener este documento como referencia del alcance funcional y actualizarlo ante cambios relevantes en los procesos de negocio o en la normativa aplicable.",
]:
    p = doc.add_paragraph(t, style="List Number")
    for r in p.runs:
        r.font.size = Pt(10.5)

doc.add_paragraph()
add_para("— Fin del documento —", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

doc.save(OUT)
print("DOCX generado:", OUT)
print("Tamaño:", os.path.getsize(OUT), "bytes")
