# -*- coding: utf-8 -*-
"""
Genera: ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx
Estilo alineado al documento 2025 (portada, historial, TOC, diagramas,
especificaciones de proceso, requerimientos funcionales, especificaciones
funcionales, conclusiones).
Basado en revision real de catastro_back y catastro_front.
"""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

GRAF = r"D:\proyectos\catastro_back\docs\graficos_2026"
OUT = r"D:\proyectos\catastro_back\docs\ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx"

doc = Document()

# --- Page setup ---
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# --- Styles ---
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
    if i == 1:
        hs.font.size = Pt(16)
    elif i == 2:
        hs.font.size = Pt(13)
    else:
        hs.font.size = Pt(11)


def set_cell_shading(cell, hex_color):
    tc = cell._tePr if hasattr(cell, "_tePr") else cell._tc
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def add_para(text, style_name="Normal", bold=False, size=None, align=None, space_after=None):
    p = doc.add_paragraph(style=style_name)
    run = p.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    if align:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def add_image(path, width=6.0):
    if not os.path.exists(path):
        add_para(f"[Imagen no encontrada: {path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))


def add_spec_table(title, body):
    """Tabla 2 filas: título + especificación (patrón 2025)."""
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
        set_cell_shading(cell, "1F4E79")
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.color.rgb = RGBColor(255, 255, 255)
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


# ===========================================================================
# PORTADA
# ===========================================================================
for _ in range(6):
    doc.add_paragraph()
add_para("ANÁLISIS DE REQUERIMIENTO – TOBE", bold=True, size=22,
         align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Plataforma de Catastro Fiscal", bold=True, size=18,
         align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_paragraph()
add_para("Actualización 2026", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Ministerio de Economía y Finanzas — DPDF", size=12,
         align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("Revisión técnica de los proyectos catastro_back y catastro_front",
         size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
for _ in range(4):
    doc.add_paragraph()
add_para("Junio – Octubre 2026", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ===========================================================================
# HISTORIAL DE REVISIÓN
# ===========================================================================
add_para("HISTORIAL DE REVISIÓN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
hist = doc.add_table(rows=3, cols=4)
hist.style = "Table Grid"
headers = ["Fecha", "Versión", "Descripción", "Autor"]
data = [
    ["30/06/2022", "01", "Elaboración Inicial (TOBE)", "Kadir Huamani Posso"],
    ["06/10/2026", "02", "Actualización 2026: revisión de proyectos catastro_back y catastro_front; incorporación de macroprocesos de campañas arancelarias, arancel VATU, planos arancelarios e integraciones", "Revisión técnica Catastro Fiscal"],
]
for j, h in enumerate(headers):
    hist.rows[0].cells[j].text = h
    for p in hist.rows[0].cells[j].paragraphs:
        for r in p.runs:
            r.bold = True
            r.font.size = Pt(10)
    set_cell_shading(hist.rows[0].cells[j], "1F4E79")
    for p in hist.rows[0].cells[j].paragraphs:
        for r in p.runs:
            r.font.color.rgb = RGBColor(255, 255, 255)
for i, row in enumerate(data):
    for j, val in enumerate(row):
        hist.rows[i + 1].cells[j].text = val
        for p in hist.rows[i + 1].cells[j].paragraphs:
            for r in p.runs:
                r.font.size = Pt(9)
doc.add_page_break()

# ===========================================================================
# TABLA DE CONTENIDO (texto, como el 2025)
# ===========================================================================
add_para("Tabla de contenido", bold=True, size=14)
toc_items = [
    "1. Antecedentes",
    "2. Objetivo General",
    "   2.1 Generales",
    "   2.2 Específicos",
    "3. Alcance y limitaciones",
    "4. Diagrama del Proceso del Negocio",
    "   4.1 Diagrama de Macroprocesos 2026",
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
]
for item in toc_items:
    add_para(item, size=10.5, space_after=2)
doc.add_page_break()

# ===========================================================================
# 1. ANTECEDENTES
# ===========================================================================
doc.add_heading("1. Antecedentes", level=1)
add_para(
    "A partir del levantamiento y análisis de la información realizado en 2022, se determinó la necesidad "
    "de identificar todos los requerimientos funcionales para la creación de la Plataforma Digital para la "
    "Gestión del Catastro Fiscal y su integración con el Sistema de Recaudación Tributaria Municipal (SRTM). "
    "El análisis TOBE de 2022 describió los macroprocesos de seguridad, predios, cartografía, reportes, "
    "asistencia técnica y valorización."
)
add_para(
    "En el marco del Servicio de Registro de Predios en la Plataforma de Catastro Fiscal (orden de servicio "
    "N° 0000153-2026, DPDF), se implementaron los módulos de registro de predios urbano/rural, gestor "
    "cartográfico, campañas arancelarias, cálculo de valores de arancel (VATU), planos arancelarios y "
    "sincronización de Declaraciones Juradas con el SRTM/NSRTM."
)
add_para(
    "La presente actualización (2026) se elaboró a partir de la revisión técnica directa de los repositorios "
    "catastro_back (API Django) y catastro_front (aplicación Angular 17), contrastando el estado real de "
    "código, modelos, endpoints y flujos con el documento TOBE 2022. No se incorporaron funcionalidades "
    "que no estén implementadas o documentadas en dichos proyectos."
)
add_para("Fuentes de revisión:", bold=True)
for t in [
    "catastro_back — Django 3.2 / Python 3.9, apps under catastro_fiscal/apps/ (24 apps), API /api/v1/",
    "catastro_front — Angular 17.3 + Fuse, módulos under src/app/modules/admin/",
    "planos-arancelarios — worker GIS (MSSQL + ArcGIS) que consume PLANO_JOB",
    "Informes de entregables 2026 y AGENTS.md de ambos repositorios",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# ===========================================================================
# 2. OBJETIVO GENERAL
# ===========================================================================
doc.add_heading("2. Objetivo General", level=1)
doc.add_heading("2.1 Generales", level=2)
add_para(
    "El objetivo general es contar con un documento actualizado (2026) que recopile los requerimientos y "
    "necesidades de la Plataforma Digital para la Gestión del Catastro Fiscal y su integración con el "
    "Sistema de Recaudación Tributaria Municipal (SRTM), reflejando el estado funcional implementado en "
    "los proyectos catastro_back y catastro_front, e identificando los macroprocesos, procesos y "
    "requerimientos funcionales vigentes."
)
doc.add_heading("2.2 Específicos", level=2)
for t in [
    "Documentar el estado actual de la plataforma a partir de la revisión de código de catastro_back y catastro_front.",
    "Actualizar el modelo de macroprocesos incorporando campañas arancelarias, inspección ocular, cálculo VATU y planos arancelarios.",
    "Describir los flujos de integración con SRTM/NSRTM, ArcGIS FeatureServer, SDE y file server SMB.",
    "Registrar los requerimientos funcionales y especificaciones por dominio, alineados a la funcionalidad existente.",
    "Servir como línea base para desarrollos futuros, pruebas de aceptación y transferencia de conocimiento.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# ===========================================================================
# 3. ALCANCE Y LIMITACIONES
# ===========================================================================
doc.add_heading("3. Alcance y limitaciones", level=1)
add_para(
    "El presente informe tiene como alcance el análisis funcional TOBE de la Plataforma de Catastro Fiscal "
    "2026, basado en la revisión de los proyectos de software catastro_back y catastro_front. Se describen "
    "los macroprocesos, procesos, flujos de datos e interfaces relevantes, así como los requerimientos "
    "funcionales identificados en el código y en la documentación técnica existente."
)
add_para("Limitaciones:", bold=True)
for t in [
    "Los diagramas son representaciones funcionales generadas a partir del análisis de código; no reemplazan los diagramas BPMN oficiales de la entidad.",
    "No se incluyen credenciales, contraseñas ni datos sensibles de producción.",
    "Algunos módulos legacy (inspección predial con mocks en localStorage, apps de ejemplo) se documentan como existentes pero con alcance parcial.",
    "El módulo de planos arancelarios depende de un worker externo (planos-arancelarios) con licencia ArcGIS; su despacho en el worker de tipoExport=1 presenta riesgos operativos conocidos.",
    "Contadores de endpoints del gráfico de cobertura son órdenes de magnitud de la revisión, no un inventario exhaustivo certificado.",
]:
    p = doc.add_paragraph(t, style="List Bullet")
    for r in p.runs:
        r.font.size = Pt(10.5)

# ===========================================================================
# 4. DIAGRAMA DEL PROCESO DEL NEGOCIO
# ===========================================================================
doc.add_page_break()
doc.add_heading("4. Diagrama del Proceso del Negocio", level=1)
add_para(
    "Según el análisis de requerimientos 2026 y la revisión de los proyectos, el Modelo de Procesos de la "
    "Plataforma de Catastro Fiscal comprende diez (10) macroprocesos. Los seis macroprocesos originales "
    "del análisis 2022 se mantienen (con actualización de alcance) y se incorporan cuatro dominios "
    "operativos implementados durante 2025–2026."
)

# --- 4.1 Macroprocesos ---
doc.add_heading("4.1 Diagrama de Macroprocesos 2026", level=2)
add_image(os.path.join(GRAF, "01_macroprocesos.png"), width=6.3)
add_spec_table(
    "Especificación del diagrama: Plataforma Digital para la Gestión del Catastro Fiscal (2026).",
    "El Modelo de Procesos comprende diez macroprocesos: S01 Usuarios y Seguridad (JWT, RBAC, monitoreo); "
    "S02 Predios (registro urbano/rural, consulta, cargas masivas, DJ); S03 Cartografía (geovisor, capas GIS, "
    "metadatos); S04 Campañas Arancelarias e Inspección (solicitudes, etapas, inducción, recorridos, documentos); "
    "S05 Arancel VATU (muestras, motor de cálculo, aprobación); S06 Planos Arancelarios (etiquetado SDE y exportación "
    "PDF); S07 Integraciones (SRTM/NSRTM, ArcGIS, CF_PREDIO, Laserfiche, SMB); S08 Reportes y Tableros; "
    "S09 Asistencia Técnica; S10 Valorización y Rentas Municipales. La plataforma se implementa como API "
    "REST (catastro_back) consumida por una aplicación web Angular (catastro_front), con workers externos "
    "para tareas GIS y cálculo arancelario."
)

# --- S01 ---
doc.add_heading("4.2 S01 Gestión de Usuarios y Seguridad", level=2)
add_para(
    "El Macroproceso S01 comprende el mantenimiento de usuarios, roles y permisos, y el monitoreo de "
    "actividades. La autenticación es JWT (expiración 16 horas, refresh 7 días) con captcha en login. "
    "El RBAC se modela con Role / Permission / PermissionNavigation. El scope geográfico del usuario "
    "(place_scope) restringe la consulta por ubigeo. El historial de login y de acciones alimenta los "
    "tableros de monitoreo del módulo security del frontend."
)
add_spec_table(
    "Especificación del diagrama: S01 Gestión de Usuarios y Seguridad.",
    "Procesos: P1.1 Mantenimiento de Usuarios (CRUD, roles, ámbito); P1.2 Mantenimiento de Roles y Permisos; "
    "P1.3 Monitoreo de Usuarios (login history, registros históricos, monitoreo de APIs). Frontend: módulo "
    "security de catastro_front con users, roles, menu, permissions, user-monitoring y api-monitoring. "
    "Endpoints: /api/v1/auth/sign-in/, /api/v1/users/, /api/v1/users/role/, /api/v1/monitoreo-apis/."
)

# --- S02 ---
doc.add_heading("4.3 S02 Gestión de Predios", level=2)
add_image(os.path.join(GRAF, "02_s02_predios.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S02 Gestión de Predios.",
    "Procesos: P2.1 Consulta de Predios (listado, detalle, propietarios, DJs); P2.2 Registro de Predios "
    "(contribuyente + predio georreferenciado, urbano y rural); P2.3 Carga Masiva (Excel, workers Dramatiq, "
    "historial de cargas); P2.4 Gestor Cartográfico (reasignar, acumular, subdividir, inactivar, independizar); "
    "P2.5 DJ / SRTM (consultas y reprocesos de Declaraciones Juradas); P2.6 Aranceles Base (ArancelHistórico, "
    "ValorArancel). Tablas: PREDIO, PROPIETARIO, PREDIO_PROPIETARIO, PREDIO_NIVEL_CONSTRUCCION, "
    "SOLICITUD (mantenimiento), RESULTADO, HISTORIAL_CARGA. Sincronización periódica desde CF_PREDIO (SDE) "
    "a PREDIO en horarios 06:00, 12:00 y 20:00."
)
add_image(os.path.join(GRAF, "09_etapas_solicitud.png"), width=6.0)

# --- S03 ---
doc.add_heading("4.4 S03 Gestión Cartográfica", level=2)
add_para(
    "El Macroproceso S03 administra la información cartográfica de la plataforma: visualización en el "
    "geovisor, carga y actualización de capas, gestión de metadatos y servicios interoperables. El frontend "
    "expone el módulo mapping con rutas basic, geovisor, management-upload, metadata, repository y "
    "land-maintenance, integrados a ArcGIS (FeatureServer CARTO_FISCAL y portales IIS/iframe)."
)
add_spec_table(
    "Especificación del diagrama: S03 Gestión Cartográfica.",
    "Procesos: P3.1 Gestión y carga de cartografía base (shapefile → geodatabase); P3.2 Mantenimiento de "
    "base de datos cartográfica (predios sobre cartografía); P3.3 Gestión de Metadatos (catálogos GIS); "
    "P3.4 Geovisor (consulta, medición, impresión, descarga SHP); P3.5 Servicios interoperables "
    "(FeatureServer y endpoints de capas). Backend: app gis y servicios ArcGIS; Frontend: módulo mapping."
)

# --- S04 ---
doc.add_heading("4.5 S04 Campañas Arancelarias e Inspección", level=2)
add_image(os.path.join(GRAF, "03_s04_campanas_inspeccion.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S04 Campañas Arancelarias e Inspección Ocular.",
    "Procesos: P4.1 Alta de Solicitud (una solicitud activa por campaña y ubigeo); P4.2 Gestión de Etapas "
    "(1 Registrado → 11 Suspendido); P4.3 Inducción (programación, participantes, actas); P4.4 Recorridos "
    "GIS (cuadrante, lámina, aranceles base y de homogeneidad); P4.5 Documentos (carga SMB, hoja de ruta, "
    "espera de documentos); P4.6 Programación de inspección e inspectores; P4.7 Inspección ocular (app móvil "
    "y muestras); P4.8 Trabajo de gabinete (cálculo y aprobación); P4.9 Conciliación de aranceles GIS ↔ muestras. "
    "Campaña fija norma (NormaVersion) y año VOH aplicable. Frontend: módulo tariff-values / ocular-inspection."
)

# --- S05 ---
doc.add_heading("4.6 S05 Cálculo de Valores Arancelarios (VATU)", level=2)
add_image(os.path.join(GRAF, "04_s05_vatu.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S05 Cálculo de Valores Arancelarios (VATU).",
    "Procesos: entrada de muestras con evidencia fotográfica y factores (K, OF, zonificación, estrato); "
    "motor de cálculo por estrategias versionadas (Z, K, ESE, VOH, CD, HU, FM) cargadas según NormaConfiguracion; "
    "persistencia en MUESTRA_RESULTADO_CALCULO con componentes voh, k, z, ese, cd, hu, fm, w1, w2, wmi, oi y vatu; "
    "cola de jobs MUESTRA_JOB consumida por el comando run_tariff_jobs; aprobación individual o masiva; "
    "exportación Excel; formularios públicos de equipamiento con token. Catálogos MVAU_* en la BD."
)

# --- S06 ---
doc.add_heading("4.7 S06 Planos Arancelarios", level=2)
add_image(os.path.join(GRAF, "05_s06_planos.png"), width=6.0)
add_image(os.path.join(GRAF, "08_ciclo_solicitud_plano.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S06 Planos Arancelarios.",
    "Ciclo: (1) el front o la solicitud encolan un job en PLANO_JOB (ubigeo, tipoExport 1|2); (2) el worker "
    "externo planos-arancelarios reclama el job; (3) tipoExport=1 ejecuta definir-etiquetado.py (etiquetas desde "
    "SDE) y tipoExport=2 descarga etiquetas ya calculadas; (4) autodetecta zona UTM en la GDB; (5) exporta PDFs "
    "por lámina; (6) copia al file server SMB y registra PLANO_JOB_PDF; (7) el back sirve el PDF o ZIP en "
    "GET /api/v1/planos/jobs/{id}/pdf/. La solicitud de inspección guarda el vínculo en SolicitudInspeccion.plano_job. "
    "Documentación de contrato API: catastro_fiscal/docs/api_planos_frontend.md."
)

# --- S07 ---
doc.add_heading("4.8 S07 Integraciones y Sincronizaciones", level=2)
add_image(os.path.join(GRAF, "06_s07_integraciones.png"), width=6.0)
add_spec_table(
    "Especificación del diagrama: S07 Integraciones y Sincronizaciones.",
    "Integraciones: SRTM/NSRTM para DJ prediales (app syncronization + endpoints /lands/external/*); "
    "ArcGIS FeatureServer CARTO_FISCAL para consulta y edición de predios/lotes/manzanas/vías; sincronización "
    "CF_PREDIO → PREDIO (SDE GDBPMDF) cada 6/12/20 horas; Laserfiche para soportes de mantenimiento; "
    "file server SMB \\\\Ws2012-fs\\DGDFAS\\SPST\\PCF para documentos y PDFs de planos; workers Dramatiq+Redis "
    "(cargas), run_tariff_jobs (arancel) y planos-arancelarios (GIS)."
)

# --- S08 ---
doc.add_heading("4.9 S08 Reportes y Tableros", level=2)
add_para(
    "El Macroproceso S08 agrupa la generación de reportes y tableros de control: tablero nacional, reportes "
    "cartográficos, situacionales e indicadores municipales. El frontend expone el módulo reports; el backend "
    "expone monitoreo de APIs y resúmenes operativos. La exportación de muestras arancelarias a Excel y los "
    "actas PDF/Word de recorridos complementan el paquete de reportes del dominio arancelario."
)
add_spec_table(
    "Especificación del diagrama: S08 Reportes y Tableros.",
    "Procesos: P8.1 Tableros de control (nacional y por jurisdicción); P8.2 Reportes cartográficos y "
    "situacionales; P8.3 Indicadores municipales (ingresos/rentas RT); P8.4 Reportes operativos de campaña "
    "(muestras, conciliación, actas de recorrido)."
)

# --- S09 ---
doc.add_heading("4.10 S09 Asistencia Técnica", level=2)
add_para(
    "El Macroproceso S09 comprende el gestor de manuales, FAQ y contenidos de ayuda. El backend expone "
    "/api/v1/documents/... y el frontend el módulo technical-assistance con manuals y faq."
)
add_spec_table(
    "Especificación del diagrama: S09 Gestor de Asistencia Técnica.",
    "Procesos: P9.1 Gestor de manuales (categorías, PDF); P9.2 Gestor de preguntas frecuentes; "
    "P9.3 Contenidos de ayuda y orientación al usuario de la plataforma."
)

# --- S10 ---
doc.add_heading("4.11 S10 Valorización y Rentas Municipales", level=2)
add_para(
    "El Macroproceso S10 reúne la gestión de valorización (capas históricas de valor arancelario en el visor) "
    "y la consulta de rentas tributarias municipales (RT). El frontend expone gesvalo y los submódulos de "
    "incomes-data bajo lands; el backend expone /api/v1/valorization/ y /api/v1/incomes/rt*."
)
add_spec_table(
    "Especificación del diagrama: S10 Valorización y Rentas Municipales.",
    "Procesos: P10.1 Visualización de capas de valorización por año; P10.2 Descarga de información "
    "valorizada; P10.3 Consulta de rentas (contribuyente, arancel, deuda, recaudación, emisión, alicuota, "
    "amnistías)."
)

# ===========================================================================
# 5. ARQUITECTURA TÉCNICA
# ===========================================================================
doc.add_page_break()
doc.add_heading("5. Arquitectura Técnica", level=1)
add_image(os.path.join(GRAF, "07_arquitectura.png"), width=6.2)
add_para(
    "catastro_back expone una API REST Django bajo /api/v1/ (camelCase, JWT, Swagger drf-yasg) sobre SQL "
    "Server. La base de producción es GDBPMDF_ADM; en desarrollo se usa GDBPMDF_VALUACION_TAB; la BD "
    "espacial bdDgpmdf_geo alimenta el SDE de aranceles y etiquetas. catastro_front es una SPA Angular 17 "
    "basada en Fuse que consume dicha API, integra ArcGIS Maps SDK / esri-loader y publica los módulos "
    "listados en la sección 4. El worker de planos arancelarios comparte la tabla PLANO_JOB con el back y "
    "escribe PDFs en el file server SMB que el back reexpone vía RemoteUploadStorage."
)
add_image(os.path.join(GRAF, "10_cobertura_funcional.png"), width=5.8)

# ===========================================================================
# 6. REQUERIMIENTOS FUNCIONALES
# ===========================================================================
doc.add_page_break()
doc.add_heading("6. Requerimientos Funcionales", level=1)
add_para(
    "Los requerimientos siguientes se derivaron de la revisión de código y documentación de los proyectos. "
    "Prioridad: Alta = funcionalidad núcleo implementada; Media = implementada con alcance parcial o "
    "dependencias externas."
)

doc.add_heading("6.1 S01 Gestión de Usuarios y Seguridad", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S01-01", "Login con JWT y captcha", "Autenticación Bearer 16h con refresh y captcha", "Frontend sign-in + backend /auth/sign-in/", "Alta"],
        ["RF-S01-02", "Gestión de usuarios", "Alta, edición, baja y búsqueda de usuarios con rol y ámbito", "Módulo security/users + /api/v1/users/", "Alta"],
        ["RF-S01-03", "Roles y permisos", "CRUD de roles con permisos por navegación", "security/roles y permissions + RBAC back", "Alta"],
        ["RF-S01-04", "Monitoreo de usuarios", "Historial de login y de acciones por usuario", "user-monitoring + /users/login-history/ y /historical-records/", "Alta"],
        ["RF-S01-05", "Monitoreo de APIs", "Resumen, endpoints y errores de uso de la API", "api-monitoring + /monitoreo-apis/*", "Media"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.2 S02 Gestión de Predios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S02-01", "Consulta de predios", "Búsqueda por propietario, CPU, ubigeo; detalle y DJs", "land-registry + /lands/records|owners|land-owner-detail/", "Alta"],
        ["RF-S02-02", "Registro de contribuyentes", "Alta y edición de propietarios", "/lands/owners-register|owners-search/", "Alta"],
        ["RF-S02-03", "Registro de predios", "Alta georreferenciada sobre cartografía o satélite; CPU mod-11", "/lands/register/ + FeatureServer", "Alta"],
        ["RF-S02-04", "Carga masiva", "Carga Excel con workers y control de estado", "/lands/registry|upload/* + Dramatiq", "Alta"],
        ["RF-S02-05", "Gestor cartográfico", "Acumular, subdividir, independizar, reasignar, inactivar", "/maintenance/application|land|observation|", "Alta"],
        ["RF-S02-06", "Aranceles base", "Consulta de arancel histórico y valor por vía", "/lands/arancel-historico|valor-arancel/", "Media"],
        ["RF-S02-07", "Registro rural", "Predios rurales con arancel propio (región, grupo tierra, calidad)", "apps/lands + catálogos master_data rural", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.3 S03 Gestión Cartográfica", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S03-01", "Geovisor", "Visualización de capas CARTO_FISCAL y temáticas", "mapping/geovisor + @arcgis/core", "Alta"],
        ["RF-S03-02", "Carga de cartografía base", "Carga SHP/ZIP a la geodatabase", "mapping/management-upload (iframe portal)", "Alta"],
        ["RF-S03-03", "Metadatos GIS", "Catálogo de categorías, servicios y capas", "/gis/categories|catalogs|services/", "Media"],
        ["RF-S03-04", "Repositorio cartográfico", "Acceso al repositorio y visor de mantenimiento", "mapping/repository y land-maintenance (iframes)", "Media"],
        ["RF-S03-05", "Actualización cartográfica", "Actualización en línea de capas del catastro", "mapping/basic + portal", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.4 S04 Campañas Arancelarias e Inspección", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S04-01", "Campaña arancelaria", "Alta y cierre de campaña con norma y año VOH", "/inspection-request/campanas/", "Alta"],
        ["RF-S04-02", "Solicitud de inspección", "Alta/edición; unicidad activa por campaña+distrito", "crear/actualizar-solicitud-inspeccion/", "Alta"],
        ["RF-S04-03", "Gestión de etapas", "Cierre/apertura de etapas 1–11", "solicitud-inspeccion/{id}/etapas/ + cerrar-aperturar-etapas", "Alta"],
        ["RF-S04-04", "Inducción", "Programación, participantes y actas", "/induccion/*", "Alta"],
        ["RF-S04-05", "Recorridos GIS", "Alta de recorridos con cuadrante/lámina y aranceles", "/recorridos/* + sitios-interes/", "Alta"],
        ["RF-S04-06", "Documentos", "Carga SMB, hoja de ruta y espera de documentos", "/documentos/* + espera_documentos/* + hoja_rutas/", "Alta"],
        ["RF-S04-07", "Programación", "Fechas, inspectores y validación", "/programar-inspeccion/ + /inspectores/", "Alta"],
        ["RF-S04-08", "Conciliación aranceles", "Conciliar aranceles GIS con muestras", "/tariff-reconciliation/*", "Alta"],
        ["RF-S04-09", "Generar plano desde solicitud", "Encolar job de plano y vincularlo a la solicitud", "POST solicitud-inspeccion/{id}/generar-plano/", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.5 S05 Arancel VATU", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S05-01", "Alta de muestras", "Registro de muestras por recorrido y campaña", "/tariff-values/muestras/", "Alta"],
        ["RF-S05-02", "Cálculo VATU", "Motor por estrategias (VOH, K, Z, ESE, CD, HU, FM)", "calculation-detail + MUESTRA_RESULTADO_CALCULO", "Alta"],
        ["RF-S05-03", "Aprobación", "Aprobación individual y masiva de muestras", "muestras/{id}/aprobar/ y por solicitud/recorrido", "Alta"],
        ["RF-S05-04", "Recálculo", "Re-cálculo de muestra o de un recorrido completo", "re-calcular endpoints", "Alta"],
        ["RF-S05-05", "Equipamiento", "Formularios públicos con token y puntaje", "equipment-catalog, external/forms/equipment/{token}", "Media"],
        ["RF-S05-06", "Exportación Excel", "Descarga de muestras por campaña", "muestras/export/excel/", "Media"],
        ["RF-S05-07", "Trabajo de gabinete", "Resumen y flujo de cálculo por solicitud", "trabajo-gabinete/resumen/{id}/ + cabinet-workspace", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.6 S06 Planos Arancelarios", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S06-01", "Encolar exportación de plano", "Crear job por ubigeo con tipoExport 1 o 2", "POST /planos/jobs/exportar/ (JWT)", "Alta"],
        ["RF-S06-02", "Seguimiento de job", "Poll de estado PENDING→PROCESSING→DONE/FAILED", "GET /planos/jobs/{id}/ y listado con filtros", "Alta"],
        ["RF-S06-03", "Inventario de PDFs", "Listar láminas generadas del job", "GET /planos/jobs/{id}/archivos/", "Alta"],
        ["RF-S06-04", "Descarga PDF/ZIP", "Descargar una lámina o todas en ZIP vía file server", "GET /planos/jobs/{id}/pdf/?lamina=", "Alta"],
        ["RF-S06-05", "Vínculo con solicitud", "Generar plano desde solicitud y guardar job", "POST solicitud-inspeccion/{id}/generar-plano/", "Alta"],
        ["RF-S06-06", "Procesamiento GIS", "Etiquetado SDE o descarga de etiquetas + export PDF", "worker planos-arancelarios (externo)", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.7 S07 Integraciones", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S07-01", "Sincronización CF_PREDIO", "Copia periódica de predios SDE → PREDIO", "scripts/predio + Task Scheduler 6/12/20h", "Alta"],
        ["RF-S07-02", "DJ / NSRTM", "Listado y reprocesos de DJ", "/syncronization/listado|reprocesos-*", "Alta"],
        ["RF-S07-03", "ArcGIS FeatureServer", "Consulta/edición de capas CARTO_FISCAL", "Front services cfpredio, cflote, cfmanzana, cfvia, cfuu", "Alta"],
        ["RF-S07-04", "File server SMB", "Almacenamiento de documentos y PDFs", "RemoteUploadStorage + worker planos", "Alta"],
        ["RF-S07-05", "Laserfiche", "Soportes de solicitudes de mantenimiento", "upload-support-file + documentos", "Media"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

doc.add_heading("6.8 S08–S10 Reportes, Asistencia y Valorización", level=2)
add_req_table(
    ["N°", "Nombre del Requerimiento", "Descripción del Requerimiento", "Alcance Funcional", "Prioridad"],
    [
        ["RF-S08-01", "Tableros y reportes", "Tablero nacional, cartográfico, situacional", "módulo reports", "Alta"],
        ["RF-S08-02", "Reportes de campaña", "Actas PDF/Word y export muestras", "inspection_request + tariff_values", "Alta"],
        ["RF-S09-01", "Manuales y FAQ", "Repositorio de ayuda al usuario", "/documents/* + technical-assistance", "Media"],
        ["RF-S10-01", "Capas de valorización", "Visualización histórica de valor arancelario", "gesvalo + CARTO_VALORIZACION_*", "Alta"],
        ["RF-S10-02", "Rentas municipales", "Consulta RT (contribuyente, deuda, recaudación, etc.)", "incomes-data + /incomes/rt*", "Alta"],
    ],
    [0.9, 1.4, 2.0, 1.8, 0.7],
)

# ===========================================================================
# 7. ESPECIFICACIONES FUNCIONALES
# ===========================================================================
doc.add_page_break()
doc.add_heading("7. Especificaciones Funcionales", level=1)
add_para(
    "Tipo: 1 = Nuevo, 2 = Modificación, 3 = Implementado / en operación según revisión de código 2026. "
    "Solicitado por: Proyecto (desarrollo/plataforma) o Necesidad operativa."
)

doc.add_heading("7.1 Gestión de la seguridad", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["EF-01", "Login JWT con captcha e historial de intentos", "Acceso seguro y trazable a la plataforma", "3", "Proyecto"],
        ["EF-02", "RBAC por roles, permisos y navegación", "Control de acceso por módulo y vista", "3", "Proyecto"],
        ["EF-03", "Scope geográfico de usuario", "Restringir datos por ámbito/distrito", "3", "Proyecto"],
        ["EF-04", "Monitoreo de APIs y usuarios", "Visibilidad de uso, errores y acciones", "3", "Proyecto"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.2 Gestión de Predios", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["EF-05", "Registro y consulta de predios urbanos/rurales", "Alta georreferenciada, DJ, propietarios, direcciones", "3", "Proyecto"],
        ["EF-06", "Carga masiva con control de errores", "Excel → workers → historial de cargas", "3", "Proyecto"],
        ["EF-07", "Gestor cartográfico de predios", "Acumular, subdividir, independizar, reasignar, inactivar", "3", "Necesidad operativa"],
        ["EF-08", "Sincronización CF_PREDIO", "Mantenimiento automático del padrón desde SDE", "3", "Proyecto"],
        ["EF-09", "Integración DJ con SRTM/NSRTM", "Consulta y reproceso de declaraciones juradas", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.3 Gestión de campañas, inspección y arancel", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["EF-10", "Campañas arancelarias con norma y año VOH", "Marco normativo de solicitudes y muestras", "3", "Necesidad operativa"],
        ["EF-11", "Flujo de etapas de solicitud", "Ciclo completo de inducción a aprobación", "3", "Necesidad operativa"],
        ["EF-12", "Recorridos GIS y conciliación de aranceles", "Alineación de capas con muestras de campo", "3", "Necesidad operativa"],
        ["EF-13", "Motor de cálculo VATU", "Cálculo versionado y aprobación de muestras", "3", "Necesidad operativa"],
        ["EF-14", "Planos arancelarios end-to-end", "Job GIS → PDF/ZIP descargable por distrito/lámina", "3", "Necesidad operativa"],
        ["EF-15", "Vínculo solicitud ↔ plano", "Un job de plano asociado a la solicitud de inspección", "3", "Proyecto"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

doc.add_heading("7.4 Cartografía, reportes, asistencia y valorización", level=2)
add_req_table(
    ["N°", "Descripción del Requerimiento", "Alcance Funcional", "Tipo", "Solicitado por"],
    [
        ["EF-16", "Geovisor y carga de cartografía", "Visualización, edición y metadatos GIS", "3", "Proyecto"],
        ["EF-17", "Tableros y reportes", "Indicadores nacionales y reportes operativos", "3", "Proyecto"],
        ["EF-18", "Asistencia técnica (manuales/FAQ)", "Repositorio de ayuda", "3", "Proyecto"],
        ["EF-19", "Valorización y rentas municipales", "Capas de valor y consulta RT", "3", "Necesidad operativa"],
        ["EF-20", "App móvil de inspección", "Captura en campo de muestras y recorridos", "3", "Necesidad operativa"],
    ],
    [0.7, 2.4, 2.0, 0.6, 0.9],
)

# ===========================================================================
# 8. CONCLUSIONES
# ===========================================================================
doc.add_heading("8. Conclusiones", level=1)
for t in [
    "La Plataforma de Catastro Fiscal 2026 supera el alcance TOBE 2022: además de seguridad, predios, cartografía, reportes, asistencia y valorización, opera campañas arancelarias, inspección ocular, cálculo VATU y planos arancelarios.",
    "La arquitectura es coherente entre catastro_back (API Django) y catastro_front (Angular 17), con contratos API camelCase, JWT y módulos alineados a los macroprocesos documentados.",
    "La integración con SRTM/NSRTM, ArcGIS y el file server SMB es transversal y crítica para el ciclo predial y arancelario.",
    "El módulo de planos arancelarios ya tiene contrato API y worker; pendiente consolidar la operación del worker tipoExport=1 (etiquetado) y la experiencia de descarga en el frontend.",
    "Se recomienda mantener este documento como línea base 2026 y actualizarlo en cada entregable o cambio de macroproceso relevante.",
    "Los diagramas de esta versión son representaciones funcionales generadas para apoyar la comunicación; pueden sustituirse por diagramas BPMN oficiales cuando la entidad los emita.",
]:
    p = doc.add_paragraph(t, style="List Number")
    for r in p.runs:
        r.font.size = Pt(10.5)

doc.add_paragraph()
add_para("— Fin del documento —", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)

doc.save(OUT)
print("DOCX generado:", OUT)
print("Tamaño:", os.path.getsize(OUT), "bytes")
