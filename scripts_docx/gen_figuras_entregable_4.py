# -*- coding: utf-8 -*-
"""Genera las figuras nuevas del Cuarto Entregable (actividad g de los TDR).

Estilo identico al del Tercer Entregable: matplotlib, paleta del informe,
lotes como poligonos irregulares estilo ArcGIS, 200 dpi.

Salidas (en FIG_DIR):
  fig1_procedimiento_perimetral.png  - Propuesta A: procedimiento por etapas
  fig2_procedimiento_bandas.png      - Propuesta B: procedimiento por etapas
  fig3_parametros_bandas.png         - Parametros objetivos reproducibles (obs.)
  fig4_escenarios_antes_despues.png  - Subdivision / acumulacion / modificacion
  fig5_arbol_decision.png            - Arbol de decision ajustado
  fig6_lote_vs_predio.png            - El codigo va al lote, no al sublote
  fig7_decision_adopcion.png         - Decision DPDFFS: adopta A, descarta B
  fig8_inicio_recorrido.png         - Punto de inicio y recorrido perimetral

fig7 y fig8 se definen en figuras_e4_extra.py.
Solo fig1, fig4 y fig6 se usan en el informe; fig0, fig2, fig3 y fig5
corresponden a la Propuesta B o al arbol de tres metodos, ya descartados.
"""
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

FIG_DIR = os.path.join(os.environ.get("TEMP", "."), "opencode", "figuras_e4")
os.makedirs(FIG_DIR, exist_ok=True)

# --- paleta (misma que el E3) ------------------------------------------------
C_TITLE = "#1F4E79"
C_RULE = "#2E75B6"
C_STEP_F = "#DEEBF7"
C_STEP_E = "#2E75B6"
C_OK_F = "#E2EFDA"
C_OK_E = "#548235"
C_NOTE_F = "#F2F2F2"
C_NOTE_E = "#808080"
C_ARROW = "#1F4E79"
C_TXT = "#404040"
C_ANTES = "#1F3864"
C_DESP = "#548235"

LOT_P = "#B7A9E8"      # morado Lima (lote existente)
LOT_P_E = "#4D4D4D"
LOT_G = "#E2EFDA"      # verde (lote nuevo o modificado)
LOT_G_E = "#548235"
LOT_O = "#FCE4D6"      # naranja (lotes que se fusionan)
LOT_O_E = "#C65911"
MAP_F_A = "#DBE8C4"    # verde Surco
MAP_F_B = "#B7A9E8"    # morado Lima
MAP_EDGE = "#4D4D4D"

rnd = random.Random(7)


# --- helpers ----------------------------------------------------------------
def _save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)
    print("OK", path)
    return path


def step_box(ax, x, y, w, h, text, fc=C_STEP_F, ec=C_STEP_E, fs=9, lw=1.2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=lw, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color="#000000", zorder=4, linespacing=1.35)


def down_arrow(ax, x, y1, y2):
    ax.add_patch(FancyArrowPatch((x, y1), (x, y2), arrowstyle="-|>",
                                 mutation_scale=14, lw=1.5, color=C_ARROW,
                                 zorder=2, shrinkA=0, shrinkB=0))


def right_arrow(ax, x1, x2, y):
    ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>",
                                 mutation_scale=14, lw=1.5, color=C_ARROW,
                                 zorder=2, shrinkA=0, shrinkB=0))


def map_frame(ax, x0, y0, x1, y1):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor="white",
                           edgecolor="black", lw=1.5, zorder=1))


def north_arrow(ax, x, y, h=0.42):
    ax.add_patch(FancyArrowPatch((x, y), (x, y + h), arrowstyle="-|>",
                                 mutation_scale=13, lw=1.5, color="black", zorder=6))
    ax.text(x, y + h + 0.06, "N", ha="center", va="bottom", fontsize=8.5,
            fontweight="bold", color="black", zorder=6)


def centroid(poly):
    n = len(poly)
    return (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)


def rot(poly, cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * ca - (y - cy) * sa,
             cy + (x - cx) * sa + (y - cy) * ca) for x, y in poly]


def draw_lots(ax, lots, fc, fs=7.2, color="#333333", label_bbox=False):
    for poly, label in lots:
        ax.add_patch(Polygon(poly, closed=True, facecolor=fc,
                             edgecolor=MAP_EDGE, lw=0.7, zorder=3))
        cx, cy = centroid(poly)
        kw = {}
        if label_bbox:
            kw["bbox"] = dict(facecolor="white", edgecolor="none", pad=0.6)
        ax.text(cx, cy, label, ha="center", va="center", fontsize=fs,
                color=color, zorder=4, **kw)


def lot_strip(ax, x0, x1, y0, y1, specs, seed=1, ang_deg=-3.0, jit=0.045, fs=10):
    """Tira de lotes contiguos con borde irregular (estilo mapa ArcGIS).
    specs: lista de (label, fill, edge, linestyle)."""
    r = random.Random(seed)
    n = len(specs)
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    jt = [y1 + r.uniform(-jit, jit) for _ in range(n + 1)]
    jb = [y0 + r.uniform(-jit, jit) for _ in range(n + 1)]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ang = math.radians(ang_deg)
    for k in range(n):
        pts = [(xs[k], jt[k]), (xs[k + 1], jt[k + 1]),
               (xs[k + 1], jb[k + 1]), (xs[k], jb[k])]
        pts = rot(pts, cx, cy, ang)
        label, fill, edge, ls = specs[k]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge,
                             lw=0.9, linestyle=ls, zorder=3))
        lx, ly = centroid(pts)
        ax.text(lx, ly, label, ha="center", va="center", fontsize=fs,
                color="#1A1A1A", zorder=4)


# ---------------------------------------------------------------------------
# Figura 1 - Propuesta A: procedimiento perimetral
# ---------------------------------------------------------------------------
def fig1_procedimiento_perimetral():
    W, H = 16.0, 9.4
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.36,
            "Método PERIMETRAL_N — codificación perimetral secuencial",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)

    # --- panel mapa (izquierda) -------------------------------------------
    px0, py0, px1, py1 = 0.35, 1.60, 7.75, 7.60
    ax.text((px0 + px1) / 2, py1 + 0.16, "Esquema del recorrido (manzana)",
            ha="center", va="bottom", fontsize=9.5, color=C_TXT)
    map_frame(ax, px0, py0, px1, py1)

    cx, cy = (px0 + px1) / 2, (py0 + py1) / 2 - 0.05
    hw, hh, ihw, ihh = 2.55, 1.55, 1.15, 0.45
    o = [(-hw, hh), (hw, hh), (hw, -hh), (-hw, -hh)]
    i = [(-ihw, ihh), (ihw, ihh), (ihw, -ihh), (-ihw, -ihh)]
    segs = (3, 1, 3, 1)
    sides = [(o[0], o[1], i[0], i[1], segs[0]),
             (o[1], o[2], i[1], i[2], segs[1]),
             (o[2], o[3], i[2], i[3], segs[2]),
             (o[3], o[0], i[3], i[0], segs[3])]
    raw, num = [], 1
    for op0, op1, ip0, ip1, n in sides:
        ops = _split_side(op0, op1, n, 0.07)
        ips = _split_side(ip0, ip1, n, 0.05)
        for k in range(n):
            raw.append(([ops[k], ops[k + 1], ips[k + 1], ips[k]], "%03d" % num))
            num += 1
    ang = math.radians(-14)
    lots = [(rot(p, 0, 0, ang), lab) for p, lab in raw]
    lots = [([(x + cx, y + cy) for x, y in p], lab) for p, lab in lots]
    draw_lots(ax, lots, MAP_F_A, fs=7.5)

    court = rot([(-ihw, ihh), (ihw, ihh), (ihw, -ihh), (-ihw, -ihh)], 0, 0, ang)
    court = [(x + cx, y + cy) for x, y in court]
    ax.add_patch(Polygon(court, closed=True, facecolor="white",
                         edgecolor=MAP_EDGE, lw=0.6, zorder=3))

    c1 = centroid(lots[0][0])
    ax.plot([c1[0] - 0.12], [c1[1] + 0.12], marker="o", ms=7, color=C_TITLE, zorder=5)
    ax.text(c1[0] - 0.28, c1[1] + 0.34, "Inicio (norte)", ha="center", va="center",
            fontsize=7.5, color=C_TITLE, zorder=5, fontweight="bold")

    ccx, ccy, r = cx, cy + 0.14, 0.32
    p1 = (ccx + r * math.cos(math.radians(210)), ccy + r * math.sin(math.radians(210)))
    p2 = (ccx + r * math.cos(math.radians(-30)), ccy + r * math.sin(math.radians(-30)))
    ax.add_patch(FancyArrowPatch(p1, p2, connectionstyle="arc3,rad=-0.75",
                                 arrowstyle="-|>", mutation_scale=10, lw=1.2,
                                 color=C_TXT, zorder=5, shrinkA=2, shrinkB=2))
    ax.text(ccx, cy - 0.20, "sentido horario", ha="center", va="center",
            fontsize=7, style="italic", color=C_TXT, zorder=5)
    north_arrow(ax, px1 - 0.30, py1 - 0.78)

    # --- pasos (derecha) ---------------------------------------------------
    bx, bw = 8.35, 7.30
    amx = bx + bw / 2
    steps = [
        (0.68, "1. Entrada: capa de lotes del ámbito (UBIGEO) y verificación de C-1"),
        (0.68, "2. Depurar repetidos y contar los lotes N del grupo manzana-sector"),
        (0.68, "3. Punto de inicio: frente principal (F_MZN = 1) o lote más al norte"),
        (0.52, "4. Recorrer el perímetro en sentido horario desde el norte"),
        (0.68, "5. Asignar COD_LOTE 001, 002, 003 … en el orden del recorrido"),
        (0.68, "6. Validar unicidad e integridad (R-2) y registrar trazabilidad (R-3)"),
    ]
    y = 7.55
    gap = 0.26
    for h, txt in steps:
        step_box(ax, bx, y - h, bw, h, txt, fs=9)
        y -= h + gap
        down_arrow(ax, amx, y + gap, y)
    h = 0.84
    step_box(ax, bx, y - h, bw, h,
             "Salida: COD_LOTE propagado a CF_LOTES_PUN y CF_PREDIO;\n"
             "el código pertenece al lote, no al predio (SUB_LOTE solo identifica al predio)",
             fc=C_OK_F, ec=C_OK_E, fs=8.5)

    # --- nota (abajo izquierda) -------------------------------------------
    ax.add_patch(Rectangle((0.35, 0.35), 7.40, 0.98, facecolor=C_NOTE_F,
                           edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text(4.05, 0.84,
            "Método por defecto en manzanas regulares o compactas con información de frentes.\n"
            "Renumeración controlada: siempre dentro del grupo, con código anterior y propuesto (R-3).",
            ha="center", va="center", fontsize=8.5, color="#000000", zorder=4,
            linespacing=1.4)
    return _save(fig, "fig1_procedimiento_perimetral.png")


def _split_side(p0, p1, n, jit=0.06):
    pts = [p0]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    for k in range(1, n):
        px = p0[0] + dx * k / n
        py = p0[1] + dy * k / n
        j = rnd.uniform(-jit, jit)
        pts.append((px + nx * j, py + ny * j))
    pts.append(p1)
    return pts


# ---------------------------------------------------------------------------
# Figura 2 - Propuesta B: procedimiento por bandas con parametros objetivos
# ---------------------------------------------------------------------------
def fig2_procedimiento_bandas():
    W, H = 16.0, 9.4
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.36,
            "Método LINEAL_BANDES_N — codificación lineal por bandas",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)

    # --- panel mapa (izquierda) -------------------------------------------
    px0, py0, px1, py1 = 0.35, 1.60, 7.75, 7.60
    ax.text((px0 + px1) / 2, py1 + 0.16,
            "División de la manzana en bandas y lectura de cada banda",
            ha="center", va="bottom", fontsize=9.5, color=C_TXT)
    map_frame(ax, px0, py0, px1, py1)

    bx0, bx1 = 1.95, 7.30
    band_h, band_gap = 1.30, 0.06
    tops = [6.85, 6.85 - (band_h + band_gap), 6.85 - 2 * (band_h + band_gap)]
    ang = math.radians(-4)
    for bi, y1 in enumerate(tops):
        y0 = y1 - band_h
        ax.text(0.50, (y0 + y1) / 2, "Banda %d\n(lectura: izquierda\na derecha)" % (bi + 1),
                ha="left", va="center", fontsize=7, color=C_TXT, zorder=4,
                linespacing=1.25)
        n = 8
        lots = []
        segw = (bx1 - bx0) / n
        for k in range(n):
            x0 = bx0 + k * segw
            x1 = x0 + segw
            jl = 0.03
            top = [(x0, y1 + rnd.uniform(-jl, jl)), (x1, y1 + rnd.uniform(-jl, jl))]
            bot = [(x1, y0 + rnd.uniform(-jl, jl)), (x0, y0 + rnd.uniform(-jl, jl))]
            poly = rot(top + bot, (bx0 + bx1) / 2, (y0 + y1) / 2, ang)
            lots.append((poly, "%03d" % (bi * n + k + 1)))
        draw_lots(ax, lots, MAP_F_B, fs=7.5)

    for k in range(2):
        y_a = tops[k] - band_h / 2
        y_b = tops[k + 1] - band_h / 2
        down_arrow(ax, 7.52, y_a, y_b)

    north_arrow(ax, px1 - 0.26, 7.05)
    ax.text((px0 + px1) / 2, 1.20,
            "flecha = orden de lectura de las bandas (de norte a sur)",
            ha="center", va="center", fontsize=8.5, style="italic", color=C_TXT)

    # --- pasos (derecha) ---------------------------------------------------
    bx, bw = 8.35, 7.30
    amx = bx + bw / 2
    steps = [
        (0.66, "1. Entrada: capa de lotes de la manzana"),
        (0.66, "2. Eje principal: mínimo rectángulo envolvente (L y rumbo)"),
        (0.66, "3. Frente promedio F; capacidad C = L / F; nº de bandas k = ⌈N / C⌉"),
        (0.66, "4. Dividir la manzana en k bandas paralelas al eje principal"),
        (0.66, "5. Numerar de menor a mayor coordenada perpendicular y luego a lo largo del eje"),
        (0.66, "6. Validar unicidad e integridad (R-2) y registrar parámetros (R-3)"),
    ]
    y = 7.55
    gap = 0.26
    for h, txt in steps:
        step_box(ax, bx, y - h, bw, h, txt, fs=8.7)
        y -= h + gap
        down_arrow(ax, amx, y + gap, y)
    h = 0.84
    step_box(ax, bx, y - h, bw, h,
             "Salida: COD_LOTE 001…N continua por grupo, reproducible con los\n"
             "parámetros L, F, C, k, rumbo y sentido de lectura registrados en la ficha geométrica",
             fc=C_OK_F, ec=C_OK_E, fs=8.5)

    ax.add_patch(Rectangle((0.35, 0.35), 7.40, 0.98, facecolor=C_NOTE_F,
                           edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text(4.05, 0.84,
            "Método recomendado en manzanas alargadas o lineales y en ámbitos sin capa de frentes.\n"
            "Los parámetros objetivos hacen que cualquier ejecutor obtenga exactamente la misma secuencia.",
            ha="center", va="center", fontsize=8.5, color="#000000", zorder=4,
            linespacing=1.4)
    return _save(fig, "fig2_procedimiento_bandas.png")


# ---------------------------------------------------------------------------
# Figura 3 - Parametros objetivos de la metodologia por bandas (observacion)
# ---------------------------------------------------------------------------
def fig3_parametros_bandas():
    W, H = 16.0, 8.6
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.36,
            "Parámetros objetivos de la metodología por bandas (condiciones de reproducibilidad)",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)
    ax.plot([0.40, 15.60], [H - 0.72, H - 0.72], color=C_RULE, lw=2.2, zorder=2)

    # --- panel izquierdo: geometria de la manzana --------------------------
    px0, py0, px1, py1 = 0.40, 1.55, 7.60, 7.35
    ax.text((px0 + px1) / 2, py1 + 0.14,
            "Cálculo de los parámetros sobre la manzana",
            ha="center", va="bottom", fontsize=10, color=C_TXT)
    map_frame(ax, px0, py0, px1, py1)

    # manzana alargada con bandas
    mx0, my0, mx1, my1 = 1.75, 2.55, 6.15, 6.55
    ang = math.radians(-5)
    # eje principal (linea roja)
    ecx, ecy = (mx0 + mx1) / 2, (my0 + my1) / 2
    ax.plot([mx0 + 0.2, mx1 - 0.2], [ecy, ecy], color="#C00000", lw=2.0,
            linestyle=(0, (6, 3)), zorder=3.5)
    ax.text(px0 + 0.15, 6.98, "eje principal  (línea roja: L y rumbo)",
            ha="left", va="center", fontsize=8, color="#C00000",
            fontweight="bold", zorder=5)

    # 3 bandas
    nb = 3
    bh = (my1 - my0) / nb
    for bi in range(nb):
        y1 = my1 - bi * bh
        y0 = y1 - bh + 0.04
        lots = []
        n = 7
        segw = (mx1 - mx0) / n
        for k in range(n):
            x0 = mx0 + k * segw
            x1 = x0 + segw
            jl = 0.025
            top = [(x0, y1 + rnd.uniform(-jl, jl)), (x1, y1 + rnd.uniform(-jl, jl))]
            bot = [(x1, y0 + rnd.uniform(-jl, jl)), (x0, y0 + rnd.uniform(-jl, jl))]
            poly = rot(top + bot, ecx, ecy, ang)
            lots.append((poly, "%03d" % (bi * n + k + 1)))
        draw_lots(ax, lots, MAP_F_B, fs=6.6, label_bbox=True)
        ax.text(mx0 - 0.78, (y0 + y1) / 2, "Banda %d" % (bi + 1),
                ha="center", va="center", fontsize=7.5, color=C_TXT, zorder=5)

    # medida de L (linea con flechas)
    ax.annotate("", xy=(mx0 + 0.2, my0 - 0.42), xytext=(mx1 - 0.2, my0 - 0.42),
                arrowprops=dict(arrowstyle="<->", color="#C00000", lw=1.4))
    ax.text(ecx, my0 - 0.66, "L = longitud del eje principal (m)",
            ha="center", va="center", fontsize=8, color="#C00000", fontweight="bold")

    # frente promedio
    ax.annotate("", xy=(mx1 + 0.30, my1 - 0.35), xytext=(mx1 + 0.30, my1 - bh + 0.04),
                arrowprops=dict(arrowstyle="<->", color=C_TITLE, lw=1.4))
    ax.text(mx1 + 0.62, my1 - bh / 2 - 0.15, "frente promedio F",
            ha="center", va="center", fontsize=7.0, color=C_TITLE,
            rotation=90, linespacing=1.2)

    north_arrow(ax, px1 - 0.34, py1 - 0.80)

    # --- panel derecho: formulas ------------------------------------------
    bx, bw = 8.15, 7.45
    items = [
        ("Eje principal",
         "Mínimo rectángulo envolvente del polígono de la manzana.\n"
         "Se registran su longitud L (metros) y su rumbo (N–S u O–E)."),
        ("Frente promedio (F)",
         "F = Σ frentes de los lotes / N.\n"
         "Sin capa de frentes: F = área promedio / profundidad media; en su defecto F = √(área promedio)."),
        ("Capacidad de banda (C)",
         "C = ⌊ L / F ⌋  →  máximo número de lotes que caben a lo largo del eje."),
        ("Número de bandas (k)",
         "k = ⌈ N / C ⌉.  Si la cartografía base muestra un número distinto de filas,\n"
         "prima la fila identificable y la diferencia se anota en la ficha geométrica."),
        ("Sentido de lectura",
         "Bandas de menor a mayor coordenada perpendicular al eje; dentro de cada banda,\n"
         "de menor a mayor coordenada a lo largo del eje (O→E o N→S según el rumbo)."),
        ("Desempate",
         "Coordenadas iguales → vértice más al oeste (o más al norte si el eje es N–S),\n"
         "luego código anterior y, si subsiste la igualdad, el identificador del registro (ID)."),
    ]
    y = 7.32
    for titulo, cuerpo in items:
        h = 0.96 if "\n" in cuerpo else 0.82
        ax.add_patch(Rectangle((bx, y - h), bw, h, facecolor=C_STEP_F,
                               edgecolor=C_STEP_E, lw=1.1, zorder=3))
        ax.text(bx + 0.16, y - 0.23, titulo, ha="left", va="center",
                fontsize=9, fontweight="bold", color=C_TITLE, zorder=4)
        ax.text(bx + 0.16, y - h / 2 - 0.16, cuerpo, ha="left", va="center",
                fontsize=7.6, color="#1A1A1A", zorder=4, linespacing=1.30)
        y -= h + 0.07

    ax.add_patch(Rectangle((0.40, 0.26), 15.20, 0.92, facecolor=C_NOTE_F,
                           edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text(8.0, 0.72,
            "Registro (R-3): L, rumbo, F, C, k, sentido de lectura, método y fecha quedan en la ficha geométrica del grupo;\n"
            "con esos valores la secuencia 001…N se vuelve a calcular de forma idéntica por cualquier ejecutor.",
            ha="center", va="center", fontsize=8.5, color="#333333", zorder=4,
            linespacing=1.5)
    return _save(fig, "fig3_parametros_bandas.png")


# ---------------------------------------------------------------------------
# Figura 4 - Escenarios de gestion predial: antes / despues
# ---------------------------------------------------------------------------
def fig4_escenarios_antes_despues():
    W = 16.0
    H = 16.0 * 3151059.0 / 5580000.0
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.34,
            "Escenarios de gestión predial: efecto en la codificación (ejemplo antes / después)",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)
    ax.plot([0.40, 15.60], [H - 0.72, H - 0.72], color=C_RULE, lw=2.2, zorder=2)

    bx0, bx1 = 4.05, 8.35
    ax0, ax1 = 9.95, 15.60
    rows = [
        dict(y0=7.05, y1=7.93, nlab="N: 4 → 5",
             antes=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_P, LOT_P_E, "-"),
                    ("003", LOT_P, LOT_P_E, "-"), ("004", LOT_P, LOT_P_E, "-")],
             desp=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_P, LOT_P_E, "-"),
                   ("003", LOT_P, LOT_P_E, "-"), ("004", LOT_G, LOT_G_E, "-"),
                   ("005", LOT_G, LOT_G_E, "-")],
             desp_w=None, nombre="Subdivisión",
             d1="Un lote se divide en dos lotes", d2="con geometría propia",
             e1="El lote original conserva 003; el lote nuevo recibe 004 en su posición espacial y el 004 anterior pasa a 005:",
             e2="se restaura la secuencia continua 001…N (renumeración de los lotes posteriores)."),
        dict(y0=4.87, y1=5.75, nlab="N: 4 → 3",
             antes=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_O, LOT_O_E, (0, (4, 2))),
                    ("003", LOT_O, LOT_O_E, (0, (4, 2))), ("004", LOT_P, LOT_P_E, "-")],
             desp=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_G, LOT_G_E, "-"),
                   ("003", LOT_G, LOT_G_E, "-")],
             desp_w=[1.55, 2.15, 1.95], nombre="Acumulación",
             d1="Dos lotes vecinos se fusionan", d2="en un solo lote",
             e1="El lote sobre el cual se acumulan los demás conserva el código menor (002); el 003 se retira y el 004 pasa a 003:",
             e2="los códigos de los lotes retirados quedan fuera de secuencia y se renumeran los posteriores."),
        dict(y0=2.69, y1=3.57, nlab="N = 4 (constante)",
             antes=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_P, LOT_P_E, "-"),
                    ("003", LOT_P, LOT_P_E, "-"), ("004", LOT_P, LOT_P_E, "-")],
             desp=[("001", LOT_P, LOT_P_E, "-"), ("002", LOT_G, LOT_G_E, "-"),
                   ("003", LOT_G, LOT_G_E, "-"), ("004", LOT_P, LOT_P_E, "-")],
             desp_w=[1.25, 1.85, 0.75, 1.80], nombre="Modificación",
             d1="Cambian los límites o los atributos", d2="del lote, sin cambiar N",
             e1="Se desplaza el límite entre 002 y 003 (línea roja punteada = límite anterior): los códigos se conservan,",
             e2="se actualiza la geometría y se revalida la unicidad e integridad (R-2) y la trazabilidad (R-3).",
             edy=0.32),
    ]

    for ri, r in enumerate(rows):
        y0, y1 = r["y0"], r["y1"]
        ym = (y0 + y1) / 2
        ax.text(0.45, ym + 0.42, r["nombre"], ha="left", va="center", fontsize=12,
                fontweight="bold", color=C_TITLE)
        ax.text(0.45, ym - 0.05, r["d1"], ha="left", va="center", fontsize=8.5,
                style="italic", color=C_TXT)
        ax.text(0.45, ym - 0.38, r["d2"], ha="left", va="center", fontsize=8.5,
                style="italic", color=C_TXT)

        ax.text((bx0 + bx1) / 2, y1 + 0.13, "ANTES", ha="center", va="bottom",
                fontsize=9, fontweight="bold", color=C_ANTES)
        ax.text((ax0 + ax1) / 2, y1 + 0.13, "DESPUÉS", ha="center", va="bottom",
                fontsize=9, fontweight="bold", color=C_DESP)
        ax.text(9.05, ym + 0.40, r["nlab"], ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=C_ARROW)
        ax.add_patch(FancyArrowPatch((8.55, ym), (9.75, ym), arrowstyle="-|>",
                                     mutation_scale=16, lw=1.7, color=C_ARROW,
                                     zorder=2, shrinkA=0, shrinkB=0))

        lot_strip(ax, bx0, bx1, y0, y1, r["antes"], seed=10 + ri)
        if r["desp_w"]:
            xs = [ax0] + [ax0 + sum(r["desp_w"][:k]) for k in range(1, len(r["desp"]))]
            rr = random.Random(50 + ri)
            jt = [y1 + rr.uniform(-0.045, 0.045) for _ in range(len(r["desp"]) + 1)]
            jb = [y0 + rr.uniform(-0.045, 0.045) for _ in range(len(r["desp"]) + 1)]
            cx, cy = (ax0 + ax1) / 2, ym
            a = math.radians(-3)
            xs = xs + [ax1]
            for k, sp in enumerate(r["desp"]):
                pts = [(xs[k], jt[k]), (xs[k + 1], jt[k + 1]),
                       (xs[k + 1], jb[k + 1]), (xs[k], jb[k])]
                pts = rot(pts, cx, cy, a)
                label, fill, edge, ls = sp
                ax.add_patch(Polygon(pts, closed=True, facecolor=fill,
                                     edgecolor=edge, lw=0.9, linestyle=ls, zorder=3))
                lx, ly = centroid(pts)
                ax.text(lx, ly, label, ha="center", va="center", fontsize=10,
                        color="#1A1A1A", zorder=4)
            if ri == 2:
                k = 1
                b = rot([(xs[k + 1], jb[k + 1] - 0.10), (xs[k + 1], jt[k + 1] + 0.10)],
                        cx, cy, a)
                ax.plot([b[0][0], b[1][0]], [b[0][1], b[1][1]], color="#C00000",
                        lw=1.5, linestyle=(0, (3, 2)), zorder=5)
                ax.text(b[0][0], b[0][1] - 0.05, "límite anterior", ha="center",
                        va="top", fontsize=7.5, color="#C00000", zorder=5)
        else:
            lot_strip(ax, ax0, ax1, y0, y1, r["desp"], seed=80 + ri)

        edy = r.get("edy", 0.0)
        ax.text(9.6, y0 - 0.35 - edy, r["e1"], ha="center", va="center", fontsize=8,
                color=C_TXT, zorder=4)
        ax.text(9.6, y0 - 0.65 - edy, r["e2"], ha="center", va="center", fontsize=8,
                color=C_TXT, zorder=4)

    ax.add_patch(Rectangle((0.40, 0.30), 15.20, 1.15, facecolor=C_NOTE_F,
                           edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text(8.0, 0.875,
            "Efecto sobre la secuencia: subdivisión y acumulación alteran N y obligan a renumerar para restaurar 001…N (R-2);\n"
            "la modificación no altera N y conserva los códigos. En los tres escenarios se registra el cambio con código anterior y\n"
            "propuesto, fecha y método aplicado (regla de selección documentada, R-3).",
            ha="center", va="center", fontsize=8.5, color="#333333", zorder=4,
            linespacing=1.5)
    return _save(fig, "fig4_escenarios_antes_despues.png")


# ---------------------------------------------------------------------------
# Figura 5 - Arbol de decision ajustado
# ---------------------------------------------------------------------------
def fig5_arbol_decision():
    # Lienzo mas estrecho que el ancho logico (W=17.6) para que, al insertarlo
    # a 6.2 in de ancho en el DOCX, el texto quede legible en pagina.
    W, H = 17.6, 9.8
    fig, ax = plt.subplots(figsize=(13.0, 13.0 * H / W))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.40,
            "Árbol de decisión ajustado de la selección del criterio de orden (regla R-3)",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)

    # --- raiz --------------------------------------------------------------
    rw, rh = 5.2, 1.05
    rx, ry = (W - rw) / 2, H - 2.20          # caja 7.60 .. 8.65
    ax.add_patch(Rectangle((rx, ry), rw, rh, facecolor="#1F3864",
                           edgecolor="#1F3864", lw=1.2, zorder=3))
    ax.text(rx + rw / 2, ry + rh / 2 + 0.17, "Grupo manzana-sector a numerar",
            ha="center", va="center", fontsize=11, fontweight="bold",
            color="white", zorder=4)
    ax.text(rx + rw / 2, ry + rh / 2 - 0.24, "C-1 fija la unidad de numeración",
            ha="center", va="center", fontsize=8.5, color="#D6E4F7", zorder=4)

    # --- geometria de los tres niveles -------------------------------------
    cond_top, cond_h = 6.95, 1.60           # 5.35 .. 6.95
    met_top, met_h = 4.85, 1.35             # 3.50 .. 4.85
    reg_top, reg_h = 3.00, 1.15             # 1.85 .. 3.00
    val_top, val_h = 1.35, 0.85             # 0.50 .. 1.35

    conds = [
        ("N = 1 lote en el grupo", "TRIVIAL",
         "código 001 fijo, sin renumeración", C_OK_F, C_OK_E),
        ("Manzana regular o compacta\ncon información de frentes\n(C = L / F admite todas las filas)",
         "PERIMETRAL_N\n(Propuesta A)",
         "recorrido horario desde el norte (R-1)", C_STEP_F, C_STEP_E),
        ("Manzana alargada o lineal\no ámbito sin capa de frentes\n(k = ⌈N / C⌉ > 1)",
         "LINEAL_BANDES_N\n(Propuesta B)",
         "bandas paralelas al eje, secuencia 001…N", "#FFF2CC", "#BF8F00"),
    ]
    bw, gap = 5.15, 0.62
    total = 3 * bw + 2 * gap
    x0 = (W - total) / 2
    cxs = [x0 + k * (bw + gap) + bw / 2 for k in range(3)]

    # conector desde la raiz
    ax.plot([rx + rw / 2, rx + rw / 2], [ry, 7.25], color=C_ARROW, lw=1.6, zorder=2)
    ax.plot([cxs[0], cxs[2]], [7.25, 7.25], color=C_ARROW, lw=1.6, zorder=2)
    for cx in cxs:
        ax.plot([cx, cx], [7.25, cond_top], color=C_ARROW, lw=1.6, zorder=2)

    for k, (cond, met, sub, fc, ec) in enumerate(conds):
        x = x0 + k * (bw + gap)
        # condicion
        ax.add_patch(Rectangle((x, cond_top - cond_h), bw, cond_h,
                               facecolor="#DEEBF7", edgecolor=C_STEP_E,
                               lw=1.2, zorder=3))
        ax.text(x + bw / 2, cond_top - cond_h / 2, cond, ha="center",
                va="center", fontsize=9.2, color="#1A1A1A", zorder=4,
                linespacing=1.35)
        # flecha condicion -> metodo
        ax.plot([x + bw / 2, x + bw / 2], [cond_top - cond_h, met_top + 0.12],
                color=C_ARROW, lw=1.6, zorder=2)
        ax.add_patch(FancyArrowPatch((x + bw / 2, met_top + 0.24),
                                     (x + bw / 2, met_top + 0.12),
                                     arrowstyle="-|>", mutation_scale=13,
                                     lw=1.6, color=C_ARROW, zorder=3))
        # metodo
        ax.add_patch(Rectangle((x, met_top - met_h), bw, met_h, facecolor=fc,
                               edgecolor=ec, lw=1.4, zorder=3))
        ax.text(x + bw / 2, met_top - 0.43, met, ha="center", va="center",
                fontsize=11, fontweight="bold", color="#1A1A1A", zorder=4,
                linespacing=1.25)
        ax.text(x + bw / 2, met_top - 1.01, sub, ha="center", va="center",
                fontsize=8.6, color="#404040", zorder=4, linespacing=1.3)
        # linea al registro
        ax.plot([x + bw / 2, x + bw / 2], [met_top - met_h, reg_top],
                color=C_ARROW, lw=1.6, zorder=2)

    # --- registro ----------------------------------------------------------
    ax.add_patch(Rectangle((x0, reg_top - reg_h), total, reg_h,
                           facecolor=C_NOTE_F, edgecolor=C_NOTE_E, lw=1.1, zorder=3))
    ax.text(x0 + total / 2, reg_top - reg_h / 2,
            "Registro del método aplicado (R-3): método, ficha geométrica (L, rumbo, F, C, k, sentido),\n"
            "versión de reglas, códigos anterior y propuesto, ámbito y fecha.",
            ha="center", va="center", fontsize=9.5, color="#333333", zorder=4,
            linespacing=1.45)

    # --- validacion previa (R-2) -------------------------------------------
    ax.add_patch(Rectangle((x0, val_top - val_h), total, val_h,
                           facecolor=C_OK_F, edgecolor=C_OK_E, lw=1.2, zorder=3))
    ax.text(x0 + total / 2, val_top - val_h / 2,
            "Previo a la publicación, en los tres casos: validación de unicidad e integridad (R-2) — 001…N sin vacíos, duplicados ni huecos.",
            ha="center", va="center", fontsize=9.5, color="#1F3864", zorder=4)
    ax.plot([W / 2, W / 2], [reg_top - reg_h, val_top], color=C_ARROW, lw=1.6, zorder=2)
    return _save(fig, "fig5_arbol_decision.png")


# ---------------------------------------------------------------------------
# Figura 6 - El codigo va al lote, no al sublote
# ---------------------------------------------------------------------------
def fig6_lote_vs_predio():
    W, H = 16.0, 8.2
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.36,
            "El código pertenece al lote: relación lote – predio y uso de SUB_LOTE",
            ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)
    ax.plot([0.40, 15.60], [H - 0.72, H - 0.72], color=C_RULE, lw=2.2, zorder=2)

    # --- columna izquierda: manzana con lotes ------------------------------
    lx0, ly0, lx1, ly1 = 0.45, 1.75, 5.35, 6.75
    ax.add_patch(Rectangle((lx0, ly0), lx1 - lx0, ly1 - ly0, facecolor="white",
                           edgecolor="black", lw=1.4, zorder=1))
    ax.text((lx0 + lx1) / 2, ly1 + 0.16, "Manzana (grupo manzana-sector)",
            ha="center", va="bottom", fontsize=9.5, color=C_TXT)

    # 4 lotes contiguos
    specs = [("001", LOT_P, LOT_P_E, "-"), ("002", LOT_G, LOT_G_E, "-"),
             ("003", LOT_P, LOT_P_E, "-"), ("004", LOT_P, LOT_P_E, "-")]
    lot_strip(ax, lx0 + 0.30, lx1 - 0.30, ly0 + 2.55, ly1 - 0.45, specs,
              seed=3, ang_deg=-4, fs=11)

    ax.text((lx0 + lx1) / 2, ly0 + 2.05,
            "Cada lote recibe un COD_LOTE\n001…N dentro de la manzana",
            ha="center", va="center", fontsize=9, color=C_TXT, linespacing=1.4)

    ax.add_patch(Rectangle((lx0 + 0.30, ly0 + 0.35), (lx1 - lx0) - 0.60, 1.35,
                           facecolor=C_NOTE_F, edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text((lx0 + lx1) / 2, ly0 + 1.02,
            "Estructura de salida (E-1):\nUBIGEO(6) + COD_SECT(2) + COD_MZN(3) + COD_LOTE(3)",
            ha="center", va="center", fontsize=8.6, color="#333333",
            zorder=4, linespacing=1.45)

    # flecha
    ax.add_patch(FancyArrowPatch((5.55, 4.35), (6.55, 4.35), arrowstyle="-|>",
                                 mutation_scale=18, lw=2.0, color=C_ARROW, zorder=3))
    ax.text(6.05, 4.72, "1 lote\n1 o n predios", ha="center", va="center",
            fontsize=8.4, color=C_ARROW, linespacing=1.3, fontweight="bold")

    # --- columna derecha: predios dentro del lote 002 ----------------------
    rx0, ry0, rx1, ry1 = 6.80, 1.75, 11.60, 6.75
    ax.add_patch(Rectangle((rx0, ry0), rx1 - rx0, ry1 - ry0, facecolor="white",
                           edgecolor="black", lw=1.4, zorder=1))
    ax.text((rx0 + rx1) / 2, ry1 + 0.16, "Detalle del lote 002 (predios)",
            ha="center", va="bottom", fontsize=9.5, color=C_TXT)

    # caja del lote (dentro del marco)
    gx0, gy0, gx1, gy1 = rx0 + 0.40, 3.80, rx1 - 0.40, 6.45
    ax.add_patch(Rectangle((gx0, gy0), gx1 - gx0, gy1 - gy0,
                           facecolor=LOT_G, edgecolor=LOT_G_E, lw=1.6, zorder=3))
    ax.text((gx0 + gx1) / 2, gy1 - 0.27, "LOTE  —  COD_LOTE = 002",
            ha="center", va="center", fontsize=12, fontweight="bold",
            color="#1F3864", zorder=4)
    ax.text((gx0 + gx1) / 2, gy1 - 0.55,
            "el código de codificación pertenece aquí",
            ha="center", va="center", fontsize=8.4, style="italic",
            color="#375623", zorder=4)

    # dos predios dentro del lote
    for k, (pid, sub, partida) in enumerate([("P-1041", "SUB_LOTE 1", "PREDIO 001"),
                                             ("P-1042", "SUB_LOTE 2", "PREDIO 002")]):
        ph = 0.70
        py = 5.40 - k * 0.90               # centros: 5.40 y 4.50
        ax.add_patch(Rectangle((gx0 + 0.35, py - ph / 2), (gx1 - gx0) - 0.70, ph,
                               facecolor="white", edgecolor=LOT_G_E, lw=1.1,
                               linestyle=(0, (4, 2)), zorder=4))
        ax.text((gx0 + gx1) / 2, py + 0.14,
                "%s   ·   %s   ·   %s" % (pid, sub, partida),
                ha="center", va="center", fontsize=8.6, fontweight="bold",
                color="#1F3864", zorder=5)
        ax.text((gx0 + gx1) / 2, py - 0.17,
                "identifica al predio dentro del lote (C-3)",
                ha="center", va="center", fontsize=7.6, color="#595959", zorder=5)

    # nota E-2 bajo la caja del lote
    ax.add_patch(Rectangle((gx0, 2.10), gx1 - gx0, 1.35,
                           facecolor=C_NOTE_F, edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text((gx0 + gx1) / 2, 2.78,
            "Estructura de predio (E-2): el predio hereda la\n"
            "clave del lote y se identifica con ID_PRED,\n"
            "COD_PRE, CPU y PARTIDA (registro catastral).",
            ha="center", va="center", fontsize=8.0, color="#333333",
            zorder=4, linespacing=1.40)

    # --- caja derecha: regla ----------------------------------------------
    ax.add_patch(Rectangle((11.95, 1.75), 3.65, 5.00, facecolor=C_STEP_F,
                           edgecolor=C_STEP_E, lw=1.3, zorder=3))
    ax.text(13.775, 6.35, "Regla aplicable", ha="center", va="center",
            fontsize=11, fontweight="bold", color=C_TITLE, zorder=4)
    ax.text(12.15, 5.72,
            "·  El código de codificación\n   (COD_LOTE) se asigna SIEMPRE\n   al lote, nunca al predio.\n\n"
            "·  SUB_LOTE es opcional y solo\n   identifica al predio cuando\n   hay más de uno en el lote.\n\n"
            "·  Si el lote tiene un solo\n   predio, no se usa SUB_LOTE.\n\n"
            "·  La modificación que agrega\n   un predio no cambia COD_LOTE\n   ni renumera la manzana.",
            ha="left", va="top", fontsize=8.6, color="#1A1A1A", zorder=4,
            linespacing=1.42)

    # --- nota inferior -----------------------------------------------------
    ax.add_patch(Rectangle((0.45, 0.30), 11.15, 1.05, facecolor=C_NOTE_F,
                           edgecolor=C_NOTE_E, lw=1.0, zorder=3))
    ax.text(6.02, 0.825,
            "Un mismo COD_LOTE puede estar asociado a varios predios en CF_PREDIO: la codificación identifica al lote,\n"
            "y la relación lote–predio se resuelve con el componente de predio (C-3) mediante el segmento SUB_LOTE.",
            ha="center", va="center", fontsize=8.6, color="#333333", zorder=4,
            linespacing=1.5)
    return _save(fig, "fig6_lote_vs_predio.png")


# ---------------------------------------------------------------------------
# Figura 0 - Procedimiento UNICO de codificacion (la novedad del E4)
# ---------------------------------------------------------------------------
def fig0_procedimiento_unico():
    # Lienzo de 12 in (no 16): al insertarlo a 6.2 in en el DOCX el texto queda
    # en ~4.8 pt efectivos, mejor que los ~3.3 pt de las figuras del E3, y sin
    # desbordar las cajas.
    W, H = 16.0, 11.4
    fig, ax = plt.subplots(figsize=(12.0, 12.0 * H / W))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    ax.text(W / 2, H - 0.38,
            "Procedimiento único de codificación de lotes y predios (versión ajustada)",
            ha="center", va="center", fontsize=14, fontweight="bold", color=C_TITLE)
    ax.plot([0.40, 15.60], [H - 0.76, H - 0.76], color=C_RULE, lw=2.2, zorder=2)

    # --- columna izquierda: etapas comunes a los tres metodos --------------
    lx, lw = 0.45, 6.35
    ax.text(lx + lw / 2, H - 1.10, "Etapas comunes",
            ha="center", va="center", fontsize=10, fontweight="bold", color=C_TXT)

    etapas = [
        ("1. Preparación del insumo",
         "Cargar capa de lotes, verificar C-1,\ndepurar repetidos y contar N."),
        ("2. Delimitación de la unidad",
         "Agrupar por COD_SECT + COD_MZN;\ncada grupo se numera por separado."),
        ("3. Selección del método",
         "Árbol de decisión de la R-3: TRIVIAL,\nPERIMETRAL_N o LINEAL_BANDES_N."),
        ("4. Asignación de la secuencia",
         "COD_LOTE 001…N en el orden del método,\ncon tres dígitos (componente C-2)."),
        ("5. Validación de integridad",
         "Sin vacíos, duplicados ni huecos;\nclave compuesta única (regla R-2)."),
        ("6. Registro de trazabilidad",
         "Ámbito, fecha, método, versión de\nreglas y códigos (regla R-3)."),
        ("7. Publicación y proyección",
         "Propagar COD_LOTE a CF_LOTES_PUN\ny CF_PREDIO; SUB_LOTE si hay predios."),
    ]
    y = H - 1.55
    bh, gap = 1.02, 0.155
    for i, (tit, det) in enumerate(etapas):
        fc = C_STEP_F if i != 2 else "#FFF2CC"
        ec = C_STEP_E if i != 2 else "#BF8F00"
        ax.add_patch(Rectangle((lx, y - bh), lw, bh, facecolor=fc,
                               edgecolor=ec, lw=1.2, zorder=3))
        ax.text(lx + 0.16, y - 0.27, tit, ha="left", va="center",
                fontsize=8.6, fontweight="bold", color=C_TITLE, zorder=4)
        ax.text(lx + 0.16, y - 0.66, det, ha="left", va="center",
                fontsize=6.9, color="#1A1A1A", zorder=4, linespacing=1.35)
        if i < len(etapas) - 1:
            down_arrow(ax, lx + lw / 2, y - bh, y - bh - gap)
        y -= (bh + gap)

    # --- columna derecha: los tres metodos (salida de la etapa 3) ----------
    rx, rw = 7.35, 8.20
    ax.text(rx + rw / 2, H - 1.10, "Método según la geometría del grupo",
            ha="center", va="center", fontsize=10, fontweight="bold", color=C_TXT)

    metodos = [
        ("TRIVIAL", "condición: N = 1 lote en el grupo",
         "Código 001 fijo, sin renumeración.", C_OK_F, C_OK_E),
        ("PERIMETRAL_N", "condición: manzana regular con frentes",
         "Recorrido horario desde el norte (R-1);\ninicio en el frente principal F_MZN = 1.",
         C_STEP_F, C_STEP_E),
        ("LINEAL_BANDES_N", "condición: manzana alargada o sin frentes",
         "Bandas paralelas al eje con parámetros\nL, F, C y k; secuencia 001…N reproducible.",
         "#FFF2CC", "#BF8F00"),
    ]
    y = H - 1.55
    mh, mgap = 1.55, 0.42
    # centrar la columna de metodos respecto de la columna de etapas
    total_met = 3 * mh + 2 * mgap
    y_etapas_fin = (H - 1.55) - 7 * (bh + gap) + gap
    y = (H - 1.55 + y_etapas_fin) / 2 + total_met / 2
    for i, (nom, cond, det, fc, ec) in enumerate(metodos):
        ax.add_patch(Rectangle((rx, y - mh), rw, mh, facecolor=fc,
                               edgecolor=ec, lw=1.4, zorder=3))
        ax.text(rx + 0.20, y - 0.32, nom, ha="left", va="center",
                fontsize=10.5, fontweight="bold", color="#1A1A1A", zorder=4)
        ax.text(rx + 0.20, y - 0.66, cond, ha="left", va="center",
                fontsize=7.4, style="italic", color="#404040", zorder=4)
        ax.text(rx + 0.20, y - 1.10, det, ha="left", va="center",
                fontsize=7.6, color="#1A1A1A", zorder=4, linespacing=1.4)
        if i < len(metodos) - 1:
            down_arrow(ax, rx + rw / 2, y - mh, y - mh - mgap * 0.55)
        y -= (mh + mgap)

    # conector etapa 3 -> panel de metodos
    y3 = H - 1.55 - 2 * (bh + gap) - bh / 2
    ax.plot([lx + lw, rx], [y3, y3], color=C_ARROW, lw=1.6, zorder=2)
    ax.add_patch(FancyArrowPatch((rx - 0.30, y3), (rx, y3), arrowstyle="-|>",
                                 mutation_scale=13, lw=1.6, color=C_ARROW,
                                 zorder=3, shrinkA=0, shrinkB=0))
    ax.text((lx + lw + rx) / 2, y3 + 0.20, "elige", ha="center", va="bottom",
            fontsize=8, style="italic", color=C_ARROW, zorder=4)

    # --- caja inferior: salida unica ---------------------------------------
    ax.add_patch(Rectangle((0.45, 0.32), 15.10, 1.10, facecolor=C_OK_F,
                           edgecolor=C_OK_E, lw=1.3, zorder=3))
    ax.text(8.0, 0.87,
            "Salida única de los tres métodos: estructura de lote E-1  UBIGEO(6)+COD_SECT(2)+COD_MZN(3)+COD_LOTE(3)  y estructura de\n"
            "predio E-2; validación previa de unicidad e integridad (R-2) y registro de trazabilidad (R-3). Un solo procedimiento,\ntres métodos alternativos seleccionados por el árbol de decisión.",
            ha="center", va="center", fontsize=8.6, color="#1F3864", zorder=4,
            linespacing=1.5)
    return _save(fig, "fig0_procedimiento_unico.png")


if __name__ == "__main__":
    from figuras_e4_extra import _build as _build_extra

    fig7_decision_adopcion, fig8_inicio_recorrido = _build_extra(globals())
    fig7_decision_adopcion()
    fig8_inicio_recorrido()
    fig0_procedimiento_unico()
    fig1_procedimiento_perimetral()
    fig2_procedimiento_bandas()
    fig3_parametros_bandas()
    fig4_escenarios_antes_despues()
    fig5_arbol_decision()
    fig6_lote_vs_predio()
    print("\nDIR:", FIG_DIR)
