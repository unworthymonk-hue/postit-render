// Farm chunk renderer: 536 AD studio preview, first 300 frames (10s) at 960x540.
// Workflow frames 1-300 map to project frames 0-299.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { chromium } from 'playwright';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const farmStart = Number(process.argv[2]);
const farmEnd = Number(process.argv[3]);
const outDir = process.argv[4];
if (!farmStart || !farmEnd || !outDir) { console.error('usage: farm_chunk.mjs FSTART FEND OUTDIR'); process.exit(2); }
fs.mkdirSync(outDir, { recursive: true });
const server = await createServer({ root: ROOT, logLevel: 'error', server: { host: '127.0.0.1', port: 5199, strictPort: false } });
await server.listen();
const baseUrl = server.resolvedUrls?.local?.[0] ?? 'http://127.0.0.1:5199/';
let browser;
try {
  browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error(`[page error] ${e.message}`));
  await page.goto(`${baseUrl}?capture=1`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.ready === true, null, { timeout: 180000 });
  for (let n = farmStart; n <= farmEnd; n++) {
    const frame = n - 1;
    const b64 = await page.evaluate((f) => {
      window.setFrame(f);
      const src = document.querySelector('#stage');
      const c = document.createElement('canvas');
      c.width = 960; c.height = 540;
      c.getContext('2d').drawImage(src, 0, 0, 960, 540);
      return c.toDataURL('image/png').split(',')[1];
    }, frame);
    fs.writeFileSync(path.join(outDir, `f_${String(n).padStart(4, '0')}.png`), Buffer.from(b64, 'base64'));
    if (n % 15 === 0) console.log(`frame ${frame} -> f_${n}`);
  }
} finally {
  if (browser) await browser.close();
  await server.close();
}
