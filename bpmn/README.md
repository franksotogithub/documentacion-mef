# Diagramas BPMN — Analisis de Requerimiento Catastro Fiscal 2026

Herramienta para generar diagramas de procesos con apariencia Bizagi/BPMN 2.0
a partir de definiciones YAML, alineados al informe `ANALISIS DE REQUERIMIENTO CATASTRO FISCAL 2026.docx`.

## Arquitectura

```
procesos/*.yaml  →  scripts/render_bpmn.js  →  bpmn/*.bpmn  +  diagramas/*.svg
                                                         ↓
                                              scripts/svg_to_png.js  →  png/*.png
                                                         ↓
                                              scripts/insert_docx.py → DOCX
```

## Comandos

```bash
cd docs/bpmn
npm install
npm run render:all
node scripts/svg_to_png.js
# (opcional) insertar en el DOCX:
python scripts/insert_docx.py
```

Un solo proceso:

```bash
npm run render:bpmn -- procesos/S01_gestion_usuarios.yaml
```

## Estructura

| Carpeta | Contenido |
|---------|-----------|
| `procesos/` | Definición YAML de cada macroproceso (S01–S09) |
| `bpmn/` | BPMN 2.0 editable (Bizagi / bpmn.io) |
| `diagramas/` | SVG vectorial estilo Bizagi |
| `png/` | PNG para Word/DOCX |
| `scripts/` | Render, conversión e inserción |

## Estilo visual (Bizagi)

- Pool con borde gris y título vertical
- Inicio: círculo verde
- Fin: círculo rojo
- Tareas: rectángulo redondeado, azul claro
- Gateways: rombo amarillo
- Flechas negras ortogonales
- Códigos de actividad (1.1, 6.1…) en negrita

## YAML mínimo

```yaml
process:
  id: S01
  name: "S01 Gestión de Usuarios"

lanes:
  - id: lane_sistema
    name: "Sistema Catastro Fiscal"

nodes:
  - id: start
    type: startEvent
  - id: m11
    type: task
    code: "1.1"
    name: "Mantenimiento de Usuarios"
  - id: end
    type: endEvent

flow:
  - start -> m11
  - m11 -> end
```

Tipos de nodo: `startEvent`, `endEvent`, `task`, `exclusiveGateway`.

## Reglas

1. Usar BPMN 2.0 (no Mermaid) como formato canónico.
2. Mantener el YAML alineado a las tablas de especificación del informe.
3. Nivel de diagrama: **macroproceso** (actividades 1.1, 1.2…), no el detalle 1.1.1.
4. Regenerar SVG/PNG/DOCX cuando cambie un YAML.
5. No editar el texto del DOCX en este pipeline (solo imágenes).

## Procesos incluidos

| YAML | Macroproceso |
|------|----------------|
| S01_gestion_usuarios | Gestión de Usuarios |
| S02_gestion_predios | Gestor de Predios |
| S03_gestion_cartografico | Gestor Cartográfico |
| S04_geovisor | Geovisor |
| S05_inspeccion_predios | Inspección de Predios |
| S06_valores_arancelarios | Valores Arancelarios |
| S07_gestion_reportes | Gestor de Reportes |
| S08_asistencia_tecnica | Asistencia Técnica |
| S09_sincronizacion | Sincronización |
