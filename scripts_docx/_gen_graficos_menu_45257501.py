# -*- coding: utf-8 -*-
"""Diagramas 2026 alineados al MENU real del usuario 45257501."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = r"D:\proyectos\catastro_back\docs\graficos_2026"
os.makedirs(OUT, exist_ok=True)

C_MACRO = "#1F4E79"
C_MACRO_F = "#D6E3F0"
C_PROC = "#2E75B6"
C_PROC_F = "#DEEBF7"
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
# 1. Macroprocesos (menú real 45257501)
# ---------------------------------------------------------------------------
fig, ax = new_canvas(13, 9.5, "Plataforma de Catastro Fiscal — Macroprocesos (Menú de usuario)")
ax.text(6, 7.2, "Módulos según navegación del usuario 45257501 (rol Pruebas Desarrolladores)",
        ha="center", fontsize=8, style="italic", color="#666666")

macros = [
    ("S01", "Gestión de\nUsuarios", "4 procesos", C_MACRO_F, C_MACRO),
    ("S02", "Gestor de\nPredios", "3 procesos", "#FFF2CC", C_EXT),
    ("S03", "Gestor\nCartográfico", "2 procesos", "#E2EFDA", "#548235"),
    ("S04", "Geovisor", "visualización", "#E2EFDA", "#548235"),
    ("S05", "Inspección\nde Predios", "4 procesos", "#FFF2CC", C_EXT),
    ("S06", "Valores\nArancelarios", "2 procesos", "#FCE4D6", "#C65911"),
    ("S07", "Gestor de\nReportes", "2 tableros", "#DEEBF7", C_PROC),
    ("S08", "Asistencia\nTécnica", "3 procesos", "#DEEBF7", C_PROC),
    ("S09", "Sincronización", "DJ / SRTM", "#F2F2F2", "#666666"),
]
for i, (code, name, sub, fc, ec) in enumerate(macros):
    row = i // 5
    col = i % 5
    x = 0.35 + col * 2.4
    y = 4.0 if row == 0 else 1.3
    box(ax, x, y, 2.2, 1.8, f"{code}\n{name}", sub, fc=fc, ec=ec, fs=9, fss=7)

# home + articulacion
box(ax, 4.8, 6.5, 2.4, 0.7, "Inicio (home)", "Punto de entrada", fc="#FFFFFF", ec="#666666")
for col in range(5):
    arrow(ax, 6.0, 6.5, 1.45 + col * 2.4, 5.85)
arrow(ax, 1.45, 4.0, 1.45, 3.15)
arrow(ax, 3.85, 4.0, 3.85, 3.15)
arrow(ax, 6.25, 4.0, 6.25, 3.15)
arrow(ax, 8.65, 4.0, 8.65, 3.15)
arrow(ax, 11.05, 4.0, 11.05, 3.15)

ax.text(6, 0.4, "catastro_front (Angular) · catastro_back (API) · worker GIS planos-arancelarios",
        ha="center", fontsize=7.5, color="#444444")
save(fig, "01_macroprocesos.png")


# ---------------------------------------------------------------------------
# 2. S01 Gestión de Usuarios — 4 procesos del menú
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "S01 — Gestión de Usuarios (menú real)")
box(ax, 4.2, 7.0, 3.6, 0.7, "Gestión de Usuarios", "menú gesuser", fc=C_MACRO_F, ec=C_MACRO)

procs = [
    (0.4, "P1.1 Usuarios", "guuser", "/security/users", "Alta, edición,\nbúsqueda y baja"),
    (3.3, "P1.2 Roles y\nPermisos", "gupermi", "/security/permissions", "Definición de roles\ny permisos"),
    (6.2, "P1.3 Monitoreo\nde usuarios", "monuser", "security/monitoring", "Acciones y actividad\ndel usuario"),
    (9.1, "P1.4 Historial\nde Servicios", "loginhist", "security/api-monitoring", "Uso de APIs,\nerrores y endpoints"),
]
for x, title, code, link, desc in procs:
    box(ax, x, 4.5, 2.5, 1.7, title, desc, fc=C_PROC_F, ec=C_PROC, fs=9, fss=7)
    ax.text(x + 1.25, 4.15, code, ha="center", fontsize=7, color="#666666")
    ax.text(x + 1.25, 3.85, link, ha="center", fontsize=6.5, color="#2E75B6")

box(ax, 2.0, 1.5, 8.0, 1.2, "Soporte / datos",
    "Usuarios · Roles · Permisos · Navegación (MENU) · Historial login · Monitoreo de APIs",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.3)
for x in (1.65, 4.55, 7.45, 10.35):
    arrow(ax, 6.0, 6.3, x, 6.3)
    arrow(ax, x, 6.3, x, 6.3)
for x in (1.65, 4.55, 7.45, 10.35):
    arrow(ax, x, 4.5, x, 2.8)
save(fig, "02_s01_usuarios.png")


# ---------------------------------------------------------------------------
# 3. S02 Gestor de Predios
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "S02 — Gestor de Predios (menú real)")
box(ax, 4.2, 7.0, 3.6, 0.7, "Gestor de Predios", "menú asigcarto", fc="#FFF2CC", ec=C_EXT)

procs = [
    (0.8, "P2.1 Predios\nRegistrados", "gprpregist", "/land/registry/search/search-land",
     "Consulta, detalle\ny titularidad"),
    (4.4, "P2.2 Registro\nde Predios", "regnrewcon", "/land/registry/new-owner",
     "Alta de contribuyente\ny predio georreferenciado"),
    (8.0, "P2.3 Mantenimiento\nde Predios", "gprmain", "/land/maintenance",
     "Acumular, subdividir,\nindependizar, inactivar"),
]
for x, title, code, link, desc in procs:
    box(ax, x, 4.5, 2.8, 1.7, title, desc, fc="#FCE4D6", ec=C_EXT, fs=9, fss=7)
    ax.text(x + 1.4, 4.15, code, ha="center", fontsize=7, color="#666666")
    ax.text(x + 1.4, 3.85, link, ha="center", fontsize=6.5, color="#C65911")

box(ax, 1.5, 1.5, 9.0, 1.2, "Soporte / integraciones",
    "PREDIO · PROPIETARIO · DJs/SRTM · sincronización CF_PREDIO · cartografía ArcGIS",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.3)
for x in (2.2, 5.8, 9.4):
    arrow(ax, 6.0, 6.3, x, 6.3)
    arrow(ax, x, 4.5, x, 2.8)
save(fig, "03_s02_predios.png")


# ---------------------------------------------------------------------------
# 4. S03 Gestor Cartográfico + S04 Geovisor
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 7.5, "S03/S04 — Gestor Cartográfico y Geovisor")
box(ax, 3.5, 6.3, 5.0, 0.75, "Gestor Cartográfico", "menú gescarto", fc="#E2EFDA", ec="#548235")
box(ax, 0.5, 4.3, 4.5, 1.4, "P3.1 Repositorio\nCartográfico", "gesrepcart\n/mapping/repository", fc=C_PROC_F, ec=C_PROC)
box(ax, 7.0, 4.3, 4.5, 1.4, "P3.2 Atención de\nmantenimiento predios", "gesmapmain\n/mapping/land-maintenance", fc=C_PROC_F, ec=C_PROC)
box(ax, 3.5, 2.3, 5.0, 1.2, "P3.3 Geovisor", "gescargeo  ·  /geovisor\nvisualización de capas del Catastro Fiscal", fc="#E2EFDA", ec="#548235")

arrow(ax, 6.0, 6.3, 2.75, 5.75)
arrow(ax, 6.0, 6.3, 9.25, 5.75)
arrow(ax, 2.75, 4.3, 5.0, 3.55)
arrow(ax, 9.25, 4.3, 7.0, 3.55)
save(fig, "04_s03_cartografia_geovisor.png")


# ---------------------------------------------------------------------------
# 5. S05 Inspección de Predios
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "S05 — Inspección de Predios (menú real)")
box(ax, 3.8, 7.0, 4.4, 0.7, "Inspección de Predios", "menú inspre  ·  /land-inspection", fc="#FFF2CC", ec=C_EXT)

procs = [
    (0.3, "P5.1 Análisis\nde brechas", "gapana", "gap-analysis"),
    (3.1, "P5.2 Asignación\nde carga", "ascargip", "assignment-of-load"),
    (5.9, "P5.3 Gestión\nde Resultados", "resmanagi", "results-management"),
    (8.7, "P5.4 Operación\nde campo", "inspedash", "dashboard"),
]
for x, title, code, link in procs:
    box(ax, x, 4.6, 2.4, 1.5, title, code + "\n" + link, fc="#FCE4D6", ec=C_EXT, fs=9, fss=7)

box(ax, 2.0, 2.2, 8.0, 1.3, "Capas y datos de apoyo",
    "carto_asignacion_carga_* · CARTO_PUNTO_CAMPO_* · CARTO_MANZANA_CAMPO_*\ninspección legacy (tickets, ubicaciones, suministros)",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.4)
for x in (1.5, 4.3, 7.1, 9.9):
    arrow(ax, 6.0, 6.4, x, 6.4)
    arrow(ax, x, 4.6, x, 3.6)
save(fig, "05_s05_inspeccion_predios.png")


# ---------------------------------------------------------------------------
# 6. S06 Valores Arancelarios
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "S06 — Valores Arancelarios (menú real)")
box(ax, 3.5, 7.0, 5.0, 0.7, "Valores Arancelarios", "menú gtariffval  ·  /tariff-values", fc="#FCE4D6", ec=C_EXT)

box(ax, 0.8, 4.6, 4.5, 1.6, "P6.1 Inspección Ocular", "gocularins\n/tariff-values/ocular-inspection\nsolicitudes · etapas · recorridos\nmuestras · VATU · planos", fc=C_PROC_F, ec=C_PROC, fs=9, fss=7)
box(ax, 6.7, 4.6, 4.5, 1.6, "P6.2 Ofertas Inmobiliarias", "goffers\n/tariff-values/property-offers\nofertas de compra-venta\npara valorización", fc=C_PROC_F, ec=C_PROC, fs=9, fss=7)

box(ax, 1.5, 2.2, 9.0, 1.4, "Procesos internos de la inspección ocular",
    "Campañas arancelarias · Inducción · Documentos · Programación\nCálculo VATU · Conciliación aranceles · Planos arancelarios",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 6.0, 7.0, 6.0, 6.4)
arrow(ax, 6.0, 6.4, 3.05, 6.4)
arrow(ax, 6.0, 6.4, 8.95, 6.4)
arrow(ax, 3.05, 4.6, 4.5, 3.65)
arrow(ax, 8.95, 4.6, 7.5, 3.65)
save(fig, "06_s06_valores_arancelarios.png")


# ---------------------------------------------------------------------------
# 7. S07 Reportes + S08 Asistencia + S09 Sincronización
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 7.5, "S07/S08/S09 — Reportes, Asistencia y Sincronización")

box(ax, 0.3, 5.0, 3.5, 1.5, "S07 Gestor de\nReportes", "gesrepo\nrepoconnat · repocarto", fc=C_PROC_F, ec=C_PROC)
box(ax, 4.2, 5.0, 3.5, 1.5, "S08 Asistencia\nTécnica", "asitec\nasismanual · asistutori · asisfaq", fc=C_PROC_F, ec=C_PROC)
box(ax, 8.1, 5.0, 3.5, 1.5, "S09 Sincronización", "sinc\nDJ / NSRTM / SRTM", fc="#F2F2F2", ec="#666666")

box(ax, 0.3, 2.8, 3.5, 1.3, "Tableros", "Tablero control nacional\nTablero control cartográfico", fc="#FFFFFF", ec="#2E75B6", fs=8, fss=7)
box(ax, 4.2, 2.8, 3.5, 1.3, "Contenidos", "Manuales PDF\nTutoriales · Marco normativo", fc="#FFFFFF", ec="#2E75B6", fs=8, fss=7)
box(ax, 8.1, 2.8, 3.5, 1.3, "Procesos", "Listado DJ\nReprocesos individuales/masivos", fc="#FFFFFF", ec="#2E75B6", fs=8, fss=7)

box(ax, 2.0, 0.8, 8.0, 1.0, "Cruce transversal",
    "Reportes y sincronización alimentan la toma de decisiones sobre predios y aranceles",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 2.05, 5.0, 2.05, 4.15)
arrow(ax, 5.95, 5.0, 5.95, 4.15)
arrow(ax, 9.85, 5.0, 9.85, 4.15)
arrow(ax, 2.05, 2.8, 4.0, 1.85)
arrow(ax, 9.85, 2.8, 8.0, 1.85)
save(fig, "07_s07_s08_s09.png")


# ---------------------------------------------------------------------------
# 8. Arquitectura
# ---------------------------------------------------------------------------
fig, ax = new_canvas(12, 8, "Arquitectura Técnica — Catastro Fiscal 2026")
box(ax, 0.3, 5.8, 3.5, 1.5, "catastro_front",
    "Angular 17.3 · Fuse · Material\nArcGIS · JWT · menú por rol",
    fc="#E2EFDA", ec="#548235")
box(ax, 4.2, 5.8, 3.5, 1.5, "catastro_back",
    "Django 3.2 · DRF · JWT\nSQL Server · SMB · Dramatiq",
    fc=C_PROC_F, ec=C_PROC)
box(ax, 8.1, 5.8, 3.5, 1.5, "planos-arancelarios",
    "Worker MSSQL · ArcGIS\netiquetas + PDFs",
    fc=C_MACRO_F, ec=C_MACRO)

box(ax, 0.3, 3.5, 5.2, 1.4, "Bases de datos",
    "GDBPMDF_ADM (prod) · GDBPMDF_VALUACION_TAB (dev)\nbdDgpmdf_geo (SDE) · PLANO_JOB compartida",
    fc="#FFF2CC", ec=C_EXT)
box(ax, 6.0, 3.5, 5.6, 1.4, "GIS / Archivos / Externos",
    "CARTO_FISCAL · SDE VA_PLANOS_* · \\\\Ws2012-fs\\...\nNSRTM/SRTM · Laserfiche",
    fc="#FFF2CC", ec=C_EXT)

box(ax, 2.0, 1.2, 8.0, 1.2, "Menú por rol (MENU + permisos)",
    "Inicio · Gestión de Usuarios · Gestor Cartográfico · Geovisor · Gestor de Predios\nInspección de Predios · Reportes · Asistencia · Sincronización · Valores Arancelarios",
    fc="#F2F2F2", ec="#666666")

arrow(ax, 3.8, 6.55, 4.2, 6.55)
arrow(ax, 7.7, 6.55, 8.1, 6.55)
arrow(ax, 2.0, 5.8, 2.0, 4.95)
arrow(ax, 6.0, 5.8, 4.0, 4.95)
arrow(ax, 9.5, 5.8, 9.0, 4.95)
arrow(ax, 4.0, 3.5, 5.0, 2.45)
arrow(ax, 9.0, 3.5, 8.0, 2.45)
save(fig, "08_arquitectura.png")


# ---------------------------------------------------------------------------
# 9. Cobertura por módulo del menú
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.5))
mods = [
    "Gestión de\nUsuarios",
    "Gestor de\nPredios",
    "Gestor\nCartográfico",
    "Geovisor",
    "Inspección\nde Predios",
    "Valores\nArancelarios",
    "Gestor de\nReportes",
    "Asistencia\nTécnica",
    "Sincronización",
]
# items visibles en el menú (hijos + nodos propios con link)
counts = [4, 3, 2, 1, 4, 2, 2, 3, 1]
colors_bar = ["#1F4E79", "#C65911", "#548235", "#548235", "#C65911",
              "#ED7D31", "#2E75B6", "#2E75B6", "#808080"]
bars = ax.bar(mods, counts, color=colors_bar, edgecolor="#333333", linewidth=0.6)
ax.set_ylabel("Módulos / pantallas visibles", fontsize=9)
ax.set_title("Módulos del menú según usuario 45257501", fontsize=12, fontweight="bold", color=C_MACRO)
ax.tick_params(axis="x", labelsize=7.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for b, c in zip(bars, counts):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08, str(c),
            ha="center", fontsize=9)
ax.set_ylim(0, max(counts) + 1.2)
fig.tight_layout()
save(fig, "09_cobertura_menu.png")

print("\nDiagramas OK en", OUT)
