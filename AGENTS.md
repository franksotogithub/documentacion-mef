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
| `informes/ANEXO N° 7 MANUAL DE USUARIO_VF2026v3.docx` | Salida anterior (v2 + módulos Playwright local) |
| `informes/ANEXO N° 7 MANUAL DE USUARIO_VF2026v4.docx` | Salida actual (v2 + evidencias Playwright sobre **appstest**) |
| `manual-generator/` | Playwright + flows + scripts |

### Flujo del manual (appstest)

```
https://appstest.mineco.gob.pe/plataformaCF/catastrofront/
        ↓
Playwright (manual-generator) → screenshots + steps.json
        ↓
generate-manual.js → output/manual.md
        ↓
build-docx.py → VF2026v4.docx (copia v2 + capítulos de módulos)
```

### Comandos

```bash
cd manual-generator
npm install
# .env.local: BASE_URL=appstest + TOKEN JWT (o PASS si se resuelve captcha)
npm run test:e2e          # capturas contra appstest
npm run generate:manual
npm run build:docx        # genera VF2026v4 (usa python-docx)
# o en uno solo:
npm run docs:all
```

### Entorno de captura

- **Front:** `https://appstest.mineco.gob.pe/plataformaCF/catastrofront/`
- **API:** `https://appstest.mineco.gob.pe/plataformaCF/catastroback/api/v1`
- Login UI usa **captcha de imagen** → automatizar con `TOKEN` en `.env.local` (inyecta `localStorage.accessToken`).
- El token JWT en `.env.local` vence (exp ~2026-10-09); renovar antes de cada corrida larga.
- Las rutas de los flows YAML están alineadas con `catastro_front/src/app/app.routing.ts`.

### Planos arancelarios

El ANEXO 7 incluye nota **“UI pendiente”**: no hay pantalla Angular de planos; el backend ya tiene `POST /api/v1/planos/jobs/exportar/` y descarga PDF/ZIP.

## Commits

Ejemplo: `docs: generar manual usuario VF2026v3 con modulos Playwright`
