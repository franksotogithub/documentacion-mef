// e2e/02_modules.spec.ts — recorre módulos del manual contra appstest
// Rutas alineadas con app.routing.ts y módulos Angular de catastro_front.
const { test, expect } = require('@playwright/test');
const fs = require('fs');
const helpers = require('../helpers/manual');

const MODULES = [
  {
    id: '02_gestion_usuarios',
    title: 'Gestión de Usuarios',
    route: '/security',
    subs: [
      ['/security/users', 'Visualizar el listado de usuarios'],
      ['/security/roles', 'Abrir Roles y Permisos'],
      ['/security/monitoring', 'Abrir Monitoreo de usuarios'],
      ['/security/api-monitoring', 'Abrir Historial de Servicios'],
    ],
  },
  {
    id: '03_gestor_predios',
    title: 'Gestor de Predios',
    route: '/land',
    subs: [
      ['/land/registry/search/search-owner', 'Abrir consulta de predios por propietario'],
      ['/land/registry/search/search-land', 'Abrir consulta de predios por identificación'],
      ['/land/registry/new-owner', 'Abrir registro de nuevos predios/propietarios'],
      ['/land/maintenance', 'Abrir Solicitudes de Mantenimiento'],
      ['/land/maintenance/list', 'Abrir listado de mantenimientos de predios'],
    ],
  },
  {
    id: '04_gestor_cartografico',
    title: 'Gestor Cartográfico',
    route: '/mapping',
    subs: [
      ['/mapping/basic', 'Abrir mapeo básico cartográfico'],
      ['/mapping/repository', 'Abrir Repositorio Cartográfico'],
      ['/mapping/land-maintenance', 'Abrir Atención de mantenimiento cartográfico'],
      ['/mapping/metadata', 'Consultar Metadatos'],
    ],
  },
  {
    id: '05_geovisor',
    title: 'Geovisor',
    route: '/geovisor',
    subs: [
      ['/geovisor', 'Explorar el mapa y herramientas del visor'],
      ['/mapping/geovisor', 'Abrir Geovisor desde módulo Cartográfico'],
    ],
  },
  {
    id: '06_inspeccion_predios',
    title: 'Inspección de Predios',
    route: '/land-inspection',
    subs: [
      ['/land-inspection/gap-analysis', 'Abrir Análisis de brechas'],
      ['/land-inspection/assignment-of-load', 'Abrir Asignación de carga'],
      ['/land-inspection/results-management', 'Abrir Gestión de resultados'],
      ['/land-inspection/dashboard', 'Abrir Operación de campo'],
    ],
  },
  {
    id: '07_valores_arancelarios',
    title: 'Valores Arancelarios',
    route: '/tariff-values',
    note:
      'Planos arancelarios: UI pendiente (no existe componente Angular; documentar cuando se implemente la descarga PDF/ZIP).',
    subs: [
      ['/tariff-values/ocular-inspection', 'Abrir listado de inspección ocular'],
      ['/tariff-values/ocular-inspection/register', 'Abrir registro de solicitud'],
      ['/tariff-values/property-offers', 'Abrir Ofertas Inmobiliarias'],
      ['/tariff-values/settings', 'Abrir Configuración del módulo'],
    ],
  },
  {
    id: '08_reportes',
    title: 'Gestor de Reportes',
    route: '/reports',
    subs: [
      ['/reports/report/control-national', 'Abrir Tablero de Control Nacional'],
      ['/reports/report/cartographic', 'Abrir Tablero de Control Cartográfico'],
      ['/reports/report/situational', 'Abrir Reporte Situacional'],
      ['/reports/report/municipal-indicators', 'Abrir Indicadores Municipales'],
    ],
  },
  {
    id: '09_sincronizacion',
    title: 'Sincronización',
    route: '/synchronization',
    subs: [],
  },
  {
    id: '10_asistencia',
    title: 'Asistencia Técnica',
    route: '/technical-assistance',
    subs: [
      ['/technical-assistance/manuals', 'Consultar manuales técnicos'],
      ['/technical-assistance/faq', 'Consultar preguntas frecuentes'],
    ],
  },
];

async function ensureAuth(page) {
  helpers.loadEnvLocal();
  await page.goto(helpers.appUrl('sign-in'), { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1000);
  const existing = await page.evaluate(() => localStorage.getItem('accessToken'));
  if (existing) {
    await page.goto(helpers.appUrl('home'), { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2000);
    return existing;
  }
  const { token } = await helpers.loginViaApi();
  const saved = await helpers.applyToken(page, token);
  return saved || token;
}

test.describe('02 Módulos del manual', () => {
  test('Recorrer módulos y generar evidencias', async ({ page }) => {
    await ensureAuth(page);

    helpers.initModule('00_home', 'Menú principal');
    await helpers.gotoModule(page, '/home');
    await helpers.step(page, '00_home', 'Visualizar el menú principal de la plataforma', 'menu');

    for (const mod of MODULES) {
      helpers.initModule(mod.id, mod.title);
      await helpers.gotoModule(page, mod.route);
      await helpers.step(page, mod.id, `Ingresar al módulo ${mod.title}`, 'ingreso');

      if (mod.note) {
        const data = JSON.parse(fs.readFileSync(helpers.STEPS_FILE, 'utf8'));
        const m = data.find((x) => x.moduleId === mod.id);
        if (m) {
          m.note = mod.note;
          fs.writeFileSync(helpers.STEPS_FILE, JSON.stringify(data, null, 2));
        }
      }

      for (const [subRoute, desc] of mod.subs || []) {
        await helpers.gotoModule(page, subRoute);
        await helpers.step(page, mod.id, desc, subRoute.split('/').filter(Boolean).pop());
      }

      await page.waitForTimeout(500);
    }
  });
});
