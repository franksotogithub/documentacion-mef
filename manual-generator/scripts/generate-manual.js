#!/usr/bin/env node
/**
 * generate-manual.js
 * Une steps.json + screenshots → output/manual.md
 * Estilo institucional del ANEXO 7 (pasos numerados + imágenes).
 */
"use strict";
const fs = require("fs");
const path = require("path");
const yaml = require("js-yaml");

const ROOT = path.join(__dirname, "..");
const OUTPUT = path.join(ROOT, "output");
const FLOWS = path.join(ROOT, "flows");
const SCREEN = path.join(ROOT, "screenshots");
const STEPS = path.join(OUTPUT, "steps.json");

function loadFlows() {
  const files = fs
    .readdirSync(FLOWS)
    .filter((f) => f.endsWith(".yaml") || f.endsWith(".yml"))
    .sort();
  return files.map((f) => {
    const doc = yaml.load(fs.readFileSync(path.join(FLOWS, f), "utf8"));
    return { file: f, ...doc };
  });
}

function loadSteps() {
  if (!fs.existsSync(STEPS)) return [];
  return JSON.parse(fs.readFileSync(STEPS, "utf8"));
}

function main() {
  const flows = loadFlows();
  const stepsDb = loadSteps();
  const byId = {};
  stepsDb.forEach((m) => {
    byId[m.moduleId] = m;
  });

  const envLocal = path.join(ROOT, ".env.local");
  let baseUrl = "https://appstest.mineco.gob.pe/plataformaCF/catastrofront/";
  if (fs.existsSync(envLocal)) {
    const m = fs.readFileSync(envLocal, "utf8").match(/^BASE_URL=(.+)$/m);
    if (m) baseUrl = m[1].trim();
  }

  const lines = [];
  lines.push("# Manual de Usuario — Plataforma Digital para la Gestión del Catastro Fiscal");
  lines.push("");
  lines.push("> Generado automáticamente desde flujos Playwright + evidencias.");
  lines.push("> Fuente de referencia del texto institucional: ANEXO N° 7 VF2026v2.");
  lines.push("> Entorno de captura: " + baseUrl);
  lines.push("> Fecha de generación: " + new Date().toISOString().slice(0, 10));
  lines.push("");
  lines.push("## Contenido");
  lines.push("");
  flows.forEach((fl) => {
    lines.push(`- ${fl.module_id}: ${fl.title}`);
  });
  lines.push("");
  lines.push("---");
  lines.push("");

  let cap = 0;
  flows.forEach((fl) => {
    cap += 1;
    lines.push(`## ${cap}. ${fl.title}`);
    lines.push("");
    if (fl.note) {
      lines.push(`> ${fl.note}`);
      lines.push("");
    }
    const route = fl.route || fl.base_url_note;
    if (route) {
      lines.push(`**Ruta de la aplicación:** \`${route}\``);
      lines.push("");
    }

    const live = byId[fl.module_id];
    const flowSteps = (fl.steps || []).map((s, i) => {
      const liveStep = live && live.steps && live.steps[i];
      return {
        n: s.id || i + 1,
        description: s.description,
        screenshot: liveStep ? liveStep.screenshot : null,
        note: (liveStep && liveStep.note) || s.note || null,
      };
    });

    lines.push("### Procedimiento");
    lines.push("");
    flowSteps.forEach((s) => {
      lines.push(`${s.n}. **${s.description}**`);
      if (s.note) {
        lines.push(`   - _Nota:_ ${s.note}`);
      }
      if (s.screenshot) {
        const imgPath = path.join(SCREEN, s.screenshot);
        if (fs.existsSync(imgPath)) {
          lines.push(`   ![${s.description}](../screenshots/${s.screenshot})`);
        } else {
          lines.push(`   - _(evidencia pendiente: ${s.screenshot})_`);
        }
      } else {
        lines.push("   - _(captura pendiente — ejecutar Playwright)_");
      }
      lines.push("");
    });

    lines.push("---");
    lines.push("");
  });

  lines.push("## Notas");
  lines.push("");
  lines.push(
    "- **Planos arancelarios:** UI pendiente en el frontend; el backend expone `POST /api/v1/planos/jobs/exportar/` y descarga PDF/ZIP. Documentar el módulo cuando exista la pantalla."
  );
  lines.push("- Las capturas se regeneran con `npm run test:e2e` en `manual-generator`.");
  lines.push(
    "- El texto institucional (introducción, objetivos, requisitos) se toma del ANEXO 7 VF2026v2 y no se automatiza en este script."
  );
  lines.push("");

  fs.mkdirSync(OUTPUT, { recursive: true });
  const out = path.join(OUTPUT, "manual.md");
  fs.writeFileSync(out, lines.join("\n"), "utf8");
  console.log("OK", out);
  console.log(
    "Módulos:",
    flows.length,
    "| pasos live:",
    stepsDb.reduce((a, m) => a + (m.steps || []).length, 0)
  );
}

if (require.main === module) main();
module.exports = { main };
