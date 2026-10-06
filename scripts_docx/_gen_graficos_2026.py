# -*- coding: utf-8 -*-
"""
Genera diagramas PNG para el Analisis de Requerimiento Catastro Fiscal 2026.
Estilo cajas-flechas con matplotlib (sin dependencias extra).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = r"D:\proyectos\catastro_back\docs\graficos_2026"
os.makedirs(OUT, exist_ok=True)

# Colores
C_MACRO = "#1F4E79"      # azul oscuro
C_MACRO_F = "#D6E3F0"
C_PROC = "#2E75B6"
C_PROC_F = "#DEEBF7"
C_ACT = "#548235"
C_ACT_F = "#E2EFDA"
C_EXT = "#C65911"
C_EXT_F = "#FCE4D6"
C_TXT = "#000000"
C_LINE = "#404040"


def box(ax, x, y, w, h, title, subtitle=None, fc="#DEEBF7", ec="#2E75B6", fs=9, fss=7):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        linewidth=1.2, facecolor=fc, edgecolor=ec, zorder=2,
    )
    ax.add_patch(p)
    if subtitle:
        ax.text(x + w / 2, y + h / 2 + 0.04, title, ha="center", va="center",
                fontsize=fs, fontweight="bold", color=C_TXT, zorder=3)
        ax.text(x + w / 2, y + h / 2 - 0.07, subtitle, ha="center", va="center",
                fontsize=fss, color=C_TXT, zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, fontweight="bold", color=C_TXT, zorder=3)
    return p


def arrow(ax, x1, y1, x2, y2, label=None, color=C_LINE, ls="-"):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>", mutation_scale=12,
        linewidth=1.3, color=color, linestyle=ls, zorder=1,
        shrinkA=1, shrinkB=1,
    )
    ax.add_patch(a)
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.02, label,
                ha="center", va="bottom", fontsize=6.5, color=color, zorder=3)


def new_canvas(w=12, h=8, title=None):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    if title:
        ax.text(6, 7.6, title, ha="center", va="center", fontsize=13,
                fontweight="bold", color=C_MACRO)
    return fig, ax


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("OK", path)


# ---------------------------------------------------------------------------
# 1. Macroprocesos de la plataforma (vista general 2026)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(13, 9, "Plataforma de Catastro Fiscal — Modelo de Macroprocesos 2026")
ax.text(6, 7.2, "Basado en revisión de catastro_back (Django) y catastro_front (Angular 17)",
        ha="center", fontsize=8, style="italic", color="#666666")

macros = [
    ("S01", "Usuarios y\nSeguridad", "JWT · RBAC · Monitoreo"),
    ("S02", "Predios", "Registro · DJ · Cargas"),
    ("S03", "Cartografía", "Geovisor · Capas GIS"),
    ("S04", "Campañas\nArancelarias", "Solicitudes · Etapas"),
    ("S05", "Arancel\nVATU", "Muestras · Cálculo"),
    ("S06", "Planos\nArancelarios", "Etiquetas · PDF"),
    ("S07", "Integraciones", "NSRTM · SRTM · ArcGIS"),
    ("S08", "Reportes", "Tableros · Indicadores"),
    ("S09", "Asistencia\nTécnica", "Manuales · FAQ"),
    ("S10", "Valorización\ny Rentas", "Ofertas · RT Municipal"),
]
# two rows of 5
for i, (code, name, sub) in enumerate(macros):
    row = i // 5
    col = i % 5
    x = 0.4 + col * 2.4
    y = 3.6 if row == 0 else 0.9
    fc = C_MACRO_F if row == 0 else "#FFF2CC"
    ec = C_MACRO if row == 0 else C_EXT
    box(ax, x, y, 2.15, 1.7, f"{code}\n{name}", sub, fc=fc, ec=ec, fs=9, fss=7)

# articulaciones
arrow(ax, 1.45, 3.6, 1.45, 2.6)
arrow(ax, 3.85, 3.6, 3.85, 2.6)
arrow(ax, 6.25, 3.6, 6.25, 2.6)
arrow(ax, 8.65, 3.6, 8.65, 2.6)
arrow(ax, 11.05, 3.6, 11.05, 2.6)

ax.text(6, 0.25, "catastro_back: API Django REST · catastro_front: Angular 17 Fuse · Worker GIS: planos-arancelarios",
        ha="center", fontsize=7.5, color="#444444")
save(fig, "01_macroprocesos.png")


# ---------------------------------------------------------------------------
# 2. S02 Gestión de Predios
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8.5, "S02 — Gestión de Predios")
box(ax, 4.5, 7.0, 3.0, 0.7, "Ingreso / Autenticación", "JWT Bearer", fc=C_EXT_F, ec=C_EXT)
box(ax, 0.3, 5.3, 3.4, 1.2, "P2.1 Consulta de Predios",
    "Filtros · detalle · owners · DJ", fc=C_PROC_F, ec=C_PROC)
box(ax, 4.3, 5.3, 3.4, 1.2, "P2.2 Registro de Predios",
    "Contribuyente + predio georreferenciado", fc=C_PROC_F, ec=C_PROC)
box(ax, 8.3, 5.3, 3.4, 1.2, "P2.3 Carga Masiva",
    "Excel · Dramatiq · historial", fc=C_PROC_F, ec=C_PROC)
box(ax, 0.3, 3.2, 3.4, 1.2, "P2.4 Gestor Cartográfico",
    "Acumular · Subdividir · Independizar", fc=C_PROC_F, ec=C_PROC)
box(ax, 4.3, 3.2, 3.4, 1.2, "P2.5 DJ / SRTM",
    "Consultas y reprocesos DJ", fc=C_PROC_F, ec=C_PROC)
box(ax, 8.3, 3.2, 3.4, 1.2, "P2.6 Aranceles Base",
    "ArancelHistórico · ValorArancel", fc=C_PROC_F, ec=C_PROC)
box(ax, 2.0, 1.0, 8.0, 1.2, "Persistencia / Integraciones",
    "PREDIO · PROPIETARIO · FeatureServer CARTO_FISCAL · CF_PREDIO sync 6/12/20h",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.5)
arrow(ax, 6.0, 6.5, 2.0, 6.5)
arrow(ax, 6.0, 6.5, 6.0, 6.5)
arrow(ax, 6.0, 6.5, 10.0, 6.5)
arrow(ax, 2.0, 5.3, 2.0, 4.4)
arrow(ax, 6.0, 5.3, 6.0, 4.4)
arrow(ax, 10.0, 5.3, 10.0, 4.4)
arrow(ax, 2.0, 3.2, 2.0, 2.2)
arrow(ax, 6.0, 3.2, 6.0, 2.2)
arrow(ax, 10.0, 3.2, 10.0, 2.2)
save(fig, "02_s02_predios.png")


# ---------------------------------------------------------------------------
# 3. S04 Campañas Arancelarias / Inspección
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8.5, "S04 — Campañas Arancelarias e Inspección Ocular")
box(ax, 4.2, 7.0, 3.6, 0.7, "Campaña Arancelaria", "Norma + año VOH · ABIERTA/CERRADA", fc=C_MACRO_F, ec=C_MACRO)

steps = [
    (0.2, "P4.1 Alta de\nSolicitud", "campana + distrito\n(únicidad activa)"),
    (2.5, "P4.2 Etapas", "1 Registrado → 11\nSuspendido"),
    (4.8, "P4.3 Inducción", "programar · participantes\nactas"),
    (7.1, "P4.4 Recorridos GIS", "cuadrante · lámina\naranceles base"),
    (9.4, "P4.5 Documentos", "upload SMB · hoja ruta\nespera docs"),
]
for x, t, s in steps:
    box(ax, x, 5.2, 2.15, 1.3, t, s, fc=C_PROC_F, ec=C_PROC, fs=8, fss=6.5)

box(ax, 0.2, 3.2, 2.8, 1.2, "P4.6 Programación", "inspectores · fechas", fc=C_PROC_F, ec=C_PROC)
box(ax, 3.2, 3.2, 2.8, 1.2, "P4.7 Inspección\nOcular", "app móvil · muestras", fc=C_PROC_F, ec=C_PROC)
box(ax, 6.2, 3.2, 2.8, 1.2, "P4.8 Gabinete", "cálculo VATU ·\naprobación", fc=C_PROC_F, ec=C_PROC)
box(ax, 9.2, 3.2, 2.6, 1.2, "P4.9 Conciliación\nAranceles", "GIS ↔ muestras", fc=C_PROC_F, ec=C_PROC)
box(ax, 2.0, 1.0, 8.0, 1.2, "Tablas clave",
    "CAMPANA_ARANCELARIA · SOLICITUD_INSPECCION[_ETAPA|_RECORRIDO|_ARANCELES] · MUESTRA",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.55)
for i in range(4):
    arrow(ax, 2.35 + i * 2.3, 5.85, 2.5 + i * 2.3, 5.85)
arrow(ax, 1.2, 5.2, 1.2, 4.45)
arrow(ax, 4.5, 5.2, 4.5, 4.45)
arrow(ax, 7.5, 5.2, 7.5, 4.45)
arrow(ax, 10.4, 5.2, 10.4, 4.45)
arrow(ax, 1.5, 3.2, 3.5, 2.25)
arrow(ax, 4.5, 3.2, 5.5, 2.25)
arrow(ax, 7.5, 3.2, 7.0, 2.25)
arrow(ax, 10.4, 3.2, 9.0, 2.25)
save(fig, "03_s04_campanas_inspeccion.png")


# ---------------------------------------------------------------------------
# 4. S05 Arancel VATU
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "S05 — Cálculo de Valores Arancelarios (VATU)")
box(ax, 0.3, 6.5, 3.2, 1.0, "Muestra en campo", "app móvil · fotos · factores", fc=C_PROC_F, ec=C_PROC)
box(ax, 4.0, 6.5, 3.2, 1.0, "Norma / Catálogos", "MVAU_* · VOH · estratos", fc=C_PROC_F, ec=C_PROC)
box(ax, 7.7, 6.5, 3.2, 1.0, "Equipamiento", "formulario token · puntaje", fc=C_PROC_F, ec=C_PROC)

box(ax, 2.0, 4.5, 8.0, 1.2, "Motor de cálculo (StrategyLoader)",
    "Componentes: Z · K · ESE · VOH · CD · HU · FM  →  resultado vatu",
    fc=C_MACRO_F, ec=C_MACRO)

box(ax, 0.5, 2.5, 3.3, 1.2, "Cola de jobs", "MUESTRA_JOB\nrun_tariff_jobs", fc=C_EXT_F, ec=C_EXT)
box(ax, 4.3, 2.5, 3.3, 1.2, "Resultado", "MUESTRA_RESULTADO_\nCALCULO + JSON", fc=C_PROC_F, ec=C_PROC)
box(ax, 8.1, 2.5, 3.3, 1.2, "Aprobación / Excel", "aprobar · re-calcular\nexport muestras", fc=C_PROC_F, ec=C_PROC)

arrow(ax, 1.9, 6.5, 3.5, 5.75)
arrow(ax, 5.6, 6.5, 5.6, 5.75)
arrow(ax, 9.3, 6.5, 8.0, 5.75)
arrow(ax, 5.6, 4.5, 5.6, 3.75)
arrow(ax, 4.0, 3.75, 2.5, 3.75)
arrow(ax, 7.2, 3.75, 9.5, 3.75)
save(fig, "04_s05_vatu.png")


# ---------------------------------------------------------------------------
# 5. S06 Planos arancelarios (ciclo end-to-end)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8.5, "S06 — Planos Arancelarios (Ciclo end-to-end)")
box(ax, 3.5, 7.1, 5.0, 0.75,
    "catastro_front / API",
    "POST planos/jobs/exportar  ·  generar-plano desde solicitud",
    fc=C_EXT_F, ec=C_EXT)
box(ax, 3.5, 5.5, 5.0, 0.9, "catastro_back — PLANO_JOB",
    "enqueue PENDING · tipoExport 1|2 · ubigeo", fc=C_PROC_F, ec=C_PROC)
box(ax, 0.3, 3.5, 3.5, 1.3, "Worker tipoExport=1",
    "definir-etiquetado.py\n(SDE → etiquetas + PDF)", fc=C_MACRO_F, ec=C_MACRO)
box(ax, 4.2, 3.5, 3.5, 1.3, "Worker tipoExport=2",
    "descargar_etiquetas_sde.py\n(SDE → GDB + PDF)", fc=C_MACRO_F, ec=C_MACRO)
box(ax, 8.1, 3.5, 3.5, 1.3, "Autodetección UTM",
    "detectar_zona_utm()\nen GDB area_empalme", fc=C_PROC_F, ec=C_PROC)
box(ax, 2.0, 1.5, 8.0, 1.1, "Entrega",
    "File server SMB  ·  PLANO_JOB_PDF  ·  GET jobs/{id}/pdf/ → PDF o ZIP",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.1, 6.0, 6.45)
arrow(ax, 5.0, 5.5, 2.5, 4.85)
arrow(ax, 7.0, 5.5, 6.0, 4.85)
arrow(ax, 7.0, 5.5, 9.5, 4.85)
arrow(ax, 2.5, 3.5, 4.0, 2.65)
arrow(ax, 6.0, 3.5, 6.0, 2.65)
arrow(ax, 9.5, 3.5, 8.5, 2.65)
save(fig, "05_s06_planos.png")


# ---------------------------------------------------------------------------
# 6. S07 Integraciones
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 7.5, "S07 — Integraciones y Sincronizaciones")
box(ax, 4.0, 6.2, 4.0, 0.9, "Plataforma Catastro Fiscal", "API Django + Front Angular", fc=C_MACRO_F, ec=C_MACRO)

externos = [
    (0.3, "SRTM / NSRTM", "DJ prediales\nreprocesos"),
    (3.3, "ArcGIS FeatureServer", "CARTO_FISCAL\nquery / edit"),
    (6.3, "CF_PREDIO (SDE)", "sync 6/12/20h\n→ PREDIO"),
    (9.3, "Laserfiche", "soportes de\nmantenimiento"),
]
for x, t, s in externos:
    box(ax, x, 3.8, 2.5, 1.3, t, s, fc=C_EXT_F, ec=C_EXT, fs=8, fss=6.5)

box(ax, 2.0, 1.5, 8.0, 1.2, "Almacenamiento y workers",
    "SMB Ws2012-fs (DGDFAS/SPST/PCF) · Dramatiq+Redis · run_tariff_jobs · worker planos-arancelarios",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 5.0, 6.2, 1.5, 5.15)
arrow(ax, 5.5, 6.2, 4.5, 5.15)
arrow(ax, 6.5, 6.2, 7.5, 5.15)
arrow(ax, 7.0, 6.2, 10.5, 5.15)
arrow(ax, 4.0, 3.8, 5.0, 2.75)
arrow(ax, 8.0, 3.8, 7.5, 2.75)
save(fig, "06_s07_integraciones.png")


# ---------------------------------------------------------------------------
# 7. Arquitectura técnica (back + front + worker)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "Arquitectura Técnica — Catastro Fiscal 2026")

# Front
box(ax, 0.3, 5.8, 3.5, 1.5, "catastro_front",
    "Angular 17.3 · Fuse · Material\nArcGIS · JWT · i18n (Transloco)",
    fc="#E2EFDA", ec=C_ACT)
# Back
box(ax, 4.2, 5.8, 3.5, 1.5, "catastro_back",
    "Django 3.2 · DRF · JWT 16h\nSQL Server · SMB · Dramatiq",
    fc=C_PROC_F, ec=C_PROC)
# Worker
box(ax, 8.1, 5.8, 3.5, 1.5, "planos-arancelarios",
    "Worker MSSQL · ArcGIS Py2.7\netiquetas + PDFs",
    fc=C_MACRO_F, ec=C_MACRO)

# BD
box(ax, 0.3, 3.5, 5.2, 1.4, "Bases de datos",
    "GDBPMDF_ADM (prod) · GDBPMDF_VALUACION_TAB (dev)\nbdDgpmdf_geo (SDE espacial) · PLANO_JOB compartida",
    fc="#FFF2CC", ec=C_EXT)
# GIS
box(ax, 6.0, 3.5, 5.6, 1.4, "GIS / File server / Externos",
    "CARTO_FISCAL FeatureServer · SDE VA_PLANOS_*\n\\Ws2012-fs\\DGDFAS\\SPST\\PCF · NSRTM/SRTM · Laserfiche",
    fc="#FFF2CC", ec=C_EXT)

box(ax, 2.0, 1.2, 8.0, 1.2, "Endpooints API principales",
    "/api/v1/{auth,users,places,master,lands,maintenance,inspection-request,tariff-values,planos,syncronization,monitoreo-apis}/",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 3.8, 6.55, 4.2, 6.55)
arrow(ax, 7.7, 6.55, 8.1, 6.55)
arrow(ax, 2.0, 5.8, 2.0, 4.95)
arrow(ax, 6.0, 5.8, 4.0, 4.95)
arrow(ax, 9.5, 5.8, 9.0, 4.95)
arrow(ax, 2.0, 3.5, 4.0, 2.45)
arrow(ax, 9.0, 3.5, 8.0, 2.45)
save(fig, "07_arquitectura.png")


# ---------------------------------------------------------------------------
# 8. Ciclo de vida solicitud + planos (secuencia)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 7.5, "Ciclo de vida: Solicitud → Plano arancelario")

lanes = [
    (1.0, "Usuario / Front"),
    (4.0, "Back Django"),
    (7.5, "Worker GIS / SDE"),
]
for x, name in lanes:
    ax.add_patch(plt.Rectangle((x - 0.2, 0.6), 2.8, 6.5, fill=False, ec="#BFBFBF", lw=1, ls="--"))
    ax.text(x + 1.2, 7.0, name, ha="center", fontsize=9, fontweight="bold", color=C_MACRO)

events = [
    (1.0, 6.3, "Crear/abrir solicitud", "front"),
    (4.0, 6.3, "POST crear-solicitud", "back"),
    (1.0, 5.2, "POST generar-plano", "front"),
    (4.0, 5.2, "enqueue PLANO_JOB", "back"),
    (7.5, 5.2, "claim job PENDING", "worker"),
    (7.5, 4.1, "etiquetas / PDF", "worker"),
    (4.0, 4.1, "UPDATE DONE + PDF rows", "back-side worker SQL"),
    (1.0, 3.0, "poll jobs/{id}", "front"),
    (1.0, 1.9, "GET pdf/ (PDF|ZIP)", "front"),
    (4.0, 1.9, "SMB RemoteUploadStorage", "back"),
]
for x, y, text, _ in events:
    box(ax, x - 0.3, y - 0.25, 2.6, 0.55, text, fc="#FFFFFF", ec="#2E75B6", fs=7.5)

# vertical connectors in lanes
for lane_x in (1.0, 4.0, 7.5):
    pass
arrow(ax, 4.0, 6.05, 4.0, 5.5)
arrow(ax, 2.5, 5.0, 4.0, 5.0)
arrow(ax, 6.5, 5.0, 7.5, 5.0)
arrow(ax, 7.5, 4.9, 7.5, 4.4)
arrow(ax, 7.5, 3.9, 4.5, 3.9)
arrow(ax, 4.0, 3.7, 4.0, 3.3)
arrow(ax, 2.5, 2.8, 2.5, 2.2)
arrow(ax, 2.5, 1.7, 4.0, 1.7)
save(fig, "08_ciclo_solicitud_plano.png")


# ---------------------------------------------------------------------------
# 9. Etapas solicitud (barra de proceso)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 4.5, "Etapas de la Solicitud de Inspección (inspection_request)")
etapas = [
    "1\nRegistrado", "2\nInducción", "3\nEspera docs", "4\nDocs recibidos",
    "5\nProgramación", "6\nProgramado", "7\nInspección", "8\nGabinete",
    "9\nInforme", "10\nAprobado", "11\nSuspendido",
]
colors = [C_PROC] * 10 + [C_EXT]
for i, (name, col) in enumerate(zip(etapas, colors)):
    x = 0.15 + i * 1.08
    box(ax, x, 1.5, 1.0, 1.3, name, fc=C_PROC_F if i < 10 else C_EXT_F,
        ec=col, fs=7)
    if i < 10:
        arrow(ax, x + 1.0, 2.15, x + 1.08, 2.15)
ax.text(6, 0.7, "Estados por etapa: 0 Sin registro · 2 Pendiente · 3 Completado  |  Solicitud única activa por (campaña, ubigeo)",
        ha="center", fontsize=7.5, color="#444444")
save(fig, "09_etapas_solicitud.png")


# ---------------------------------------------------------------------------
# 10. Alcance funcional por módulo (bar chart)
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.5))
mods = [
    "Seguridad/\nUsuarios",
    "Predios",
    "Cartografía",
    "Inspección /\nCampañas",
    "Arancel\nVATU",
    "Planos",
    "Integraciones\nDJ/SRTM",
    "Reportes",
    "Asistencia\ntécnica",
    "Valorización\n/ Rentas",
]
# Conteo aproximado de endpoints documentados en revisión (orden de magnitud)
counts = [25, 40, 15, 70, 35, 8, 10, 12, 6, 18]
colors_bar = ["#1F4E79", "#2E75B6", "#548235", "#C65911", "#7030A0",
              "#00B0F0", "#808080", "#FFC000", "#A9D18E", "#F4B183"]
bars = ax.bar(mods, counts, color=colors_bar, edgecolor="#333333", linewidth=0.6)
ax.set_ylabel("Endpoints / servicios identificados (aprox.)", fontsize=9)
ax.set_title("Cobertura funcional por dominio — revisión 2026", fontsize=12, fontweight="bold", color=C_MACRO)
ax.tick_params(axis="x", labelsize=7.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for b, c in zip(bars, counts):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, str(c),
            ha="center", fontsize=8)
ax.set_ylim(0, max(counts) + 8)
fig.tight_layout()
save(fig, "10_cobertura_funcional.png")

print("\nTodos los diagramas generados en:", OUT)
