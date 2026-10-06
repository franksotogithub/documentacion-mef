# -*- coding: utf-8 -*-
"""2026 docx SIN imagenes — tablas con formato de párrafos/subtítulos."""
import os
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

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
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p

# Patrón actividad: 1.1.1 Nombre / 6.1.12 Nombre
ACT_RE = re.compile(r"(\d+\.\d+\.\d+\s+[A-ZÁÉÍÓÚÑ][^.:]{0,80})")

def fill_cell_paragraphs(cell, blocks, font_size=9.5):
    """blocks: lista de (texto, bold, space_after) o strings."""
    # limpiar párrafos por defecto
    cell.text = ""
    first = True
    for item in blocks:
        if isinstance(item, str):
            text, bold, sa = item, False, 6
        else:
            text, bold, sa = item
        if first:
            p = cell.paragraphs[0]
            first = False
        else:
            p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        # si el bloque tiene código de actividad al inicio, ponerlo en negrita
        if bold:
            run = p.add_run(text)
            run.bold = True
            run.font.size = Pt(font_size)
        else:
            m = ACT_RE.match(text.strip())
            if m:
                code_and_title = m.group(1).strip()
                rest = text.strip()[m.end():].lstrip(": ").strip()
                run = p.add_run(code_and_title)
                run.bold = True
                run.font.size = Pt(font_size)
                if rest:
                    run2 = p.add_run(": " + rest if not rest.startswith(":") else " " + rest)
                    run2.font.size = Pt(font_size)
            else:
                run = p.add_run(text)
                run.font.size = Pt(font_size)

def split_activity_blocks(body_text):
    """Divide el cuerpo en párrafos por actividades (N.N.N) y bloques de proceso."""
    body = " ".join(body_text.split())
    # separar por códigos de actividad al inicio de oración
    parts = re.split(r"(?=(?:^|[\.\s])(\d+\.\d+\.\d+)\s+[A-Z])", body)
    # reconstruir
    chunks = []
    buf = ""
    i = 0
    tokens = re.split(r"(\d+\.\d+\.\d+\s+[A-ZÁÉÍÓÚÑ][^:]{0,90}:)", body)
    # tokens: [intro, act1, resto1, act2, resto2, ...]
    intro = tokens[0].strip()
    if intro:
        chunks.append(intro)
    j = 1
    while j < len(tokens):
        header = tokens[j].strip()
        resto = tokens[j+1].strip() if j+1 < len(tokens) else ""
        if resto:
            chunks.append(header + " " + resto)
        else:
            chunks.append(header)
        j += 2
    return chunks

def add_spec_table(title, body, bold_title_prefixes=None):
    """Tabla 2 filas: título + cuerpo con párrafos formateados."""
    table = doc.add_table(rows=2, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0 = table.rows[0].cells[0]
    c0.text = title
    for p in c0.paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.size = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(4)
    set_cell_shading(c0, "D6E3F0")
    c1 = table.rows[1].cells[0]
    blocks = split_activity_blocks(body)
    # formato: primera línea intro normal; bloques con actividad en negrita
    fill_list = []
    for b in blocks:
        fill_list.append((b, False, 8))
    fill_cell_paragraphs(c1, fill_list, font_size=9.5)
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
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
        set_cell_shading(cell, "1F4E79")
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(str(val))
            run.font.size = Pt(8.5)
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
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
    set_cell_shading(hist.rows[0].cells[j], "1F4E79")
row = ["2026", "01", "Elaboración del Análisis de Requerimiento TOBE de la Plataforma de Catastro Fiscal", "Proyecto Catastro Fiscal"]
for j, val in enumerate(row):
    hist.rows[1].cells[j].text = ""
    p = hist.rows[1].cells[j].paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    r = p.add_run(val)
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
    "   4.1 Modelo de Macroprocesos",
    "   4.2 S01 Gestión de Usuarios",
    "   4.3 S02 Gestor de Predios",
"   4.4 S03 Gestor Cartográfico",
    "   4.5 S04 Geovisor",
    "   4.6 S05 Inspección de Predios",
    "   4.7 S06 Valores Arancelarios",
    "   4.8 S07 Gestor de Reportes",
    "   4.9 S08 Asistencia Técnica",
    "   4.10 S09 Sincronización",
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

# 4 PROCESOS
doc.add_page_break()
doc.add_heading("4. Diagrama del Proceso del Negocio", level=1)
add_para("Según el análisis de requerimientos y la estructura de módulos de la aplicación, se ha diseñado el Diagrama de Macroprocesos de la Plataforma de Catastro Fiscal. El modelo se organiza en nueve (9) macroprocesos que corresponden a los grupos del menú principal. A continuación, se presenta una descripción de cada uno de ellos y de sus procesos.")

doc.add_heading("4.1 Modelo de Macroprocesos", level=2)
add_spec_table(
    "Especificación del diagrama: Plataforma Digital para la Gestión del Catastro Fiscal.",
    """El Modelo de Procesos de la Plataforma Digital para la Gestión del Catastro Fiscal comprende nueve (9) macroprocesos que se articulan para cumplir su finalidad. A continuación, se presenta una descripción de cada uno:

S01. Gestión de Usuarios: Este macroproceso se enfoca en la administración de los usuarios de la plataforma, permitiendo la creación, actualización y eliminación de usuarios, la asignación de roles y permisos según las actividades que cada perfil puede ejecutar, el monitoreo de la actividad de los usuarios y el análisis del historial de servicios y uso de las interfaces de la plataforma. Incluye el control de acceso por rol y ámbito geográfico, la trazabilidad de las acciones y la supervisión del uso de los servicios.

S02. Gestor de Predios: Este macroproceso proporciona una visión completa de los predios de un distrito. Permite la consulta de predios registrados con filtros avanzados y detalle de titularidad y Declaraciones Juradas; el registro de contribuyentes y predios georreferenciados sobre cartografía existente o imagen satelital; y la gestión de solicitudes de mantenimiento predial (acumulación, subdivisión, independización, reasignación de ubicación e inactivación), con soporte documental y seguimiento de estado.

S03. Gestor Cartográfico: Este macroproceso asegura el acceso y la actualización de la información cartográfica del Catastro Fiscal. Comprende el repositorio cartográfico, desde el cual se consulta y descarga la información geoespacial disponible, y la atención de solicitudes de mantenimiento de predios desde el entorno cartográfico, garantizando que la base geográfica refleje los cambios en la configuración territorial.

S04. Geovisor: Este macroproceso permite la visualización, consulta y análisis de la información cartográfica del Catastro Fiscal y de fuentes externas, mediante herramientas interactivas en línea: activación y desactivación de capas, búsqueda de direcciones y predios, medición, impresión de mapas y consulta espacial, mejorando la gestión de la información geoespacial.

S05. Inspección de Predios: Este macroproceso se centra en la verificación de predios en campo. Incluye el análisis de brechas entre el padrón predial y la cobertura cartográfica, la asignación de carga de trabajo a los operadores de campo, la gestión de resultados de las inspecciones y el seguimiento de la operación de campo, articulándose con el aplicativo móvil para la captura de datos en tiempo real.

S06. Valores Arancelarios: Este macroproceso gestiona de manera centralizada las campañas de valuación arancelaria. Comprende la inspección ocular (solicitudes, etapas, inducción, recorridos sobre plano, documentos, programación, muestras, cálculo del valor arancelario VATU, conciliación de aranceles y generación de planos arancelarios) y el registro de ofertas inmobiliarias para fines de valorización.

S07. Gestor de Reportes: Este macroproceso proporciona herramientas para la supervisión de la información catastral a través de tableros de control. Incluye el Tablero de Control Nacional, que presenta indicadores de cobertura a nivel país, y el Tablero de Control Cartográfico, que permite evaluar el estado de la información cartográfica por jurisdicción.

S08. Asistencia Técnica: Este macroproceso facilita el aprendizaje y manejo del sistema mediante la provisión de manuales de uso, tutoriales y marco normativo, mejorando la experiencia del usuario y resolviendo dudas de manera eficiente.

S09. Sincronización: Este macroproceso asegura la coherencia y actualización de la información predial entre el Sistema de Recaudación Tributaria Municipal (SRTM / NSRTM) y la Plataforma de Catastro Fiscal, mediante la consulta y el reproceso de Declaraciones Juradas."""
)

# S01
doc.add_heading("4.2 S01 Gestión de Usuarios", level=2)
add_para("El Macroproceso S01 comprende cuatro (4) Procesos. A continuación, se describe cada uno de ellos y sus actividades principales.")
add_spec_table(
    "Especificación del diagrama: S01 Gestión de Usuarios.",
    """El Macroproceso S01 comprende cuatro Procesos.

El Proceso 1.1 Usuarios, tiene como objetivo permitir crear, actualizar, buscar y eliminar usuarios de la plataforma, asignando roles y permisos a los módulos que podrá visualizar, a las herramientas disponibles y al ámbito geográfico en el que podrá operar.

El Proceso 1.2 Roles y Permisos, tiene como objetivo gestionar los roles y permisos de los usuarios dentro del sistema. Esto incluye la definición y asignación de roles basados en las funciones y responsabilidades de los usuarios, la configuración y gestión de permisos asociados a cada rol por módulo y acción, y la revisión y actualización periódica de roles y permisos.

El Proceso 1.3 Monitoreo de usuarios, tiene como objetivo supervisar y registrar la actividad de los usuarios dentro del sistema para garantizar la seguridad y el cumplimiento de las políticas. Esto incluye la captura y almacenamiento de acciones realizadas por los usuarios, la generación de informes de uso y la auditoría de accesos.

El Proceso 1.4 Historial de Servicios, tiene como objetivo analizar el consumo de los servicios y interfaces de la plataforma. Permite revisar operaciones ejecutadas, endpoints utilizados, errores presentados y usuarios involucrados, constituyendo una herramienta de soporte y control de la plataforma."""
)

doc.add_heading("P1.1 Usuarios", level=3)
add_spec_table(
    "Especificación del diagrama: P1.1 Usuarios.",
    """El Proceso P1.1 se inicia con la siguiente secuencia de actividades:

1.1.1 Agregar usuario: El administrador ingresa los datos necesarios del usuario, asigna el rol y los permisos adecuados, define el ámbito del distrito al que el usuario tendrá acceso y verifica la información antes de confirmar el registro.

1.1.2 Buscar y filtrar usuario: Permite buscar usuarios existentes utilizando distintos filtros, como nombre, rol o ámbito geográfico, facilitando la identificación rápida y precisa del usuario requerido.

1.1.3 Actualizar usuario: Permite modificar los datos registrados, generar una nueva contraseña y cambiar los roles o el ámbito asignados, asegurando que la información se mantenga actualizada y que los permisos sean gestionados de manera eficiente.

1.1.4 Eliminar usuario: Permite remover un usuario de manera segura, archivando o eliminando los datos asociados según las políticas establecidas y garantizando la integridad de la información."""
)

doc.add_heading("P1.2 Roles y Permisos", level=3)
add_spec_table(
    "Especificación del diagrama: P1.2 Roles y Permisos.",
    """El Proceso P1.2 se inicia con la siguiente secuencia de actividades:

1.2.1 Agregar un rol: Permite al administrador generar un nuevo rol según las actividades designadas en la plataforma. Esta actividad asegura que cada rol esté claramente definido y alineado con las responsabilidades específicas.

1.2.2 Asignar permisos: Se seleccionan los permisos de visualización, edición y actualización para los módulos de la Plataforma de Catastro Fiscal. Esta asignación garantiza que los usuarios tengan acceso adecuado a las funcionalidades necesarias para su rol.

1.2.3 Actualizar rol: Permite modificar la asignación de permisos a los roles existentes, añadiendo o retirando módulos según los requerimientos. Esto asegura que los roles se mantengan relevantes y adaptados a las necesidades cambiantes de la plataforma y de la organización.

1.2.4 Eliminar rol: Permite al administrador remover roles que ya no sean necesarios, manteniendo organizada la gestión y que solo los roles pertinentes estén activos en la plataforma."""
)

doc.add_heading("P1.3 Monitoreo de usuarios", level=3)
add_spec_table(
    "Especificación del diagrama: P1.3 Monitoreo de usuarios.",
    """El Proceso P1.3 se inicia con la siguiente secuencia de actividades:

1.3.1 Buscar usuarios: Permite al administrador localizar usuarios según la jurisdicción o distrito.

1.3.2 Listar usuarios por distrito: Una vez seleccionada la jurisdicción, se listan los usuarios creados para ese distrito, mostrando sus datos relevantes como nombre, rol y estado.

1.3.3 Seleccionar usuario: El administrador selecciona un usuario específico de la lista para ver más detalles.

1.3.4 Mostrar acciones del usuario: Se muestran las acciones realizadas por el usuario dentro de la plataforma, incluyendo fecha, hora y módulos en los que se ejecutaron, proporcionando una visión detallada de su actividad.

1.3.5 Generar reporte: El sistema permite exportar un reporte de las acciones del usuario para facilitar la auditoría y la supervisión."""
)

doc.add_heading("P1.4 Historial de Servicios", level=3)
add_spec_table(
    "Especificación del diagrama: P1.4 Historial de Servicios.",
    """El Proceso P1.4 se inicia con la siguiente secuencia de actividades:

1.4.1 Consultar resumen de servicios: Presenta un panorama del uso de las interfaces de la plataforma, incluyendo operaciones ejecutadas y su estado.

1.4.2 Revisar endpoints: Permite identificar los servicios más consumidos y aquellos con baja o nula utilización.

1.4.3 Analizar errores: Permite revisar las fallas registradas por servicio, con su fecha y usuario involucrado, para apoyar las acciones de soporte.

1.4.4 Exportar información: Finalmente, el usuario puede descargar el historial de servicios para su análisis o respaldo."""
)

# S02
doc.add_heading("4.3 S02 Gestor de Predios", level=2)
add_para("El Macroproceso S02 comprende tres (3) Procesos que permiten consultar, registrar y mantener la información predial del distrito.")
add_spec_table(
    "Especificación del diagrama: S02 Gestor de Predios.",
    """El Macroproceso S02 comprende tres Procesos.

El Proceso 2.1 Predios Registrados, tiene como finalidad permitir la consulta de todos los predios registrados en un distrito. Incluye funcionalidades de filtrado y búsqueda avanzada por propietario, CPU o ubicación, la visualización del detalle del predio con titularidad y Declaraciones Juradas, la generación de croquis de ubicación y la exportación de reportes.

El Proceso 2.2 Registro de Predios, está orientado a la gestión del registro de nuevos contribuyentes y predios, permitiendo su georreferenciación sobre cartografía existente o imagen satelital, la generación de códigos prediales y la vinculación con la información del Sistema de Recaudación Tributaria Municipal (SRTM).

El Proceso 2.3 Solicitud de Mantenimiento de Predios, tiene como finalidad facilitar el registro y seguimiento de las solicitudes de mantenimiento. Permite gestionar operaciones de acumulación, subdivisión, independización, reasignación de ubicación e inactivación de predios, con adjunto de documentos de sustento y control de estado de cada solicitud."""
)

doc.add_heading("P2.1 Predios Registrados", level=3)
add_spec_table(
    "Especificación del diagrama: P2.1 Predios Registrados.",
    """El Proceso P2.1 se inicia con la siguiente secuencia de actividades:

2.1.1 Ingresar al sistema: El usuario se autentica y accede al Gestor de Predios.

2.1.2 Consulta por contribuyente: El usuario busca los predios asociados a un contribuyente determinado (por nombre o DNI).

2.1.3 Consulta por predio: Se realiza una búsqueda directa por CPU u otro criterio catastral.

2.1.4 Visualización de detalle del predio: Se muestran ubicación, dimensiones, titularidad y Declaraciones Juradas del predio consultado.

2.1.5 Generación de croquis de ubicación del predio: Se obtiene un mapa visual de la ubicación del predio.

2.1.6 Generación de reportes: Se consolida la información de los predios consultados en formato de planilla para su descarga.

Nota: las actividades 2.1.4 y 2.1.5 son comunes a los dos caminos de consulta (por contribuyente o por predio)."""
)

doc.add_heading("P2.2 Registro de Predios", level=3)
add_spec_table(
    "Especificación del diagrama: P2.2 Registro de Predios.",
    """El Proceso P2.2 se inicia con la siguiente secuencia de actividades:

2.2.1 Ingresar al sistema: El usuario accede al módulo de registro de predios.

2.2.2 Búsqueda por contribuyente: El sistema verifica si el contribuyente ya se encuentra registrado en la base de datos.

Punto de decisión: si el contribuyente existe, se continúa con 2.2.3; si no existe, se registra el contribuyente antes de continuar.

2.2.3 Listado de predios por contribuyente: Se muestran los predios previamente registrados a nombre del contribuyente.

2.2.4 Registrar predio con contribuyente: Se asocia un nuevo predio al contribuyente encontrado.

2.2.5 Ubicación cartográfica: El usuario selecciona la posición del predio sobre la cartografía existente o la imagen satelital.

2.2.6 Generar DJ de ubicación: Se emite la Declaración Jurada de ubicación correspondiente, concluyendo el proceso."""
)

doc.add_heading("P2.3 Solicitud de Mantenimiento de Predios", level=3)
add_spec_table(
    "Especificación del diagrama: P2.3 Solicitud de Mantenimiento de Predios.",
    """El Proceso P2.3 se inicia con la siguiente secuencia de actividades:

2.3.1 Ingresar al sistema: El usuario accede al módulo de mantenimiento de predios.

2.3.2 Listado de solicitudes de mantenimiento: Se muestran las solicitudes existentes y se da paso a la creación de una nueva.

2.3.3 Generar solicitud de mantenimiento: El usuario ingresa los datos de la solicitud.

2.3.4 Búsqueda de predio por CPU: Se localiza el predio que se desea modificar mediante su código único.

2.3.5 Selección de tipo de mantenimiento: El usuario define el tipo de operación requerida (acumulación, subdivisión, independización, reasignación de ubicación o inactivación).

2.3.6 Inicio de la solicitud: Se completan los datos propios de la modificación.

2.3.7 Adjuntar documento de sustento: Se cargan los archivos justificatorios necesarios para respaldar la solicitud. La atención posterior genera los predios resultado y actualiza el estado del expediente."""
)

# S03 Gestor Cartográfico
doc.add_heading("4.4 S03 Gestor Cartográfico", level=2)
add_para("El Macroproceso S03 Gestor Cartográfico comprende los procesos de consulta y descarga de información cartográfica y de atención de mantenimiento desde el entorno cartográfico.")
add_spec_table(
    "Especificación del diagrama: S03 Gestor Cartográfico.",
    """El Macroproceso S03 comprende el Gestor Cartográfico, con dos Procesos.

El Proceso 3.1 Repositorio Cartográfico, proporciona un repositorio centralizado de información cartográfica con fines fiscales y administrativos. Facilita la consulta y descarga de datos cartográficos para los usuarios responsables del mantenimiento de la cartografía, asegurando el acceso eficiente a la información y optimizando la gestión de la cartografía municipal.

El Proceso 3.2 Atención de solicitud de mantenimiento de predios, permite atender solicitudes de mantenimiento predial desde el visor cartográfico, vinculando la operación territorial con la actualización de la base catastral."""
)

doc.add_heading("P3.1 Repositorio Cartográfico", level=3)
add_spec_table(
    "Especificación del diagrama: P3.1 Repositorio Cartográfico.",
    """El Proceso P3.1 se inicia con la siguiente secuencia de actividades:

3.1.1 Ingresar al sistema: El usuario navega hacia el módulo de Gestor Cartográfico, donde se habilita la opción del repositorio cartográfico.

3.1.2 Descarga de cartografía: El usuario puede descargar información cartográfica disponible para su jurisdicción.

3.1.3 Selección de capas espaciales: Se define qué capas serán incluidas en la descarga, permitiendo gestionar el paquete de datos de manera personalizada.

3.1.4 Selección de área de interés: El usuario delimita la zona específica que desea descargar del mapa.

3.1.5 Selección de formato de descarga: Se determina el tipo de archivo en el que se guardará la información cartográfica obtenida, concluyendo el proceso."""
)

doc.add_heading("P3.2 Atención de solicitud de mantenimiento (cartográfico)", level=3)
add_spec_table(
    "Especificación del diagrama: P3.2 Atención de solicitud de mantenimiento (cartográfico).",
    """El Proceso P3.2 se inicia con la siguiente secuencia de actividades:

3.2.1 Ingresar al sistema: El usuario accede al módulo de Gestor Cartográfico, donde se habilita la atención de solicitudes de mantenimiento de predios.

3.2.2 Consulta de solicitudes: Se listan las solicitudes pendientes de atención en el entorno cartográfico.

3.2.3 Selección de solicitud: El usuario elige la solicitud que desea atender y visualiza el predio o predios involucrados sobre la cartografía.

3.2.4 Ejecución de la operación cartográfica: Se aplican las modificaciones geométricas y de atributos que correspondan según el tipo de mantenimiento solicitado (acumulación, subdivisión, independización, reasignación o inactivación).

3.2.5 Confirmación y cierre: Se registra la atención de la solicitud y se actualiza el estado del expediente y de la información cartográfica."""
)

# S04 Geovisor — macroproceso independiente
doc.add_heading("4.5 S04 Geovisor", level=2)
add_para("El Macroproceso S04 Geovisor permite la visualización, consulta y análisis de la información cartográfica del Catastro Fiscal y de fuentes externas. Constituye un módulo independiente del Gestor Cartográfico, enfocado en la consulta geoespacial en línea.")
add_spec_table(
    "Especificación del diagrama: S04 Geovisor.",
    """El Macroproceso S04 comprende funciones clave para la visualización y consulta de información cartográfica:

4.1 Visualización de cartografía: Permite desplegar capas temáticas y fiscales sobre un visor geoespacial, ofreciendo una representación clara y dinámica del territorio.

4.2 Selección de capas espaciales: Integra controles que permiten activar o desactivar distintos conjuntos de datos según la necesidad del usuario.

4.3 Búsqueda de direcciones: Proporciona una forma ágil de localizar ubicaciones puntuales a partir de nombres de calles o direcciones domiciliarias.

4.4 Búsqueda de predios: Permite identificar predios específicos mediante criterios como el código catastral, brindando acceso a información fiscal y espacial de unidades prediales individuales.

4.5 Selección del mapa base: Ofrece distintas opciones cartográficas de fondo que contextualizan la información temática.

4.6 Visualización de leyenda: Proporciona la simbología correspondiente a las capas activas, facilitando la interpretación de los elementos representados sobre el visor."""
)

# S05
doc.add_heading("4.6 S05 Inspección de Predios", level=2)
add_para("El Macroproceso S05 comprende cuatro (4) Procesos orientados a la verificación de predios en campo y al seguimiento de su estado.")
add_spec_table(
    "Especificación del diagrama: S05 Inspección de Predios.",
    """El Macroproceso S05 comprende cuatro Procesos.

El Proceso 5.1 Análisis de brechas, tiene como objetivo identificar las diferencias entre el padrón predial y la cobertura cartográfica disponible, permitiendo detectar vacíos de información y priorizar acciones de verificación.

El Proceso 5.2 Asignación de carga, permite distribuir los predios o frentes de trabajo entre los operadores de campo, definiendo las jornadas y las jurisdicciones de intervención.

El Proceso 5.3 Gestión de resultados, permite administrar el avance y los resultados de las inspecciones, incluyendo el estado de los tickets y la consolidación de la información recolectada.

El Proceso 5.4 Operación de campo, permite el seguimiento de las actividades de inspección en terreno, articulándose con el aplicativo móvil para la captura y sincronización de datos en tiempo real."""
)

doc.add_heading("P5.1 Análisis de brechas", level=3)
add_spec_table(
    "Especificación del diagrama: P5.1 Análisis de brechas.",
    """El Proceso P5.1 se inicia con la siguiente secuencia de actividades:

5.1.1 Ingresar al sistema: El usuario accede al módulo de Inspección de Predios, donde se habilita el análisis de brechas.

5.1.2 Selección de jurisdicción: El usuario define el departamento, provincia o distrito sobre el cual desea evaluar la cobertura.

5.1.3 Visualización de indicadores: El sistema presenta las estadísticas de brecha entre el padrón predial y la cartografía disponible.

5.1.4 Exploración en el visor: El usuario puede filtrar y visualizar espacialmente las áreas con mayor déficit de información.

5.1.5 Generación de reporte: Permite descargar el análisis para su uso en la planificación de las inspecciones."""
)

doc.add_heading("P5.2 Asignación de carga", level=3)
add_spec_table(
    "Especificación del diagrama: P5.2 Asignación de carga.",
    """El Proceso P5.2 se inicia con la siguiente secuencia de actividades:

5.2.1 Ingresar al sistema: El usuario accede al módulo de asignación de carga.

5.2.2 Selección de operador: Se identifica el inspector o operador de campo al que se le asignará la carga de trabajo.

5.2.3 Definición de jurisdicción y período: Se establece el área geográfica y el rango de fechas de la jornada de inspección.

5.2.4 Asignación de predios o frentes: El sistema distribuye los elementos de trabajo entre los operadores según los criterios de carga definidos.

5.2.5 Confirmación de la asignación: Se registra la carga asignada y se habilita la descarga de la información en el aplicativo móvil."""
)

doc.add_heading("P5.3 Gestión de resultados", level=3)
add_spec_table(
    "Especificación del diagrama: P5.3 Gestión de resultados.",
    """El Proceso P5.3 se inicia con la siguiente secuencia de actividades:

5.3.1 Ingresar al sistema: El usuario accede a la gestión de resultados.

5.3.2 Listado de inspecciones: Se muestran las inspecciones con su estado actual (pendiente, en proceso, finalizada u observada).

5.3.3 Revisión de resultados: El supervisor examina la información recolectada en campo, incluyendo observaciones y evidencias.

5.3.4 Validación o devolución: Se aprueban los resultados o se devuelven a campo con observaciones.

5.3.5 Consolidación de información: Se actualiza el padrón y los reportes con los resultados aceptados."""
)

doc.add_heading("P5.4 Operación de campo", level=3)
add_spec_table(
    "Especificación del diagrama: P5.4 Operación de campo.",
    """El Proceso P5.4 se inicia con la siguiente secuencia de actividades:

5.4.1 Descarga de carga asignada: En el aplicativo móvil, el operador recibe los predios o frentes que le fueron asignados.

5.4.2 Ejecución de la inspección en terreno: El operador registra las características del predio, fotografías y observaciones, y sincroniza la información con el sistema central.

5.4.3 Reporte de novedades: Se documentan situaciones especiales detectadas en campo (predios inexistentes, diferencias con la cartografía, entre otras).

5.4.4 Cierre de jornada: Permite al operador finalizar su actividad del día y al sistema actualizar el estado de las inspecciones realizadas."""
)

# S06
doc.add_heading("4.7 S06 Valores Arancelarios", level=2)
add_para("El Macroproceso S06 comprende dos (2) Procesos: la inspección ocular, que gestiona el ciclo completo de las campañas de valuación arancelaria, y las ofertas inmobiliarias, que complementan la valorización con información de mercado.")
add_spec_table(
    "Especificación del diagrama: S06 Valores Arancelarios.",
    """El Macroproceso S06 comprende dos Procesos.

El Proceso 6.1 Inspección Ocular, gestiona de manera centralizada las solicitudes, documentos y estados del proceso de inspección ocular de valores arancelarios, garantizando trazabilidad y control en cada etapa. Comprende la creación de campañas arancelarias; el registro de solicitudes de inspección por distrito; la gestión de etapas; la inducción; el registro de recorridos sobre plano; la gestión de documentos; la programación de inspecciones; la captura de muestras; el trabajo de gabinete con cálculo VATU; la conciliación de aranceles; y la generación de planos arancelarios.

El Proceso 6.2 Ofertas Inmobiliarias, permite registrar y consultar ofertas de compra-venta de predios, constituyendo un insumo adicional para los procesos de valorización."""
)

doc.add_heading("P6.1 Inspección Ocular — Ciclo de la campaña arancelaria", level=3)
add_spec_table(
    "Especificación del diagrama: P6.1 Inspección Ocular.",
    """El Proceso P6.1 se inicia con la siguiente secuencia de actividades:

6.1.1 Crear campaña arancelaria: Se define el año, la norma aplicable y el año de valores de ordenamiento territorial (VOH) que regirán las solicitudes y muestras de la campaña.

6.1.2 Alta de solicitud de inspección: Se registra una solicitud por distrito dentro de la campaña, validando que solo exista una solicitud activa por campaña y distrito.

6.1.3 Gestión de etapas: Se controla el avance de la solicitud a través de sus etapas: registrado, en inducción, en espera de documentos, documento recibido, en programación, programado, en inspección ocular, trabajo de gabinete, informe final, aprobado o suspendido.

6.1.4 Inducción: Se programan las sesiones de inducción, se registran los participantes y se emiten los actas correspondientes.

6.1.5 Registro de recorridos: Se definen sobre el plano los recorridos de inspección, identificando cuadrante, lámina y los aranceles de los frentes de manzana que serán verificados.

6.1.6 Gestión de documentos: Se cargan los archivos de respaldo de la solicitud y se controla su hoja de ruta y los plazos de espera.

6.1.7 Programación de inspección: Se asignan fechas, inspectores y recursos para la ejecución de las inspecciones en campo.

6.1.8 Inspección ocular y captura de muestras: Los inspectores registran las muestras con factores de cálculo, fotografías y características del predio, vinculándolas al recorrido correspondiente.

6.1.9 Trabajo de gabinete: Se ejecuta el cálculo del valor arancelario aplicando la norma y los catálogos vigentes (VOH, estratos, zonificación, equipamiento, entre otros factores), y se aprueban los resultados individual o masivamente.

6.1.10 Conciliación de aranceles: Se comparan los aranceles de la cartografía con las muestras de campo, aplicando acciones de conciliación (coincidencia exacta, fusión, dibujo a mano, entre otras).

6.1.11 Generación de planos arancelarios: Se solicita la generación del plano del distrito, se procesan las etiquetas de valor sobre los frentes y se exportan las láminas en PDF para su descarga por el usuario.

6.1.12 Aprobación y cierre: Se consolidan los resultados de la campaña y se cierra la solicitud cuando se han completado todas las etapas requeridas."""
)

doc.add_heading("P6.2 Ofertas Inmobiliarias", level=3)
add_spec_table(
    "Especificación del diagrama: P6.2 Ofertas Inmobiliarias.",
    """El Proceso P6.2 se inicia con la siguiente secuencia de actividades:

6.2.1 Ingresar al sistema: El usuario accede al módulo de ofertas inmobiliarias.

6.2.2 Registro de oferta: Se capturan los datos de la oferta de compra-venta: ubicación, superficie, precio ofertado y caracterización del predio.

6.2.3 Consulta de ofertas: El usuario puede filtrar las ofertas por distrito, período u otros criterios para su análisis.

6.2.4 Uso en valorización: La información registrada alimenta los procesos de valorización y de fiscalización de la plataforma."""
)

# S07
doc.add_heading("4.8 S07 Gestor de Reportes", level=2)
add_spec_table(
    "Especificación del diagrama: S07 Gestor de Reportes.",
    """El Macroproceso S07 comprende el conjunto de actividades destinadas a la generación y análisis de reportes estratégicos a través de tableros de control.

El Proceso 7.1 Tablero de Control Nacional, proporciona una herramienta integral para gestionar y supervisar la información catastral a nivel país. Muestra el listado de municipalidades con Catastro Fiscal, incluyendo la cantidad de lotes y predios por distrito, y permite diagnosticar el estado y avance de la cobertura mediante datos agregados a escala nacional.

El Proceso 7.2 Tablero de Control Cartográfico, proporciona a los usuarios un resumen detallado sobre la cartografía de un distrito. Incluye información sobre la cantidad de manzanas, sectores, lotes, predios y brechas cartográficas existentes."""
)

doc.add_heading("P7.1 Tablero de Control Nacional", level=3)
add_spec_table(
    "Especificación del diagrama: P7.1 Tablero de Control Nacional.",
    """El Proceso P7.1 se inicia con la siguiente secuencia de actividades:

7.1.1 Ingresar al sistema: El usuario navega hacia el módulo de Gestor de Reportes, donde se habilita el Tablero de Control Nacional. Al ingresar, el sistema despliega visualizaciones clave: distritos a nivel nacional, cantidad de manzanas con cartografía mosaico y cantidad de lotes con cartografía mosaico.

7.1.2 Selección de categoría mosaico: Ofrece filtros y clasificaciones relacionados con la existencia o ausencia de cartografía mosaico.

7.1.3 Selección de categoría cartográfica: Permite explorar los datos según el tipo de cartografía fiscal o acondicionada.

7.1.4 Exportación de indicadores: El usuario puede descargar los indicadores para su uso en reportes de gestión."""
)

doc.add_heading("P7.2 Tablero de Control Cartográfico", level=3)
add_spec_table(
    "Especificación del diagrama: P7.2 Tablero de Control Cartográfico.",
    """El Proceso P7.2 se inicia con la siguiente secuencia de actividades:

7.2.1 Ingresar al sistema: El usuario accede al Tablero de Control Cartográfico.

7.2.2 Selección de jurisdicción: El usuario define el distrito sobre el cual desea evaluar la información cartográfica.

7.2.3 Visualización de indicadores: El tablero presenta la cantidad de manzanas, sectores, lotes y predios del distrito, junto con las brechas cartográficas detectadas.

7.2.4 Exploración espacial: El usuario puede visualizar los resultados sobre el mapa y filtrar las áreas de interés.

7.2.5 Generación de reporte: Permite descargar el resumen cartográfico del distrito para su análisis y seguimiento."""
)

# S08
doc.add_heading("4.9 S08 Asistencia Técnica", level=2)
add_spec_table(
    "Especificación del diagrama: S08 Asistencia Técnica.",
    """El Macroproceso S08 comprende tres Procesos.

El Proceso 8.1 Manuales, tiene como objetivo contar con un repositorio de manuales de uso de la plataforma en formato PDF, de libre disponibilidad para los usuarios, organizados por tema y módulo.

El Proceso 8.2 Tutoriales, tiene como objetivo contar con material de tutorial y guías de uso que faciliten el aprendizaje de los procesos de la plataforma.

El Proceso 8.3 Marco Normativo, tiene como objetivo centralizar los documentos legales y normativos que respaldan los procesos de la Plataforma de Catastro Fiscal."""
)

doc.add_heading("P8.1 Manuales", level=3)
add_spec_table(
    "Especificación del diagrama: P8.1 Manuales.",
    """El Proceso P8.1 se inicia con la siguiente secuencia de actividades:

8.1.1 Ingresar al sistema: El usuario accede al módulo de Asistencia Técnica, donde se habilita el gestor de manuales.

8.1.2 Selección de categoría: El usuario elige el tema o módulo al que pertenece el manual que necesita consultar.

8.1.3 Visualización y descarga: El manual se muestra en línea o se descarga en formato PDF para su consulta posterior."""
)

doc.add_heading("P8.2 Tutoriales", level=3)
add_spec_table(
    "Especificación del diagrama: P8.2 Tutoriales.",
    """El Proceso P8.2 se inicia con la siguiente secuencia de actividades:

8.2.1 Ingresar al sistema: El usuario accede al gestor de tutoriales.

8.2.2 Selección de tema: El usuario identifica el proceso que desea aprender.

8.2.3 Consulta del tutorial: Se presenta el material de tutorial correspondiente para su uso como guía de las actividades de la plataforma."""
)

doc.add_heading("P8.3 Marco Normativo", level=3)
add_spec_table(
    "Especificación del diagrama: P8.3 Marco Normativo.",
    """El Proceso P8.3 se inicia con la siguiente secuencia de actividades:

8.3.1 Ingresar al sistema: El usuario accede al repositorio de marco normativo.

8.3.2 Selección de documento: El usuario identifica la norma o resolución que necesita consultar.

8.3.3 Consulta y descarga: El documento se muestra o se descarga para su conocimiento y aplicación en los procesos de la plataforma."""
)

# S09
doc.add_heading("4.10 S09 Sincronización", level=2)
add_spec_table(
    "Especificación del diagrama: S09 Sincronización.",
    """El Macroproceso S09 comprende la consulta y el reproceso de Declaraciones Juradas (DJ) enlazadas con el Sistema de Recaudación Tributaria Municipal (SRTM / NSRTM).

El Proceso 9.1 Consulta de DJ, permite listar las Declaraciones Juradas asociadas a predios y contribuyentes, con filtros por jurisdicción y criterios catastrales.

El Proceso 9.2 Reproceso de DJ, permite solicitar el reproceso de Declaraciones Juradas de forma individual o masiva, garantizando la coherencia de la información predial entre el SRTM y la Plataforma de Catastro Fiscal."""
)

doc.add_heading("P9.1 Consulta de DJ", level=3)
add_spec_table(
    "Especificación del diagrama: P9.1 Consulta de DJ.",
    """El Proceso P9.1 se inicia con la siguiente secuencia de actividades:

9.1.1 Ingresar al sistema: El usuario accede al módulo de Sincronización.

9.1.2 Selección de criterios de búsqueda: El usuario define los filtros de consulta (jurisdicción, contribuyente u otros criterios catastrales).

9.1.3 Listado de Declaraciones Juradas: El sistema presenta las DJ que cumplen con los criterios seleccionados, mostrando su estado y su vinculación con los predios correspondientes."""
)

doc.add_heading("P9.2 Reproceso de DJ", level=3)
add_spec_table(
    "Especificación del diagrama: P9.2 Reproceso de DJ.",
    """El Proceso P9.2 se inicia con la siguiente secuencia de actividades:

9.2.1 Ingresar al sistema: El usuario accede a la opción de reproceso.

9.2.2 Selección de DJ a reprocesar: El usuario identifica la declaración individual o el conjunto de declaraciones que requieren actualización.

9.2.3 Ejecución del reproceso: El sistema envía la solicitud al SRTM / NSRTM y espera la respuesta de actualización.

9.2.4 Verificación de resultados: Se confirma que la información haya sido actualizada correctamente en la plataforma."""
)

# 5
doc.add_page_break()
doc.add_heading("5. Arquitectura Técnica", level=1)
add_para("La Plataforma de Catastro Fiscal se implementa como un sistema distribuido compuesto por una capa de servicios (API), una aplicación web de usuario y servicios especializados de procesamiento de información cartográfica y arancelaria. La capa de servicios centraliza el acceso a la información predial, cartográfica y arancelaria. La capa de presentación permite a los usuarios ejecutar los módulos del menú según sus permisos. Los servicios de procesamiento (cálculo arancelario y generación de planos) operan de forma asíncrona, publicando resultados en la base de datos y en el servidor de archivos.")

# 6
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
        ["RF-06", "Predios Registrados", "Permite buscar y visualizar predios por propietario, CPU o ubicación", "Listado, filtros, detalle con titularidad y DJs, croquis y reportes", "Alta"],
        ["RF-07", "Registro de Predios", "Permite registrar contribuyentes y predios georreferenciados", "Alta de contribuyente y predio sobre cartografía o imagen satelital", "Alta"],
        ["RF-08", "Solicitud de Mantenimiento de Predios", "Permite solicitar y atender operaciones sobre predios", "Acumular, subdividir, independizar, reasignar ubicación e inactivar", "Alta"],
        ["RF-09", "Consulta de Declaraciones Juradas", "Permite consultar y reprocesar DJs asociadas a predios", "Interfaz de consulta y reproceso hacia el SRTM", "Alta"],
        ["RF-10", "Registro de predios rurales", "Permite registrar predios rurales con valor arancelario según región, grupo de tierra y calidad", "Formulario rural y consulta de aranceles rurales", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.3 S03 Gestor Cartográfico", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-11", "Repositorio Cartográfico", "Permite consultar y descargar la información cartográfica disponible", "Descarga de capas por jurisdicción, selección de capas y formato", "Alta"],
        ["RF-12", "Atención de solicitud de mantenimiento (cartográfico)", "Permite atender solicitudes de mantenimiento desde el visor cartográfico", "Atención de mantenimiento predial en el entorno cartográfico", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.4 S04 Geovisor", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-13", "Geovisor", "Permite visualizar las capas cartográficas del Catastro Fiscal y fuentes externas", "Visor con consulta espacial, búsqueda, medición e impresión", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.5 S05 Inspección de Predios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-14", "Análisis de brechas", "Permite identificar diferencias entre el padrón predial y la cobertura cartográfica", "Indicadores y reportes de brechas por jurisdicción", "Alta"],
        ["RF-15", "Asignación de carga", "Permite distribuir predios entre los operadores de campo", "Asignación y seguimiento de carga de trabajo", "Alta"],
        ["RF-16", "Gestión de Resultados", "Permite administrar el avance y los resultados de las inspecciones", "Tablero de resultados, validación y consolidación", "Alta"],
        ["RF-17", "Operación de campo", "Permite el seguimiento de las actividades de inspección en terreno", "Descarga de carga, captura móvil y cierre de jornada", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.6 S06 Valores Arancelarios", level=2)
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

doc.add_heading("6.7 S07 Gestor de Reportes", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-24", "Tablero de Control Nacional", "Permite visualizar los principales indicadores del catastro fiscal", "Tablero con indicadores nacionales y exportación", "Alta"],
        ["RF-25", "Tablero de Control Cartográfico", "Permite evaluar la cobertura y el estado de la información cartográfica", "Tablero cartográfico por jurisdicción", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.8 S08 Asistencia Técnica", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-26", "Manuales", "Permite consultar y descargar los manuales de la plataforma", "Repositorio de manuales por tema", "Media"],
        ["RF-27", "Tutoriales", "Permite acceder a material de tutorial y guías de uso", "Repositorio de tutoriales", "Media"],
        ["RF-28", "Marco Normativo", "Permite consultar los documentos legales y normativos aplicables", "Repositorio normativo", "Media"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

doc.add_heading("6.9 S09 Sincronización", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-29", "Consulta de DJ (SRTM)", "Permite listar Declaraciones Juradas enlazadas con el SRTM", "Listado y filtros de DJ", "Alta"],
        ["RF-30", "Reproceso de DJ", "Permite reprocesar DJ de forma individual o masiva", "Reprocesos hacia el SRTM/NSRTM", "Alta"],
    ],
    [0.8, 1.5, 2.0, 1.8, 0.7],
)

# 7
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
        ["RF-05", "Consulta de predios registrados", "Búsqueda y detalle de predios con titularidad y DJs", "3", "Proyecto"],
        ["RF-06", "Registro de contribuyentes y predios", "Alta georreferenciada de titulares y predios", "3", "Proyecto"],
        ["RF-07", "Mantenimiento de predios", "Acumular, subdividir, independizar, reasignar e inactivar", "3", "Necesidad operativa"],
        ["RF-08", "Integración con SRTM para DJ", "Consulta y reproceso de Declaraciones Juradas", "3", "Necesidad operativa"],
        ["RF-09", "Registro de predios rurales", "Predios rurales con arancel por región, grupo y calidad", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.3 Cartografía, Geovisor e Inspección de Predios", level=2)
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

# 8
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
imgs=sum(1 for rel in doc.part.rels.values() if 'image' in rel.reltype)
print("imagenes:", imgs)
print("tablas:", len(doc.tables))
# verificar formato de una tabla de proceso
for t in doc.tables:
    if len(t.rows)==2 and 'P1.1 Usuarios' in t.rows[0].cells[0].text:
        cell=t.rows[1].cells[0]
        print("P1.1 parrafos:", len(cell.paragraphs))
        for i,p in enumerate(cell.paragraphs):
            bold=any(r.bold for r in p.runs)
            print(f"  p{i} bold={bold} | {p.text[:80]}")
