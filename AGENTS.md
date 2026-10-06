# AGENTS — Documentación Catastro Fiscal

Repositorio **solo de documentación** (informes, BPMN, manual de usuario, scripts). No hay app Django/Angular aquí.

## Estructura

- `informes/` — DOCX y MD oficiales (Análisis de Requerimiento, entregables, ANEXO 7)
- `bpmn/` — YAML → BPMN 2.0 → SVG/PNG estilo Bizagi
- `graficos/` — PNG de macroprocesos (respaldo)
- `scripts_docx/` — generadores/extractores del DOCX de análisis
- `manual-generator/` — Playwright + generación del Manual de Usuario (ANEXO 7)

## Reglas

1. **No regenerar** un DOCX con scripts si el usuario lo editó a mano.
2. Diagramas BPMN: editar YAML en `bpmn/procesos/`, luego `npm run render:all`.
3. Nivel de diagrama BPMN: macroproceso (1.1, 1.2…), no 1.1.1.
4. Commits en español, convención conventional (`feat:`, `docs:`, `fix:`).
5. No commitear `node_modules/`, `_tmp_*`, `~$*`, `.env.local`.
6. El DOCX del informe es fuente de verdad del texto; el YAML BPMN solo describe flujos.

## Manual de Usuario (ANEXO 7)

| Archivo | Rol |
|---------|-----|
| `informes/ANEXO N° 7 MANUAL DE USUARIO_VF2026v2.docx` | **Referencia** (no se pisa) |
| `informes/ANEXO N° 7 MANUAL DE USUARIO_VF2026v3.docx` | Salida actual (v2 + módulos Playwright) |
| `manual-generator/` | Playwright + flows + scripts |

### Flujo del manual

```
catastro_front (dist o ng serve) + catastro_back :8000
        ↓
Playwright (manual-generator) → screenshots + steps.json
        ↓
generate-manual.js → output/manual.md
        ↓
build-docx.py → VF2026v3.docx (copia v2 + capítulos de módulos)
```

### Comandos

```bash
cd manual-generator
npm install
# Completar PASS en .env.local (usuario 45257501)
npm run test:e2e          # requiere front :4200 y PASS
npm run generate:manual
npm run build:docx        # usa Python con python-docx
```

### Front local para capturas

- Opción liviana: `npx serve -s "D:\proyectos\catastro_front\dist\plataformaCF\catastrofront" -l 4200`
- Opción dev: `npm start` en `catastro_front` (requiere `NODE_OPTIONS=--max_old_space_size=8192`)
- El front necesita `environment.tariffPreviewWebMapId` en `src/environments/*`

### Planos arancelarios

El ANEXO 7 v3 incluye nota **“UI pendiente”**: no hay pantalla Angular de planos; el backend ya tiene `POST /api/v1/planos/jobs/exportar/` y descarga PDF/ZIP.

## Commits

Ejemplo: `docs: generar manual usuario VF2026v3 con modulos Playwright`
