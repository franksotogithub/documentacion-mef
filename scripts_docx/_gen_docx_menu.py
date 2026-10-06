# -*- coding: utf-8 -*-
"""ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx — v01, módulos del menú real (45257501)."""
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
    hs = doc.styles["Heading %d" % i]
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

# HISTORIAL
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
row = ["2026", "01", "Elaboración del Análisis de Requerimiento TOBE de la Plataforma de Catastro Fiscal (módulos según menú de usuario)", "Proyecto Catastro Fiscal"]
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
    "   4.2 S01 Gestión de Usuarios",
    "   4.3 S02 Gestor de Predios",
    "   4.4 S03 Gestor Cartográfico y Geovisor",
    "   4.5 S05 Inspección de Predios",
    "   4.6 S06 Valores Arancelarios",
    "   4.7 S07 Gestor de Reportes",
    "   4.8 S08 Asistencia Técnica",
    "   4.9 S09 Sincronización",
    "5. Arquitectura Técnica",
    "6. Requerimientos Funcionales",
    "7. Especificaciones Funcionales",
    "8. Conclusiones",
]:
    add_para(item, size=10.5, space_after=2)
doc.add_page_break()

# 1 ANTECEDENTES
doc.add_heading("1. Antecedentes", level=1)
add_para("A partir del levantamiento y análisis de la información realizada, se determinó la necesidad de identificar todos los requerimientos funcionales para la creación de la Plataforma Digital para la Gestión del Catastro Fiscal y su integración con el Sistema de Recaudación Tributaria Municipal (SRTM). El objetivo es describir de manera ordenada los procesos de negocio, los módulos operativos y los requerimientos que soportan dicha plataforma.")
add_para("Las características actuales del Sistema de Recaudación Tributaria Municipal (SRTM): se analizaron las funcionalidades y limitaciones del SRTM para asegurar que la plataforma de Catastro Fiscal sea compatible y pueda integrarse de manera eficiente.")
add_para("Las necesidades manifestadas por la muestra o relación de municipalidades en los pilotos de gestión cartográfica: se recopilaron y evaluaron las necesidades específicas de las municipalidades participantes, asegurando que la plataforma cubra los casos de uso reales de registro y consulta predial.")
add_para("La necesidad de las municipalidades de contar con una herramienta de información catastral: se identificó la importancia de disponer de una herramienta que permita medir el potencial tributario de la jurisdicción y orientar los procesos de fiscalización mediante valores arancelarios, inspecciones y planos prediales.")
add_para("El presente documento describe los módulos operativos de la plataforma tal como se despliegan en el menú de la aplicación, tomando como referencia el perfil de usuario de operación de la entidad.")

# 2 OBJETIVOS
doc.add_heading("2. Objetivo General", level=1)
doc.add_heading("2.1 Generales", level=2)
add_para("El objetivo general es contar con un documento que recopile los requerimientos y necesidades para la Plataforma Digital para la Gestión del Catastro Fiscal y su integración con el Sistema de Recaudación Tributaria Municipal (SRTM). Esto se logrará mediante la descripción de los módulos de la plataforma, los flujos de información y los requerimientos funcionales que definen su alcance.")
doc.add_heading("2.2 Específicos", level=2)
for t in [
    "Brindar una propuesta para la vinculación de la información cartográfica existente en las municipalidades al Sistema de Recaudación Tributaria Municipal (SRTM).",
    "Permitir la creación de un repositorio de información cartográfica accesible para todos los gobiernos municipales, mejorando así las acciones de Recaudación Tributaria.",
    "Documentar los módulos de gestión de usuarios, predios, cartografía, inspección de predios y valores arancelarios.",
    "Describir los procesos de campañas arancelarias, inspección ocular y cálculo de valores de arancel (VATU).",
    "Especificar la generación y descarga de planos arancelarios por distrito y lámina.",
    "Definir las interfaces de integración con SRTM, ArcGIS y los servicios de almacenamiento de archivos.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# 3 ALCANCE
doc.add_heading("3. Alcance y limitaciones", level=1)
add_para("El presente informe tiene como alcance realizar el análisis funcional para la plataforma de Catastro Fiscal, identificando las necesidades del usuario y plasmándolas en los módulos y flujos de procesos. Además, se identificarán los requerimientos funcionales necesarios y las especificaciones que permitan el desarrollo, validación y puesta en operación de la plataforma.")
add_para("Limitaciones:", bold=True)
for t in [
    "El alcance se limita a los módulos visibles en el menú de la aplicación y a su articulación con el SRTM.",
    "Los diagramas son representaciones funcionales del modelo de procesos; pueden ser sustituidos por notación BPMN oficial cuando corresponda.",
    "No se incluyen credenciales, datos sensibles ni configuraciones de seguridad de producción.",
    "Las integraciones con sistemas externos (SRTM, ArcGIS, Laserfiche) se describen a nivel funcional, no de implementación técnica detallada.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# 4 DIAGRAMAS
doc.add_page_break()
doc.add_heading("4. Diagrama del Proceso del Negocio", level=1)
add_para("Según el análisis de requerimientos y la estructura de módulos de la plataforma, se ha diseñado el Diagrama de Macroprocesos. El modelo se organiza en nueve (9) macroprocesos que corresponden a los grupos del menú principal de la aplicación.")

doc.add_heading("4.1 Diagrama de Macroprocesos", level=2)
add_image(os.path.join(GRAF, "01_macroprocesos.png"), width=6.3)
add_spec_table(
    "Especificación del diagrama: Plataforma Digital para la Gestión del Catastro Fiscal.",
    "El Modelo de Procesos comprende nueve macroprocesos alineados al menú de la aplicación: S01 Gestión de Usuarios (4 procesos); S02 Gestor de Predios (3 procesos); S03 Gestor Cartográfico (2 procesos); S04 Geovisor (visualización de capas); S05 Inspección de Predios (4 procesos); S06 Valores Arancelarios (2 procesos); S07 Gestor de Reportes (2 tableros); S08 Asistencia Técnica (3 procesos); S09 Sincronización. Cada grupo del menú se desagrega en los módulos operativos que se detallan a continuación."
)

# S01
doc.add_heading("4.2 S01 Gestión de Usuarios", level=2)
add_image(os.path.join(GRAF, "02_s01_usuarios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S01 Gestión de Usuarios.",
    "El Macroproceso S01 comprende cuatro (4) Procesos. El Proceso 1.1 Usuarios permite crear, actualizar, buscar y eliminar usuarios de la plataforma, asignando rol y ámbito geográfico. El Proceso 1.2 Roles y Permisos permite definir los roles según las actividades de la plataforma y asignar permisos por módulo y acción. El Proceso 1.3 Monitoreo de usuarios permite revisar las acciones realizadas por los usuarios dentro de la plataforma. El Proceso 1.4 Historial de Servicios permite analizar el uso de los servicios de la plataforma, incluyendo operaciones, endpoints y errores."
)

# S02
doc.add_heading("4.3 S02 Gestor de Predios", level=2)
add_image(os.path.join(GRAF, "03_s02_predios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S02 Gestor de Predios.",
    "El Macroproceso S02 comprende tres (3) Procesos. El Proceso 2.1 Predios Registrados permite consultar y visualizar los predios del distrito, con filtros de búsqueda, detalle de titularidad y Declaraciones Juradas. El Proceso 2.2 Registro de Predios permite registrar contribuyentes y predios georreferenciados sobre cartografía existente o imagen satelital. El Proceso 2.3 Solicitud de Mantenimiento de Predios permite solicitar y atender operaciones de acumulación, subdivisión, independización, reasignación de ubicación e inactivación de predios."
)

# S03
doc.add_heading("4.4 S03 Gestor Cartográfico y Geovisor", level=2)
add_image(os.path.join(GRAF, "04_s03_cartografia_geovisor.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S03 Gestor Cartográfico y Geovisor.",
    "El Macroproceso S03 comprende el Gestor Cartográfico, que incluye el Proceso 3.1 Repositorio Cartográfico (consulta y descarga de la información cartográfica disponible) y el Proceso 3.2 Atención de solicitud de mantenimiento de predios desde el visor cartográfico. El Macroproceso S04 Geovisor permite la visualización de las capas del Catastro Fiscal y fuentes externas, con herramientas de consulta espacial, medición e impresión."
)

# S05
doc.add_heading("4.5 S05 Inspección de Predios", level=2)
add_image(os.path.join(GRAF, "05_s05_inspeccion_predios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S05 Inspección de Predios.",
    "El Macroproceso S05 comprende cuatro (4) Procesos. El Proceso 5.1 Análisis de brechas permite identificar diferencias entre el padrón predial y la cobertura cartográfica. El Proceso 5.2 Asignación de carga permite distribuir los predios entre los operadores de campo. El Proceso 5.3 Gestión de Resultados permite administrar el avance y los resultados de las inspecciones. El Proceso 5.4 Operación de campo permite el seguimiento de las actividades en terreno."
)

# S06
doc.add_heading("4.6 S06 Valores Arancelarios", level=2)
add_image(os.path.join(GRAF, "06_s06_valores_arancelarios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S06 Valores Arancelarios.",
    "El Macroproceso S06 comprende dos (2) Procesos. El Proceso 6.1 Inspección Ocular gestiona el ciclo completo de las campañas arancelarias: solicitudes de inspección, etapas, inducción, recorridos sobre plano, documentos, programación, captura de muestras, cálculo del valor arancelario (VATU), conciliación de aranceles y generación de planos arancelarios. El Proceso 6.2 Ofertas Inmobiliarias permite registrar y consultar ofertas de compra-venta para fines de valorización."
)

# S07
doc.add_heading("4.7 S07 Gestor de Reportes", level=2)
add_spec_table(
    "Especificación del diagrama: S07 Gestor de Reportes.",
    "El Macroproceso S07 comprende el Proceso 7.1 Tablero de Control Nacional, que presenta los principales indicadores del catastro fiscal a nivel país, y el Proceso 7.2 Tablero de Control Cartográfico, que permite evaluar la cobertura y el estado de la información cartográfica por jurisdicción."
)

# S08
doc.add_heading("4.8 S08 Asistencia Técnica", level=2)
add_spec_table(
    "Especificación del diagrama: S08 Asistencia Técnica.",
    "El Macroproceso S08 comprende tres (3) Procesos: P8.1 Manuales (repositorio de manuales de la plataforma en formato PDF); P8.2 Tutoriales (material audiovisual y guías de uso); P8.3 Marco Normativo (documentos legales y normativos que respaldan los procesos de la plataforma)."
)

# S09
doc.add_heading("4.9 S09 Sincronización", level=2)
add_spec_table(
    "Especificación del diagrama: S09 Sincronización.",
    "El Macroproceso S09 comprende la consulta y el reproceso de Declaraciones Juradas (DJ) enlazadas con el Sistema de Recaudación Tributaria Municipal (SRTM / NSRTM). Permite listado de DJ, reprocesos individuales y masivos para mantener la información predial actualizada."
)

# 5 ARQUITECTURA
doc.add_page_break()
doc.add_heading("5. Arquitectura Técnica", level=1)
add_para("La Plataforma de Catastro Fiscal se implementa como un sistema distribuido compuesto por una capa de servicios (API), una aplicación web de usuario y servicios especializados de procesamiento de información cartográfica y arancelaria.")
add_image(os.path.join(GRAF, "08_arquitectura.png"), width=6.2)
add_para("La capa de servicios centraliza el acceso a la información predial, cartográfica y arancelaria. La capa de presentación permite a los usuarios ejecutar los módulos del menú según sus permisos. Los servicios de procesamiento (cálculo arancelario y generación de planos) operan de forma asíncrona, publicando resultados en la base de datos y en el servidor de archivos.")
add_image(os.path.join(GRAF, "09_cobertura_menu.png"), width=5.8)
add_para("El gráfico de cobertura resume la cantidad de módulos visibles por grupo del menú según el perfil de usuario de operación, y sirve como referencia para la planificación de pruebas y transferencia.")

# 6 REQUERIMIENTOS
doc.add_page_break()
doc.add_heading("6. Requerimientos Funcionales", level=1)
add_para("A continuación se presentan los requerimientos funcionales por módulo del menú. Prioridad Alta: funcionalidad esencial para el cumplimiento del objeto de la plataforma. Prioridad Media: funcionalidad de soporte o complementaria.")

doc.add_heading("6.1 S01 Gestión de Usuarios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-01", "Módulo de Usuarios", "Permite crear, buscar, actualizar y eliminar usuarios de la plataforma", "Alta, edición, búsqueda con filtros y baja de usuarios con rol y ámbito", "Alta"],
        ["RF-02", "Módulo de Roles y Permisos", "Permite definir roles y asignar permisos por módulo y acción", "Administración de roles y permisos de la plataforma", "Alta"],
        ["RF-03", "Monitoreo de usuarios", "Permite revisar las acciones y accesos de los usuarios", "Historial de actividad y consulta por usuario", "Alta"],
        ["RF-04", "Historial de Servicios", "Permite analizar el uso de los servicios y APIs de la plataforma", "Resumen de operaciones, endpoints, errores y usuarios", "Alta"],
        ["RF-05", "Control de acceso por rol y ámbito", "Restringe los módulos y la información según el rol y la jurisdicción del usuario", "Menú dinámico y filtros automáticos por distrito", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.2 S02 Gestor de Predios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-06", "Predios Registrados", "Permite buscar y visualizar predios por propietario, CPU o ubicación", "Listado, filtros y detalle con titularidad y DJs", "Alta"],
        ["RF-07", "Registro de Predios", "Permite registrar contribuyentes y predios georreferenciados", "Alta de contribuyente y predio sobre cartografía o imagen satelital", "Alta"],
        ["RF-08", "Solicitud de Mantenimiento de Predios", "Permite solicitar y atender operaciones sobre predios", "Acumular, subdividir, independizar, reasignar ubicación e inactivar", "Alta"],
        ["RF-09", "Consulta de Declaraciones Juradas", "Permite consultar y reprocesar DJs asociadas a predios", "Interfaz de consulta y reproceso hacia el SRTM", "Alta"],
        ["RF-10", "Registro de predios rurales", "Permite registrar predios rurales con valor arancelario según región, grupo de tierra y calidad", "Formulario rural y consulta de aranceles rurales", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.3 S03 Gestor Cartográfico y Geovisor", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-11", "Repositorio Cartográfico", "Permite consultar y descargar la información cartográfica disponible", "Acceso al repositorio de capas del Catastro Fiscal", "Alta"],
        ["RF-12", "Atención de solicitud de mantenimiento (cartográfico)", "Permite atender solicitudes de mantenimiento desde el visor cartográfico", "Interfaz de atención de mantenimiento de predios en el módulo cartográfico", "Alta"],
        ["RF-13", "Geovisor", "Permite visualizar las capas cartográficas del Catastro Fiscal y fuentes externas", "Visor con consulta espacial, medición e impresión", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.4 S05 Inspección de Predios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-14", "Análisis de brechas", "Permite identificar diferencias entre el padrón predial y la cobertura cartográfica", "Estadísticas y reportes de brechas por jurisdicción", "Alta"],
        ["RF-15", "Asignación de carga", "Permite distribuir predios entre los operadores de campo", "Asignación y seguimiento de carga de trabajo", "Alta"],
        ["RF-16", "Gestión de Resultados", "Permite administrar el avance y los resultados de las inspecciones", "Tablero de resultados y estados de inspección", "Alta"],
        ["RF-17", "Operación de campo", "Permite el seguimiento de las actividades de inspección en terreno", "Panel de operación de campo", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.5 S06 Valores Arancelarios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-18", "Inspección Ocular — solicitudes y etapas", "Permite crear solicitudes de inspección y seguir su avance por etapas", "Campañas, solicitudes, etapas, inducción y documentos", "Alta"],
        ["RF-19", "Recorridos sobre plano", "Permite definir recorridos con cuadrante, lámina y aranceles", "Alta de recorridos y sitios de interés en el mapa", "Alta"],
        ["RF-20", "Cálculo del valor arancelario (VATU)", "Permite calcular el valor arancelario de las muestras de campo", "Motor de cálculo, aprobación y recálculo de muestras", "Alta"],
        ["RF-21", "Conciliación de aranceles", "Permite conciliar los aranceles de la cartografía con las muestras", "Acciones de conciliación por recorrido", "Alta"],
        ["RF-22", "Generación y descarga de planos arancelarios", "Permite generar y descargar planos por distrito y lámina", "Solicitud de plano, seguimiento, inventario de láminas y descarga PDF/ZIP", "Alta"],
        ["RF-23", "Ofertas Inmobiliarias", "Permite registrar y consultar ofertas de compra-venta", "Módulo de ofertas para valorización", "Media"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.6 S07 Gestor de Reportes", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-24", "Tablero de Control Nacional", "Permite visualizar los principales indicadores del catastro fiscal", "Tablero con indicadores nacionales", "Alta"],
        ["RF-25", "Tablero de Control Cartográfico", "Permite evaluar la cobertura y el estado de la información cartográfica", "Tablero cartográfico por jurisdicción", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.7 S08 Asistencia Técnica", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-26", "Manuales", "Permite consultar y descargar los manuales de la plataforma", "Repositorio de manuales por tema", "Media"],
        ["RF-27", "Tutoriales", "Permite acceder a material de tutorial y guías de uso", "Repositorio de tutoriales", "Media"],
        ["RF-28", "Marco Normativo", "Permite consultar los documentos legales y normativos aplicables", "Repositorio normativo", "Media"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.8 S09 Sincronización", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-29", "Consulta de DJ (SRTM)", "Permite listar Declaraciones Juradas enlazadas con el SRTM", "Listado y filtros de DJ", "Alta"],
        ["RF-30", "Reproceso de DJ", "Permite reprocesar DJ de forma individual o masiva", "Reprocesos hacia el SRTM/NSRTM", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

# 7 ESPECIFICACIONES
doc.add_page_break()
doc.add_heading("7. Especificaciones Funcionales", level=1)
add_para("Tipo: 3 = Proyecto (desarrollo/plataforma). Solicitado por: Proyecto o Necesidad operativa.")

doc.add_heading("7.1 Gestión de Usuarios", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-01", "Módulo de gestión de usuarios", "Registra a los usuarios y les asigna rol y ámbito", "3", "Proyecto"],
        ["RF-02", "Módulo de roles y permisos", "Gestiona los roles y permisos por módulo", "3", "Proyecto"],
        ["RF-03", "Monitoreo de usuarios", "Historial de acciones y accesos de los usuarios", "3", "Proyecto"],
        ["RF-04", "Historial de servicios", "Análisis de uso de APIs, operaciones y errores", "3", "Proyecto"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.2 Gestor de Predios", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-05", "Consulta de predios registrados", "Búsqueda y detalle de predios con titularidad", "3", "Proyecto"],
        ["RF-06", "Registro de contribuyentes y predios", "Alta georreferenciada de titulares y predios", "3", "Proyecto"],
        ["RF-07", "Mantenimiento de predios", "Acumular, subdividir, independizar, reasignar e inactivar", "3", "Necesidad operativa"],
        ["RF-08", "Integración con SRTM para DJ", "Consulta y reproceso de Declaraciones Juradas", "3", "Necesidad operativa"],
        ["RF-09", "Registro de predios rurales", "Predios rurales con arancel por región, grupo y calidad", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.3 Cartografía e Inspección de Predios", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-10", "Repositorio cartográfico", "Consulta y descarga de capas del Catastro Fiscal", "3", "Proyecto"],
        ["RF-11", "Geovisor", "Visualización y consulta de capas cartográficas", "3", "Proyecto"],
        ["RF-12", "Análisis de brechas", "Diferencias entre padrón y cobertura cartográfica", "3", "Necesidad operativa"],
        ["RF-13", "Asignación de carga e inspección de campo", "Distribución y seguimiento de inspecciones en terreno", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.4 Valores Arancelarios, Reportes, Asistencia y Sincronización", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["RF-14", "Inspección ocular y cálculo VATU", "Campañas, muestras y valor arancelario", "3", "Necesidad operativa"],
        ["RF-15", "Planos arancelarios", "Generación y descarga de planos por distrito y lámina", "3", "Necesidad operativa"],
        ["RF-16", "Ofertas inmobiliarias", "Registro de ofertas para valorización", "3", "Necesidad operativa"],
        ["RF-17", "Tableros de control", "Tablero nacional y cartográfico", "3", "Proyecto"],
        ["RF-18", "Asistencia técnica", "Manuales, tutoriales y marco normativo", "3", "Proyecto"],
        ["RF-19", "Sincronización DJ", "Consulta y reproceso de Declaraciones Juradas", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

# 8 CONCLUSIONES
doc.add_heading("8. Conclusiones", level=1)
for t in [
    "La Plataforma de Catastro Fiscal se organiza en módulos operativos que cubren la gestión de usuarios, predios, cartografía, inspección de predios, valores arancelarios, reportes, asistencia técnica y sincronización con el SRTM.",
    "El módulo de Gestión de Usuarios comprende cuatro procesos: Usuarios, Roles y Permisos, Monitoreo de usuarios e Historial de Servicios, que garantizan el control de acceso y la trazabilidad de la plataforma.",
    "El Gestor de Predios y el Gestor Cartográfico articulan el ciclo de registro, mantenimiento y visualización de la información predial y cartográfica.",
    "El módulo de Valores Arancelarios concentra las campañas de inspección ocular, el cálculo del valor arancelario y la generación de planos prediales, componentes esenciales para la fiscalización tributaria.",
    "Los requerimientos y especificaciones recogidos en este documento definen la línea base funcional de la plataforma para su desarrollo, validación y puesta en operación.",
]:
    p = doc.add_paragraph(t, style="List Number")
    for r in p.runs:
        r.font.size = Pt(10.5)

doc.add_paragraph()
add_para("— Fin del documento —", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

doc.save(OUT)
print("DOCX generado:", OUT)
print("Tamaño:", os.path.getsize(OUT), "bytes")
