# AGENTS — Documentación Catastro Fiscal

Repositorio **solo de documentación** (informes, BPMN, scripts de DOCX). No hay app Django/Angular aquí.

## Estructura

- `informes/` — DOCX y MD oficiales (Análisis de Requerimiento, entregables)
- `bpmn/` — YAML → BPMN 2.0 → SVG/PNG estilo Bizagi
- `graficos/` — PNG de macroprocesos (respaldo)
- `scripts_docx/` — generadores/extractores del DOCX 2026

## Reglas

1. **No regenerar** un DOCX con `scripts_docx/_gen_*.py` si el usuario lo editó a mano.
2. Diagramas BPMN: editar YAML en `bpmn/procesos/`, luego `npm run render:all`.
3. Nivel de diagrama: macroproceso (actividades 1.1, 1.2…), no 1.1.1.
4. Commits en español, convención conventional (`feat:`, `docs:`, `fix:`).
5. No commitear `node_modules/`, `_tmp_*`, `~$*`.
6. El DOCX del informe es fuente de verdad del texto; el YAML BPMN solo describe flujos.

## Comandos BPMN

```bash
cd bpmn
npm install
npm run render:all
node scripts/svg_to_png.js
```

## Commits

Ejemplo: `docs: agregar seccion de ambitos al informe 2026`
