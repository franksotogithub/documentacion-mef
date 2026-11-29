// e2e/01_login.spec.ts — captura del proceso de inicio de sesión (appstest)
// El captcha es imagen personalizada; con TOKEN en .env.local se inyecta JWT
// y se documenta la UI sin resolver captcha.
const { test, expect } = require('@playwright/test');
const helpers = require('../helpers/manual');

test.describe('01 Acceso a la plataforma', () => {
  test('Capturar login y menú principal', async ({ page }) => {
    helpers.loadEnvLocal();
    helpers.initModule('01_acceso', 'Acceso a la Plataforma');

    await page.goto(helpers.appUrl('sign-in'), { waitUntil: 'domcontentloaded' });
    await page.waitForTimeout(2000);
    await helpers.step(
      page,
      '01_acceso',
      'Abrir la dirección de acceso de la plataforma',
      'url-signin',
      helpers.appRoute('sign-in')
    );

    const user = process.env.USER || '45257501';
    const pass = process.env.PASS || '';

    const userSel = 'input#username, input[formcontrolname="username"], input[name="username"]';
    const passSel = 'input#password, input[formcontrolname="password"], input[name="password"]';
    const captchaSel = 'input#captcha, input[formcontrolname="captcha"]';

    await page.locator(userSel).first().fill(user);
    if (pass) {
      await page.locator(passSel).first().fill(pass);
    }
    if (await page.locator(captchaSel).first().isVisible().catch(() => false)) {
      // No se resuelve captcha en automatización; se deja visible para evidencia
    }
    await helpers.step(
      page,
      '01_acceso',
      'Ingresar usuario, contraseña y código captcha',
      'credenciales',
      pass
        ? 'Credenciales precargadas desde .env.local'
        : 'PASS vacío — capturar UI del formulario'
    );

    const submit = page.locator(
      'button[type="submit"], button:has-text("Iniciar sesión"), button:has-text("Iniciar")'
    ).first();
    if (await submit.isVisible().catch(() => false)) {
      await helpers.step(
        page,
        '01_acceso',
        'Presionar el botón Iniciar sesión',
        'boton-iniciar',
        'Con captcha visible el login UI no se completa en automático'
      );
    }

    // Autenticación por token JWT (evita captcha)
    const token = process.env.TOKEN || '';
    if (token) {
      const saved = await helpers.applyToken(page, token);
      await helpers.step(
        page,
        '01_acceso',
        'Visualizar el menú principal tras autenticarse',
        'menu-principal',
        saved ? 'Sesión iniciada con token JWT' : 'Token inyectado'
      );
    } else {
      await page.waitForTimeout(1500);
      await helpers.step(
        page,
        '01_acceso',
        'Confirmar el estado del inicio de sesión',
        'post-login',
        'Completar PASS o TOKEN en .env.local para evidencia post-login'
      );
    }

    // Cerrar sesión si el menú lo permite
    const logout = page
      .locator('text=Cerrar sesión, text=Cerrar Sesion, text=Sign out, text=Salir')
      .first();
    if (await logout.isVisible().catch(() => false)) {
      await logout.click();
      await page.waitForTimeout(1500);
      await helpers.step(page, '01_acceso', 'Cerrar sesión desde el menú de usuario', 'cerrar-sesion');
    }
  });
});
