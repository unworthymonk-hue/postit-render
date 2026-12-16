// One-command local render: steps window.setFrame(0..149) in headless Chromium and pipes PNG frames to FFmpeg.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { chromium } from 'playwright';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TOTAL_FRAMES = 150, FPS = 30, WIDTH = 1920, HEIGHT = 1080;
const PRESETS = ['CLEAR_SPRING', 'ASH_VEIL', 'FREEZING_DRIZZLE', 'HEAVY_SNOW', 'INTERIOR_HEARTH', 'SUN_RETURN'];

const args = process.argv.slice(2);
const weatherArg = args.find((a) => a.startsWith('--weather='));
const weather = (weatherArg ? weatherArg.slice('--weather='.length) : 'ASH_VEIL').toUpperCase();
const useGpu = args.includes('--gpu');

if (!PRESETS.includes(weather)) {
  console.error(`Unknown weather preset "${weather}". Choose one of: ${PRESETS.join(', ')}`);
  process.exit(1);
}

const outDir = path.join(ROOT, 'out');
const outFile = path.join(outDir, 'preview_5s.mp4');
fs.mkdirSync(outDir, { recursive: true });

function progress(done, startNs) {
  const filled = Math.round((done / TOTAL_FRAMES) * 30);
  const elapsed = Number(process.hrtime.bigint() - startNs) / 1e9;
  const eta = done > 0 ? (elapsed / done) * (TOTAL_FRAMES - done) : 0;
  process.stdout.write(`\r[${'#'.repeat(filled)}${'-'.repeat(30 - filled)}] ${done}/${TOTAL_FRAMES}  ETA ${eta.toFixed(0)}s   `);
}

const server = await createServer({
  root: ROOT,
  configFile: false,
  logLevel: 'error',
  server: { host: '127.0.0.1', port: 5199, strictPort: false },
});
await server.listen();
const baseUrl = server.resolvedUrls?.local?.[0] ?? 'http://127.0.0.1:5199/';

// Default is software WebGL (SwiftShader), which never produces a black canvas. --gpu uses the GPU if available.
const launchArgs = ['--ignore-gpu-blocklist', '--enable-webgl'];
if (!useGpu) launchArgs.push('--use-angle=swiftshader', '--enable-unsafe-swiftshader');

let browser;
let ff;
try {
  browser = await chromium.launch({ headless: true, args: launchArgs });
  ff = spawn('ffmpeg', [
    '-y', '-f', 'image2pipe', '-vcodec', 'png', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    outFile,
  ], { stdio: ['pipe', 'ignore', 'inherit'] });
  ff.on('error', (err) => {
    console.error(`\nCould not start FFmpeg (is it on PATH?): ${err.message}`);
    process.exit(1);
  });
  ff.stdin.on('error', () => {});
  const closed = new Promise((resolve, reject) => {
    ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`FFmpeg exited with code ${code}`))));
  });
  closed.catch(() => {});

  const page = await browser.newPage({ viewport: { width: WIDTH, height: HEIGHT }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error(`\n[page error] ${e.message}`));
  await page.goto(`${baseUrl}?render=1&weather=${weather}`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.READY === true, null, { timeout: 180000 });

  const start = process.hrtime.bigint();
  for (let f = 0; f < TOTAL_FRAMES; f++) {
    const b64 = await page.evaluate((frame) => {
      window.setFrame(frame);
      return document.querySelector('#stage canvas').toDataURL('image/png').split(',')[1];
    }, f);
    const buf = Buffer.from(b64, 'base64');
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    progress(f + 1, start);
  }
  ff.stdin.end();
  await closed;
  console.log(`\nDone: ${outFile}`);
} catch (err) {
  console.error(`\nRender failed: ${err.message}`);
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  await server.close();
}
