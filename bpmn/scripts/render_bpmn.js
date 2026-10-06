#!/usr/bin/env node
/**
 * render_bpmn.js — YAML → BPMN 2.0 XML + SVG estilo Bizagi Modeler
 *
 * Estilo basado en los diagramas del ANÁLISIS DE REQUERIMIENTO 2025:
 * - Pool grande con borde negro y franja lateral con título vertical en negrita
 * - Inicio: círculo verde con borde verde oscuro
 * - Fin: círculo rojo con borde rojo oscuro
 * - Tareas: rectángulo redondeado, relleno lavanda, borde azul, texto centrado
 * - Gateway: rombo amarillo
 * - Flechas negras ortogonales con punta
 * - Ramas paralelas apiladas verticalmente tras el gateway
 */
"use strict";

const fs = require("fs");
const path = require("path");
const yaml = require("js-yaml");

const ROOT = path.join(__dirname, "..");
const OUT_BPMN = path.join(ROOT, "bpmn");
const OUT_SVG = path.join(ROOT, "diagramas");

// Paleta Bizagi Modeler (aprox. a los PNG del 2025)
const C = {
  poolFill: "#ffffff",
  poolStroke: "#000000",
  poolTitle: "#000000",
  taskFill: "#e8eaf6", // lavanda muy claro
  taskStroke: "#3b6fb6", // azul Bizagi
  taskText: "#1a1a2e",
  gwFill: "#fffde7", // amarillo claro
  gwStroke: "#d4b106",
  startFill: "#c5e1a5", // verde
  startStroke: "#558b2f",
  endFill: "#ef9a9a", // rojo
  endStroke: "#c62828",
  arrow: "#000000",
  codeWeight: "bold",
};

function loadProcess(yamlPath) {
  const raw = fs.readFileSync(yamlPath, "utf8");
  const doc = yaml.load(raw);
  if (!doc || !doc.process || !doc.nodes || !doc.flow) {
    throw new Error("YAML invalido: requiere process, nodes y flow");
  }
  return doc;
}

function esc(s) {
  return String(s == null ? "" : s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function topoOrder(nodes, flow) {
  const ids = nodes.map((n) => n.id);
  const indeg = {};
  const adj = {};
  ids.forEach((id) => {
    indeg[id] = 0;
    adj[id] = [];
  });
  flow.forEach((f) => {
    const [a, b] = String(f).split("->").map((s) => s.trim());
    if (indeg[b] != null) indeg[b] += 1;
    if (adj[a]) adj[a].push(b);
  });
  const q = ids.filter((id) => indeg[id] === 0);
  const order = [];
  while (q.length) {
    const u = q.shift();
    order.push(u);
    (adj[u] || []).forEach((v) => {
      indeg[v] -= 1;
      if (indeg[v] === 0) q.push(v);
    });
  }
  ids.forEach((id) => {
    if (!order.includes(id)) order.push(id);
  });
  const end = nodes.find((n) => n.type === "endEvent");
  if (end) {
    const i = order.indexOf(end.id);
    if (i >= 0) {
      order.splice(i, 1);
      order.push(end.id);
    }
  }
  return order;
}

/**
 * Layout Bizagi:
 * [Pool title | Start → Ingresar → Gestor → GW → branches verticales → End]
 */
function computeLayout(doc) {
  const nodes = doc.nodes;
  const flow = doc.flow;
  const nodeById = {};
  nodes.forEach((n) => (nodeById[n.id] = n));

  // Identificar cadena lineal inicial (hasta el primer gateway) y ramas
  const gw = nodes.find((n) => n.type === "exclusiveGateway");
  const start = nodes.find((n) => n.type === "startEvent");
  const end = nodes.find((n) => n.type === "endEvent");

  // Pre-gateway tasks: following flow from start until gateway
  const pre = [];
  if (start && gw) {
    let cur = start.id;
    const seen = new Set();
    while (cur && cur !== gw.id && !seen.has(cur)) {
      seen.add(cur);
      pre.push(cur);
      const nxt = flow
        .map((f) => String(f).split("->").map((s) => s.trim()))
        .find(([a]) => a === cur);
      cur = nxt ? nxt[1] : null;
    }
    pre.push(gw.id);
  }

  // Ramas: targets del gateway que no son start/end/gateway
  // y cadena completa posterior a cada rama (tasks intermedios)
  let branchChains = [];
  if (gw) {
    const direct = flow
      .map((f) => String(f).split("->").map((s) => s.trim()))
      .filter(([a, b]) => a === gw.id && b !== gw.id && b !== (end && end.id))
      .map(([, b]) => b)
      .filter((id) => nodeById[id] && nodeById[id].type === "task");

    direct.forEach((head) => {
      const chain = [head];
      let cur = head;
      const seen = new Set([head]);
      while (cur) {
        const nxtEdge = flow
          .map((f) => String(f).split("->").map((s) => s.trim()))
          .find(([a, b]) => a === cur && b !== (end && end.id) && !seen.has(b));
        if (!nxtEdge) break;
        const nxt = nxtEdge[1];
        const n = nodeById[nxt];
        if (!n || n.type !== "task") break;
        chain.push(nxt);
        seen.add(nxt);
        cur = nxt;
      }
      branchChains.push(chain);
    });
  }
  if (!branchChains.length) {
    const linear = nodes
      .filter((n) => n.type === "task" && !pre.includes(n.id))
      .map((n) => n.id);
    if (linear.length) branchChains = [linear];
  }

  // Aplanar para posicionamiento vertical (cada cadena es una fila visual
  // solo con su primera tarea; las intermedias van a la derecha)
  const branchHeads = branchChains.map((c) => c[0]);
  const midOfChain = {}; // id intermedio -> head
  branchChains.forEach((chain) => {
    chain.slice(1).forEach((id) => {
      midOfChain[id] = chain[0];
    });
  });

  // Tamaño
  const taskW = 160;
  const taskH = 72;
  const gwSize = 64;
  const evtD = 36;
  const gapX = 56;
  const branchGapY = 28;
  const midGapX = 200; // espacio para tareas intermedias de la cadena
  const titleStrip = 42;
  const poolMargin = 24;
  const topPad = 36;

  // Posiciones
  const pos = {};
  const midY = topPad + 180;

  if (start) {
    pos[start.id] = { x: poolMargin + titleStrip + 28, y: midY - evtD / 2, w: evtD, h: evtD, t: "start" };
  }

  let x = start ? pos[start.id].x + evtD + gapX : poolMargin + titleStrip + 28;
  pre.forEach((id) => {
    if (id === start.id) return;
    const n = nodeById[id];
    if (!n) return;
    if (n.type === "exclusiveGateway") {
      pos[id] = { x, y: midY - gwSize / 2, w: gwSize, h: gwSize, t: "gw" };
      x += gwSize + gapX;
    } else {
      pos[id] = { x, y: midY - taskH / 2, w: taskW, h: taskH, t: "task" };
      x += taskW + gapX;
    }
  });

  const branchX = x;
  const nBr = branchHeads.length;
  const totalH = nBr * taskH + (nBr - 1) * branchGapY;
  let by = midY - totalH / 2;

  // Heads de rama apilados
  branchHeads.forEach((headId) => {
    pos[headId] = { x: branchX, y: by, w: taskW, h: taskH, t: "task" };
    // tareas intermedias de la cadena a la derecha del head
    const chain = branchChains.find((c) => c[0] === headId) || [];
    let mx = branchX + taskW + gapX;
    chain.slice(1).forEach((id) => {
      pos[id] = { x: mx, y: by, w: taskW, h: taskH, t: "task" };
      mx += taskW + gapX;
    });
    by += taskH + branchGapY;
  });

  // End a la derecha del punto más lejano de las ramas
  let maxRight = branchX + taskW;
  Object.values(pos).forEach((p) => {
    if (p.t === "task" && p.x >= branchX) maxRight = Math.max(maxRight, p.x + p.w);
  });
  const endX = maxRight + gapX + 40;
  if (end) {
    pos[end.id] = { x: endX, y: midY - evtD / 2, w: evtD, h: evtD, t: "end" };
  }

  // Edges
  const edges = [];
  flow.forEach((f, i) => {
    const [from, to] = String(f).split("->").map((s) => s.trim());
    const a = pos[from];
    const b = pos[to];
    if (!a || !b) return;
    const id = `Flow_${i + 1}`;

    if (gw && from === gw.id && branchHeads.includes(to)) {
      const gx = a.x + a.w;
      const gy = a.y + a.h / 2;
      const bx = b.x;
      const byc = b.y + b.h / 2;
      const midX = gx + 28;
      edges.push({
        id,
        points: [
          { x: gx, y: gy },
          { x: midX, y: gy },
          { x: midX, y: byc },
          { x: bx, y: byc },
        ],
      });
      return;
    }

    // head -> mid de misma cadena: horizontal
    if (branchChains.some((c) => c.includes(from) && c.includes(to))) {
      const x1 = a.x + a.w;
      const y1 = a.y + a.h / 2;
      const x2 = b.x;
      const y2 = b.y + b.h / 2;
      edges.push({ id, points: [{ x: x1, y: y1 }, { x: x2, y: y2 }] });
      return;
    }

    // task de rama -> end (convergencia)
    if (end && to === end.id && (branchHeads.includes(from) || midOfChain[from])) {
      const ax = a.x + a.w;
      const ayc = a.y + a.h / 2;
      const ex = b.x;
      const ey = b.y + b.h / 2;
      const convX = ex - 36;
      edges.push({
        id,
        points: [
          { x: ax, y: ayc },
          { x: convX, y: ayc },
          { x: convX, y: ey },
          { x: ex, y: ey },
        ],
      });
      return;
    }

    // Flujo lineal
    const x1 = a.x + a.w;
    const y1 = a.y + a.h / 2;
    const x2 = b.x;
    const y2 = b.y + b.h / 2;
    if (Math.abs(y1 - y2) < 3) {
      edges.push({ id, points: [{ x: x1, y: y1 }, { x: x2, y: y2 }] });
    } else {
      const midX = (x1 + x2) / 2;
      edges.push({
        id,
        points: [
          { x: x1, y: y1 },
          { x: midX, y: y1 },
          { x: midX, y: y2 },
          { x: x2, y: y2 },
        ],
      });
    }
  });

  // Pool bounds
  let minX = Infinity,
    minY = Infinity,
    maxX = -Infinity,
    maxY = -Infinity;
  Object.values(pos).forEach((p) => {
    minX = Math.min(minX, p.x);
    minY = Math.min(minY, p.y);
    maxX = Math.max(maxX, p.x + p.w);
    maxY = Math.max(maxY, p.y + p.h);
  });
  const pool = {
    x: 12,
    y: 12,
    w: maxX + 48 - 12,
    h: maxY + 40 - 12,
  };

  const elements = [];
  Object.entries(pos).forEach(([id, p]) => {
    elements.push({ kind: "shape", id, x: p.x, y: p.y, w: p.w, h: p.h, t: p.t });
  });
  edges.forEach((e) => elements.push({ kind: "edge", id: e.id, points: e.points }));

  return { pos, edges, elements, pool, titleStrip, pre, branches: branchHeads, nodeById };
}

function buildBpmn(doc) {
  const p = doc.process;
  const id = p.id || "PROCESS";
  const name = p.name || id;
  const nodes = doc.nodes;
  const flow = doc.flow;
  const layout = computeLayout(doc);

  const parts = [];
  parts.push('<?xml version="1.0" encoding="UTF-8"?>');
  parts.push(
    '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" ' +
      'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" ' +
      'xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" ' +
      `xmlns:di="http://www.omg.org/spec/DD/20100524/DI" id="DEF_${esc(id)}" targetNamespace="http://bpmn.io/schema/bpmn">`
  );
  parts.push(`  <bpmn:process id="${esc(id)}" name="${esc(name)}" isExecutable="false">`);
  nodes.forEach((n) => {
    const nameAttr = n.name ? ` name="${esc(n.name)}"` : "";
    if (n.type === "startEvent") parts.push(`    <bpmn:startEvent id="${esc(n.id)}"${nameAttr}/>`);
    else if (n.type === "endEvent") parts.push(`    <bpmn:endEvent id="${esc(n.id)}"${nameAttr}/>`);
    else if (n.type === "exclusiveGateway")
      parts.push(`    <bpmn:exclusiveGateway id="${esc(n.id)}"${nameAttr}/>`);
    else parts.push(`    <bpmn:task id="${esc(n.id)}"${nameAttr}/>`);
  });
  flow.forEach((f, i) => {
    const [from, to] = String(f).split("->").map((s) => s.trim());
    parts.push(
      `    <bpmn:sequenceFlow id="Flow_${i + 1}" sourceRef="${esc(from)}" targetRef="${esc(to)}"/>`
    );
  });
  parts.push("  </bpmn:process>");
  parts.push(`  <bpmndi:BPMNDiagram id="BPMNDiagram_${esc(id)}">`);
  parts.push(`    <bpmndi:BPMNPlane id="BPMNPlane_${esc(id)}" bpmnElement="${esc(id)}">`);
  layout.elements.forEach((el) => {
    if (el.kind === "shape") {
      parts.push(`      <bpmndi:BPMNShape id="Shape_${esc(el.id)}" bpmnElement="${esc(el.id)}">`);
      parts.push(`        <dc:Bounds x="${Math.round(el.x)}" y="${Math.round(el.y)}" width="${Math.round(el.w)}" height="${Math.round(el.h)}"/>`);
      parts.push("      </bpmndi:BPMNShape>");
    } else if (el.kind === "edge") {
      parts.push(`      <bpmndi:BPMNEdge id="Edge_${esc(el.id)}" bpmnElement="${esc(el.id)}">`);
      el.points.forEach((pt) => {
        parts.push(`        <di:waypoint x="${Math.round(pt.x)}" y="${Math.round(pt.y)}"/>`);
      });
      parts.push("      </bpmndi:BPMNEdge>");
    }
  });
  parts.push("    </bpmndi:BPMNPlane>");
  parts.push("  </bpmndi:BPMNDiagram>");
  parts.push("</bpmn:definitions>");
  return parts.join("\n") + "\n";
}

function taskLabelLines(n) {
  const lines = [];
  if (n.code) lines.push(n.code);
  const name = (n.name || "").replace(/\n/g, " ");
  // partir nombre largo en ~22 chars por línea
  if (name.length > 22) {
    const words = name.split(" ");
    let cur = "";
    words.forEach((w) => {
      if ((cur + " " + w).trim().length > 22) {
        if (cur) lines.push(cur.trim());
        cur = w;
      } else {
        cur = (cur + " " + w).trim();
      }
    });
    if (cur) lines.push(cur.trim());
  } else if (name) {
    lines.push(name);
  }
  return lines;
}

function buildSvg(doc, layout) {
  const name = doc.process.name || doc.process.id;
  const { pos, edges, pool, titleStrip, nodeById } = layout;
  const W = Math.round(pool.w + 24);
  const H = Math.round(pool.h + 24);

  const svg = [];
  svg.push(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`
  );
  svg.push(`  <rect width="100%" height="100%" fill="#ffffff"/>`);

  // Pool
  svg.push(
    `  <rect x="${pool.x}" y="${pool.y}" width="${pool.w}" height="${pool.h}" fill="${C.poolFill}" stroke="${C.poolStroke}" stroke-width="2"/>`
  );
  // Franja lateral del pool
  svg.push(
    `  <rect x="${pool.x}" y="${pool.y}" width="${titleStrip}" height="${pool.h}" fill="#ffffff" stroke="${C.poolStroke}" stroke-width="2"/>`
  );
  // Título vertical en negrita
  const tx = pool.x + titleStrip / 2;
  const ty = pool.y + pool.h / 2;
  svg.push(
    `  <text x="${tx}" y="${ty}" transform="rotate(-90 ${tx} ${ty})" text-anchor="middle" font-family="Segoe UI, Calibri, Arial, sans-serif" font-size="15" font-weight="700" fill="${C.poolTitle}">${esc(name)}</text>`
  );

  // Edges primero
  edges.forEach((e) => {
    const pts = e.points.map((pt) => `${Math.round(pt.x)},${Math.round(pt.y)}`).join(" ");
    svg.push(`  <polyline points="${pts}" fill="none" stroke="${C.arrow}" stroke-width="1.6"/>`);
    // punta flecha
    const last = e.points[e.points.length - 1];
    const prev = e.points[e.points.length - 2] || last;
    const dx = last.x - prev.x;
    const dy = last.y - prev.y;
    const len = Math.sqrt(dx * dx + dy * dy) || 1;
    const ux = dx / len;
    const uy = dy / len;
    const ah = 9;
    const p1 = `${last.x},${last.y}`;
    const p2 = `${last.x - ah * ux + ah * 0.45 * uy},${last.y - ah * uy - ah * 0.45 * ux}`;
    const p3 = `${last.x - ah * ux - ah * 0.45 * uy},${last.y - ah * uy + ah * 0.45 * ux}`;
    svg.push(`  <polygon points="${p1} ${p2} ${p3}" fill="${C.arrow}"/>`);
  });

  // Nodes
  doc.nodes.forEach((n) => {
    const p = pos[n.id];
    if (!p) return;
    if (n.type === "startEvent") {
      const cx = p.x + p.w / 2;
      const cy = p.y + p.h / 2;
      svg.push(
        `  <circle cx="${cx}" cy="${cy}" r="${p.w / 2 - 1}" fill="${C.startFill}" stroke="${C.startStroke}" stroke-width="2.5"/>`
      );
    } else if (n.type === "endEvent") {
      const cx = p.x + p.w / 2;
      const cy = p.y + p.h / 2;
      svg.push(
        `  <circle cx="${cx}" cy="${cy}" r="${p.w / 2 - 1}" fill="${C.endFill}" stroke="${C.endStroke}" stroke-width="2.5"/>`
      );
    } else if (n.type === "exclusiveGateway") {
      const cx = p.x + p.w / 2;
      const cy = p.y + p.h / 2;
      const r = p.w / 2;
      svg.push(
        `  <polygon points="${cx},${p.y} ${p.x + p.w},${cy} ${cx},${p.y + p.h} ${p.x},${cy}" fill="${C.gwFill}" stroke="${C.gwStroke}" stroke-width="2"/>`
      );
    } else {
      // Tarea Bizagi
      svg.push(
        `  <rect x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="12" fill="${C.taskFill}" stroke="${C.taskStroke}" stroke-width="2.2"/>`
      );
      const lines = taskLabelLines(n);
      const cx = p.x + p.w / 2;
      const lineH = 15;
      const startY = p.y + p.h / 2 - ((lines.length - 1) * lineH) / 2 + 4;
      lines.forEach((line, i) => {
        const isCode = i === 0 && n.code;
        svg.push(
          `  <text x="${cx}" y="${startY + i * lineH}" text-anchor="middle" font-family="Segoe UI, Calibri, Arial, sans-serif" font-size="12.5" font-weight="${isCode ? 700 : 400}" fill="${C.taskText}">${esc(line)}</text>`
        );
      });
    }
  });

  svg.push("</svg>");
  return svg.join("\n") + "\n";
}

function renderOne(yamlPath) {
  const doc = loadProcess(yamlPath);
  const base = path.basename(yamlPath).replace(/\.ya?ml$/i, "");
  const bpmn = buildBpmn(doc);
  const layout = computeLayout(doc);
  const svg = buildSvg(doc, layout);

  fs.mkdirSync(OUT_BPMN, { recursive: true });
  fs.mkdirSync(OUT_SVG, { recursive: true });

  const bpmnPath = path.join(OUT_BPMN, `${base}.bpmn`);
  const svgPath = path.join(OUT_SVG, `${base}.svg`);
  fs.writeFileSync(bpmnPath, bpmn, "utf8");
  fs.writeFileSync(svgPath, svg, "utf8");
  console.log("OK", base);
  return { base, bpmnPath, svgPath };
}

function main() {
  const arg = process.argv[2];
  if (!arg) {
    console.error("Uso: node scripts/render_bpmn.js procesos/ARCHIVO.yaml");
    process.exit(1);
  }
  const yamlPath = path.isAbsolute(arg) ? arg : path.join(ROOT, arg);
  renderOne(yamlPath);
}

if (require.main === module) main();
module.exports = { renderOne, computeLayout, buildSvg, buildBpmn };
