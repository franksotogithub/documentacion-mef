# Documentación — Plataforma de Catastro Fiscal (MEF)

Repositorio de **documentación** del proyecto Catastro Fiscal: informes,
diagramas BPMN y scripts de generación de documentos.

## Contenido

| Carpeta | Contenido |
|---------|-----------|
| `informes/` | Análisis de Requerimiento TOBE 2025/2026 y entregables |
| `bpmn/` | Diagramas BPMN 2.0 estilo Bizagi (YAML → BPMN → SVG/PNG) |
| `graficos/` | Diagramas PNG de macroprocesos (respaldo matplotlib) |
| `scripts_docx/` | Scripts Python para generar/extraer el DOCX del informe 2026 |
| `_tmp_*.docx` | Temporales (no versionar; están en `.gitignore`) |

## Informes principales

- `informes/ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2025.docx`
- `informes/ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx`
- `informes/Informe-Cuarto-Entregable-2026.md`
- `informes/Informe quinto entregable 2026 (1)_REV.docx`

## Diagramas BPMN

Ver `bpmn/README.md`.

```bash
cd bpmn
npm install
npm run render:all
node scripts/svg_to_png.js
```

Salidas: `bpmn/bpmn/*.bpmn`, `bpmn/diagramas/*.svg`, `bpmn/png/*.png`.

## Regenerar el informe 2026 (DOCX)

Los scripts en `scripts_docx/` generan el DOCX a partir de texto + tablas + figuras BPMN.

**Importante:** no regenerar el DOCX si el usuario editó el archivo a mano; en ese caso editar el DOCX directamente.

## Relación con otros repos

| Repo | Relación |
|------|----------|
| `catastro_back` | API Django; la doc funcional de planos/campañas vive en `catastro_fiscal/docs/` del back |
| `catastro_front` | Angular; consume la API |
| `planos-arancelarios` | Worker GIS de planos |

Este repositorio **no** contiene código de aplicación; solo documentación y herramientas de diagramas.
