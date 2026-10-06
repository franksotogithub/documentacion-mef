#!/usr/bin/env node
/** Convierte SVG -> PNG con @resvg/resvg-js */
"use strict";
const fs = require("fs");
const path = require("path");
const { Resvg } = require("@resvg/resvg-js");

const ROOT = path.join(__dirname, "..");
const SVG_DIR = path.join(ROOT, "diagramas");
const PNG_DIR = path.join(ROOT, "png");
fs.mkdirSync(PNG_DIR, { recursive: true });

const files = fs.readdirSync(SVG_DIR).filter((f) => f.endsWith(".svg")).sort();
console.log("SVG:", files.length);
files.forEach((f) => {
  const src = path.join(SVG_DIR, f);
  const dst = path.join(PNG_DIR, f.replace(/\.svg$/i, ".png"));
  const svg = fs.readFileSync(src, "utf8");
  const resvg = new Resvg(svg, {
    fitTo: { mode: "width", value: 1400 },
    background: "white",
  });
  const pngData = resvg.render().asPng();
  fs.writeFileSync(dst, pngData);
  console.log("OK", f.replace(".svg", ".png"), pngData.length, "bytes");
});
