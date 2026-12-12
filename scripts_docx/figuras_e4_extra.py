# -*- coding: utf-8 -*-
"""Figuras adicionales del Cuarto Entregable: decision de la DPDFFS y recorrido
perimetral de la Propuesta A. Se importan desde gen_figuras_entregable_4.py."""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle


def _build(ns):
    """Crea las funciones usando la paleta y _save del modulo principal."""
    C_TITLE = ns["C_TITLE"]
    C_RULE = ns["C_RULE"]
    C_TXT = ns["C_TXT"]
    C_ARROW = ns["C_ARROW"]
    C_OK_F = ns["C_OK_F"]
    C_OK_E = ns["C_OK_E"]
    C_NOTE_F = ns["C_NOTE_F"]
    C_NOTE_E = ns["C_NOTE_E"]
    _save = ns["_save"]
    rnd = ns["rnd"]

    def fig7_decision_adopcion():
        W, H = 16.0, 8.8
        fig, ax = plt.subplots(figsize=(W, H))
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")

        ax.text(W / 2, H - 0.36,
                "Criterio de adopción de la DPDFFS: se adopta la Propuesta A y se descarta la "
                "Propuesta B",
                ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)
        ax.plot([0.40, 15.60], [H - 0.72, H - 0.72], color=C_RULE, lw=2.2, zorder=2)

        # ---- bloque ADOPTADA -------------------------------------------------
        axx, ay0, ax1, ay1 = 0.45, 3.35, 7.55, 7.55
        ax.add_patch(Rectangle((axx, ay0), ax1 - axx, ay1 - ay0,
                               facecolor=C_OK_F, edgecolor=C_OK_E, lw=1.6, zorder=1))
        ax.text((axx + ax1) / 2, ay1 - 0.34,
                "PROPUESTA A — codificación perimetral secuencial",
                ha="center", va="center", fontsize=10.5, fontweight="bold", color=C_OK_E,
                zorder=3)
        ax.text((axx + ax1) / 2, ay1 - 0.74, "ADOPTADA COMO MÉTODO ÚNICO DE CODIFICACIÓN",
                ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1F3864",
                zorder=3)
        ax.text(axx + 0.30, ay1 - 1.18,
                "•  Recorrido horario del perímetro desde el norte, conforme a la regla R-1.\n"
                "•  Punto de inicio determinista: frente principal (F_MZN = 1) o, en su\n"
                "    ausencia, el lote más al norte con desempate al oeste.\n"
                "•  Reproducible: no depende de parámetros de diseño calculados sobre\n"
                "    la geometría, sino de una regla de orden verificable en el mapa.\n"
                "•  Coherente con la numeración vigente de las municipalidades y con la\n"
                "    percepción de la cuadra (dirección y localización del predio).\n"
                "•  Renumeración limitada al tramo posterior al punto de inserción o\n"
                "    retirada, con registro de códigos anterior y propuesto (R-3).",
                ha="left", va="top", fontsize=9.4, color=C_TXT, linespacing=1.55, zorder=3)

        # ---- bloque DESCARTADA ------------------------------------------------
        bx0, bx1 = 8.45, 15.55
        ax.add_patch(Rectangle((bx0, ay0), bx1 - bx0, ay1 - ay0,
                               facecolor="#FBE5E5", edgecolor="#B03A3A", lw=1.6, zorder=1))
        ax.text((bx0 + bx1) / 2, ay1 - 0.34,
                "PROPUESTA B — codificación lineal por bandas",
                ha="center", va="center", fontsize=10.5, fontweight="bold", color="#B03A3A",
                zorder=3)
        ax.text((bx0 + bx1) / 2, ay1 - 0.74, "DESCARTADA POR EL EQUIPO DE LA DPDFFS",
                ha="center", va="center", fontsize=11.5, fontweight="bold", color="#7B241C",
                zorder=3)
        ax.text(bx0 + 0.30, ay1 - 1.18,
                "•  Sus parámetros (eje, frente promedio F, capacidad C y número de\n"
                "    bandas k) se calculan sobre la geometría: sin capa de frentes F se\n"
                "    aproxima por área o por raíz del área, y k puede variar entre\n"
                "    ejecutores ante mínimas diferencias en la capa de lotes.\n"
                "•  La reproducibilidad de B depende de la calidad de la información de\n"
                "    entrada, que es la más débil en los ámbitos donde se proponía.\n"
                "•  No es aplicable con lotes a ambos lados del eje, donde A era la\n"
                "    opción recomendada: convivirían dos criterios sin necesidad demostrada.\n"
                "•  Rompe la correspondencia entre código y posición del lote en la cuadra,\n"
                "    afectando referencias prediales ya difundidas (partidas, avisos).",
                ha="left", va="top", fontsize=9.4, color=C_TXT, linespacing=1.55, zorder=3)

        # ---- flecha de decision ---------------------------------------------
        ax.add_patch(FancyArrowPatch((ax1 + 0.06, (ay0 + ay1) / 2),
                                     (bx0 - 0.06, (ay0 + ay1) / 2),
                                     arrowstyle="-|>", mutation_scale=17, lw=2.0,
                                     color="#B03A3A", zorder=4))
        ax.text((ax1 + bx0) / 2, (ay0 + ay1) / 2 + 0.24, "la B se",
                ha="center", va="bottom", fontsize=8.6, style="italic",
                color="#B03A3A", fontweight="bold", zorder=5)
        ax.text((ax1 + bx0) / 2, (ay0 + ay1) / 2 - 0.24, "descarta",
                ha="center", va="top", fontsize=8.6, style="italic",
                color="#B03A3A", fontweight="bold", zorder=5)

        # ---- caja inferior: caso degenerado ----------------------------------
        ax.add_patch(Rectangle((0.45, 1.35), 15.10, 1.45,
                               facecolor=C_NOTE_F, edgecolor=C_NOTE_E, lw=1.3, zorder=1))
        ax.text(8.0, 2.44,
                "Caso degenerado de la Propuesta A: grupo con un solo lote (N = 1)",
                ha="center", va="center", fontsize=10.2, fontweight="bold",
                color="#1F3864", zorder=3)
        ax.text(8.0, 1.85,
                "No hay orden que decidir: el único lote recibe el código 001 de manera fija, "
                "sin recorrido y sin renumeración. Se registra como método TRIVIAL\n"
                "(mismo procedimiento, etapas 1, 2 y de la 5 a la 8; la etapa 3 resuelve el "
                "inicio y la etapa 4 no aplica).",
                ha="center", va="center", fontsize=9.2, color=C_TXT, linespacing=1.5, zorder=3)

        # ---- caja inferior 2: salida -----------------------------------------
        ax.add_patch(Rectangle((0.45, 0.32), 15.10, 0.85,
                               facecolor=C_OK_F, edgecolor=C_OK_E, lw=1.3, zorder=1))
        ax.text(8.0, 0.74,
                "Salida única: estructura de lote E-1  UBIGEO(6)+COD_SECT(2)+COD_MZN(3)+COD_LOTE(3)"
                "  y estructura de predio E-2; validación previa de unicidad e\n"
                "integridad (R-2) y registro de trazabilidad (R-3). Un solo criterio de "
                "codificación para las cuatro municipalidades.",
                ha="center", va="center", fontsize=9.2, color="#1F3864",
                linespacing=1.5, zorder=3)
        return _save(fig, "fig7_decision_adopcion.png")

    def fig8_inicio_recorrido():
        W, H = 13.0, 9.4
        fig, ax = plt.subplots(figsize=(W, H))
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")

        ax.text(W / 2, H - 0.36,
                "Punto de inicio y recorrido perimetral (regla R-1) — Propuesta A",
                ha="center", va="center", fontsize=15, fontweight="bold", color=C_TITLE)
        ax.plot([0.40, W - 0.40], [H - 0.72, H - 0.72], color=C_RULE, lw=2.2, zorder=2)

        # --- manzana ---------------------------------------------------------
        mx0, my0, mx1, my1 = 2.60, 2.05, 10.40, 7.45
        ax.add_patch(Rectangle((mx0, my0), mx1 - mx0, my1 - my0,
                               facecolor="#FFFFFF", edgecolor="#404040", lw=1.8, zorder=1))
        ax.text((mx0 + mx1) / 2, (my0 + my1) / 2, "MANZANA\n(manos de terreno)",
                ha="center", va="center", fontsize=11, color="#A6A6A6",
                linespacing=1.4, zorder=2)

        # lotes alrededor del perimetro (sin solapes)
        top_n, bot_n, side_n = 4, 4, 2
        pad = 0.16
        h_row = 0.95          # alto de la fila norte y de la sur
        w_col = 1.00          # ancho de las columnas este y oeste
        lots = []
        # fila norte (oeste -> este), de esquina a esquina
        w = (mx1 - mx0 - 2 * pad - (top_n - 1) * pad) / top_n
        y_top = my1 - pad - h_row
        for i in range(top_n):
            x = mx0 + pad + i * (w + pad)
            lots.append(("N%d" % i, x, y_top, w, h_row))
        # columna este (norte -> sur), entre filas
        y_e0 = my0 + pad + h_row + pad
        span = y_top - pad - y_e0
        h_side = (span - (side_n - 1) * pad) / side_n
        for i in range(side_n):
            y = y_e0 + i * (h_side + pad) + (span - (side_n * h_side + (side_n - 1) * pad)) / 2
            lots.append(("E%d" % i, mx1 - pad - w_col, y, w_col, h_side))
        # fila sur (este -> oeste)
        y_bot = my0 + pad
        for i in range(bot_n):
            x = mx1 - pad - (i + 1) * w - i * pad
            lots.append(("S%d" % i, x, y_bot, w, h_row))
        # columna oeste (sur -> norte)
        for i in range(side_n):
            y = y_e0 + i * (h_side + pad) + (span - (side_n * h_side + (side_n - 1) * pad)) / 2
            lots.append(("O%d" % i, mx0 + pad, y, w_col, h_side))

        # numeracion en sentido horario arrancando en la esquina noroeste
        order = (["N%d" % i for i in range(top_n)] +
                 ["E%d" % i for i in range(side_n)] +
                 ["S%d" % i for i in range(bot_n)] +
                 ["O%d" % i for i in range(side_n)])
        start = order[0]
        centers = {}
        for key, x, y, ww, hh in lots:
            ax.add_patch(Rectangle((x, y), ww, hh,
                                   facecolor="#DBE8C4", edgecolor="#548235", lw=1.2, zorder=3))
            centers[key] = (x + ww / 2, y + hh / 2)
        for idx, key in enumerate(order):
            cx, cy = centers[key]
            ax.text(cx, cy, "%03d" % (idx + 1), ha="center", va="center",
                    fontsize=9.5, fontweight="bold",
                    color="#1F3864" if key != start else "#C00000", zorder=4)

        # punto de partida
        cx, cy = centers[start]
        ax.plot([cx], [cy], marker="o", ms=16, mfc="none", mec="#C00000", mew=2.4, zorder=6)
        ax.annotate("Lote de partida\nF_MZN = 1 (frente principal)\no lote más al norte",
                    xy=(cx, cy), xytext=(0.62, 8.15),
                    fontsize=9.6, fontweight="bold", color="#C00000",
                    ha="left", va="center", linespacing=1.4,
                    arrowprops=dict(arrowstyle="-|>", color="#C00000", lw=1.7),
                    zorder=6)

        # flechas del recorrido
        for i in range(len(order) - 1):
            p0 = centers[order[i]]
            p1 = centers[order[i + 1]]
            ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>",
                                         mutation_scale=13, lw=1.5, color=C_ARROW,
                                         shrinkA=16, shrinkB=16, zorder=5))
        # cierre: ultimo -> primero
        p0 = centers[order[-1]]
        p1 = centers[order[0]]
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=13,
                                     lw=1.5, color="#C00000", shrinkA=16, shrinkB=22,
                                     linestyle=(0, (5, 3)), zorder=5))
        ax.text((p0[0] + p1[0]) / 2 + 0.32, (p0[1] + p1[1]) / 2,
                "cierre: lote anterior\nal de partida", ha="left", va="center",
                fontsize=9, color="#C00000", linespacing=1.4, zorder=6)

        # rosa de los vientos
        nx, ny = 1.45, 5.05
        ax.annotate("", xy=(nx, ny + 0.85), xytext=(nx, ny),
                    arrowprops=dict(arrowstyle="-|>", color="#404040", lw=2.0))
        ax.text(nx, ny + 1.00, "N", ha="center", va="bottom", fontsize=12,
                fontweight="bold", color="#404040")
        ax.text(nx, ny - 0.40, "inicio\nen el norte", ha="center", va="top",
                fontsize=8.6, color="#404040", linespacing=1.4)

        # reglas
        ax.add_patch(Rectangle((0.45, 0.35), W - 0.90, 1.42,
                               facecolor="#DEEBF7", edgecolor="#2E75B6", lw=1.3, zorder=1))
        ax.text(0.75, 1.52,
                "Reglas del recorrido (regla R-1)", ha="left", va="center",
                fontsize=10, fontweight="bold", color="#1F4E79", zorder=3)
        ax.text(0.75, 1.18,
                "1.  Lote de partida: el que colinda con el frente principal de la manzana "
                "(F_MZN = 1 del arancel); en su ausencia, el lote más al norte, desempatado "
                "hacia el oeste.",
                ha="left", va="center", fontsize=9.0, color=C_TXT, zorder=3)
        ax.text(0.75, 0.87,
                "2.  Sentido del recorrido: horario, de manera continua, hasta cerrar en el "
                "lote anterior al de partida; el código se reinicia en 001 en cada grupo.",
                ha="left", va="center", fontsize=9.0, color=C_TXT, zorder=3)
        ax.text(0.75, 0.56,
                "3.  Lotes sin frente directo a la vía (interiores o con acceso por callejón): "
                "se numeran en el orden en que se alcanzan, sin romper la continuidad 001…N.",
                ha="left", va="center", fontsize=9.0, color=C_TXT, zorder=3)
        return _save(fig, "fig8_inicio_recorrido.png")

    return fig7_decision_adopcion, fig8_inicio_recorrido
