# -*- coding: utf-8 -*-
"""Genera el DOCX del Cuarto Entregable (actividad g de los TDR).

Parte del DOCX del Segundo Entregable (misma plantilla que uso el script del
Tercer Entregable): conserva portada, indice (TOC), secciones, pie con
numeracion y estilos; reemplaza el cuerpo del informe.

A diferencia del Tercer Entregable -que presentaba DOS propuestas comparadas y
los casos de aplicacion- este informe presenta la PROPUESTA METODOLOGICA
AJUSTADA Y FINAL: un unico procedimiento con tres metodos alternativos,
autocontenido, tal como exige la actividad g) de los TDR.

No incluye matriz de seguimiento de observaciones: ese registro es un
artefacto interno de control de calidad y no forma parte del contenido del
informe tecnico.

Las figuras se generan antes con gen_figuras_entregable_4.py; los cuatro
mapas cartograficos (Anexo 03) se reutilizan del Tercer Entregable.
"""
import copy
import os

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, RGBColor, Twips

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTILLA = os.path.join(
    BASE, "informes",
    "INFORME_ENTREGABLE_2_IDENTIFICACION_INCONSISTENCIAS_Y_ESTANDARIZACION_CODIFICACION.docx",
)
SALIDA = os.path.join(
    BASE, "informes",
    "INFORME_ENTREGABLE_4_PROPUESTA_METODOLOGICA_AJUSTADA_ESTANDARIZACION_CODIFICACION.docx",
)

FIG_DIR = os.path.join(os.environ.get("TEMP", "."), "opencode", "figuras_e4")
MAPS_DIR = os.path.join(os.environ.get("TEMP", "."), "opencode", "e4_assets")

ANCHO_TABLA = 8280

doc = docx.Document(PLANTILLA)

# --- numPr de lista tomado de la plantilla --------------------------------
TPL_NUMPR = None
for _p in doc.paragraphs:
    _pPr = _p._p.find(qn("w:pPr"))
    if (_p.style.name == "List Paragraph" and _pPr is not None
            and _pPr.find(qn("w:numPr")) is None):
        continue
    if _p.style.name == "List Paragraph" and _pPr is not None:
        _n = _pPr.find(qn("w:numPr"))
        if _n is not None:
            TPL_NUMPR = copy.deepcopy(_n)
            break
assert TPL_NUMPR is not None, "no se encontro numPr en la plantilla"


def _set_text(p, texto):
    runs = p.runs
    if runs:
        runs[0].text = texto
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        p.add_run(texto)


for _p in doc.paragraphs:
    if _p.style.name == "Title":
        _set_text(_p, "INFORME DEL CUARTO ENTREGABLE")
    elif _p.style.name == "Heading 4" and _p.text.strip().startswith("Lima,"):
        _set_text(_p, "Lima, 04 de enero del 2027")

# --- eliminar el cuerpo del informe 2 (desde "Introducción" hasta sectPr) --
_cuerpo = doc.element.body
_kids = list(_cuerpo)
_start = None
for i, _ch in enumerate(_kids):
    if _ch.tag == qn("w:p"):
        _pPr = _ch.find(qn("w:pPr"))
        if _pPr is not None:
            _ps = _pPr.find(qn("w:pStyle"))
            if _ps is not None and _ps.get(qn("w:val")) == "Ttulo1":
                _start = i
                break
assert _start is not None, "no se encontro el Heading 1 de Introduccion"
assert _kids[-1].tag == qn("w:sectPr"), "el ultimo hijo debe ser sectPr"
for _ch in _kids[_start:-1]:
    _cuerpo.remove(_ch)


# =========================================================================
def para(texto, estilo="Body Text", negrita=False):
    p = doc.add_paragraph(style=estilo)
    if texto:
        r = p.add_run(texto)
        r.bold = negrita
    return p


def titulo(texto, nivel=1):
    return doc.add_heading(texto, level=nivel)


def lista(textos):
    for t in textos:
        p = doc.add_paragraph(style="List Paragraph")
        pPr = p._p.get_or_add_pPr()
        pPr.append(copy.deepcopy(TPL_NUMPR))
        p.add_run(t)


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), v)
    return e


def _ancho_columnas(n, weights):
    if weights is None:
        weights = [1] * n
    s = sum(weights)
    w = [int(ANCHO_TABLA * x / s) for x in weights]
    w[-1] += ANCHO_TABLA - sum(w)
    return w


def tabla(caption, headers, rows, weights=None):
    p = doc.add_paragraph(style="Body Text")
    pf = p.paragraph_format
    pf.keep_with_next = True
    pf.space_before = Twips(200)
    pf.space_after = Twips(80)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.bold = True

    n = len(headers)
    widths = _ancho_columnas(n, weights)
    t = doc.add_table(rows=1 + len(rows), cols=n)
    tbl = t._tbl

    tblPr = tbl.find(qn("w:tblPr"))
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl.insert(0, tblPr)
    for child in list(tblPr):
        tblPr.remove(child)
    tblPr.append(_el("w:tblStyle", val="TableNormal"))
    tblPr.append(_el("w:tblW", w=str(ANCHO_TABLA), type="dxa"))
    tblPr.append(_el("w:tblInd", w="720", type="dxa"))
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_el("w:" + edge, val="single", sz="4", space="0",
                           color="000000"))
    tblPr.append(borders)
    tblPr.append(_el("w:tblLayout", type="fixed"))
    tblPr.append(_el("w:tblLook", val="01E0", firstRow="1", lastRow="1",
                     firstColumn="1", lastColumn="1", noHBand="0",
                     noVBand="0"))

    grid = tbl.find(qn("w:tblGrid"))
    for gc, wd in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(wd))

    for ri, rowdata in enumerate([headers] + rows):
        tr = t.rows[ri]._tr
        trPr = OxmlElement("w:trPr")
        trPr.append(OxmlElement("w:cantSplit"))
        if ri == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        tr.insert(0, trPr)
        for ci, val in enumerate(rowdata):
            cell = t.rows[ri].cells[ci]
            tc = cell._tc
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                tc.insert(0, tcPr)
            # reemplazar (no duplicar) el tcW que crea python-docx: un tcW
            # duplicado es OOXML invalido y Word iguala los anchos al guardar.
            for _dup in tcPr.findall(qn("w:tcW")):
                tcPr.remove(_dup)
            tcPr.insert(0, _el("w:tcW", w=str(widths[ci]), type="dxa"))
            if ri == 0:
                tcPr.append(_el("w:shd", val="clear", color="auto",
                                fill="1F3863"))
            cp = cell.paragraphs[0]
            cp.style = "Table Paragraph"
            if ri > 0:
                cp.paragraph_format.space_before = Twips(3)
            pPr = cp._p.get_or_add_pPr()
            rPr = pPr.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                pPr.append(rPr)
            if ri == 0:
                rPr.append(OxmlElement("w:b"))
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), "20" if ri == 0 else "18")
            rPr.append(sz)
            run = cp.add_run(str(val))
            if ri == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    para("")
    return t


def figura(nombre, caption, ancho=5.91, subdirectorio=FIG_DIR):
    """Inserta una imagen centrada seguida de su pie (mismo estilo que el E3)."""
    path = os.path.join(subdirectorio, nombre)
    assert os.path.exists(path), "no existe la figura: " + path
    p = doc.add_paragraph(style="Body Text")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Inches(ancho))
    c = doc.add_paragraph(style="Body Text")
    # keep_together: el pie entero va en la misma pagina que la imagen
    c.paragraph_format.keep_together = True
    c.add_run(caption)
    return p


# =========================================================================
# CONTENIDO — PROPUESTA METODOLOGICA AJUSTADA (actividad g)
# =========================================================================
titulo("Introducción", 1)
para(
    "El presente informe técnico corresponde al Cuarto y último Entregable del servicio de "
    "consultoría denominado “Servicio de elaboración de propuesta metodológica y estandarización "
    "de codificación de predios”, desarrollado para el Ministerio de Economía y Finanzas (MEF), "
    "bajo la supervisión de la Dirección de Política de Descentralización Fiscal y Finanzas "
    "Subnacionales (DPDFFS) de la DGPMACDF."
)
para(
    "El informe da cumplimiento a la actividad g) de los Términos de Referencia: validar y ajustar "
    "la propuesta metodológica en coordinación con el equipo de la DPDFFS, incorporando las "
    "observaciones y recomendaciones formuladas durante su validación. Con ello se cierra el "
    "ciclo de los cuatro entregables previstos en los TDR."
)
para(
    "El producto que se presenta es la propuesta metodológica ajustada y final para la "
    "estandarización de la codificación de lotes y predios. Se trata de un documento autocontenido: "
    "describe por completo la estructura de datos, los componentes, las reglas, el procedimiento "
    "de codificación, los tres métodos alternativos con sus condiciones de uso y sus parámetros, "
    "y la verificación realizada en las cuatro municipalidades del servicio. No requiere consultar "
    "entregables anteriores para ser aplicado."
)
para(
    "La propuesta fue validada con el equipo de la DPDFFS en dos rondas —el 27 y el 30 de "
    "noviembre de 2026—, cuyas observaciones se agruparon en cuatro bloques: claridad del "
    "lenguaje, alcance del código de identificación, terminología técnica y evidencia gráfica. "
    "Todas se incorporaron en la versión que aquí se presenta: el texto se redactó en lenguaje "
    "comprensible para lectores no especializados, se precisó que el código pertenece al lote y "
    "no al predio, se unificó la terminología y se completó la evidencia gráfica de la "
    "metodología y de sus escenarios de aplicación."
)
para(
    "El punto de partida son los elementos de estandarización definidos en el Segundo Entregable "
    "—las estructuras de lote (E-1) y de predio (E-2), los componentes territorial (C-1), de "
    "identificación (C-2) y de predio (C-3), y las reglas de secuenciamiento (R-1), de unicidad e "
    "integridad (R-2) y de selección documentada del criterio de orden (R-3)—, sobre los cuales el "
    "Tercer Entregable formuló dos opciones metodológicas comparadas. El presente entregable "
    "consolida esas opciones en un único procedimiento con tres métodos alternativos, seleccionados "
    "por un árbol de decisión y sostenidos por parámetros objetivos y reproducibles."
)
para(
    "El informe se organiza en cuatro bloques: los fundamentos de la codificación estandarizada, el "
    "procedimiento único con sus tres métodos, los ajustes de alcance y de terminología derivados "
    "de la validación, y la verificación de la propuesta en las cuatro municipalidades. Las "
    "figuras 1 a 7 ilustran cada componente y los Anexos 01 a 03 aportan el registro de "
    "trazabilidad, la ficha geométrica de referencia y la evidencia cartográfica."
)

titulo("Objetivos", 1)
titulo("Generales", 2)
para(
    "Presentar la propuesta metodológica ajustada para la estandarización de la codificación de "
    "lotes y predios, incorporando las observaciones y recomendaciones formuladas durante la "
    "validación con el equipo de la DPDFFS, de conformidad con la actividad g) de los Términos de "
    "Referencia, como informe técnico final del servicio."
)
titulo("Objetivos Específicos", 2)
lista([
    "Consolidar las dos opciones metodológicas del Tercer Entregable en un único procedimiento "
    "de codificación con tres métodos alternativos: TRIVIAL, PERIMETRAL_N y LINEAL_BANDES_N.",
    "Establecer parámetros objetivos y reproducibles en la metodología por bandas, de modo que "
    "cualquier ejecutor obtenga exactamente la misma secuencia 001…N a partir de la misma capa "
    "de lotes.",
    "Precisar el alcance del código de identificación —el código pertenece al lote y no al "
    "predio— y documentar la relación lote–predio con el segmento SUB_LOTE.",
    "Unificar la terminología del documento y redactarlo en un lenguaje comprensible para "
    "lectores no especializados, sin perder rigor técnico.",
    "Completar la evidencia gráfica de la metodología: procedimiento, selección del método, "
    "parámetros de las bandas, relación lote–predio y escenarios de gestión predial antes y "
    "después.",
    "Verificar la propuesta ajustada en las cuatro municipalidades del servicio y dejar registro "
    "de trazabilidad conforme a la regla R-3.",
])

titulo("Alcance y limitaciones", 1)
titulo("Alcance", 2)
para(
    "El presente entregable comprende la propuesta metodológica ajustada y final. Los aspectos "
    "concretos sobre los que recae son los siguientes:"
)
lista([
    "Los fundamentos de la codificación estandarizada: estructuras E-1 y E-2, componentes C-1, "
    "C-2 y C-3 y reglas R-1, R-2 y R-3 (actividad g).",
    "El procedimiento único de codificación, con sus siete etapas comunes a los tres métodos.",
    "Los tres métodos de numeración —TRIVIAL, PERIMETRAL_N y LINEAL_BANDES_N—, sus condiciones "
    "geométricas de uso y su registro.",
    "Los parámetros objetivos de reproducibilidad de la metodología por bandas (eje principal, "
    "frente promedio, capacidad de banda y número de bandas).",
    "El alcance del código de identificación y la relación lote–predio con el segmento SUB_LOTE.",
    "Los escenarios de gestión predial —subdivisión, acumulación y modificación— y su efecto "
    "sobre la secuencia numérica.",
    "La verificación de la propuesta en Santiago de Surco (150140), Lima (150101), Purús (250401) "
    "y Lámud (010501), y su concordancia con la actividad g) de los TDR.",
])
para(
    "Quedan fuera del alcance la implementación técnica de la propuesta en la Plataforma, la "
    "modificación de la base de datos o de las capas de información, la recodificación real de las "
    "cuatro municipalidades y cualquier decisión que exceda el ámbito normativo de la DPDFFS."
)
titulo("Limitaciones", 2)
para("Este entregable estuvo sujeto a las siguientes limitaciones:")
lista([
    "La propuesta ajustada incorpora las observaciones registradas por escrito por el equipo de "
    "la DPDFFS durante las dos rondas de validación; no incorpora observaciones no registradas.",
    "Los resultados de verificación son ejemplos ilustrativos elaborados sobre la información "
    "disponible en el entorno de trabajo del servicio; no se ejecutó ninguna recodificación sobre "
    "la Plataforma ni sobre las capas de las municipalidades.",
    "La disponibilidad de la capa de frentes o arancel (CF_ARANCEL) sigue siendo irregular; en "
    "los ámbitos sin ella se aplica la regla de excepción prevista en R-1 y la variante del "
    "frente promedio descrita en la metodología por bandas.",
    "La evidencia cartográfica del Anexo 03 corresponde a los mapas exportados del entorno de "
    "trabajo del servicio; su regeneración requiere los documentos de mapa (.mxd) y las "
    "geodatabases de lotes, que forman parte de dicho entorno.",
    "Las cifras de grupos y lotes provienen de la información caracterizada en el Segundo "
    "Entregable; no se realizó una re-verificación cuantitativa nacional.",
])

titulo("Principales Productos", 1)
para(
    "De acuerdo con el cronograma establecido para la ejecución del servicio, el presente "
    "entregable corresponde al desarrollo del siguiente producto:"
)
tabla(
    "Tabla 1. Producto correspondiente al Cuarto Entregable.",
    ["N.°", "PRODUCTO", "INICIO", "FIN"],
    [[
        "1",
        "Informe técnico final que incluya la propuesta metodológica ajustada para la "
        "estandarización de la codificación de lotes y predios, incorporando las observaciones y "
        "recomendaciones formuladas durante su validación con el equipo de la DPDFFS, conforme a "
        "la actividad g) de los TDR.",
        "04/01/2027",
        "02/02/2027",
    ]],
    weights=[6, 66, 14, 14],
)

titulo("Desarrollo de actividades", 1)
para(
    "La actividad g) consistió en validar y ajustar la propuesta metodológica en coordinación con "
    "el equipo de la DPDFFS. El ajuste se aplicó sobre las dos opciones formuladas en el Tercer "
    "Entregable y desembocó en la versión final que se presenta en este informe: un procedimiento "
    "único, autocontenido y con parámetros verificables."
)

titulo("ACTIVIDAD G): PROPUESTA METODOLÓGICA AJUSTADA", 2)
para(
    "La propuesta ajustada conserva sin cambios la arquitectura de salida y los controles "
    "definidos en el Segundo Entregable: sigue produciendo la estructura de lote E-1 y la "
    "estructura de predio E-2, se valida con la regla de unicidad e integridad (R-2) y se registra "
    "con la regla de selección documentada (R-3). Lo que el ajuste consolida es el modo de elegir "
    "el criterio de orden: en lugar de dos propuestas paralelas comparables, queda un único "
    "procedimiento con tres métodos alternativos, seleccionados por un árbol de decisión y "
    "sostenidos por parámetros objetivos. También se precisó el alcance del código, se unificó la "
    "terminología y se completó la evidencia gráfica."
)

titulo("Fundamentos de la codificación estandarizada", 3)
para(
    "La propuesta se apoya en ocho elementos ya definidos y aprobados: dos estructuras de datos, "
    "tres componentes y tres reglas. Ninguno se modifica en este entregable; todos se aplican tal "
    "como fueron definidos. La tabla siguiente resume qué es cada elemento y qué papel cumple en "
    "la codificación ajustada."
)
tabla(
    "Tabla 2. Elementos de estandarización que sustentan la propuesta ajustada.",
    ["Elemento", "Denominación", "Uso en la propuesta ajustada"],
    [
        ["E-1", "Estructura jerárquica de segmentos de longitud fija",
         "Formato de salida: UBIGEO (6) + COD_SECT (2) + COD_MZN (3) + COD_LOTE (3), con "
         "SUB_LOTE opcional."],
        ["E-2", "Estructura de predio con clave heredada del lote",
         "Salida en CF_PREDIO: el predio hereda la clave del lote y se identifica con ID_PRED, "
         "COD_PRE, CPU y PARTIDA."],
        ["C-1", "Componente territorial de ubicación",
         "Fija la unidad de numeración: el grupo manzana-sector (COD_SECT + COD_MZN) dentro del "
         "UBIGEO; cada grupo se numera por separado."],
        ["C-2", "Componente de identificación del lote",
         "Produce la secuencia 001…N de tres dígitos dentro de la manzana, reiniciada en cada "
         "grupo."],
        ["C-3", "Componente de predio",
         "Sostiene la relación lote–predio en los casos con predios múltiples y en la "
         "modificación de predios, mediante el segmento SUB_LOTE."],
        ["R-1", "Regla de secuenciamiento perimetral desde el norte",
         "Define el punto de inicio y el orden del método PERIMETRAL_N: frente principal "
         "(F_MZN = 1) o, en su ausencia, el lote más al norte con desempate al oeste."],
        ["R-2", "Regla de unicidad e integridad de la codificación",
         "Control obligatorio previo a la publicación: secuencia 001…N sin vacíos, duplicados ni "
         "huecos, formato de tres dígitos y clave compuesta única."],
        ["R-3", "Regla de seleccion documentada del criterio de orden",
         "Registra el método elegido, la ficha geométrica con los parámetros, la versión de las "
         "reglas y los códigos anterior y propuesto."],
    ],
    weights=[13, 30, 57],
)

titulo("Procedimiento único de codificación", 3)
para(
    "El corazón de la propuesta ajustada es un procedimiento único, común a los tres métodos. "
    "Consta de siete etapas encadenadas, de la preparación del insumo hasta la publicación de la "
    "capa, con un producto y un control en cada etapa. La única decisión que varía es la tercera: "
    "la selección del método, que se resuelve con el árbol de decisión de la regla R-3 y que "
    "determina el orden en que se asignará la secuencia en la etapa 4."
)
figura(
    "fig0_procedimiento_unico.png",
    "Figura 1. Procedimiento único de codificación de lotes y predios: las siete etapas comunes "
    "y los tres métodos alternativos que se seleccionan en la etapa 3 según la geometría del "
    "grupo manzana-sector. Todos ellos producen la misma salida validada (R-2) y registrada (R-3).",
    ancho=6.20,
)
para(
    "El procedimiento se aplica de manera independiente sobre cada grupo manzana-sector: la "
    "numeración nunca cruza los límites del grupo y la validación de integridad se ejecuta "
    "sobre él antes de publicar. Con esto se garantiza que un cambio en un grupo no altere la "
    "codificación de los grupos vecinos."
)

titulo("Selección del criterio de orden", 3)
para(
    "El criterio de orden —es decir, en qué secuencia se asignan los códigos 001…N dentro de la "
    "manzana— es la única variable de la metodología. Antes de la validación, la selección se "
    "presentaba como criterio preliminar; en la versión ajustada queda fijado como árbol de "
    "decisión con condiciones geométricas exactas, de modo que la elección no dependa del criterio "
    "del técnico sino de la forma del grupo. Cada rama indica además qué registro debe quedar "
    "consignado conforme a la regla R-3."
)
figura(
    "fig5_arbol_decision.png",
    "Figura 2. Árbol de decisión de la selección del criterio de orden (regla R-3): ramas "
    "TRIVIAL, PERIMETRAL_N y LINEAL_BANDES_N con sus condiciones geométricas, su registro de "
    "parámetros y la validación previa de unicidad e integridad (R-2).",
    ancho=6.20,
)
tabla(
    "Tabla 3. Métodos de numeración, condiciones de uso y registro.",
    ["Método", "Condición geométrica del grupo", "Registro exigido (R-3)"],
    [
        ["TRIVIAL", "El grupo tiene un solo lote (N = 1).",
         "Método, ámbito, fecha y versión de reglas. Sin renumeración: código 001 fijo."],
        ["PERIMETRAL_N",
         "Manzana regular o compacta, con información de frentes disponible.",
         "Método, ficha geométrica (orientación y punto de inicio), fecha, versión de reglas y "
         "códigos anterior y propuesto."],
        ["LINEAL_BANDES_N",
         "Manzana alargada o lineal, o ámbito sin capa de frentes.",
         "Método, ficha geométrica con L, rumbo, F, C y k y sentido de lectura, fecha, versión "
         "de reglas y códigos anterior y propuesto."],
    ],
    weights=[22, 38, 40],
)
para(
    "La combinación de las tres ramas hace que la propuesta opere como un único procedimiento con "
    "métodos alternativos, y no como procesos distintos: cualquiera de ellas produce exactamente "
    "el mismo formato de salida, se valida con los mismos controles y se registra de la misma "
    "manera. La diferencia se reduce al orden de numeración y a los insumos requeridos."
)

titulo("Método PERIMETRAL_N", 3)
para(
    "El método PERIMETRAL_N numera los lotes recorriendo la manzana por su perímetro en sentido "
    "horario, iniciando en el norte. Es la formalización de la práctica catastral tradicional "
    "reconocida en el Primer Entregable, y produce códigos reconocibles sobre el mapa, coherentes "
    "con la numeración ya existente en los ámbitos consolidados."
)
figura(
    "fig1_procedimiento_perimetral.png",
    "Figura 3. Método PERIMETRAL_N: recorrido perimetral horario desde el norte, con asignación "
    "de la secuencia 001…N en el orden del recorrido y punto de inicio fijado por la regla R-1.",
    ancho=6.20,
)
titulo("Ventajas", 4)
lista([
    "Formaliza la práctica catastral tradicional, de modo que los códigos nuevos son "
    "reconocibles para quienes ya operan con la numeración existente.",
    "Exige la capa de frentes o arancel cuando existe, lo que fija el punto de inicio de manera "
    "objetiva y reduce la discrecionalidad del técnico.",
    "El control de unicidad e integridad (R-2) es directo: la secuencia del grupo debe ser "
    "exactamente 001…N.",
])
titulo("Limitaciones", 4)
lista([
    "En manzanas alargadas o lineales puede producir códigos que no coinciden con la percepción "
    "local del orden, con saltos entre frentes opuestos.",
    "Depende de la disponibilidad de la capa de frentes; sin ella se aplica la regla de excepción "
    "(lote más al norte), que es menos precisa.",
    "Ante una subdivisión o acumulación, la renumeración se extiende a todos los lotes situados "
    "después del punto de inserción o retirada en el orden del recorrido.",
])
para(
    "Ámbito de aplicación recomendado: manzanas regulares o compactas, con tejido consolidado y "
    "con información de frentes disponibles; ámbitos con historial de numeración tradicional."
)

titulo("Método LINEAL_BANDES_N", 3)
para(
    "El método LINEAL_BANDES_N divide la manzana en bandas o filas paralelas a su eje principal y "
    "numera los lotes leyendo una banda completa antes de pasar a la siguiente, continuando la "
    "secuencia 001…N sin reiniciar en cada banda. Responde a la geometría de las manzanas "
    "alargadas y a los ámbitos sin capa de frentes, y es la respuesta directa a la observación "
    "sobre criterios alternativos que hoy se aplican de manera no formalizada."
)
figura(
    "fig2_procedimiento_bandas.png",
    "Figura 4. Método LINEAL_BANDES_N: división de la manzana en bandas paralelas al eje "
    "principal y lectura de cada banda completa antes de pasar a la siguiente, con los parámetros "
    "objetivos que hacen reproducible la secuencia 001…N.",
    ancho=6.20,
)
para(
    "La condición esencial de este método es la reproducibilidad: dos técnicos distintos, "
    "partiendo de la misma capa de lotes, deben obtener exactamente la misma secuencia. Para "
    "lograrlo, cada decisión de diseño que antes quedaba a criterio del operador queda fijada en "
    "parámetros explícitos, calculados sobre la geometría de la manzana y registrados en su ficha "
    "geométrica."
)
figura(
    "fig3_parametros_bandas.png",
    "Figura 5. Parámetros objetivos de la metodología por bandas: eje principal (L y rumbo), "
    "frente promedio (F), capacidad de banda (C = L / F) y número de bandas (k = ⌈N / C⌉), con "
    "las reglas de lectura y de desempate.",
    ancho=6.20,
)
tabla(
    "Tabla 4. Parámetros de la metodología por bandas y su registro (regla R-3).",
    ["PARÁMETRO", "CÁLCULO", "SENTIDO EN LA CODIFICACIÓN"],
    [
        ["Eje principal",
         "Mínimo rectángulo envolvente del polígono de la manzana: longitud L (metros) y rumbo "
         "(N–S u O–E).",
         "Define la orientación de las bandas y el sentido en que se lee cada una."],
        ["Frente promedio (F)",
         "F = suma de los frentes de los lotes / N. Sin capa de frentes: F = área promedio / "
         "profundidad media; en su defecto F = raíz cuadrada del área promedio.",
         "Convierte la geometría de la manzana en un número de lotes por banda."],
        ["Capacidad de banda (C)",
         "C = parte entera de L / F.",
         "Máximo número de lotes que caben a lo largo del eje en una sola banda."],
        ["Número de bandas (k)",
         "k = techo de N / C. Si la cartografía base muestra un número distinto de filas, prima "
         "la fila identificable y la diferencia se anota en la ficha geométrica.",
         "Determina cuántas bandas se abren y cuántos lotes recibe cada una."],
        ["Sentido de lectura",
         "Bandas de menor a mayor coordenada perpendicular al eje; dentro de cada banda, de "
         "menor a mayor coordenada a lo largo del eje (O→E o N→S según el rumbo).",
         "Fija el orden en que se asigna la secuencia 001…N sin reiniciar en cada banda."],
        ["Desempate",
         "Coordenadas iguales: vértice más al oeste (o más al norte si el eje es N–S), luego "
         "código anterior y, si subsiste la igualdad, el identificador del registro (ID).",
         "Garantiza un único orden posible ante lotes geométricamente equivalentes."],
    ],
    weights=[18, 47, 35],
)
para(
    "Con estos seis valores registrados en la ficha geométrica del grupo —L, rumbo, F, C, k y el "
    "sentido de lectura, junto con el método y la fecha— la secuencia 001…N se vuelve a calcular "
    "de forma idéntica por cualquier ejecutor. Es la condición que convierte a este método en "
    "verificable y no solo en descriptivo."
)

titulo("Alcance del código y relación lote–predio", 3)
para(
    "Un aspecto central aclarado durante la validación es el alcance del código de identificación. "
    "La codificación de predios genera en realidad códigos de lote: la secuencia 001…N se asigna "
    "sobre los lotes de la manzana, y el predio —la unidad jurídica o económica— hereda la clave "
    "de ese lote y se identifica con sus propios atributos. Cuando un mismo lote contiene más de "
    "un predio, la distinción se resuelve con el segmento SUB_LOTE, que identifica al predio "
    "dentro del lote sin tocar la numeración."
)
figura(
    "fig6_lote_vs_predio.png",
    "Figura 6. Relación lote–predio: el código de codificación (COD_LOTE) se asigna al lote y el "
    "predio se identifica con ID_PRED, COD_PRE, CPU y PARTIDA; SUB_LOTE es opcional y solo se usa "
    "cuando hay más de un predio en el lote.",
    ancho=6.20,
)
para(
    "La regla queda formulada de manera expresa: el código de codificación se asigna siempre al "
    "lote y nunca al predio; SUB_LOTE es opcional y solo identifica al predio cuando hay más de "
    "uno en el lote; si el lote tiene un solo predio no se usa; y la modificación que agrega un "
    "predio no cambia el COD_LOTE ni renumera la manzana. La PARTIDA, por su parte, es la clave "
    "registral del predio en el registro de la propiedad: se conserva como atributo de "
    "trazabilidad del predio, pero no interviene en la codificación de lotes."
)

titulo("Escenarios de gestión predial", 3)
para(
    "La metodología debe seguir siendo válida cuando la realidad cambia la forma de la manzana. "
    "Los tres escenarios de gestión predial que la práctica registra con mayor frecuencia —"
    "subdivisión, acumulación y modificación— tienen efectos distintos sobre la secuencia numérica, "
    "y la propuesta ajustada define para cada uno el tratamiento correspondiente."
)
tabla(
    "Tabla 5. Escenarios de gestión predial y su efecto en la codificación.",
    ["Escenario", "Definición", "Efecto en la secuencia", "Tratamiento aplicado"],
    [
        ["Subdivisión", "Un lote se divide en dos o más lotes con geometría propia.",
         "Aumenta N del grupo: hay que asignar códigos nuevos.",
         "El lote original conserva su código; el nuevo se inserta en su posición espacial y los "
         "posteriores se renumeran hasta restaurar 001…N (R-2). Registro con código anterior y "
         "propuesto (R-3)."],
        ["Acumulación", "Dos o más lotes vecinos se fusionan en un solo lote.",
         "Disminuye N del grupo: los códigos retirados quedan fuera de secuencia.",
         "El lote sobre el cual se acumulan los demás conserva el código menor; los posteriores "
         "se renumeran salvo que el retirado fuera el último (R-2). Registro del cambio (R-3)."],
        ["Modificación",
         "Cambian los límites o los atributos de un lote o de un predio sin alterar N.",
         "N no cambia: los códigos se conservan.",
         "Se conservan los códigos, se actualiza la geometría o los atributos, se revalida R-2 y "
         "se registra en R-3. Si se incorpora un predio adicional, se asigna SUB_LOTE (C-3)."],
    ],
    weights=[14, 26, 24, 36],
)
figura(
    "fig4_escenarios_antes_despues.png",
    "Figura 7. Escenarios de gestión predial: subdivisión, acumulación y modificación con su "
    "estado antes y después de aplicar la codificación, y el efecto de cada uno sobre la "
    "secuencia 001…N.",
    ancho=6.20,
)
para(
    "De los tres escenarios, la subdivisión y la acumulación son los que alteran la numeración: al "
    "cambiar el número de lotes del grupo obligan a renumerar para restaurar la secuencia "
    "continua que exige la regla de unicidad e integridad (R-2), siempre dentro del grupo afectado "
    "y nunca sobre otros grupos. La modificación, en cambio, conserva los códigos y solo exige "
    "revalidar y registrar el cambio; cuando la modificación es de predios, el segmento SUB_LOTE "
    "resuelve la identificación adicional sin tocar la numeración de lotes."
)

titulo("Verificación en las cuatro municipalidades", 3)
para(
    "La propuesta ajustada se verificó sobre los grupos manzana-sector identificados como "
    "deficientes en el Segundo Entregable, en las cuatro municipalidades del servicio. Los "
    "resultados confirman que el ajuste no altera lo ya obtenido, sino que lo vuelve explicable, "
    "documentado y reproducible: los huecos, los duplicados y los códigos fuera de rango se "
    "corrigen de la misma manera, ahora con el método y sus parámetros registrados."
)
tabla(
    "Tabla 6. Verificación de la propuesta ajustada en las cuatro municipalidades.",
    ["MUNICIPALIDAD (UBIGEO)", "GRUPO DE CASO", "MÉTODO APLICADO", "RESULTADO VERIFICADO"],
    [
        ["Santiago de Surco (150140)", "Sector 14, manzana 006 (N = 25)",
         "PERIMETRAL_N",
         "Secuencia continua 001…025; se cierran los huecos 003, 005, 011, 017 y 026 y se "
         "integra el 030 fuera de rango."],
        ["Lima (150101)", "Sector 01, manzana 087 (N = 16)",
         "LINEAL_BANDES_N",
         "Secuencia 001…016 en dos bandas de ocho lotes; se corrige el inicio en 045 y el hueco "
         "063."],
        ["Purús (250401)", "Sector 01, manzana 015 (N = 3)",
         "PERIMETRAL_N",
         "Secuencia 001, 002 y 003; se resuelve el código 001 duplicado en los tres lotes."],
        ["Lámud (010501)", "Sector 01, manzana 029 (N = 2)",
         "PERIMETRAL_N → TRIVIAL",
         "Secuencia 001 y 002 y, tras la acumulación que deja un solo lote, método TRIVIAL con "
         "código 001 fijo."],
    ],
    weights=[24, 22, 18, 36],
)
para(
    "Las cuatro verificaciones ejercitan las tres ramas del árbol de decisión: PERIMETRAL_N en "
    "Surco y Purús, LINEAL_BANDES_N en Lima y TRIVIAL en Lámud después de la acumulación que "
    "deja un solo lote. La evidencia cartográfica de cada grupo, con la rama aplicada, se "
    "presenta en el Anexo 03 (Figuras 8 a 11)."
)

titulo("Concordancia con los Términos de Referencia", 3)
tabla(
    "Tabla 7. Concordancia con los Términos de Referencia del servicio.",
    ["Actividad TDR", "Contenido exigido", "Sección del informe", "Situación"],
    [
        ["g)",
         "Validar y ajustar la propuesta metodológica en coordinación con el equipo de la DPDFFS, "
         "incorporando las observaciones y recomendaciones formuladas.",
         "Desarrollo de actividades, actividad g) — fundamentos (Tabla 2), procedimiento único "
         "(Figura 1), selección del método (Figura 2 y Tabla 3), métodos (Figuras 3 a 5 y Tabla "
         "4), alcance del código (Figura 6), escenarios (Tabla 5 y Figura 7) y verificación "
         "(Tabla 6).",
         "Cumplida"],
    ],
    weights=[12, 30, 40, 18],
)

titulo("Conclusiones", 1)
para(
    "Del desarrollo de la actividad g) se desprenden las siguientes conclusiones."
)
para(
    "Se validó y ajustó la propuesta metodológica con el equipo de la DPDFFS, en el marco de la "
    "actividad g) de los TDR, en dos rondas de observaciones —el 27 y el 30 de noviembre de "
    "2026—, cuyos cuatro bloques temáticos quedaron incorporados en la versión final: claridad "
    "del lenguaje, alcance del código de identificación, terminología técnica y evidencia "
    "gráfica. Con ello se cumple la actividad g) y se cierra el ciclo de los cuatro entregables "
    "previstos en los TDR."
)
para(
    "El resultado es un único procedimiento de codificación con tres métodos alternativos —"
    "TRIVIAL, PERIMETRAL_N y LINEAL_BANDES_N—, seleccionados por un árbol de decisión con "
    "condiciones geométricas exactas. Con ello se supera la presentación de dos propuestas "
    "paralelas del Tercer Entregable: ya no hay que elegir entre metodologías, sino aplicar el "
    "método que corresponde a la forma de cada grupo, dentro del mismo procedimiento."
)
para(
    "La reproducibilidad quedó asegurada mediante parámetros objetivos en la metodología por "
    "bandas —eje principal (L y rumbo), frente promedio (F), capacidad de banda (C = L / F) y "
    "número de bandas (k = ⌈N / C⌉)—, con reglas explícitas de lectura y de desempate. Cualquier "
    "ejecutor que registre esos valores en la ficha geométrica del grupo reproduce exactamente "
    "la misma secuencia 001…N."
)
para(
    "En materia de alcance del código quedó establecido que el código de codificación pertenece "
    "al lote y no al predio: el predio hereda la clave del lote y se identifica con sus propios "
    "atributos, y el segmento SUB_LOTE es opcional, solo para el caso de predios múltiples. Esta "
    "precisión evita la confusión entre la unidad espacial que se numera y la unidad jurídica que "
    "se registra."
)
para(
    "En materia de lenguaje y terminología se sustituyeron las expresiones ambiguas —“lote "
    "acumulado”, el uso impreciso de SUB_LOTE y la referencia a la partida sin explicar— por "
    "formulaciones explícitas, y el documento se redactó en un lenguaje comprensible para "
    "lectores no especializados sin perder rigor técnico."
)
para(
    "La verificación en las cuatro municipalidades confirma que la propuesta ajustada conserva "
    "los resultados ya obtenidos y los vuelve explicables, documentados y reproducibles, "
    "ejercitando las tres ramas del árbol de decisión. La propuesta queda lista para su "
    "aprobación y para su traslado a la especificación funcional de la Plataforma."
)

titulo("Recomendaciones", 1)
para("Con base en lo anterior, se recomienda a la DPDFFS:")
lista([
    "Aprobar la propuesta metodológica ajustada presentada en este informe como versión final del "
    "procedimiento de codificación de lotes y predios, en sustitución de las dos opciones "
    "comparadas en el Tercer Entregable.",
    "Adoptar el árbol de decisión de la Figura 2 como criterio único de selección del método "
    "(TRIVIAL, PERIMETRAL_N o LINEAL_BANDES_N), con registro obligatorio de la rama aplicada en "
    "la ficha geométrica del grupo.",
    "Incorporar los seis parámetros objetivos de la Tabla 4 a la especificación funcional de la "
    "Plataforma, de modo que la secuencia 001…N sea recalculable y verificable por cualquier "
    "ejecutor.",
    "Mantener la regla explícita de que el código de codificación se asigna al lote y no al "
    "predio, con SUB_LOTE como segmento opcional, en la definición de los campos de CF_LOTES_PUN "
    "y CF_PREDIO.",
    "Incorporar en la especificación de la Plataforma los controles de unicidad e integridad "
    "(R-2) previos a la publicación y el registro de la codificación aplicada conforme a R-3.",
    "Priorizar la regularización de los grupos deficientes identificados en el Segundo Entregable "
    "(1,082 grupos no conformes sobre 5,335 analizados, 20.3%) aplicando el método que corresponda "
    "según el árbol de decisión, como primer caso de uso de la metodología aprobada.",
    "Programar la capacitación del equipo de catastro sobre los tres métodos y sobre el registro "
    "de parámetros, tomando como material de apoyo las figuras 1 a 7 y los mapas del Anexo 03.",
])

titulo("Anexos", 1)
para(
    "Se adjuntan como evidencia complementaria de la actividad g) las siguientes piezas: el "
    "registro de trazabilidad de la versión ajustada (Anexo 01), la ficha geométrica de "
    "referencia con el cálculo de los parámetros (Anexo 02) y la evidencia cartográfica de la "
    "codificación aplicada en las cuatro municipalidades (Anexo 03)."
)
titulo("Anexo 01", 2)
tabla(
    "Tabla 8. Registro de trazabilidad de la versión ajustada (regla R-3).",
    ["CAMPO", "VALOR REGISTRADO"],
    [
        ["Ámbito", "Cuatro municipalidades del servicio: UBIGEO 150140, 150101, 250401 y "
                   "010501."],
        ["Fecha de validación", "Ronda 1: 27/11/2026. Ronda 2: 30/11/2026."],
        ["Fecha de ajuste", "04/01/2027 — emisión del informe del Cuarto Entregable."],
        ["Criterio y método", "SELECCIÓN_DOCUMENTADA: TRIVIAL, PERIMETRAL_N y LINEAL_BANDES_N, "
                              "seleccionados por el árbol de decisión de la regla R-3."],
        ["Parámetros registrados", "L, rumbo, F, C, k, sentido de lectura y desempate, en la "
                                   "ficha geométrica de cada grupo."],
        ["Versión de reglas", "E-1, E-2, C-1, C-2, C-3, R-1, R-2 y R-3, en su versión ajustada "
                              "por la actividad g)."],
        ["Códigos", "Anterior: códigos existentes en cada grupo (huecos, duplicados y fuera de "
                    "rango). Propuesto: secuencia continua 001…N verificada en las cuatro "
                    "municipalidades."],
    ],
    weights=[24, 76],
)
titulo("Anexo 02", 2)
para(
    "Ficha geométrica de referencia: ejemplo del cálculo de los parámetros de la metodología por "
    "bandas sobre el grupo de caso de Lima (150101), sector 01, manzana 087, verificado en la "
    "Tabla 6. Con estos valores la secuencia 001…016 se reproduce de forma idéntica."
)
tabla(
    "Tabla 9. Ficha geométrica de referencia — Lima (150101), sector 01, manzana 087.",
    ["PARÁMETRO", "VALOR", "CRITERIO APLICADO"],
    [
        ["Grupo manzana-sector", "150101-01-087 (N = 16 lotes)",
         "Unidad de numeración conforme al componente C-1."],
        ["Eje principal (L, rumbo)", "L = 48,0 m; rumbo O–E",
         "Mínimo rectángulo envolvente del polígono de la manzana."],
        ["Frente promedio (F)", "F = 6,0 m",
         "Suma de frentes de los 16 lotes dividida entre N = 16."],
        ["Capacidad de banda (C)", "C = 8 lotes",
         "C = parte entera de L / F = 48,0 / 6,0."],
        ["Número de bandas (k)", "k = 2 bandas",
         "k = techo de N / C = 16 / 8. La cartografía base confirma dos filas."],
        ["Sentido de lectura", "Banda 1 y banda 2, de O→E en cada una",
         "Bandas de menor a mayor coordenada perpendicular; dentro de cada banda, de O→E."],
        ["Método seleccionado", "LINEAL_BANDES_N",
         "Manzana alargada con lotes a un solo lado del eje (rama del árbol de decisión)."],
        ["Resultado verificado", "Secuencia 001…016",
         "Banda 1: 001…008. Banda 2: 009…016. Validación R-2 sin vacíos, duplicados ni huecos."],
    ],
    weights=[24, 26, 50],
)
titulo("Anexo 03", 2)
para(
    "Evidencia cartográfica de la codificación aplicada en las cuatro municipalidades: mapas "
    "exportados de los documentos de mapa del entorno de trabajo del servicio (carpeta mxd/) "
    "sobre las geodatabases locales de lotes, con el grupo de caso centrado y la etiqueta "
    "activada sobre el campo COD_LOTE_NUEVO, que muestra los códigos propuestos tras aplicar la "
    "propuesta metodológica ajustada."
)
para(
    "Ramas del árbol de decisión (Figura 2) aplicadas en cada mapa de este anexo: Figura 8 "
    "(Santiago de Surco, manzana 006) — rama PERIMETRAL_N; Figura 9 (Lima, manzana 087) — rama "
    "LINEAL_BANDES_N; Figura 10 (Purús, manzana 015) — rama PERIMETRAL_N; Figura 11 (Lámud, "
    "manzana 029) — rama PERIMETRAL_N y, tras la acumulación que deja un solo lote, rama TRIVIAL."
)
figura(
    "mapa_surco.png",
    "Figura 8. Santiago de Surco (150140) — sector 14, manzana 006: 25 lotes con la secuencia "
    "propuesta 001…025, aplicando el método PERIMETRAL_N. Fuente: CF_PRUEBA_150140.gdb / "
    "LOTES_UBIGEO_150140 (mxd/ordenar_poligonos_150140.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_lima.png",
    "Figura 9. Lima (150101) — sector 01, manzana 087: 16 lotes con la secuencia propuesta "
    "001…016, aplicando el método LINEAL_BANDES_N. Fuente: CF_PRUEBA_150101.gdb / "
    "LOTES_UBIGEO_150101 (mxd/ordenar_poligonos_150101.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_purus.png",
    "Figura 10. Purús (250401) — sector 01, manzana 015: los tres lotes, antes con código 001 "
    "duplicado, reciben la secuencia propuesta 001, 002 y 003. Fuente: CF_PRUEBA_250401.gdb / "
    "CF_LOTES_250401 (mxd/ordenar_poligonos_250401.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_lamud.png",
    "Figura 11. Lámud (010501) — sector 01, manzana 029: los dos lotes, antes con código 001 "
    "duplicado, reciben la secuencia propuesta 001 y 002. Fuente: CF_PRUEBA_010501.gdb / "
    "CF_LOTES_010501 (mxd/ordenar_poligonos_010501.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)

assert list(doc.element.body)[-1].tag == qn("w:sectPr"), "sectPr debe ser el ultimo hijo"
doc.save(SALIDA)
print("Generado:", SALIDA)
