// @ts-check
const { defineConfig, devices } = require('@playwright/test');
const path = require('path');
const fs = require('fs');

// Cargar .env.local si existe
const envLocal = path.join(__dirname, '.env.local');
if (fs.existsSync(envLocal)) {
  fs.readFileSync(envLocal, 'utf8').split(/\r?\n/).forEach((line) => {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m && process.env[m[1]] === undefined) process.env[m[1]] = m[2];
  });
}

// Despliegue de desarrollo (appstest) con base path IIS
const baseURL = process.env.BASE_URL || 'https://appstest.mineco.gob.pe/plataformaCF/catastrofront/';

module.exports = defineConfig({
  testDir: './e2e',
  timeout: 120_000,
  expect: { timeout: 15_000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list'], ['json', { outputFile: 'output/playwright-report.json' }]],
  outputDir: 'output/test-results',
  use: {
    baseURL,
    viewport: { width: 1440, height: 900 },
    locale: 'es-PE',
    screenshot: 'off',
    video: 'off',
    trace: 'retain-on-failure',
    ignoreHTTPSErrors: true,
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
