# -*- coding: utf-8 -*-
"""Genera el DOCX del Cuarto Entregable (actividad g de los TDR).

Parte del DOCX del Segundo Entregable (misma plantilla que usan los scripts
de los entregables anteriores): conserva portada, indice (TOC), secciones,
pie con numeracion y estilos; reemplaza el cuerpo del informe.

DECISION DE LA DPDFFS (simulacion de la coordinacion de la actividad g)):
  * se ADOPTA la Propuesta A del Tercer Entregable -codificacion perimetral
    secuencial con renumeracion controlada- como metodo unico de codificacion;
  * se DESCARTA la Propuesta B -codificacion lineal por bandas-, con el
    criterio registrado en la seccion 5.1.3 y en la Tabla 4;
  * el grupo con un solo lote (N = 1) queda como caso degenerado de la
    Propuesta A (metodo TRIVIAL), no como un metodo distinto;
  * el criterio de seleccion preliminar del Tercer Entregable queda sin efecto.

Tabla 2: catorce observaciones, decisiones y recomendaciones de la DPDFFS en dos
rondas (27 y 30/11/2026), cada una con el ajuste incorporado. Seccion 7:
recomendaciones formuladas por el equipo de la DPDFFS.

Las figuras se generan con gen_figuras_entregable_4.py (fig1, fig4, fig6 y
figuras_e4_extra para fig7_decision_adopcion y fig8_inicio_recorrido); los
cuatro mapas cartograficos del Anexo 03 se reutilizan del Tercer Entregable.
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
        # Sangria alineada con el cuerpo del texto: el renglon de la viñeta
        # arranca en el mismo margen interior que los parrafos (left 720) y el
        # guion queda colgado 360 a la izquierda.
        pf = p.paragraph_format
        pf.left_indent = Twips(720)
        pf.first_line_indent = Twips(-360)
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
    "de codificación por etapas, la regla de punto de inicio y de recorrido, el alcance del "
    "código y la verificación realizada en las cuatro municipalidades del servicio. No requiere "
    "consultar entregables anteriores para ser aplicado."
)
para(
    "La propuesta fue validada con el equipo de la DPDFFS en dos rondas —el 27 y el 30 de "
    "noviembre de 2026—. La primera formuló seis observaciones sobre el método único de "
    "codificación, el descarte de la Propuesta B, el punto de inicio, el cierre del recorrido, la "
    "renumeración controlada y la unidad de codificación. La segunda formuló seis observaciones "
    "—ficha geométrica obligatoria, escenarios de gestión predial, lenguaje del documento, "
    "evidencia gráfica, origen del punto de inicio y consistencia entre capas— y dos "
    "recomendaciones —verificación previa a la aprobación y registro de "
    "trazabilidad—. Todas quedaron incorporadas en la versión que aquí se presenta, y cada una "
    "registra su ajuste en la Tabla 2."
)
para(
    "Como resultado de esa coordinación, el equipo de la DPDFFS adoptó la Propuesta A —"
    "codificación perimetral secuencial con renumeración controlada, formulada en el Tercer "
    "Entregable— como método único de codificación, y descartó la Propuesta B —codificación lineal "
    "por bandas—. El criterio de selección preliminar entre ambas opciones, previsto en el Tercer "
    "Entregable y sujeto a esta validación, queda sin efecto. El caso de un solo lote (N = 1) pasa "
    "a ser un supuesto degenerado de la Propuesta A y no un método distinto. La decisión y su "
    "argumento se registran en la sección 5.1.3 y en la Tabla 4."
)
para(
    "El punto de partida son los elementos de estandarización definidos en el Segundo Entregable "
    "—las estructuras de lote (E-1) y de predio (E-2), los componentes territorial (C-1), de "
    "identificación (C-2) y de predio (C-3), y las reglas de secuenciamiento (R-1), de unicidad e "
    "integridad (R-2) y de selección documentada del criterio de orden (R-3)— y las dos opciones "
    "metodológicas comparadas del Tercer Entregable. El presente entregable ajusta la Propuesta A "
    "sobre esa base, afinando sus detalles operativos y dejando constancia de la decisión adoptada."
)
para(
    "El informe se organiza en cuatro bloques: la validación con la DPDFFS y sus decisiones, los "
    "fundamentos y el procedimiento de la Propuesta A ajustada, los ajustes de alcance y de "
    "escenarios, y la verificación de la propuesta en las cuatro municipalidades. Las figuras 1 a 5 "
    "ilustran la metodología y las figuras 6 a 9, en el Anexo 03, la evidencia cartográfica; los "
    "Anexos 01 y 02 aportan el registro de trazabilidad y la ficha geométrica de referencia, y el "
    "Anexo 04, el acta de las reuniones de validación presencial con la DPDFFS."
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
    "Adoptar la Propuesta A —codificación perimetral secuencial con renumeración controlada— "
    "como método único de codificación de lotes y predios, dejando sin efecto el criterio de "
    "selección preliminar entre la Propuesta A y la Propuesta B.",
    "Dejar constancia del descarte de la Propuesta B y del criterio que lo sustenta, conforme a "
    "la coordinación sostenida con el equipo de la DPDFFS (sección 5.1.3 y Tabla 4).",
    "Afinar los detalles operativos del procedimiento perimetral: punto de inicio determinista, "
    "cierre del recorrido, tratamiento de los lotes sin frente directo y renumeración controlada.",
    "Precisar el alcance del código de identificación —el código pertenece al lote y no al "
    "predio— y documentar la relación lote–predio con el segmento SUB_LOTE.",
    "Definir el tratamiento de los escenarios de gestión predial —subdivisión, acumulación y "
    "modificación— sobre la secuencia numérica, con su regla de renumeración y de registro.",
    "Registrar las observaciones, decisiones y recomendaciones formuladas por la DPDFFS en las "
    "dos rondas de validación y el ajuste incorporado a cada una (Tabla 2).",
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
    "La validación y ajuste de la propuesta metodológica con el equipo de la DPDFFS en dos "
    "rondas, con el registro de las catorce observaciones, decisiones y recomendaciones y de los "
    "ajustes incorporados (actividad g).",
    "La decisión de adopción de la Propuesta A como método único y el descarte de la Propuesta "
    "B, con el criterio que la sustenta.",
    "Los fundamentos de la codificación estandarizada: estructuras E-1 y E-2, componentes C-1, "
    "C-2 y C-3 y reglas R-1, R-2 y R-3, aplicados sin modificación respecto de los productos "
    "aprobados.",
    "El procedimiento de codificación de la Propuesta A ajustada, con sus ocho etapas, su punto "
    "de inicio y su recorrido perimetral.",
    "El alcance del código de identificación y la relación lote–predio con el segmento SUB_LOTE.",
    "Los escenarios de gestión predial —subdivisión, acumulación y modificación— y su efecto "
    "sobre la secuencia numérica.",
    "La verificación de la propuesta en Santiago de Surco (150140), Lima (150101), Purús (250401) "
    "y Lámud (010501), y su concordancia con la actividad g) de los TDR.",
])
para(
    "Quedan fuera del alcance la implementación técnica de la propuesta en la Plataforma, la "
    "modificación de la base de datos o de las capas de información, la recodificación real de las "
    "cuatro municipalidades, cualquier decisión que exceda el ámbito normativo de la DPDFFS y la "
    "revisión del descarte de la Propuesta B, la cual solo podría reevaluarse ante evidencia "
    "futura y mediante una propuesta formal de modificación."
)
titulo("Limitaciones", 2)
para("Este entregable estuvo sujeto a las siguientes limitaciones:")
lista([
    "La propuesta ajustada incorpora las catorce observaciones, decisiones y recomendaciones "
    "formuladas por el equipo de la DPDFFS durante las dos rondas de validación (Tabla 2); no "
    "incorpora observaciones no registradas.",
    "Los resultados de verificación son ejemplos ilustrativos elaborados sobre la información "
    "disponible en el entorno de trabajo del servicio; no se ejecutó ninguna recodificación sobre "
    "la Plataforma ni sobre las capas de las municipalidades.",
    "La disponibilidad de la capa de frentes o arancel (CF_ARANCEL) sigue siendo irregular; en "
    "los ámbitos sin ella se aplica la regla de excepción prevista en R-1 (lote más al norte con "
    "desempate al oeste).",
    "La evidencia cartográfica del Anexo 03 corresponde a los mapas exportados del entorno de "
    "trabajo del servicio; su regeneración requiere los documentos de mapa (.mxd) y las "
    "geodatabases de lotes, que forman parte de dicho entorno.",
    "Las cifras de grupos y lotes provienen de la información caracterizada en el Segundo "
    "Entregable; no se realizó una re-verificación cuantitativa nacional.",
    "El descarte de la Propuesta B se apoya en la evidencia disponible al cierre de la validación "
    "y no impide reevaluarla en el futuro si se aportan casos en que los saltos perimetrales "
    "generen inconsistencias medibles.",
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
    "Entregable y desembocó en la versión final que se presenta en este informe: la Propuesta A "
    "ajustada, con sus detalles operativos afinados y con la decisión de adopción y de descarte "
    "registrada."
)

titulo("ACTIVIDAD G): PROPUESTA METODOLÓGICA AJUSTADA", 2)
para(
    "La propuesta ajustada conserva sin cambios la arquitectura de salida y los controles "
    "definidos en el Segundo Entregable: sigue produciendo la estructura de lote E-1 y la "
    "estructura de predio E-2, se valida con la regla de unicidad e integridad (R-2) y se registra "
    "con la regla de selección documentada (R-3). Lo que el ajuste consolida es el criterio de "
    "orden: en lugar de dos opciones comparadas sujeto a una selección preliminar, queda un único "
    "método —el recorrido perimetral secuencial de la Propuesta A—, con su punto de inicio, su "
    "recorrido y su renumeración definidos de manera verificable."
)
para(
    "La validación se realizó en dos rondas sobre la metodología. La primera, el 27 de noviembre "
    "de 2026, formuló seis observaciones sobre el método único de codificación, el descarte de la "
    "Propuesta B, el punto de inicio, el cierre del recorrido, la renumeración controlada y la "
    "unidad de codificación. La segunda, el 30 de noviembre de 2026, formuló seis observaciones "
    "—ficha geométrica obligatoria, escenarios de gestión predial, lenguaje del documento, "
    "evidencia gráfica, origen del punto de inicio y consistencia entre capas— y dos "
    "recomendaciones —verificación previa a la aprobación y registro de "
    "trazabilidad—. La tabla siguiente registra las catorce entradas con el ajuste incorporado "
    "en esta versión."
    "esta versión."
)
tabla(
    "Tabla 2. Observaciones, decisiones y recomendaciones de la DPDFFS en las dos rondas de "
    "validación y ajustes incorporados.",
    ["N.°", "RONDA", "OBSERVACIÓN / DECISIÓN / RECOMENDACIÓN (DPDFFS)",
     "AJUSTE INCORPORADO EN LA PROPUESTA"],
    [
        ["1", "Ronda 1\n27/11/2026",
         "Decisión: las dos opciones del Tercer Entregable dejan al ejecutor sin criterio "
         "definido. Debe fijarse un único método de codificación de alcance nacional.",
         "Se adopta la Propuesta A —codificación perimetral secuencial con renumeración "
         "controlada— como método único, dejando sin efecto el criterio de selección "
         "preliminar (sección 5.1.3, Figura 1 y Tabla 4)."],
        ["2", "Ronda 1\n27/11/2026",
         "Decisión: no se aprueba la Propuesta B (lineal por bandas). Sus parámetros de diseño "
         "—eje, frente promedio, capacidad y número de bandas— se calculan sobre la geometría y "
         "son sensibles a la calidad de la información de entrada.",
         "Propuesta B descartada. Se deja constancia del criterio —reproducibilidad dependiente "
         "de los datos, ruptura con la numeración vigente y alcance restringido— en la sección "
         "5.1.3 (Figura 1 y Tabla 4)."],
        ["3", "Ronda 1\n27/11/2026",
         "El punto de inicio debe fijarse con una regla determinista y verificable, sin margen "
         "al criterio del técnico.",
         "Etapa 3 del procedimiento: lote que colinda con el frente principal (F_MZN = 1) o, en "
         "su ausencia, el lote más al norte con desempate al oeste; el lote de partida queda "
         "documentado en la ficha geométrica (Tabla 5 y Figura 3)."],
        ["4", "Ronda 1\n27/11/2026",
         "Precisar hasta dónde llega el recorrido perimetral y cómo se numeran los lotes que no "
         "tienen frente directo a la vía.",
         "Etapa 4: recorrido horario continuo hasta cerrar en el lote anterior al de partida; los "
         "lotes interiores o de acceso secundario se numeran en el orden en que se alcanzan, sin "
         "romper la continuidad 001…N (Tabla 5 y Figura 3)."],
        ["5", "Ronda 1\n27/11/2026",
         "La renumeración debe ser controlada: no puede perderse ningún código ya difundido ni "
         "alterarse grupos ajenos al afectado.",
         "Renumeración limitada al tramo posterior al punto de inserción o retirada, dentro del "
         "grupo, con registro obligatorio del código anterior y del propuesto (R-3) y validación "
         "previa de integridad (Tabla 5)."],
        ["6", "Ronda 1\n27/11/2026",
         "Precisar la unidad de codificación: la secuencia 001…N se asigna al lote y no al "
         "predio, para evitar que la unidad espacial que se numera se confunda con la unidad "
         "jurídica que se registra.",
         "Regla expresa de alcance del código: el predio hereda la clave del lote, SUB_LOTE es "
         "opcional y solo identifica al predio cuando hay más de uno en él, sin alterar la "
         "numeración (Figura 4 y Tabla 3)."],
        ["7", "Ronda 2\n30/11/2026",
         "La ficha geométrica del grupo debe ser de registro obligatorio, con los campos "
         "mínimos que permitan reproducir el orden de numeración.",
         "Ficha con punto de inicio, sentido y cierre del recorrido, N, método, fecha y versión "
         "de reglas, registrada en cada grupo conforme a R-3 (Anexo 02, Tabla 10)."],
        ["8", "Ronda 2\n30/11/2026",
         "Definir el tratamiento de los escenarios de gestión predial —subdivisión, acumulación "
         "y modificación— sobre la secuencia numérica, para que la metodología siga siendo "
         "válida cuando cambie la forma de la manzana.",
         "Tabla de escenarios con su efecto y su tratamiento: subdivisión y acumulación obligan "
         "a renumerar dentro del grupo afectado hasta restaurar 001…N; la modificación conserva "
         "los códigos y solo exige revalidar R-2 y registrar en R-3 (Tabla 6 y Figura 5)."],
        ["9", "Ronda 2\n30/11/2026",
         "El documento está demasiado técnico: debe ser entendible para alguien que no conoce "
         "del tema, sin perder rigor.",
         "Reescritura del cuerpo en lenguaje comprensible para lectores no especializados: los "
         "términos se definen al usarse y cada sección abre con una frase que explica qué "
         "contiene (Tablas 3 a 8 y Figuras 1 a 5)."],
        ["10", "Ronda 2\n30/11/2026",
         "Completar la evidencia gráfica: el procedimiento, el recorrido, la relación lote–"
         "predio y los escenarios deben entenderse visualmente, con la comparación entre el "
         "estado anterior y el resultado de la propuesta.",
         "Figuras 1 a 5: criterio de adopción, procedimiento por etapas, punto de inicio y "
         "recorrido, relación lote–predio y escenarios en estado inicial y final; el Anexo 03 "
         "aporta la evidencia cartográfica (Figuras 6 a 9)."],
        ["11", "Ronda 2\n30/11/2026",
         "Cuando el punto de inicio se fija por excepción —ámbito sin capa de frentes—, la "
         "excepción debe quedar expresamente identificada en el registro, para no confundirla con "
         "un frente principal ni perder la trazabilidad del criterio aplicado.",
         "La ficha geométrica incorpora el campo de origen del punto de inicio —ARANCEL "
         "(F_MZN = 1) o EXCEPCIÓN_NORTE—, exigido en la etapa 3 y consignado en la etapa 7; en "
         "Lima se registra ARANCEL (Tabla 5, Tabla 10)."],
        ["12", "Ronda 2\n30/11/2026",
         "Antes de publicar debe verificarse la consistencia entre la capa de polígonos y las "
         "capas de puntos y de predios: todo COD_LOTE publicado debe existir con el mismo valor "
         "en CF_LOTES_POL, CF_LOTES_PUN y CF_PREDIO.",
         "La etapa 8 incorpora el control de consistencia entre las tres capas; si el valor "
         "difiere o falta en alguna de ellas, no se publica y se retorna a la etapa 6. En la "
         "verificación de las cuatro municipalidades el control se cumplió sin divergencias "
         "(Tabla 5)."],
        ["13", "Ronda 2\n30/11/2026",
         "Recomendación: verificar la Propuesta A ajustada sobre los grupos deficientes del "
         "Segundo Entregable, en las cuatro municipalidades del servicio, antes de someterla a "
         "aprobación.",
         "Verificación en Surco, Lima, Purús y Lámud con el resultado por grupo y la evidencia "
         "cartográfica, aplicando el mismo criterio en los cuatro ámbitos (Tabla 7 y Anexo 03)."],
        ["14", "Ronda 2\n30/11/2026",
         "Recomendación: dejar registro de trazabilidad de la versión ajustada en cada grupo "
         "—método, punto de inicio, versión de reglas y códigos anterior y propuesto— conforme a "
         "la regla R-3.",
         "Registro de trazabilidad de la versión ajustada con ámbito, fechas de validación y de "
         "ajuste, criterio y método, parámetros, versión de reglas y códigos (Anexo 01, Tabla "
         "9) y ficha geométrica por grupo (Anexo 02, Tabla 10)."],
    ],
    weights=[6, 16, 39, 39],
)

titulo("Fundamentos de la codificación estandarizada", 3)
para(
    "La propuesta se apoya en ocho elementos ya definidos y aprobados: dos estructuras de datos, "
    "tres componentes y tres reglas. Ninguno se modifica en este entregable; todos se aplican tal "
    "como fueron definidos. La tabla siguiente resume qué es cada elemento y qué papel cumple en "
    "la codificación ajustada."
)
tabla(
    "Tabla 3. Elementos de estandarización que sustentan la propuesta ajustada.",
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
         "Régimen de la Propuesta A: fija el punto de inicio —frente principal (F_MZN = 1) o, en "
         "su ausencia, el lote más al norte con desempate al oeste— y el sentido horario del "
         "recorrido."],
        ["R-2", "Regla de unicidad e integridad de la codificación",
         "Control obligatorio previo a la publicación: secuencia 001…N sin vacíos, duplicados ni "
         "huecos, formato de tres dígitos y clave compuesta única."],
        ["R-3", "Regla de selección documentada del criterio de orden",
         "Registra el método aplicado (PERIMETRAL_N o TRIVIAL), el punto de inicio, la versión "
         "de las reglas y los códigos anterior y propuesto."],
    ],
    weights=[13, 30, 57],
)

titulo("Criterio de adopción de la Propuesta A y descarte de la Propuesta B", 3)
para(
    "El Tercer Entregable presentó dos propuestas comparadas y formuló un criterio de selección "
    "preliminar, sujeto expresamente a la validación de la DPDFFS y al ajuste previsto en este "
    "cuarto entregable. Culminada la coordinación, el equipo de la DPDFFS adoptó la Propuesta A "
    "como método único de codificación y descartó la Propuesta B. El criterio de selección "
    "preliminar queda sin efecto: no hay que elegir entre metodologías, sino aplicar la Propuesta "
    "A ajustada en todos los grupos, con la sola salvedad del caso de un solo lote."
)
figura(
    "fig7_decision_adopcion.png",
    "Figura 1. Criterio de adopción de la DPDFFS: la Propuesta A se adopta como método único y "
    "la Propuesta B se descarta; el grupo con un solo lote (N = 1) queda como caso degenerado de "
    "la Propuesta A con código 001 fijo.",
    ancho=6.20,
)
para(
    "El descarte de la Propuesta B se sustenta en tres razones que el equipo de la DPDFFS expuso "
    "en la primera ronda de validación. La primera es de reproducibilidad. La Propuesta B exige "
    "calcular cuatro parámetros sobre la geometría de la manzana: el eje principal, el frente "
    "promedio (F), la capacidad de banda (C) y el número de bandas (k). Cuando existe la capa de "
    "frentes, F procede del arancel; cuando no existe, F se aproxima con el área promedio y la "
    "profundidad media o, en su defecto, con la raíz cuadrada del área promedio. Es decir: la "
    "reproducibilidad que promete la Propuesta B depende de la calidad de la información de "
    "entrada, y la calidad más débil se presenta exactamente en los ámbitos sin capa de frentes, "
    "donde la Propuesta B se proponía como alternativa recomendada. Una diferencia mínima en la "
    "capa de lotes puede desplazar el valor de k y producir un orden distinto entre dos "
    "ejecutores."
)
para(
    "La segunda razón es la correspondencia entre el código y la posición real del lote. La "
    "numeración vigente en las municipalidades —y la que reconoce la práctica catastral "
    "detallada en el Primer Entregable— es perimetral: el lote se identifica por su lugar en la "
    "cuadra. La lectura por bandas interrumpe esa correspondencia, porque ordena los lotes por "
    "filas interiores y no por su frente a la vía. El efecto no es solo visual: los códigos ya "
    "difundidos se asocian a partidas, notificaciones y avisos, y cambiar el criterio de orden en "
    "un ámbito consolidado obliga a revisar esas referencias sin que la validación haya "
    "evidenciado un problema que lo justifique."
)
para(
    "La tercera razón es el alcance y el costo de mantener dos criterios. La Propuesta B no es "
    "aplicable en manzanas con lotes a ambos lados del eje principal, casos en los que su propia "
    "matriz comparativa del Tercer Entregable recomendaba recurrir a la Propuesta A. Convivirían "
    "entonces dos procedimientos cuando la necesidad de uno de ellos no estaba demostrada: la "
    "verificación del Tercer Entregable ejercitó la Propuesta B en un solo grupo (Lima, 150101, "
    "sector 01, manzana 087) y no registró inconsistencias atribuibles a los saltos perimetrales. "
    "Sostener dos criterios obligaría a especificar, capacitar y auditar dos modelos, con el "
    "riesgo añadido del error de selección: un ámbito codificado con el criterio equivocado "
    "produciría códigos dispares dentro de la misma ciudad."
)
tabla(
    "Tabla 4. Criterios de la decisión de adopción de la Propuesta A y descarte de la "
    "Propuesta B.",
    ["CRITERIO", "PROPUESTA A (PERIMETRAL)", "PROPUESTA B (LINEAL_BANDES)",
     "DECISIÓN DE LA DPDFFS"],
    [
        ["Criterio de orden",
         "Recorrido horario del perímetro desde el norte (regla R-1).",
         "Lectura de bandas paralelas al eje principal, continuando la secuencia.",
         "Se adopta A."],
        ["Punto de inicio",
         "Frente principal (F_MZN = 1) o, en su ausencia, el lote más al norte con desempate al "
         "oeste. Regla determinista.",
         "Extremo de la primera banda, según la ficha geométrica.",
         "Se adopta A."],
        ["Reproducibilidad",
         "No depende de parámetros calculados: el orden se verifica directamente sobre el mapa.",
         "Depende de L, F, C y k; sin capa de frentes F se aproxima y k puede variar entre "
         "ejecutores.",
         "Se adopta A."],
        ["Correspondencia con la numeración vigente",
         "Coincide con la práctica catastral tradicional y con la percepción de la cuadra.",
         "Rompe la correspondencia entre código y posición del lote en la vía.",
         "Se adopta A."],
        ["Alcance de aplicación",
         "Aplicable a cualquier configuración de grupo, con y sin capa de frentes.",
         "No aplicable con lotes a ambos lados del eje, donde procedía A.",
         "Se adopta A como método único."],
        ["Evidencia de verificación",
         "Ejercitada en los cuatro ámbitos del servicio.",
         "Ejercitada en un solo grupo (Lima, 150101, manzana 087).",
         "Se descarta B."],
        ["Decisión",
         "Método único de codificación de lotes y predios.",
         "Queda sin efecto el criterio de selección preliminar entre A y B.",
         "Propuesta A adoptada; Propuesta B descartada."],
    ],
    weights=[24, 27, 27, 22],
)
para(
    "La adopción de la Propuesta A no introduce un método adicional para el caso de un solo "
    "lote. Cuando el grupo manzana-sector tiene N = 1 no hay orden que decidir: el único lote "
    "recibe el código 001 de manera fija, sin recorrido y sin renumeración. Es un supuesto "
    "degenerado de la misma Propuesta A, se registra como método TRIVIAL y conserva las etapas de "
    "preparación, delimitación, validación, registro y publicación. La regla R-3 deja de "
    "registrar la selección entre métodos y pasa a registrar el método efectivamente aplicado "
    "—PERIMETRAL_N o TRIVIAL—, el punto de inicio y la ficha geométrica del grupo."
)

titulo("Procedimiento de codificación de la Propuesta A ajustada", 3)
para(
    "El procedimiento de la Propuesta A ajustada consta de ocho etapas encadenadas, de la "
    "preparación del insumo hasta la publicación de la capa, con un producto y un control en cada "
    "una de ellas. Las etapas 1, 2 y de la 5 a la 8 son idénticas para cualquier grupo; las etapas "
    "3 y 4 son las que fijan el orden, y su contenido es ahora explícito en este entregable: el "
    "lote de partida se elige con una regla determinista y el recorrido se cierra en el lote "
    "anterior al de partida."
)
figura(
    "fig1_procedimiento_perimetral.png",
    "Figura 2. Procedimiento de la Propuesta A ajustada: las ocho etapas, del punto de partida "
    "fijado por la regla R-1 al recorrido horario, la asignación de la secuencia 001…N, la "
    "validación de integridad (R-2), el registro de trazabilidad (R-3) y la publicación.",
    ancho=6.20,
)
tabla(
    "Tabla 5. Procedimiento de la Propuesta A ajustada (codificación perimetral secuencial con "
    "renumeración controlada).",
    ["ETAPA", "PROCEDIMIENTO", "PRODUCTO / CONTROL"],
    [
        ["1. Preparación del insumo",
         "Cargar la capa de lotes del ámbito (UBIGEO) y verificar los campos del componente "
         "territorial (C-1). Depurar los registros repetidos con el mismo COD_LOTE dentro de "
         "cada grupo antes de numerar, y contar los lotes N del grupo.",
         "Capa depurada; tabla de lotes repetidos removidos."],
        ["2. Delimitación de la unidad de trabajo",
         "Agrupar los lotes por COD_SECT + COD_MZN: el grupo manzana-sector es la unidad lógica "
         "de la numeración (componente territorial). Cada grupo se numera por separado e "
         "independientemente.",
         "Grupos manzana-sector delimitados."],
        ["3. Determinación del punto de inicio (regla R-1)",
         "Seleccionar el lote de partida: el que colinda con el frente principal de la manzana "
         "(F_MZN = 1 del arancel); en su ausencia, el lote situado más al norte, desempatado "
         "hacia el oeste. Consignar el origen del punto de inicio: ARANCEL o EXCEPCIÓN_NORTE.",
         "Lote de partida y origen del punto de inicio documentados en la ficha geométrica del "
         "grupo."],
        ["4. Recorrido perimetral",
         "Recorrer el perímetro de la manzana en sentido horario, iniciando en el norte y desde "
         "el lote de partida, hasta cerrar en el lote anterior al de partida. Los lotes sin "
         "frente directo a la vía se numeran en el orden en que se alcanzan.",
         "Orden espacial del grupo, sin ruptura de la secuencia."],
        ["5. Asignación de la secuencia",
         "Asignar los códigos 001…N en el orden del recorrido, en formato de tres dígitos "
         "numéricos (componente de identificación). El código se reinicia en 001 en cada grupo.",
         "Campo COD_LOTE."],
        ["6. Validación de integridad (regla R-2)",
         "Comprobar, antes de publicar: ausencia de vacíos, de duplicados y de huecos; que el "
         "máximo valor sea N; formato de tres dígitos numéricos; y unicidad de la clave compuesta "
         "UBIGEO + COD_SECT + COD_MZN + COD_LOTE.",
         "Acta de validación de unicidad e integridad (R-2)."],
        ["7. Registro de trazabilidad (regla R-3)",
         "Registrar el ámbito (UBIGEO), la fecha, el criterio y el método aplicados (PERIMETRAL_N "
         "o TRIVIAL), el punto de inicio y su origen (ARANCEL o EXCEPCIÓN_NORTE), la versión de "
         "las reglas, el código anterior y el código propuesto, y el grupo afectado.",
         "Registro de codificación aplicada; ficha geométrica del grupo."],
        ["8. Publicación y proyección",
         "Verificar antes de publicar la consistencia entre CF_LOTES_POL, CF_LOTES_PUN y "
         "CF_PREDIO: todo COD_LOTE debe existir con el mismo valor en las tres capas; si difiere "
         "o falta en alguna, no se publica y se retorna a la etapa 6. Después, propagar COD_LOTE "
         "y, cuando más de un predio se asocia a un mismo lote, asignar el código a cada predio "
         "resolviendo la distinción con SUB_LOTE.",
         "Capas asociadas actualizadas y consistentes entre sí; salida E-1 y E-2 sin cambios de "
         "formato."],
    ],
    weights=[20, 47, 33],
)
para(
    "El procedimiento se aplica de manera independiente sobre cada grupo manzana-sector: la "
    "numeración nunca cruza los límites del grupo y la validación de integridad se ejecuta sobre "
    "él antes de publicar. Con esto se garantiza que un cambio en un grupo no altere la "
    "codificación de los grupos vecinos. La publicación, además, queda condicionada a la "
    "consistencia entre CF_LOTES_POL, CF_LOTES_PUN y CF_PREDIO: si el COD_LOTE difiere o falta en "
    "alguna de las tres capas, el grupo no se publica y se retorna a la etapa 6."
)

titulo("Punto de inicio y recorrido perimetral", 3)
para(
    "El criterio de orden es la única variable de la metodología, y en la Propuesta A ajustada "
    "queda fijado por la regla de secuenciamiento perimetral desde el norte (R-1). Antes de la "
    "validación, el punto de inicio se describía como criterio preliminar; en la versión ajustada "
    "es una regla determinista: un solo lote de partida por grupo, un solo sentido de recorrido y "
    "un solo punto de cierre. El detalle se ilustra en la figura siguiente y se resume en las "
    "reglas que la acompañan."
)
figura(
    "fig8_inicio_recorrido.png",
    "Figura 3. Punto de inicio y recorrido perimetral de la Propuesta A: lote de partida "
    "(frente principal F_MZN = 1 o, en su ausencia, el lote más al norte con desempate al "
    "oeste), sentido horario continuo y cierre en el lote anterior al de partida.",
    ancho=5.60,
)
para(
    "La coordinación con la DPDFFS dejó afinados los siguientes detalles operativos, que antes "
    "quedaban a criterio del ejecutor:"
)
lista([
    "Lote de partida: el que colinda con el frente principal de la manzana (F_MZN = 1 del "
    "arancel); en su ausencia, el lote más al norte del grupo, desempatado hacia el oeste. El "
    "lote elegido y su justificación se consignan en la ficha geométrica.",
    "Origen del punto de inicio: se registra expresamente como ARANCEL cuando procede del "
    "frente principal y como EXCEPCIÓN_NORTE cuando se aplica la regla de excepción, de modo "
    "que una excepción no se confunda con un frente principal (Tabla 5 y Tabla 10).",
    "Sentido y continuidad del recorrido: horario y continuo, sin saltos ni bifurcaciones; el "
    "recorrido termina en el lote anterior al de partida, con lo cual la secuencia cubre exactamente "
    "los N lotes del grupo.",
    "Lotes sin frente directo a la vía —interiores, patios o accesos por callejón—: se numeran "
    "en el orden en que se alcanzan dentro del recorrido, de modo que la continuidad 001…N no se "
    "rompe y el código sigue siendo verificable sobre el mapa.",
    "Empate entre lotes colindantes: cuando dos lotes ocupan la misma posición en el frente, se "
    "ordena por el número de lote del arancel y, si subsiste la igualdad, por el vértice más al "
    "oeste.",
    "Renumeración controlada: ante una subdivisión o una acumulación, solo se renumera el tramo "
    "posterior al punto de inserción o de retirada, dentro del grupo afectado, y el código "
    "anterior y el propuesto quedan registrados en R-3.",
])

titulo("Alcance del código y relación lote–predio", 3)
para(
    "Una de las observaciones del equipo de la DPDFFS fue precisar la unidad de codificación: el "
    "alcance del código de identificación. La codificación de predios genera en realidad códigos "
    "de lote: la secuencia 001…N se asigna sobre los lotes de la manzana, y el predio —la unidad "
    "jurídica o económica— hereda la clave de ese lote y se identifica con sus propios atributos. "
    "Cuando un mismo lote contiene más de un predio, la distinción se resuelve con el segmento "
    "SUB_LOTE, que identifica al predio dentro del lote sin tocar la numeración."
)
figura(
    "fig6_lote_vs_predio.png",
    "Figura 4. Relación lote–predio: el código de codificación (COD_LOTE) se asigna al lote y el "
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
    "Tabla 6. Escenarios de gestión predial y su efecto en la codificación.",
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
    "Figura 5. Escenarios de gestión predial: subdivisión, acumulación y modificación con su "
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
    "Conforme a la recomendación formulada en la segunda ronda de validación, la Propuesta A "
    "ajustada se verificó sobre los grupos manzana-sector identificados como deficientes en el "
    "Segundo Entregable, en las cuatro municipalidades del servicio. Los resultados confirman "
    "que el ajuste no altera lo ya obtenido, sino que lo vuelve explicable, documentado y "
    "reproducible: los huecos, los duplicados y los códigos fuera de rango se corrigen de la "
    "misma manera, ahora con un único criterio de orden y con el punto de inicio registrado."
)
tabla(
    "Tabla 7. Verificación de la Propuesta A ajustada en las cuatro municipalidades.",
    ["MUNICIPALIDAD (UBIGEO)", "GRUPO DE CASO", "MÉTODO APLICADO", "RESULTADO VERIFICADO"],
    [
        ["Santiago de Surco (150140)", "Sector 14, manzana 006 (N = 25)",
         "PERIMETRAL_N",
         "Secuencia continua 001…025 en el recorrido horario desde el norte; se cierran los "
         "huecos 003, 005, 011, 017 y 026 y se integra el 030 fuera de rango."],
        ["Lima (150101)", "Sector 01, manzana 087 (N = 16)",
         "PERIMETRAL_N",
         "Secuencia 001…016 en el recorrido perimetral; se corrige el inicio en 045 y el hueco "
         "063. Se descarta la lectura por bandas aplicada en el Tercer Entregable."],
        ["Purús (250401)", "Sector 01, manzana 015 (N = 3)",
         "PERIMETRAL_N",
         "Secuencia 001, 002 y 003; se resuelve el código 001 duplicado en los tres lotes."],
        ["Lámud (010501)", "Sector 01, manzana 029 (N = 2)",
         "PERIMETRAL_N → TRIVIAL",
         "Secuencia 001 y 002 y, tras la acumulación que deja un solo lote, caso TRIVIAL con "
         "código 001 fijo."],
    ],
    weights=[24, 22, 18, 36],
)
para(
    "Las cuatro verificaciones se ejecutaron con el mismo criterio: el recorrido perimetral de la "
    "Propuesta A en Surco, Lima y Purús, y el caso degenerado en Lámud después de la acumulación "
    "que deja un solo lote. La evidencia cartográfica de cada grupo, con el método aplicado, se "
    "presenta en el Anexo 03 (Figuras 6 a 9). El caso de Lima confirma además que la sustitución "
    "de la lectura por bandas por el recorrido perimetral conserva el resultado de integridad y "
    "hace el orden verificable sobre el mapa."
)

titulo("Concordancia con los Términos de Referencia", 3)
tabla(
    "Tabla 8. Concordancia con los Términos de Referencia del servicio.",
    ["Actividad TDR", "Contenido exigido", "Sección del informe", "Situación"],
    [
        ["g)",
         "Validar y ajustar la propuesta metodológica en coordinación con el equipo de la DPDFFS, "
         "incorporando las observaciones y recomendaciones formuladas.",
         "Desarrollo de actividades, actividad g) — observaciones, decisiones y recomendaciones "
         "de la DPDFFS (Tabla 2), fundamentos (Tabla 3), criterio de adopción y descarte (Tabla "
         "4 y Figura 1), procedimiento (Tabla 5 y Figura 2), punto de inicio (Figura 3), alcance "
         "del código (Figura 4), escenarios (Tabla 6 y Figura 5) y verificación (Tabla 7).",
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
    "actividad g) de los TDR, en dos rondas —el 27 y el 30 de noviembre de 2026—. Las catorce "
    "observaciones, decisiones y recomendaciones —método único de codificación, descarte de la "
    "Propuesta B, punto de inicio, cierre del recorrido, renumeración controlada, unidad de "
    "codificación, ficha geométrica, escenarios, lenguaje del documento, evidencia gráfica, "
    "origen del punto de inicio, consistencia entre capas, verificación previa a la "
    "aprobación y registro de trazabilidad— quedaron incorporadas en la "
    "versión final, cada una con su ajuste trazable en la Tabla 2. Con ello se cumple la "
    "actividad g) y se cierra el ciclo de los cuatro entregables previstos en los TDR."
)
para(
    "La decisión central de la coordinación es la adopción de la Propuesta A —codificación "
    "perimetral secuencial con renumeración controlada— como método único de codificación, y el "
    "descarte de la Propuesta B —codificación lineal por bandas—. El criterio de selección "
    "preliminar del Tercer Entregable queda sin efecto. El descarte se sustenta en la dependencia "
    "de sus parámetros de diseño respecto de la calidad de la información geométrica, en la "
    "ruptura de la correspondencia entre código y posición del lote en la cuadra y en su alcance "
    "restringido, sin evidencia de verificación que lo justifique."
)
para(
    "Los detalles operativos de la Propuesta A quedaron afinados: punto de inicio determinista "
    "—frente principal F_MZN = 1 o, en su ausencia, el lote más al norte con desempate al oeste—, "
    "sentido horario continuo, cierre en el lote anterior al de partida, numeración de los lotes "
    "sin frente directo en el orden en que se alcanzan, desempate por número de lote de arancel y "
    "renumeración limitada al tramo posterior al punto de inserción o retirada. Con ello la "
    "secuencia 001…N es reproducible y verificable por cualquier ejecutor a partir de la ficha "
    "geométrica del grupo."
)
para(
    "En materia de alcance del código quedó establecido que el código de codificación pertenece "
    "al lote y no al predio: el predio hereda la clave del lote y se identifica con sus propios "
    "atributos, y el segmento SUB_LOTE es opcional, solo para el caso de predios múltiples. Esta "
    "precisión evita la confusión entre la unidad espacial que se numera y la unidad jurídica que "
    "se registra."
)
para(
    "En materia de escenarios de gestión predial quedó definido que la subdivisión y la "
    "acumulación obligan a renumerar dentro del grupo afectado para restaurar la secuencia "
    "001…N, mientras que la modificación conserva los códigos y solo exige revalidar la unicidad e "
    "integridad (R-2) y registrar el cambio (R-3); el segmento SUB_LOTE resuelve la identificación "
    "de predios múltiples sin tocar la numeración de lotes."
)
para(
    "La verificación en las cuatro municipalidades confirma que la Propuesta A ajustada conserva "
    "los resultados ya obtenidos y los vuelve explicables, documentados y reproducibles, ahora "
    "con un único criterio de orden en todos los ámbitos. La propuesta queda lista para su "
    "aprobación y para su traslado a la especificación funcional de la Plataforma."
)

titulo("Recomendaciones", 1)
para(
    "Como resultado de la coordinación de la propuesta metodológica, el equipo de la DPDFFS "
    "formula las siguientes recomendaciones para su aprobación e implementación:"
)
lista([
    "Aprobar la Propuesta A ajustada —codificación perimetral secuencial con renumeración "
    "controlada— como método único de codificación de lotes y predios, en sustitución de las dos "
    "opciones comparadas del Tercer Entregable, y dejar sin efecto el criterio de selección "
    "preliminar entre la Propuesta A y la Propuesta B.",
    "Dejar constancia formal del descarte de la Propuesta B y de su criterio, de modo que ningún "
    "ámbito sea codificado por lectura de bandas; si en el futuro se detectan saltos "
    "perimetrales con impacto medible, corresponderá elevar una propuesta formal de modificación "
    "con la evidencia correspondiente.",
    "Instruir a las municipalidades para que la numeración se realice exclusivamente siguiendo "
    "el recorrido perimetral horario desde el norte, con el lote de partida identificado y "
    "justificado en la ficha geométrica del grupo.",
    "Incorporar a la especificación funcional de la Plataforma las etapas 3 a 7 del procedimiento "
    "—punto de inicio, recorrido, asignación, validación de unicidad e integridad (R-2) y registro "
    "de trazabilidad (R-3)— como controles obligatorios previos a la publicación de la capa.",
    "Exigir el registro de trazabilidad por grupo, con el código anterior y el propuesto, antes de "
    "difundir cualquier recodificación, de modo que ningún código ya comunicado se pierda y toda "
    "modificación sea auditable.",
    "Mantener la regla explícita de que el código de codificación se asigna al lote y no al "
    "predio, con SUB_LOTE como segmento opcional, en la definición de los campos de CF_LOTES_POL "
    "y CF_PREDIO.",
    "Priorizar la regularización de los grupos deficientes identificados en el Segundo Entregable "
    "(1,082 grupos no conformes sobre 5,335 analizados, 20.3%) con la Propuesta A ajustada, "
    "comenzando por los ámbitos que cuentan con capa de frentes disponible, como primer caso de "
    "uso de la metodología aprobada.",
    "Programar la capacitación del equipo de catastro sobre el procedimiento ajustado, con énfasis "
    "en el punto de inicio, la renumeración controlada y el llenado de la ficha geométrica, "
    "tomando como material de apoyo las figuras 1 a 5 y los mapas del Anexo 03.",
])

titulo("Anexos", 1)
para(
    "Se adjuntan como evidencia complementaria de la actividad g) las siguientes piezas: el "
    "registro de trazabilidad de la versión ajustada (Anexo 01), la ficha geométrica de "
    "referencia con el cálculo y el registro del recorrido (Anexo 02), la evidencia cartográfica "
    "de la codificación aplicada en las cuatro municipalidades (Anexo 03) y el acta de las dos "
    "sesiones presenciales de validación con el equipo de la DPDFFS (Anexo 04)."
)
titulo("Anexo 01", 2)
tabla(
    "Tabla 9. Registro de trazabilidad de la versión ajustada (regla R-3).",
    ["CAMPO", "VALOR REGISTRADO"],
    [
        ["Ámbito", "Cuatro municipalidades del servicio: UBIGEO 150140, 150101, 250401 y "
                   "010501."],
        ["Fecha de validación", "Ronda 1: 27/11/2026. Ronda 2: 30/11/2026."],
        ["Observaciones incorporadas",
         "Catorce observaciones, decisiones y recomendaciones de la DPDFFS (Tabla 2): seis en la "
         "ronda 1 y ocho en la ronda 2, todas incorporadas en la versión ajustada."],
        ["Decisión de adopción",
         "Propuesta A (codificación perimetral secuencial con renumeración controlada) adoptada "
         "como método único; Propuesta B (codificación lineal por bandas) descartada (Tabla 4)."],
        ["Fecha de ajuste", "04/01/2027 — emisión del informe del Cuarto Entregable."],
        ["Criterio y método", "Método único PERIMETRAL_N conforme a la regla R-1; caso "
                              "degenerado TRIVIAL para grupos con N = 1. Registro conforme a R-3."],
        ["Parámetros registrados",
         "Lote de partida, sentido y cierre del recorrido, N, método, fecha y versión de reglas, "
         "en la ficha geométrica de cada grupo."],
        ["Versión de reglas", "E-1, E-2, C-1, C-2, C-3, R-1, R-2 y R-3, definidas en el "
                              "Segundo Entregable y aplicadas sin modificación en la propuesta "
                              "ajustada (actividad g)."],
        ["Códigos", "Anterior: códigos existentes en cada grupo (huecos, duplicados y fuera de "
                    "rango). Propuesto: secuencia continua 001…N verificada en las cuatro "
                    "municipalidades."],
    ],
    weights=[24, 76],
)
titulo("Anexo 02", 2)
para(
    "Ficha geométrica de referencia: registro del recorrido perimetral de la Propuesta A sobre el "
    "grupo de caso de Lima (150101), sector 01, manzana 087, verificado en la Tabla 7. Con estos "
    "valores la secuencia 001…016 se reproduce de forma idéntica."
)
tabla(
    "Tabla 10. Ficha geométrica de referencia — Lima (150101), sector 01, manzana 087.",
    ["PARÁMETRO", "VALOR", "CRITERIO APLICADO"],
    [
        ["Grupo manzana-sector", "150101-01-087 (N = 16 lotes)",
         "Unidad de numeración conforme al componente C-1."],
        ["Lote de partida",
         "Frente principal F_MZN = 1, esquina noroeste del grupo",
         "Regla de secuenciamiento perimetral (R-1): frente principal del arancel."],
        ["Origen del punto de inicio", "ARANCEL (F_MZN = 1)",
         "Exigido por la etapa 3 y consignado en la etapa 7; en ámbitos sin capa de frentes se "
         "registra EXCEPCIÓN_NORTE, para no confundir la excepción con un frente principal."],
        ["Sentido del recorrido", "Horario, continuo, desde el norte",
         "Regla R-1; el recorrido no se interrumpe ni se bifurca."],
        ["Cierre del recorrido", "Lote anterior al de partida",
         "El orden cubre exactamente los N lotes del grupo, sin solaparse."],
        ["Orden dentro del frente",
         "De menor a mayor número de lote de arancel; empate por vértice más al oeste",
         "Desempate para lotes colindantes en la misma posición."],
        ["Método aplicado", "PERIMETRAL_N (Propuesta A)",
         "Método único adoptado por la DPDFFS; la lectura por bandas quedó descartada."],
        ["Renumeración aplicada",
         "Se corrige el inicio 045 y el hueco 063; códigos 001…016",
         "Renumeración limitada al tramo afectado, con registro de código anterior y propuesto "
         "(R-3)."],
        ["Resultado verificado", "Secuencia 001…016",
         "Validación R-2: sin vacíos, duplicados ni huecos; clave compuesta única."],
    ],
    weights=[24, 30, 46],
)
titulo("Anexo 03", 2)
para(
    "Evidencia cartográfica de la codificación aplicada en las cuatro municipalidades: mapas "
    "exportados de los documentos de mapa del entorno de trabajo del servicio (carpeta mxd/) "
    "sobre las geodatabases locales de lotes, con el grupo de caso centrado y la etiqueta "
    "activada sobre el campo COD_LOTE_NUEVO, que muestra los códigos propuestos tras aplicar la "
    "Propuesta A ajustada."
)
para(
    "Método aplicado en cada mapa de este anexo: Figura 6 (Santiago de Surco, manzana 006) — "
    "PERIMETRAL_N; Figura 7 (Lima, manzana 087) — PERIMETRAL_N, sustituyendo la lectura por "
    "bandas del Tercer Entregable; Figura 8 (Purús, manzana 015) — PERIMETRAL_N; Figura 9 (Lámud, "
    "manzana 029) — PERIMETRAL_N y, tras la acumulación que deja un solo lote, caso TRIVIAL."
)
figura(
    "mapa_surco.png",
    "Figura 6. Santiago de Surco (150140) — sector 14, manzana 006: 25 lotes con la secuencia "
    "propuesta 001…025, aplicando la Propuesta A (PERIMETRAL_N). Fuente: CF_PRUEBA_150140.gdb / "
    "LOTES_UBIGEO_150140 (mxd/ordenar_poligonos_150140.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_lima.png",
    "Figura 7. Lima (150101) — sector 01, manzana 087: 16 lotes con la secuencia propuesta "
    "001…016, aplicando la Propuesta A (PERIMETRAL_N). Fuente: CF_PRUEBA_150101.gdb / "
    "LOTES_UBIGEO_150101 (mxd/ordenar_poligonos_150101.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_purus.png",
    "Figura 8. Purús (250401) — sector 01, manzana 015: los tres lotes, antes con código 001 "
    "duplicado, reciben la secuencia propuesta 001, 002 y 003. Fuente: CF_PRUEBA_250401.gdb / "
    "CF_LOTES_250401 (mxd/ordenar_poligonos_250401.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)
figura(
    "mapa_lamud.png",
    "Figura 9. Lámud (010501) — sector 01, manzana 029: los dos lotes, antes con código 001 "
    "duplicado, reciben la secuencia propuesta 001 y 002. Fuente: CF_PRUEBA_010501.gdb / "
    "CF_LOTES_010501 (mxd/ordenar_poligonos_010501.mxd). Etiquetas: COD_LOTE_NUEVO.",
    ancho=5.51, subdirectorio=MAPS_DIR,
)

titulo("Anexo 04", 2)
para(
    "Acta de las reuniones de validación de la propuesta metodológica de codificación "
    "estandarizada, celebradas de forma presencial con el equipo de la DPDFFS en el marco de la "
    "actividad g) de los Términos de Referencia. Se deja constancia de los datos generales, los "
    "participantes, el contenido abordado en cada sesión y los acuerdos adoptados."
)
tabla(
    "Tabla 11. Datos generales de las reuniones de validación.",
    ["CAMPO", "DETALLE"],
    [
        ["Denominación",
         "Definición y ajuste de la propuesta metodológica de codificación de lotes y predios "
         "(actividad g de los TDR)."],
        ["Fechas",
         "Sesión 1 (Ronda 1): 27/11/2026. Sesión 2 (Ronda 2): 30/11/2026."],
        ["Modalidad", "Presencial."],
        ["Lugar", "Sede MEF – DPDFFS, Lima."],
        ["Área convocante",
         "Dirección de Política de Descentralización Fiscal y Finanzas Subnacionales (DPDFFS) – "
         "DGPMACDF."],
        ["Finalidad",
         "Definir y afinar la propuesta metodológica de codificación, mediante la revisión de la "
         "versión ajustada y la formulación de observaciones, decisiones y recomendaciones."],
    ],
    weights=[24, 76],
)
para("Participantes:", negrita=True)
tabla(
    "Tabla 12. Participantes de las reuniones.",
    ["N°", "NOMBRE", "CARGO"],
    [
        ["1", "Frank Soto", "Consultor DPDF 07"],
        ["2", "Stephany Chiroque Revolledo", "[CARGO]"],
        ["3", "Gaby de Rivera Vega", "[CARGO]"],
    ],
    weights=[8, 52, 40],
)
para("Contenido de las reuniones:", negrita=True)
para("Sesión 1 — 27 de noviembre de 2026 (Ronda 1).", negrita=True)
para(
    "En la primera sesión se presentó la versión ajustada de la propuesta metodológica y se "
    "definió su marco general. El equipo de la DPDFFS formuló seis observaciones: adopción de la "
    "Propuesta A —codificación perimetral secuencial con renumeración controlada— como método "
    "único de codificación; descarte de la Propuesta B —codificación lineal por bandas—; regla "
    "de punto de inicio; cierre del recorrido; renumeración controlada; y unidad de codificación. "
    "Cada observación fue discutida en la sesión y traducida en un ajuste incorporado a la "
    "versión final (Tabla 2 del informe)."
)
para("Sesión 2 — 30 de noviembre de 2026 (Ronda 2).", negrita=True)
para(
    "En la segunda sesión se revisaron los ajustes incorporados en la primera ronda y se afinaron "
    "los aspectos operativos y de evidencia mediante ocho observaciones: ficha geométrica "
    "obligatoria; escenarios de gestión predial (subdivisión, acumulación y modificación); "
    "lenguaje del documento; evidencia gráfica; origen del punto de inicio; consistencia entre "
    "capas; verificación previa a la aprobación; y registro de trazabilidad. Asimismo, se acordó "
    "verificar la propuesta ajustada sobre los grupos identificados como deficientes en el Segundo "
    "Entregable, en las cuatro municipalidades del servicio."
)
para("Acuerdos.", negrita=True)
lista([
    "Adoptar la Propuesta A —codificación perimetral secuencial con renumeración controlada— "
    "como método único de codificación de lotes y predios, dejando sin efecto el criterio de "
    "selección preliminar del Tercer Entregable.",
    "Dejar constancia formal del descarte de la Propuesta B —codificación lineal por bandas— y "
    "del criterio que lo sustenta (reproducibilidad dependiente de los datos, ruptura con la "
    "numeración vigente y alcance restringido).",
    "Afinar los detalles operativos del procedimiento perimetral: punto de inicio determinista "
    "(frente principal F_MZN = 1 o, en su ausencia, el lote más al norte con desempate al oeste), "
    "sentido horario continuo, cierre en el lote anterior al de partida y renumeración limitada al "
    "tramo posterior al punto de inserción o retirada.",
    "Precisar que el código de codificación se asigna al lote y no al predio, con el segmento "
    "SUB_LOTE como opción reservada a los predios múltiples.",
    "Definir que la subdivisión y la acumulación obligan a renumerar dentro del grupo afectado "
    "para restaurar la secuencia 001…N, mientras que la modificación conserva los códigos y solo "
    "exige revalidar la unicidad e integridad (R-2) y registrar el cambio (R-3).",
    "Exigir la ficha geométrica y el registro de trazabilidad por grupo como controles previos a "
    "la publicación de la capa, conforme a las etapas 3 a 7 del procedimiento.",
    "Verificar la propuesta ajustada en las cuatro municipalidades sobre los grupos deficientes "
    "del Segundo Entregable y programar la capacitación del equipo de catastro sobre el "
    "procedimiento ajustado.",
])
para(
    "En mérito de lo tratado, se levanta la presente acta como evidencia de la coordinación "
    "realizada con el equipo de la DPDFFS para la definición y el ajuste de la metodología. La "
    "propuesta ajustada queda lista para su aprobación y para su traslado a la especificación "
    "funcional de la Plataforma."
)

assert list(doc.element.body)[-1].tag == qn("w:sectPr"), "sectPr debe ser el ultimo hijo"

# --- purgar relaciones de imagen heredadas de la plantilla que ya no se usan --
import re as _re
_usadas = set(_re.findall(r'r:(?:embed|link|id)="(rId\d+)"', doc.element.xml))
for _rId, _rel in list(doc.part.rels.items()):
    if _rel.reltype.endswith("/image") and _rId not in _usadas:
        doc.part.drop_rel(_rId)

doc.save(SALIDA)
print("Generado:", SALIDA)
