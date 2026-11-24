# -*- coding: utf-8 -*-
"""Genera el DOCX del Tercer Entregable (actividades e y f de los TDR).

Parte del DOCX del Segundo Entregable: conserva portada, índice (TOC),
secciones, pie con numeración y estilos; reemplaza el cuerpo del informe.
"""
import copy
import os

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import RGBColor, Twips

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLANTILLA = os.path.join(
    BASE, "informes",
    "INFORME_ENTREGABLE_2_IDENTIFICACION_INCONSISTENCIAS_Y_ESTANDARIZACION_CODIFICACION.docx",
)
SALIDA = os.path.join(
    BASE, "informes",
    "INFORME_ENTREGABLE_3_PROPUESTAS_METODOLOGICAS_Y_CASOS_APLICACION_CODIFICACION.docx",
)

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
assert TPL_NUMPR is not None, "no se encontró numPr en la plantilla"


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
        _set_text(_p, "INFORME DEL TERCER ENTREGABLE")
    elif _p.style.name == "Heading 4" and _p.text.strip().startswith("Lima,"):
        _set_text(_p, "Lima, 23 de noviembre del 2026")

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
assert _start is not None, "no se encontró el Heading 1 de Introducción"
assert _kids[-1].tag == qn("w:sectPr"), "el último hijo debe ser sectPr"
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


# =========================================================================
# CONTENIDO
# =========================================================================
titulo("Introducción", 1)
para(
    "El presente informe técnico corresponde al Tercer Entregable del servicio de consultoría "
    "denominado “Servicio de elaboración de propuesta metodológica y estandarización de codificación "
    "de predios”, desarrollado para el Ministerio de Economía y Finanzas (MEF), bajo la supervisión "
    "de la Dirección de Política de Descentralización Fiscal y Finanzas Subnacionales (DPDFFS) de la "
    "DGPMACDF."
)
para(
    "El informe tiene como finalidad dar cumplimiento a las actividades e) y f) de los Términos de "
    "Referencia del servicio. La actividad e) consiste en elaborar por lo menos dos (02) propuestas "
    "metodológicas que establezcan los procedimientos para la generación de los códigos de lotes y "
    "predios; la actividad f) consiste en elaborar ejemplos y casos de aplicación de la propuesta "
    "metodológica, considerando escenarios de gestión predial como la subdivisión, la acumulación y "
    "la modificación de lotes y predios, en al menos cuatro (04) municipalidades."
)
para(
    "El presente entregable articula los productos de las dos etapas anteriores. Del Primer Entregable "
    "se retoma el diagnóstico de partida: la estructura jerárquica ubigeo–sector–manzana–lote, la "
    "numeración sucesiva de tres dígitos y el criterio de orden orientado al recorrido perimetral, "
    "reconocibles pero no formalizados en un documento normativo único. Del Segundo Entregable se "
    "retoman los elementos de estandarización allí definidos —las estructuras E-1 y E-2, los "
    "componentes C-1, C-2 y C-3 y las reglas R-1, R-2 y R-3—, así como los hallazgos medidos en "
    "cuatro municipalidades, que dan sentido práctico a las propuestas que se formulan en este informe."
)
para(
    "Se formulan dos propuestas metodológicas completas y comparables entre sí. Ambas comparten la "
    "misma arquitectura de salida —la estructura E-1 para el lote y la E-2 para el predio—, la misma "
    "validación de integridad (regla R-2) y el mismo registro de trazabilidad (regla R-3); difieren "
    "en el criterio de orden y en la regla de punto de inicio, que es precisamente el factor crítico "
    "identificado en el diagnóstico. La Propuesta A desarrolla el recorrido perimetral secuencial "
    "(método PERIMETRAL, conforme a R-1) y la Propuesta B desarrolla la numeración lineal por bandas "
    "(método LINEAL_BANDES, conforme a la selección documentada de R-3)."
)
para(
    "Sobre ambas propuestas se elaboran ejemplos y casos de aplicación en los escenarios de "
    "subdivisión, acumulación y modificación, aplicados en cuatro municipalidades —Santiago de "
    "Surco (150140), Lima (150101), Purús (250401) y Lámud (010501)—, tomando como referencia los "
    "grupos manzana-sector identificados como deficientes en el Segundo Entregable. En total se "
    "documentan dieciséis casos, incluida la regularización de partida de cada ámbito."
)
para(
    "Conviene precisar que las propuestas metodológicas y los casos aquí presentados constituyen "
    "propuestas de trabajo sujetas a validación y ajuste con el equipo de la DPDFFS, conforme a la "
    "actividad g) de los TDR; la propuesta ajustada, incorporando las observaciones formuladas, "
    "corresponderá al Cuarto Entregable."
)

titulo("Objetivos", 1)
titulo("Generales", 2)
para(
    "Elaborar por lo menos dos (02) propuestas metodológicas para la generación de los códigos de "
    "lotes y predios, y ejemplos y casos de aplicación de las mismas en escenarios de subdivisión, "
    "acumulación y modificación en al menos cuatro (04) municipalidades, de conformidad con las "
    "actividades e) y f) de los Términos de Referencia, como base de la propuesta metodológica "
    "ajustada que se desarrollará en el Cuarto Entregable."
)
titulo("Objetivos Específicos", 2)
lista([
    "Sistematizar los elementos de estandarización definidos en el Segundo Entregable (estructuras "
    "E-1 y E-2, componentes C-1, C-2 y C-3 y reglas R-1, R-2 y R-3) como base de las propuestas "
    "metodológicas.",
    "Formular dos propuestas metodológicas para la generación de los códigos de lotes y predios, "
    "cada una con su procedimiento por etapas, insumos requeridos, productos y controles de calidad.",
    "Contrastar ambas propuestas mediante una matriz de criterios —criterio de orden, punto de "
    "inicio, insumos requeridos, ámbitos de aplicación e impacto de la gestión predial— para "
    "sustentar su selección.",
    "Elaborar ejemplos y casos de aplicación de las propuestas en los escenarios de subdivisión, "
    "acumulación y modificación de lotes y predios.",
    "Aplicar los casos en cuatro municipalidades —Santiago de Surco, Lima, Purús y Lámud—, sobre "
    "los grupos manzana-sector identificados como deficientes en el Segundo Entregable.",
    "Dejar constancia de la codificación aplicada en cada caso conforme a la regla R-3 (ámbito, "
    "fecha, criterio y método, versión de las reglas y códigos anterior y propuesto), como insumo "
    "para la validación con la DPDFFS.",
])

titulo("Alcance y limitaciones", 1)
titulo("Alcance", 2)
para(
    "El presente entregable comprende la formulación de las propuestas metodológicas y la "
    "elaboración de sus ejemplos y casos de aplicación. Los aspectos concretos sobre los que recae "
    "son los siguientes:"
)
lista([
    "Dos propuestas metodológicas para la generación de los códigos de lotes y predios, con su "
    "procedimiento por etapas, insumos, productos y controles de calidad (actividad e).",
    "Una matriz comparativa de ambas propuestas y el criterio de selección preliminar entre ellas.",
    "Ejemplos y casos de aplicación en los escenarios de subdivisión, acumulación y modificación "
    "de lotes y predios (actividad f).",
    "Cuatro municipalidades con capa de lotes en el entorno de trabajo del servicio: Santiago de "
    "Surco (150140), Lima (150101), Purús (250401) y Lámud (010501).",
    "La concordancia de los resultados con las actividades e) y f) de los TDR.",
])
para(
    "Quedan fuera del alcance la implementación técnica de las propuestas en la Plataforma, la "
    "modificación de la base de datos o de las capas de información, la recodificación real de las "
    "cuatro municipalidades y la validación final de la metodología, que corresponde a la "
    "actividad g) y al Cuarto Entregable."
)
titulo("Limitaciones", 2)
para("Este entregable estuvo sujeto a las siguientes limitaciones:")
lista([
    "Los casos de aplicación son ejemplos ilustrativos elaborados sobre la información disponible "
    "en el entorno de trabajo del servicio (geodatabases de lotes); no se ejecutó ninguna "
    "recodificación sobre la Plataforma ni sobre las capas de las municipalidades.",
    "La disponibilidad de la capa de frentes o arancel (CF_ARANCEL) es irregular; en los ámbitos "
    "sin ella se aplicó la regla de excepción prevista en R-1 (lote situado más al norte, "
    "desempatado hacia el oeste).",
    "El resultado de cada caso depende de la configuración geométrica de la manzana tratada; la "
    "matriz comparativa entre propuestas es cualitativa y no incorpora costos ni plazos de "
    "implementación en la Plataforma.",
    "Las cifras de grupos y lotes provienen de la información caracterizada en el Segundo "
    "Entregable; no se realizó una re-verificación cuantitativa nacional.",
    "Ambas propuestas están sujetas a validación y ajuste con el equipo de la DPDFFS, conforme a "
    "la actividad g) de los TDR.",
])

titulo("Principales Productos", 1)
para(
    "De acuerdo con el cronograma establecido para la ejecución del servicio, el presente entregable "
    "corresponde al desarrollo del siguiente producto:"
)
tabla(
    "Tabla 1. Producto correspondiente al Tercer Entregable.",
    ["N.°", "PRODUCTO", "INICIO", "FIN"],
    [[
        "1",
        "Informe técnico que incluya al menos dos (02) propuestas metodológicas para la generación "
        "de los códigos de lotes y predios, acompañada de ejemplos y casos de aplicación relacionados "
        "con la subdivisión, acumulación y modificación en al menos (04) cuatro municipalidades, "
        "conforme a las actividades e) y f) de los TDR.",
        "04/12/2026",
        "03/01/2027",
    ]],
    weights=[613, 5366, 1150, 1151],
)

titulo("Desarrollo de actividades", 1)
para(
    "Las actividades e) y f) de los TDR se desarrollaron de manera integrada: primero se formularon "
    "las dos propuestas metodológicas sobre los elementos de estandarización definidos en el Segundo "
    "Entregable; sobre ellas se elaboraron después los ejemplos y casos de aplicación en las cuatro "
    "municipalidades, de modo que los casos ejercitan procedimientos reales y no supuestos."
)

titulo("ACTIVIDAD E): DOS PROPUESTAS METODOLÓGICAS PARA LA GENERACIÓN DE CÓDIGOS DE LOTES Y PREDIOS", 2)
para(
    "La actividad consistió en elaborar por lo menos dos propuestas metodológicas que establezcan "
    "los procedimientos para la generación de los códigos de lotes y predios. Ambas propuestas se "
    "formularon sobre los mismos elementos de estandarización definidos en la actividad d) del "
    "Segundo Entregable, de modo que cualquier opción seleccionada produzca códigos compatibles con "
    "la estructura aprobada y con las reglas vigentes:"
)
tabla(
    "Tabla 2. Elementos del Segundo Entregable reutilizados en las propuestas metodológicas.",
    ["Elemento", "Denominación", "Uso en las propuestas metodológicas"],
    [
        ["E-1", "Estructura jerárquica de segmentos de longitud fija",
         "Formato de salida de ambas propuestas: UBIGEO (6) + COD_SECT (2) + COD_MZN (3) + COD_LOTE (3), con SUB_LOTE opcional."],
        ["E-2", "Estructura de predio con clave heredada del lote",
         "Salida en la tabla CF_PREDIO: el predio hereda la clave del lote y se identifica con ID_PRED, COD_PRE, SUB_LOTE y PARTIDA."],
        ["C-1", "Componente territorial de ubicación",
         "Fija la unidad de numeración: el grupo manzana-sector (COD_SECT + COD_MZN) dentro del UBIGEO."],
        ["C-2", "Componente de identificación del lote",
         "Produce la secuencia 001…N de tres dígitos dentro de la manzana, con SUB_LOTE cuando hay más de un predio."],
        ["C-3", "Componente de predio",
         "Sostiene la relación lote–predio en los casos con predios múltiples y en la modificación de predios."],
        ["R-1", "Regla de secuenciamiento perimetral desde el norte",
         "Base de la Propuesta A (método PERIMETRAL) y opción de selección en la Propuesta B."],
        ["R-2", "Regla de unicidad e integridad de la codificación",
         "Control obligatorio de ambas propuestas, previo a la publicación."],
        ["R-3", "Regla de selección documentada del criterio de orden",
         "Base de la Propuesta B (método LINEAL_BANDES) y registro de método en ambas propuestas."],
    ],
    weights=[1000, 2500, 4780],
)

titulo("Propuesta metodológica A: codificación perimetral secuencial con renumeración controlada", 3)
para(
    "La Propuesta A establece un procedimiento de codificación basado en el recorrido perimetral de "
    "la manzana: la numeración se asigna siguiendo el perímetro en sentido horario, iniciando en el "
    "norte, conforme a la regla R-1. Es la metodología que formaliza la práctica catastral tradicional "
    "reconocida en el Primer Entregable y produce códigos reconocibles sobre el mapa, coherentes con "
    "la numeración ya existente en los ámbitos consolidados."
)
para(
    "El procedimiento se organiza en ocho etapas, con un producto y un control en cada una de ellas:"
)
tabla(
    "Tabla 3. Procedimiento de la Propuesta A (codificación perimetral secuencial).",
    ["Etapa", "Procedimiento", "Producto / control"],
    [
        ["1. Preparación del insumo",
         "Cargar la capa de lotes del ámbito (UBIGEO) y verificar los campos del componente territorial C-1. Depurar los registros repetidos con el mismo COD_LOTE dentro de cada grupo antes de numerar, y contar los lotes N del grupo.",
         "Capa depurada; tabla de lotes repetidos removidos"],
        ["2. Delimitación de la unidad de trabajo",
         "Agrupar los lotes por COD_SECT + COD_MZN: el grupo manzana-sector es la unidad lógica de la numeración (C-1). Cada grupo se numera por separado e independientemente.",
         "Grupos manzana-sector delimitados"],
        ["3. Determinación del punto de inicio (R-1)",
         "Seleccionar el lote de partida: el que fronta con el frente principal de la manzana (F_MZN = 1 del arancel); en su ausencia, el lote situado más al norte, desempatado hacia el oeste.",
         "Lote de partida documentado"],
        ["4. Recorrido perimetral",
         "Recorrer el perímetro de la manzana en sentido horario, iniciando en el norte y desde el lote de partida, hasta cerrar en el lote anterior al de partida.",
         "Orden espacial del grupo"],
        ["5. Asignación de la secuencia",
         "Asignar los códigos 001…N en el orden del recorrido, en formato de tres dígitos numéricos (C-2). El código se reinicia en 001 en cada grupo.",
         "Campo COD_LOTE"],
        ["6. Validación de integridad (R-2)",
         "Comprobar, antes de publicar: ausencia de vacíos, de duplicados y de huecos; que el máximo valor sea N; formato de tres dígitos numéricos; y unicidad de la clave compuesta UBIGEO + COD_SECT + COD_MZN + COD_LOTE.",
         "Acta de validación R-2"],
        ["7. Registro de trazabilidad (R-3)",
         "Registrar el ámbito (UBIGEO), la fecha, el criterio y el método aplicados (PERIMETRAL_N), la versión de las reglas, el código anterior y el código propuesto, y el grupo afectado.",
         "Registro de codificación aplicada"],
        ["8. Publicación y proyección",
         "Publicar la capa y propagar COD_LOTE a CF_LOTES_PUN y CF_PREDIO; cuando más de un predio se asocie a un mismo lote, asignar el segmento SUB_LOTE (C-3).",
         "Capas asociadas actualizadas"],
    ],
    weights=[1500, 4900, 1880],
)
para("Ventajas de la Propuesta A:")
lista([
    "Formaliza la práctica catastral tradicional (recorrido horario desde el norte), con lo cual los "
    "códigos nuevos son reconocibles para los usuarios que ya operan con la numeración existente.",
    "Exige la capa de frentes o arancel cuando existe, lo que fija el punto de inicio de manera "
    "objetiva y reduce la discrecionalidad del técnico.",
    "El control R-2 es directo: la secuencia del grupo debe ser exactamente 001…N.",
    "El registro R-3 documenta la renumeración con código anterior y propuesto, de modo que ningún "
    "código ya difundido se pierde.",
])
para("Limitaciones de la Propuesta A:")
lista([
    "En manzanas alargadas o lineales el recorrido perimetral puede producir códigos que no "
    "coinciden con la percepción local del orden (p. ej., saltos entre frentes opuestos).",
    "Depende de la disponibilidad de la capa de frentes; sin ella se aplica la regla de excepción "
    "(lote más al norte), que es menos precisa.",
    "Ante una subdivisión o acumulación, la renumeración se extiende a todos los lotes situados "
    "después del punto de inserción o retirada en el orden del recorrido.",
])
para(
    "Ámbito de aplicación recomendado: manzanas regulares o compactas, con tejido consolidado y con "
    "información de frentes disponibles; ámbitos con historial de numeración tradicional."
)

titulo("Propuesta metodológica B: codificación lineal por bandas con selección documentada de método", 3)
para(
    "La Propuesta B establece un procedimiento de codificación basado en la lectura lineal de la "
    "manzana por bandas o filas: la manzana se divide en bandas paralelas a su eje principal y los "
    "lotes se numeran en orden de lectura de las bandas, produciendo igualmente una secuencia "
    "001…N continua por grupo. El método se selecciona y documenta conforme a la regla R-3 "
    "(método LINEAL_BANDES), y responde directamente a la observación del Primer Entregable sobre "
    "criterios alternativos (orden lineal N→S / O→E, orden por filas) que hoy se aplican de manera "
    "no formalizada en configuraciones especiales."
)
tabla(
    "Tabla 4. Procedimiento de la Propuesta B (codificación lineal por bandas).",
    ["Etapa", "Procedimiento", "Producto / control"],
    [
        ["1. Preparación del insumo",
         "Igual que en la Propuesta A: cargar la capa, verificar C-1, depurar registros repetidos y contar los lotes N del grupo.",
         "Capa depurada; tabla de lotes repetidos removidos"],
        ["2. Caracterización geométrica",
         "Medir la elongación y la orientación del eje principal de la manzana, y determinar si los lotes se ubican a uno o a ambos lados del eje.",
         "Ficha geométrica del grupo"],
        ["3. Selección documentada del método (R-3)",
         "Aplicar el árbol de decisión: TRIVIAL si el grupo tiene un solo lote; LINEAL_BANDAS si la manzana es alargada o lineal y los lotes están a un solo lado del eje; PERIMETRAL (Propuesta A) si hay lotes a ambos lados del eje. Registrar el método elegido.",
         "Método seleccionado y registrado"],
        ["4. Definición de bandas",
         "Dividir la manzana en bandas o filas paralelas al eje principal (orientación N→S u O→E, según la ficha geométrica) e incorporar cada lote a la banda que le corresponde por su posición.",
         "Bandas definidas y lotes asignados"],
        ["5. Asignación de la secuencia por bandas",
         "Numerar en orden de lectura de las bandas (primera banda, luego la siguiente, …), continuando la secuencia 001…N sin reiniciar en cada banda; dentro de cada banda el orden es de extremo a extremo del eje.",
         "Campo COD_LOTE"],
        ["6. Validación de integridad (R-2)",
         "Mismos controles que la Propuesta A: vacíos, duplicados, huecos, rango máximo N, formato de tres dígitos y unicidad de la clave compuesta.",
         "Acta de validación R-2"],
        ["7. Registro de trazabilidad (R-3)",
         "Registrar ámbito, fecha, criterio y método (LINEAL_BANDES_<orientación>), versión de las reglas, código anterior y propuesto, y grupo afectado; dejar constancia de la ficha geométrica que justificó la selección.",
         "Registro de codificación aplicada"],
        ["8. Publicación y proyección",
         "Igual que la Propuesta A: publicar y propagar COD_LOTE a CF_LOTES_PUN y CF_PREDIO, con SUB_LOTE cuando corresponda (C-3).",
         "Capas asociadas actualizadas"],
    ],
    weights=[1500, 4900, 1880],
)
para("Ventajas de la Propuesta B:")
lista([
    "Responde a la configuración real de las manzanas alargadas y lineales, evitando los saltos de "
    "numeración que produce el recorrido perimetral en ese tipo de geometrías.",
    "No requiere la capa de frentes: el punto de partida se fija sobre la geometría misma (extremo "
    "de la primera banda), por lo que es aplicable en ámbitos sin arancel cargado.",
    "El orden de numeración coincide con la lectura de campo (fila por fila), lo que facilita la "
    "verificación por parte del equipo de catastro.",
    "La selección del método queda documentada conforme a R-3, junto con la ficha geométrica que "
    "la justifica.",
])
para("Limitaciones de la Propuesta B:")
lista([
    "Se aleja de la práctica tradicional del recorrido perimetral, por lo que puede requerir mayor "
    "capacitación en los ámbitos con numeración histórica.",
    "La definición de bandas introduce un parámetro de diseño (número y orientación de las bandas) "
    "que debe quedar registrado para que el resultado sea reproducible.",
    "Ante una subdivisión o acumulación, la renumeración se extiende a la banda afectada y a las "
    "bandas posteriores, donde continúa la secuencia.",
    "En manzanas con lotes a ambos lados del eje su aplicación no es recomendable; en ese caso "
    "procede la Propuesta A.",
])
para(
    "Ámbito de aplicación recomendado: manzanas alargadas, lineales o irregulares; conjuntos "
    "habitacionales y lotes dispuestos en filas; ámbitos sin capa de frentes o arancel."
)

titulo("Comparación de las propuestas y criterio de selección", 3)
para(
    "Ambas propuestas producen exactamente el mismo formato de salida (E-1), se validan con los "
    "mismos controles (R-2) y se registran con la misma trazabilidad (R-3); la diferencia esencial "
    "está en el criterio de orden y en la regla de punto de inicio. El cuadro siguiente las "
    "contrasta en los criterios relevantes para la decisión:"
)
tabla(
    "Tabla 5. Matriz comparativa de las propuestas metodológicas.",
    ["Criterio", "Propuesta A (perimetral secuencial)", "Propuesta B (lineal por bandas)"],
    [
        ["Criterio de orden", "Recorrido perimetral en sentido horario desde el norte (R-1).",
         "Lectura de bandas paralelas al eje principal, continuando la secuencia (R-3)."],
        ["Punto de inicio", "Frente principal (F_MZN = 1) o, en su ausencia, el lote más al norte con desempate al oeste.",
         "Extremo de la primera banda (esquina o accidente de referencia), según la ficha geométrica."],
        ["Insumos requeridos", "Capa de lotes; conveniente la capa de frentes o arancel (CF_ARANCEL).",
         "Sólo capa de lotes y su geometría."],
        ["Manzana regular con arancel", "Recomendada.", "Alternativa válida."],
        ["Manzana alargada o lineal", "Aceptable; puede producir saltos visuales en la numeración.",
         "Recomendada."],
        ["Ámbito sin capa de frentes", "Aplicable con la regla de excepción (lote más al norte).",
         "Recomendada."],
        ["Reconocimiento en el mapa", "Alto: coherente con la práctica catastral tradicional.",
         "Alto dentro de cada banda; coherente con la lectura de campo fila por fila."],
        ["Impacto de subdivisión o acumulación",
         "Renumeración del resto del grupo en el orden del recorrido (R-2 exige continuidad).",
         "Renumeración de la banda afectada y de las bandas posteriores."],
        ["Registro de método (R-3)", "PERIMETRAL_N.", "LINEAL_BANDES_<orientación>."],
        ["Validación previa a publicación", "R-2 en ambos casos.", "R-2 en ambos casos."],
    ],
    weights=[1700, 3290, 3290],
)
para(
    "A la luz de la matriz, el criterio de selección preliminar —formulado conforme a la regla R-3 y "
    "sujeto a la validación de la DPDFFS— es el siguiente: adoptar la Propuesta A como método por "
    "defecto en manzanas regulares o compactas con información de frentes; adoptar la Propuesta B en "
    "manzanas alargadas o lineales y en ámbitos sin capa de frentes; y recurrir al método TRIVIAL en "
    "grupos de un solo lote. La selección se documenta en cada proceso de codificación, con lo cual "
    "ambas propuestas operan como un único procedimiento con métodos alternativos, y no como "
    "procesos distintos. La definición final de la combinación y de su árbol de decisión corresponde "
    "a la validación con la DPDFFS y al ajuste previsto en el Cuarto Entregable."
)

titulo("ACTIVIDAD F): EJEMPLOS Y CASOS DE APLICACIÓN EN CUATRO MUNICIPALIDADES", 2)
para(
    "La actividad consistió en elaborar ejemplos y casos de aplicación de la propuesta metodológica, "
    "considerando escenarios de gestión predial como la subdivisión, la acumulación y la modificación "
    "de lotes y predios, en al menos cuatro municipalidades. Los casos se aplicaron sobre los grupos "
    "manzana-sector identificados como deficientes en el Segundo Entregable, de modo que cada ejemplo "
    "parte de una situación real y muestra el resultado de la codificación antes y después."
)
tabla(
    "Tabla 6. Escenarios de gestión predial y su efecto en la codificación.",
    ["Escenario", "Definición", "Efecto en la codificación", "Tratamiento en las propuestas"],
    [
        ["Subdivisión",
         "Un lote se divide en dos o más lotes con geometría propia.",
         "Aumenta el número de lotes N del grupo; hay que asignar códigos nuevos.",
         "El lote original conserva su código; el lote nuevo se inserta en su posición espacial y "
         "los lotes situados después se renumeran hasta restaurar 001…N (R-2). La renumeración se "
         "registra con código anterior y propuesto (R-3)."],
        ["Acumulación",
         "Dos o más lotes vecinos se fusionan en un solo lote.",
         "Disminuye N del grupo; los códigos de los lotes retirados quedan fuera de secuencia.",
         "El lote sobreviviente conserva el código menor de los acumulados; si el retirado era el "
         "último de la secuencia no hay renumeración, en caso contrario se renumeran los lotes "
         "posteriores (R-2) y se registra el cambio (R-3)."],
        ["Modificación",
         "Cambian los límites o los atributos de un lote o de un predio sin alterar el número de "
         "lotes del grupo.",
         "N no cambia; los códigos se conservan.",
         "Se conservan los códigos, se actualiza la geometría o los atributos, se revalida R-2 y se "
         "registra el cambio en R-3. Si la modificación incorpora un predio adicional a un lote "
         "existente, se asigna el segmento SUB_LOTE (C-3)."],
    ],
    weights=[1100, 2300, 2200, 2680],
)
para(
    "Para cada municipalidad se documentaron cuatro casos: la regularización de partida del grupo "
    "deficiente (que habilita los tres escenarios) y un caso por cada escenario de gestión predial. "
    "Los cuadros siguientes presentan los casos por municipalidad."
)

titulo("Casos de aplicación en Santiago de Surco (150140)", 3)
para(
    "Santiago de Surco concentra el mayor volumen de lotes de la muestra (67,370) y 3,517 grupos "
    "manzana-sector, de los cuales 550 (15.6%) presentan secuencias no conformes. Los casos se "
    "aplicaron sobre el sector 14, manzana 006, identificado en el Segundo Entregable como deficiente "
    "por el área usuaria: 25 lotes cuyos códigos van del 001 al 030, con huecos en 003, 005, 011, 017 "
    "y 026, y con el código 030 fuera de rango. Al ser una manzana regular con información de "
    "frentes, se aplicó la Propuesta A (método PERIMETRAL_N)."
)
tabla(
    "Tabla 7. Casos de aplicación en Santiago de Surco (150140), sector 14, manzana 006.",
    ["N.°", "Escenario", "Situación antes", "Resultado después", "Observación"],
    [
        ["1", "Regularización de partida",
         "25 lotes con códigos 001…030: faltan 003, 005, 011, 017 y 026, y el 030 supera N = 25.",
         "Secuencia 001…025 sobre los mismos 25 lotes, por recorrido perimetral desde el frente principal.",
         "Se corrigen 21 códigos; el detalle antes/después consta en el ejemplo detallado de la sección siguiente."],
        ["2", "Subdivisión",
         "El lote 012 de la secuencia regularizada se divide en dos lotes con geometría propia (26 lotes en total).",
         "El lote original conserva el 012; el lote nuevo recibe el 013; los lotes 013 a 025 se renumeran a 014 a 026. Resultado: 001…026.",
         "Renumeración de 13 lotes; códigos anterior y propuesto registrados en R-3."],
        ["3", "Acumulación",
         "Los lotes 007 y 008, vecinos en el recorrido, se acumulan en un solo lote (24 lotes).",
         "El lote sobreviviente conserva el 007; el 008 se retira; los lotes 009 a 025 se renumeran a 008 a 024. Resultado: 001…024.",
         "Renumeración de 17 lotes; sin huecos tras la retirada (R-2)."],
        ["4", "Modificación",
         "El lote 019 ajusta su límite común con el lote 020; no cambia el número de lotes.",
         "Los códigos 019 y 020 se conservan; se actualiza la geometría y se revalida la secuencia 001…025.",
         "Sin renumeración; cambio registrado en R-3 (código anterior = código propuesto)."],
    ],
    weights=[450, 1150, 2450, 2450, 1780],
)

titulo("Casos de aplicación en Lima (150101)", 3)
para(
    "Lima presenta 28,001 lotes en 1,610 grupos manzana-sector, con la mayor proporción de grupos "
    "no conformes de la muestra (509, 31.6%) y 141 grupos que ni siquiera inician en 001. Los casos "
    "se aplicaron sobre el sector 01, manzana 087: 16 lotes cuyos códigos van del 045 al 064, sin "
    "iniciar en 001 y con huecos en 055, 056, 057 y 063. Por su configuración alargada, se aplicó la "
    "Propuesta B (método LINEAL_BANDES_N), en dos bandas de ocho lotes."
)
tabla(
    "Tabla 8. Casos de aplicación en Lima (150101), sector 01, manzana 087.",
    ["N.°", "Escenario", "Situación antes", "Resultado después", "Observación"],
    [
        ["1", "Regularización de partida",
         "16 lotes con códigos 045…064: no inicia en 001 y omite 055, 056, 057 y 063.",
         "Secuencia 001…016: la banda 1 recibe 001…008 y la banda 2 recibe 009…016.",
         "Se corrigen los 16 códigos; el detalle antes/después consta en el ejemplo detallado."],
        ["2", "Subdivisión",
         "El lote 006 de la banda 1 se divide en dos lotes (17 lotes en total).",
         "El lote original conserva el 006; el nuevo recibe el 007; los lotes 007 a 016 se renumeran a 008 a 017. Resultado: 001…017.",
         "La renumeración se limita a la banda 1 afectada y a la banda 2, donde continúa la secuencia."],
        ["3", "Acumulación",
         "Los lotes 012 y 013 se acumulan (15 lotes).",
         "El sobreviviente conserva el 012; el 013 se retira; los lotes 014 y 016 se renumeran a 013 y 015. Resultado: 001…015.",
         "Sin huecos tras la retirada (R-2); registro en R-3."],
        ["4", "Modificación",
         "Un segundo predio se incorpora al lote 003, que hasta entonces tenía un solo predio.",
         "El COD_LOTE 003 se conserva; los predios se identifican con SUB_LOTE 1 y SUB_LOTE 2 (C-3, estructura E-2).",
         "Sin renumeración de lotes; la modificación es a nivel de predio."],
    ],
    weights=[450, 1150, 2450, 2450, 1780],
)

titulo("Casos de aplicación en Purús (250401)", 3)
para(
    "Purús es un ámbito pequeño: 380 lotes en 35 grupos manzana-sector, con 3 grupos no conformes "
    "(8.6%) y 3 grupos con registros repetidos (18 registros en exceso). Los casos se aplicaron sobre "
    "el sector 01, manzana 015, donde los tres lotes del grupo comparten el código 001. Al ser una "
    "manzana compacta y de pocos lotes, se aplicó la Propuesta A (método PERIMETRAL_N)."
)
tabla(
    "Tabla 9. Casos de aplicación en Purús (250401), sector 01, manzana 015.",
    ["N.°", "Escenario", "Situación antes", "Resultado después", "Observación"],
    [
        ["1", "Regularización de partida",
         "Tres lotes con el mismo código 001: no hay numeración sucesiva.",
         "Secuencia 001, 002 y 003 por recorrido perimetral desde el frente principal.",
         "Se eliminan los códigos repetidos y se numeran los tres lotes en el orden del recorrido."],
        ["2", "Subdivisión",
         "El lote 002 se divide en dos lotes (4 lotes en total).",
         "El original conserva el 002; el nuevo recibe el 003; el lote antiguo 003 se renumera a 004. Resultado: 001…004.",
         "Renumeración de un solo lote; códigos registrado en R-3."],
        ["3", "Acumulación",
         "Los lotes 002 y 003 se acumulan (2 lotes).",
         "El sobreviviente conserva el 002; el 003 se retira. Resultado: 001 y 002, sin renumeración.",
         "El lote retirado era el último de la secuencia: no hay impacto en el resto del grupo."],
        ["4", "Modificación",
         "Se ajusta el límite común entre los lotes 001 y 002; no cambia el número de lotes.",
         "Los códigos 001 y 002 se conservan; se actualiza la geometría y se revalida R-2.",
         "Sin renumeración; cambio registrado en R-3."],
    ],
    weights=[450, 1150, 2450, 2450, 1780],
)

titulo("Casos de aplicación en Lámud (010501)", 3)
para(
    "Lámud presenta 1,258 lotes en 173 grupos manzana-sector, con 20 grupos no conformes (11.6%) y "
    "12 grupos con registros repetidos (13 registros en exceso). Los casos se aplicaron sobre el "
    "sector 01, manzana 029, donde los dos lotes del grupo comparten el código 001. Se aplicó la "
    "Propuesta A (método PERIMETRAL_N) y, tras la acumulación, el método TRIVIAL previsto en R-3."
)
tabla(
    "Tabla 10. Casos de aplicación en Lámud (010501), sector 01, manzana 029.",
    ["N.°", "Escenario", "Situación antes", "Resultado después", "Observación"],
    [
        ["1", "Regularización de partida",
         "Dos lotes con el mismo código 001 (duplicidad dentro de la misma manzana).",
         "Secuencia 001 y 002 por recorrido perimetral desde el frente principal.",
         "Se resuelve la duplicidad y se establece la numeración sucesiva del grupo."],
        ["2", "Subdivisión",
         "El lote 001 se divide en dos lotes (3 lotes en total).",
         "El original conserva el 001; el nuevo recibe el 002; el antiguo 002 se renumera a 003. Resultado: 001…003.",
         "Renumeración de un solo lote; registro en R-3."],
        ["3", "Acumulación",
         "Los lotes 001 y 002 se acumulan (1 lote).",
         "El sobreviviente conserva el 001; el 002 se retira. El grupo queda con un solo lote: método TRIVIAL (R-3).",
         "Caso límite previsto: un solo lote en la manzana; sin renumeración."],
        ["4", "Modificación",
         "El lote 001, ya único del grupo, amplía su área hacia el interior de la manzana.",
         "El código 001 se conserva; se actualiza la geometría y se revalida la unicidad de la clave compuesta.",
         "Sin renumeración; cambio registrado en R-3."],
    ],
    weights=[450, 1150, 2450, 2450, 1780],
)

titulo("Ejemplo detallado de la Propuesta A: renumeración de Santiago de Surco, sector 14, manzana 006", 3)
para(
    "El ejemplo siguiente muestra, lote por lote, la aplicación completa de la Propuesta A sobre la "
    "manzana 006 del sector 14 de Santiago de Surco: la depuración del grupo (N = 25), la "
    "determinación del punto de inicio por el frente principal, el recorrido perimetral y la "
    "asignación de la secuencia 001…025, con la validación R-2 y el registro R-3 correspondientes. "
    "Los códigos anteriores presentaban huecos (003, 005, 011, 017, 026) y un valor fuera de rango "
    "(030), que la renumeración elimina:"
)
filas_a = [
    (1, "001", "001", "Se conserva"),
    (2, "002", "002", "Se conserva"),
    (3, "004", "003", "Renumerado: se corrige el hueco 003"),
    (4, "006", "004", "Renumerado: se corrige el hueco 005"),
    (5, "007", "005", "Renumerado"),
    (6, "008", "006", "Renumerado"),
    (7, "009", "007", "Renumerado"),
    (8, "010", "008", "Renumerado"),
    (9, "012", "009", "Renumerado: se corrige el hueco 011"),
    (10, "013", "010", "Renumerado"),
    (11, "014", "011", "Renumerado"),
    (12, "015", "012", "Renumerado"),
    (13, "016", "013", "Renumerado"),
    (14, "018", "014", "Renumerado: se corrige el hueco 017"),
    (15, "019", "015", "Renumerado"),
    (16, "020", "016", "Renumerado"),
    (17, "021", "017", "Renumerado"),
    (18, "022", "018", "Renumerado"),
    (19, "023", "019", "Renumerado"),
    (20, "024", "020", "Renumerado"),
    (21, "025", "021", "Renumerado: se corrige el hueco 026"),
    (22, "027", "022", "Renumerado"),
    (23, "028", "023", "Renumerado"),
    (24, "029", "024", "Renumerado"),
    (25, "030", "025", "Renumerado: se corrige el valor fuera de rango (030 > N = 25)"),
]
tabla(
    "Tabla 11. Ejemplo detallado Propuesta A — códigos antes y después, UBIGEO 150140, sector 14, manzana 006 (N = 25).",
    ["N.°", "COD_LOTE antes", "COD_LOTE después", "Observación"],
    [list(f) for f in filas_a],
    weights=[500, 1300, 1300, 5180],
)
para(
    "Validación R-2 del resultado: 25 lotes, secuencia continua 001…025, sin vacíos, sin "
    "duplicados, sin huecos, sin valores fuera de rango, formato de tres dígitos numéricos y clave "
    "compuesta única. Registro R-3: UBIGEO 150140, método PERIMETRAL_N, versión de reglas vigente, "
    "códigos anterior y propuesto por lote y fecha de asignación."
)

titulo("Ejemplo detallado de la Propuesta B: renumeración de Lima, sector 01, manzana 087", 3)
para(
    "El ejemplo siguiente muestra la aplicación completa de la Propuesta B sobre la manzana 087 del "
    "sector 01 de Lima: la caracterización geométrica (manzana alargada, lotes a un solo lado del "
    "eje), la selección documentada del método LINEAL_BANDES_N, la definición de dos bandas de ocho "
    "lotes y la asignación de la secuencia 001…016 en orden de lectura. Los códigos anteriores "
    "partían del 045 y presentaban huecos:"
)
filas_b = [
    (1, "045", "1", "001", "Renumerado: inicia en 001"),
    (2, "046", "1", "002", "Renumerado"),
    (3, "047", "1", "003", "Renumerado"),
    (4, "048", "1", "004", "Renumerado"),
    (5, "049", "1", "005", "Renumerado"),
    (6, "050", "1", "006", "Renumerado"),
    (7, "051", "1", "007", "Renumerado"),
    (8, "052", "1", "008", "Renumerado"),
    (9, "053", "2", "009", "Renumerado"),
    (10, "054", "2", "010", "Renumerado"),
    (11, "058", "2", "011", "Renumerado: se corrigen los huecos 055, 056 y 057"),
    (12, "059", "2", "012", "Renumerado"),
    (13, "060", "2", "013", "Renumerado"),
    (14, "061", "2", "014", "Renumerado"),
    (15, "062", "2", "015", "Renumerado: se corrige el hueco 063"),
    (16, "064", "2", "016", "Renumerado"),
]
tabla(
    "Tabla 12. Ejemplo detallado Propuesta B — códigos antes y después, UBIGEO 150101, sector 01, manzana 087 (N = 16).",
    ["N.°", "COD_LOTE antes", "Banda", "COD_LOTE después", "Observación"],
    [list(f) for f in filas_b],
    weights=[500, 1150, 800, 1150, 4680],
)
para(
    "Validación R-2 del resultado: 16 lotes, secuencia continua 001…016 sin vacíos, duplicados ni "
    "huecos, formato de tres dígitos y clave compuesta única. Registro R-3: UBIGEO 150101, método "
    "LINEAL_BANDES_N con dos bandas de ocho lotes, ficha geométrica que justifica la selección, "
    "códigos anterior y propuesto por lote y fecha de asignación."
)

titulo("Síntesis de los casos de aplicación", 3)
para(
    "En total se documentaron dieciséis casos: cuatro por municipalidad, de los cuales uno corresponde "
    "a la regularización de partida y tres a los escenarios de gestión predial exigidos por la "
    "actividad f). El cuadro siguiente resume la cobertura:"
)
tabla(
    "Tabla 13. Síntesis de la cobertura de casos por escenario y municipalidad.",
    ["Escenario", "Santiago de Surco (150140)", "Lima (150101)", "Purús (250401)", "Lámud (010501)", "Cobertura"],
    [
        ["Regularización de partida", "Sí (tabla 7)", "Sí (tabla 8)", "Sí (tabla 9)", "Sí (tabla 10)", "4 de 4"],
        ["Subdivisión", "Sí (tabla 7)", "Sí (tabla 8)", "Sí (tabla 9)", "Sí (tabla 10)", "4 de 4"],
        ["Acumulación", "Sí (tabla 7)", "Sí (tabla 8)", "Sí (tabla 9)", "Sí (tabla 10)", "4 de 4"],
        ["Modificación", "Sí (tabla 7)", "Sí (tabla 8)", "Sí (tabla 9)", "Sí (tabla 10)", "4 de 4"],
        ["Propuesta metodológica aplicada", "A (PERIMETRAL_N)", "B (LINEAL_BANDES_N)", "A (PERIMETRAL_N)", "A + TRIVIAL", "Ambas propuestas ejercitadas"],
    ],
    weights=[1680, 1320, 1320, 1320, 1320, 1320],
)
para(
    "Los casos permiten verificar tres comportamientos comunes a ambas propuestas. Primero, la "
    "subdivisión y la acumulación alteran el número de lotes del grupo y, por tanto, obligan a "
    "renumerar para restaurar la secuencia 001…N que exige R-2; la renumeración se limita siempre al "
    "grupo manzana-sector y nunca afecta a otros grupos. Segundo, la modificación que no altera el "
    "número de lotes conserva los códigos y sólo exige revalidar R-2 y registrar el cambio en R-3; "
    "cuando la modificación incorpora un predio, el tratamiento se resuelve con el segmento SUB_LOTE "
    "(C-3) sin tocar la numeración de lotes. Tercero, todo cambio de código queda trazado con el "
    "valor anterior y el propuesto, de modo que ningún código ya difundido se pierde y cualquier "
    "renumeración es auditable."
)

titulo("Concordancia con los Términos de Referencia", 3)
tabla(
    "Tabla 14. Concordancia con los Términos de Referencia del servicio.",
    ["Actividad TDR", "Contenido exigido", "Sección del informe", "Situación"],
    [
        ["e)", "Elaborar por lo menos dos (02) propuestas metodológicas que establezcan los "
         "procedimientos para la generación de los códigos de lotes y predios.",
         "Desarrollo de actividades, actividad e) — Propuesta A (perimetral secuencial) y Propuesta "
         "B (lineal por bandas); tablas 2 a 5.", "Cumplida"],
        ["f)", "Elaborar ejemplos y casos de aplicación de la propuesta metodológica, considerando "
         "escenarios de gestión predial como la subdivisión, acumulación y modificación de lotes y "
         "predios en al menos cuatro (04) municipalidades.",
         "Desarrollo de actividades, actividad f) — Santiago de Surco (150140), Lima (150101), "
         "Purús (250401) y Lámud (010501); tablas 6 a 13.", "Cumplida"],
    ],
    weights=[800, 3700, 2880, 900],
)

titulo("Conclusiones", 1)
para(
    "Del desarrollo de las actividades e) y f) durante el Tercer Entregable se desprenden las "
    "siguientes conclusiones."
)
para(
    "Se formularon dos propuestas metodológicas completas para la generación de los códigos de "
    "lotes y predios: la Propuesta A, de codificación perimetral secuencial con renumeración "
    "controlada, y la Propuesta B, de codificación lineal por bandas con selección documentada de "
    "método. Ambas establecen un procedimiento por etapas con insumos, productos y controles, y "
    "producen códigos compatibles con las estructuras E-1 y E-2 y con los componentes C-1, C-2 y C-3 "
    "definidos en el Segundo Entregable; la validación R-2 y la trazabilidad R-3 operan de manera "
    "idéntica en las dos opciones. Con ello se cumple la actividad e) de los TDR."
)
para(
    "La diferencia esencial entre las propuestas reside en el criterio de orden y en la regla de "
    "punto de inicio: el recorrido perimetral desde el norte (R-1) en la Propuesta A, y la lectura "
    "lineal de bandas con selección de método documentada (R-3) en la Propuesta B. Esta diferencia "
    "responde a una misma raíz diagnosticada en el Primer Entregable —la discrecionalidad en el "
    "punto de inicio y en el orden— y la convierte en una decisión explícita, registrada y "
    "reproducible, en lugar de una práctica variable entre ámbitos y técnicos."
)
para(
    "Se elaboraron dieciséis casos de aplicación —cuatro por municipalidad— en Santiago de Surco "
    "(150140), Lima (150101), Purús (250401) y Lámud (010501), cubriendo los escenarios de "
    "subdivisión, acumulación y modificación en las cuatro municipalidades, más la regularización "
    "de partida de los grupos deficientes identificados en el Segundo Entregable. Con ello se cumple "
    "la actividad f) de los TDR, que exigía al menos cuatro municipalidades."
)
para(
    "Los casos muestran que la subdivisión y la acumulación son los escenarios que alteran la "
    "numeración: al cambiar el número de lotes del grupo, obligan a renumerar para restaurar la "
    "secuencia 001…N que exige R-2, siempre dentro del grupo afectado y con registro de los códigos "
    "anterior y propuesto conforme a R-3. La modificación, en cambio, conserva los códigos y sólo "
    "exige revalidar la integridad y registrar el cambio; cuando la modificación es de predios, el "
    "segmento SUB_LOTE resuelve la identificación adicional sin tocar la numeración de lotes."
)
para(
    "La matriz comparativa permite un criterio de selección preliminar —Propuesta A por defecto en "
    "manzanas regulares con información de frentes, Propuesta B en manzanas alargadas o lineales y "
    "en ámbitos sin arancel, y método TRIVIAL en grupos de un solo lote—, operando ambas como un "
    "único procedimiento con métodos alternativos. Dicho criterio, y en general las dos propuestas "
    "y sus casos, están sujetos a la validación y al ajuste con el equipo de la DPDFFS; la "
    "propuesta metodológica ajustada corresponderá al Cuarto Entregable."
)

titulo("Recomendaciones", 1)
para("Con base en lo anterior, se recomienda a la DPDFFS:")
lista([
    "Validar y ajustar, con el equipo de la DPDFFS, las dos propuestas metodológicas, la matriz "
    "comparativa y los casos de aplicación de este informe, conforme a la actividad g) de los TDR.",
    "Aprobar la combinación de métodos conforme al árbol de decisión de R-3: Propuesta A "
    "(PERIMETRAL_N) como método por defecto en manzanas regulares con información de frentes, "
    "Propuesta B (LINEAL_BANDES_N) en manzanas alargadas o lineales y en ámbitos sin capa de "
    "frentes, y método TRIVIAL en grupos de un solo lote.",
    "Adoptar la renumeración con registro de códigos anterior y propuesto (R-3) como procedimiento "
    "obligatorio ante subdivisión y acumulaciones, de modo que ningún código ya difundido se pierda.",
    "Incorporar en la especificación de la Plataforma los controles de R-2 (validación previa a la "
    "publicación) y el registro de la codificación aplicada previsto en R-3.",
    "Priorizar la regularización de los grupos deficientes identificados en el Segundo Entregable "
    "(1,082 grupos no conformes sobre 5,335 analizados, 20.3%) aplicando el método seleccionado, "
    "como primer caso de uso de la metodología aprobada.",
    "Dejar para el Cuarto Entregable el ajuste final de la propuesta metodológica, incorporando las "
    "observaciones y recomendaciones formuladas durante la validación con la DPDFFS.",
])

titulo("Anexos", 1)
para(
    "Se adjuntan como evidencia complementaria de las actividades e) y f) las siguientes piezas, "
    "elaboradas a partir de la información de lotes del entorno de trabajo del servicio."
)
titulo("Anexo 01", 2)
para(
    "Cuadro completo de casos de aplicación por municipalidad: los dieciséis casos documentados "
    "(regularización, subdivisión, acumulación y modificación) con sus códigos antes y después en "
    "las cuatro municipalidades."
)
titulo("Anexo 02", 2)
para(
    "Registro de la codificación aplicada (regla R-3) de los casos: ámbito (UBIGEO, sector y "
    "manzana), fecha, criterio y método aplicados, versión de las reglas y códigos anterior y "
    "propuesto por lote."
)
titulo("Anexo 03", 2)
para(
    "Ejemplos detallados de renumeración: Santiago de Surco, sector 14, manzana 006 (Propuesta A) y "
    "Lima, sector 01, manzana 087 (Propuesta B), con el detalle lote por lote de la secuencia antes "
    "y después."
)
titulo("Anexo 04", 2)
para(
    "Árbol de decisión de la selección del criterio de orden (regla R-3): TRIVIAL, LINEAL_BANDES y "
    "PERIMETRAL, con las condiciones geométricas de cada rama y su registro."
)
titulo("Anexo 05", 2)
para(
    "Síntesis de las propuestas metodológicas: procedimiento por etapas, insumos, productos, "
    "controles y ámbitos de aplicación de la Propuesta A y de la Propuesta B."
)

assert list(doc.element.body)[-1].tag == qn("w:sectPr"), "sectPr debe ser el último hijo"
doc.save(SALIDA)
print("Generado:", SALIDA)
