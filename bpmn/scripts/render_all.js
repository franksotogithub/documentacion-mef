#!/usr/bin/env node
/** Renderiza todos los YAML de procesos/ */
"use strict";
const fs = require("fs");
const path = require("path");
const { renderOne } = require("./render_bpmn");

const dir = path.join(__dirname, "..", "procesos");
const files = fs
  .readdirSync(dir)
  .filter((f) => f.endsWith(".yaml") || f.endsWith(".yml"))
  .sort();

if (!files.length) {
  console.error("No hay YAML en", dir);
  process.exit(1);
}

console.log("Procesos:", files.length);
files.forEach((f) => {
  renderOne(path.join(dir, f));
});
console.log("\nListo. PNG: convertir SVG con scripts/svg_to_png.py");
