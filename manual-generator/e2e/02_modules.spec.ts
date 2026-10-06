// e2e/02_modules.spec.ts — recorre módulos con sesión iniciada (API JWT o storageState)
const { test, expect } = require('@playwright/test');
const fs = require('fs');
const path = require('path');
const helpers = require('../helpers/manual');

const MODULES = [
  { id: '02_gestion_usuarios', title: 'Gestión de Usuarios', route: '/security' },
  { id: '03_gestor_predios', title: 'Gestor de Predios', route: '/land' },
  { id: '04_gestor_cartografico', title: 'Gestor Cartográfico', route: '/mapping' },
  { id: '05_geovisor', title: 'Geovisor', route: '/geovisor' },
  { id: '06_inspeccion_predios', title: 'Inspección de Predios', route: '/land-inspection' },
  { id: '07_valores_arancelarios', title: 'Valores Arancelarios', route: '/tariff-values' },
  { id: '08_reportes', title: 'Gestor de Reportes', route: '/reports' },
  { id: '09_sincronizacion', title: 'Sincronización', route: '/synchronization' },
  { id: '10_asistencia', title: 'Asistencia Técnica', route: '/technical-assistance' },
];

async function ensureAuth(page) {
  helpers.loadEnvLocal();
  const statePath = process.env.STORAGE_STATE || 'output/storageState.json';
  if (fs.existsSync(path.resolve(statePath))) {
    await page.context().addCookies([]);
    // Playwright storageState se aplica en config; aquí fallback por token
  }
  const existing = await page.evaluate(() => localStorage.getItem('accessToken'));
  if (existing) return existing;
  const { token } = await helpers.loginViaApi();
  await helpers.applyToken(page, token);
  return token;
}

test.describe('02 Módulos del manual', () => {
  test('Recorrer módulos y generar evidencias', async ({ page }) => {
    await ensureAuth(page);

    // Home / menú
    helpers.initModule('00_home', 'Menú principal');
    await helpers.gotoModule(page, '/home');
    await helpers.step(page, '00_home', 'Visualizar el menú principal de la plataforma', 'menu');

    for (const mod of MODULES) {
      helpers.initModule(mod.id, mod.title);
      await helpers.gotoModule(page, mod.route);
      await helpers.step(
        page,
        mod.id,
        `Ingresar al módulo ${mod.title}`,
        'ingreso'
      );
      // Sub-pantallas típicas según módulo
      if (mod.id === '02_gestion_usuarios') {
        for (const sub of [
          ['/security/users', 'Abrir el módulo de Usuarios'],
          ['/security/permissions', 'Abrir Roles y Permisos'],
          ['/security/monitoring', 'Abrir Monitoreo de usuarios'],
          ['/security/api-monitoring', 'Abrir Historial de Servicios'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      } else if (mod.id === '03_gestor_predios') {
        for (const sub of [
          ['/land/registry/search/search-land', 'Abrir Predios Registrados'],
          ['/land/registry/new-owner', 'Abrir Registro de Predios'],
          ['/land/maintenance', 'Abrir Solicitud de Mantenimiento'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      } else if (mod.id === '04_gestor_cartografico') {
        for (const sub of [
          ['/mapping/repository', 'Abrir Repositorio Cartográfico'],
          ['/mapping/land-maintenance', 'Abrir Atención de mantenimiento cartográfico'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      } else if (mod.id === '06_inspeccion_predios') {
        for (const sub of [
          ['/land-inspection/gap-analysis', 'Abrir Análisis de brechas'],
          ['/land-inspection/assignment-of-load', 'Abrir Asignación de carga'],
          ['/land-inspection/results-management', 'Abrir Gestión de resultados'],
          ['/land-inspection/dashboard', 'Abrir Operación de campo'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      } else if (mod.id === '08_reportes') {
        for (const sub of [
          ['/reports/report/control-national', 'Abrir Tablero de Control Nacional'],
          ['/reports/report/cartographic', 'Abrir Tablero de Control Cartográfico'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      } else if (mod.id === '07_valores_arancelarios') {
        for (const sub of [
          ['/tariff-values/ocular-inspection', 'Abrir Inspección Ocular'],
          ['/tariff-values/property-offers', 'Abrir Ofertas Inmobiliarias'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
        // Nota UI pendiente de planos
        const steps = helpers.readSteps ? null : null;
        // registrar nota en steps.json
        const data = JSON.parse(fs.readFileSync(helpers.STEPS_FILE, 'utf8'));
        const m = data.find((x) => x.moduleId === mod.id);
        if (m) {
          m.note =
            'Planos arancelarios: UI pendiente (no existe componente Angular; documentar cuando se implemente el módulo de descarga de PDF/ZIP).';
          fs.writeFileSync(helpers.STEPS_FILE, JSON.stringify(data, null, 2));
        }
      } else if (mod.id === '10_asistencia') {
        for (const sub of [
          ['/technical-assistance/manuals', 'Consultar manuales'],
          ['/technical-assistance/tutorial', 'Consultar tutoriales'],
          ['/technical-assistance/faq', 'Consultar marco normativo'],
        ]) {
          await helpers.gotoModule(page, sub[0]);
          await helpers.step(page, mod.id, sub[1], sub[0].split('/').pop());
        }
      }

      await page.waitForTimeout(800);
    }
  });
});
