import { chromium } from "playwright";
import { createServer } from "vite";
import { timeline } from "../src/worldState.js";
import { PRESETS } from "../src/presets.js";
import assert from "node:assert/strict";
const server = await createServer({
  server: { host: "127.0.0.1", port: 5238, hmr: false, open: false },
});
import fs from "node:fs";
const dir = "qc/frames/";
fs.mkdirSync(dir, { recursive: true });
let browser;
try {
  await server.listen();
  browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH,
    channel: process.env.CHROMIUM_PATH ? undefined : "chromium",
    args: [
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
      "--disable-dev-shm-usage",
    ],
  });
  const p = await browser.newPage();
  const errors = [];
  p.on("pageerror", (e) => errors.push(String(e)));
  p.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await p.goto(server.resolvedUrls.local[0] + "?capture&qa");
  await p.waitForFunction(() => window.ready || window.startupError, null, {
    timeout: 120000,
  });
  assert.equal(await p.evaluate(() => window.startupError), undefined);
  const ids = process.argv.slice(2);
  let results = [];
  for (const q of timeline.shots) {
    if (ids.length && !ids.includes(q.id)) continue;
    const frame = Math.floor((q.start + q.end) / 2);
    const d = await p.evaluate((f) => {
      window.setFrame(f);
      return window.measure();
    }, frame);
    for (let k of ["color", "gray"])
      fs.writeFileSync(
        dir + q.id + "-" + k + ".png",
        Buffer.from(d[k].split(",")[1], "base64"),
      );
    let row = { id: q.id, title: q.title, frame, results: d.results };
    console.log(
      q.id,
      ...d.results.map(
        (r) =>
          r.label + " " + r.delta + " " + (r.pass ? "ok" : "FAIL " + r.area),
      ),
    );
    fs.writeFileSync(dir + q.id + ".json", JSON.stringify(row));
    results.push(row);
    assert.deepEqual(errors, []);
  }
  if (!ids.length) {
    for (const value of [...Object.keys(PRESETS), "AUTO"])
      await p.selectOption("#weather", value, { force: true });
    await p.evaluate(() => window.setFrame(window.TOTAL_FRAMES - 1));
    assert.deepEqual(errors, []);
    fs.writeFileSync(
      "qc/webgl.json",
      JSON.stringify(
        { shots: results.length, errors, presets: Object.keys(PRESETS) },
        null,
        2,
      ),
    );
  }
  if (results.some((q) => q.results.some((v) => !v.pass))) process.exitCode = 1;
} finally {
  await browser?.close();
  await server.close();
}
