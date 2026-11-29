/**
 * helpers/manual.js — utilidades para documentar pasos con Playwright.
 * Cada paso escribe entrada en output/steps.json y guarda screenshot.
 * Compatible con despliegue bajo base path (/plataformaCF/catastrofront/).
 */
const fs = require('fs');
const path = require('path');

const OUTPUT_DIR = process.env.OUTPUT_DIR || path.join(__dirname, '..', 'output');
const SCREEN_DIR = process.env.SCREENSHOTS_DIR || path.join(__dirname, '..', 'screenshots');
const STEPS_FILE = path.join(OUTPUT_DIR, 'steps.json');

function ensureDirs() {
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  fs.mkdirSync(SCREEN_DIR, { recursive: true });
}

function loadEnvLocal() {
  const envPath = path.join(__dirname, '..', '.env.local');
  const env = {};
  if (fs.existsSync(envPath)) {
    fs.readFileSync(envPath, 'utf8').split(/\r?\n/).forEach((line) => {
      const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
      if (m) env[m[1]] = m[2];
    });
  }
  Object.keys(env).forEach((k) => {
    if (process.env[k] === undefined || process.env[k] === '') process.env[k] = env[k];
  });
  return env;
}

/**
 * Construye URL absoluta de una ruta relativa al front.
 * BASE_URL puede incluir base path (IIS): .../plataformaCF/catastrofront/
 */
function appUrl(route = '') {
  const base = (process.env.BASE_URL || 'http://127.0.0.1:4200/').replace(/\/?$/, '/');
  const r = String(route || '').replace(/^\/+/, '');
  return base + r;
}

/** Ruta Angular sin base path (para anotar en el manual). */
function appRoute(route = '') {
  return '/' + String(route || '').replace(/^\/+/, '');
}

function readSteps() {
  if (!fs.existsSync(STEPS_FILE)) return [];
  try {
    return JSON.parse(fs.readFileSync(STEPS_FILE, 'utf8'));
  } catch {
    return [];
  }
}

function writeSteps(steps) {
  ensureDirs();
  fs.writeFileSync(STEPS_FILE, JSON.stringify(steps, null, 2), 'utf8');
}

function initModule(moduleId, title) {
  ensureDirs();
  const steps = readSteps().filter((s) => s.moduleId !== moduleId);
  steps.push({ moduleId, title, steps: [] });
  writeSteps(steps);
}

/**
 * Registra un paso del procedimiento.
 * @param {import('@playwright/test').Page} page
 * @param {string} moduleId
 * @param {string} description
 * @param {string} screenshotName  ej. '01-inicio'
 * @param {string} [note]
 */
async function step(page, moduleId, description, screenshotName, note) {
  ensureDirs();
  const steps = readSteps();
  let mod = steps.find((s) => s.moduleId === moduleId);
  if (!mod) {
    mod = { moduleId, title: moduleId, steps: [] };
    steps.push(mod);
  }
  const n = mod.steps.length + 1;
  const fileName = `${String(n).padStart(2, '0')}-${screenshotName}.png`;
  const abs = path.join(SCREEN_DIR, moduleId, fileName);
  fs.mkdirSync(path.dirname(abs), { recursive: true });
  await page.screenshot({ path: abs, fullPage: false });
  const entry = {
    n,
    description,
    screenshot: `${moduleId}/${fileName}`,
    note: note || null,
    at: new Date().toISOString(),
  };
  mod.steps.push(entry);
  writeSteps(steps);
  return entry;
}

async function loginViaApi() {
  const user = process.env.USER || '45257501';
  const pass = process.env.PASS || '';
  const tokenEnv = process.env.TOKEN || '';
  if (tokenEnv) {
    return { token: tokenEnv, user };
  }
  const api = (process.env.API_URL || 'https://appstest.mineco.gob.pe/plataformaCF/catastroback/api/v1').replace(/\/$/, '');
  if (!pass) {
    throw new Error('PASS vacío en .env.local — completar para login automático');
  }
  const res = await fetch(`${api}/auth/sign-in/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: user, password: pass }),
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`Login API falló ${res.status}: ${body.slice(0, 300)}`);
  }
  const data = await res.json();
  const token = data.token || data.accessToken || data.access;
  if (!token) throw new Error('Respuesta login sin token');
  return { token, user };
}

async function applyToken(page, token) {
  // Visitar el front (origin correcto con base path) y guardar JWT
  await page.goto(appUrl('sign-in'), { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1500);
  await page.evaluate((t) => {
    localStorage.removeItem('accessToken');
    localStorage.setItem('accessToken', t);
  }, token);
  await page.goto(appUrl('home'), { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(2500);
  const check = await page.evaluate(() => localStorage.getItem('accessToken'));
  return check;
}

async function gotoModule(page, route) {
  await page.goto(appUrl(route), { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(2000);
}

module.exports = {
  loadEnvLocal,
  ensureDirs,
  initModule,
  step,
  loginViaApi,
  applyToken,
  gotoModule,
  appUrl,
  appRoute,
  STEPS_FILE,
  SCREEN_DIR,
  OUTPUT_DIR,
};
