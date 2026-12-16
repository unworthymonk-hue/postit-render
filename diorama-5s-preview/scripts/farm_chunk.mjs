// Farm chunk renderer: workflow hardcodes 300 frames; diorama is 150.
// Each diorama frame is written twice (f_2d-1, f_2d) at 960x540 preview scale.
// Parent restores 5.0s/150f by 2x speedup after download.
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
const dStart = Math.floor((farmStart - 1) / 2);
const count = Math.ceil((farmEnd - farmStart + 1) / 2);
fs.mkdirSync(outDir, { recursive: true });

const server = await createServer({ root: ROOT, configFile: false, logLevel: 'error', server: { host: '127.0.0.1', port: 5199, strictPort: false } });
await server.listen();
const baseUrl = server.resolvedUrls?.local?.[0] ?? 'http://127.0.0.1:5199/';
let browser;
try {
  browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error(`[page error] ${e.message}`));
  await page.goto(`${baseUrl}?render=1&weather=ASH_VEIL`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.ready === true || window.READY === true, null, { timeout: 180000 });
  for (let i = 0; i < count; i++) {
    const d = dStart + i;
    const b64 = await page.evaluate((frame) => {
      window.setFrame(frame);
      const src = document.querySelector('#stage canvas') || document.querySelector('#stage');
      const c = document.createElement('canvas');
      c.width = 960; c.height = 540;
      c.getContext('2d').drawImage(src, 0, 0, 960, 540);
      return c.toDataURL('image/png').split(',')[1];
    }, d);
    const buf = Buffer.from(b64, 'base64');
    const n1 = farmStart + i * 2;
    fs.writeFileSync(path.join(outDir, `f_${String(n1).padStart(4, '0')}.png`), buf);
    if (n1 + 1 <= farmEnd) fs.writeFileSync(path.join(outDir, `f_${String(n1 + 1).padStart(4, '0')}.png`), buf);
    console.log(`diorama frame ${d} -> f_${n1}`);
  }
} finally {
  if (browser) await browser.close();
  await server.close();
}
