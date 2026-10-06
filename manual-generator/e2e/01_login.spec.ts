// e2e/01_login.spec.ts — captura real del proceso de inicio de sesión
// Requiere PASS en .env.local. El captcha se resuelve a mano si el entorno lo exige;
// si el backend está en modo dev sin captcha, completa automáticamente.
const { test, expect } = require('@playwright/test');
const helpers = require('../helpers/manual');

test.describe('01 Acceso a la plataforma', () => {
  test('Capturar login y menú principal', async ({ page }) => {
    helpers.loadEnvLocal();
    helpers.initModule('01_acceso', 'Acceso a la Plataforma');

    const base = process.env.BASE_URL || 'http://127.0.0.1:4200';
    await page.goto(`${base}/sign-in`, { waitUntil: 'domcontentloaded' });
    await helpers.step(page, '01_acceso', 'Abrir la dirección de acceso de la plataforma', 'url-signin');

    const user = process.env.USER || '45257501';
    const pass = process.env.PASS || '';

    // Campos de login (Fuse / Angular Material)
    const userSel =
      'input[formcontrolname="username"], input[name="username"], input[type="text"]';
    const passSel =
      'input[formcontrolname="password"], input[name="password"], input[type="password"]';

    await page.locator(userSel).first().fill(user);
    if (pass) {
      await page.locator(passSel).first().fill(pass);
    }
    await helpers.step(
      page,
      '01_acceso',
      'Ingresar usuario, contraseña y (si aplica) código captcha',
      'credenciales',
      pass ? 'Credenciales precargadas desde .env.local' : 'PASS vacío — solo capturar UI'
    );

    // Intentar submit; si hay captcha visible, el operador lo completa
    const submit = page.locator('button[type="submit"], button:has-text("Iniciar"), button:has-text("Sign")').first();
    if (await submit.isVisible().catch(() => false)) {
      await submit.click();
    }
    await page.waitForTimeout(2500);
    await helpers.step(page, '01_acceso', 'Confirmar el inicio de sesión', 'post-login');

    // Si llegó al home
    const url = page.url();
    if (url.includes('home') || url.includes('signed-in')) {
      await helpers.step(page, '01_acceso', 'Visualizar el menú principal tras autenticarse', 'menu-principal');
    } else {
      // Guardar storage solo si el login fue exitoso
      test.info().annotations.push({
        type: 'warning',
        description: 'Login no llegó a home; revisar captcha o PASS',
      });
    }

    // Cerrar sesión si el menú lo permite
    const logout = page.locator('text=Cerrar sesión, text=Cerrar Sesion, text=Sign out').first();
    if (await logout.isVisible().catch(() => false)) {
      await logout.click();
      await page.waitForTimeout(1500);
      await helpers.step(page, '01_acceso', 'Cerrar sesión desde el menú lateral', 'cerrar-sesion');
    }
  });
});
