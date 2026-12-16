import { chromium } from "playwright";
import { createServer } from "vite";
import { timeline } from "../src/worldState.js";
import { PRESETS } from "../src/presets.js";
import assert from "node:assert/strict";
const server = await createServer({
  server: { host: "127.0.0.1", port: 5310, hmr: false, open: false },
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
  await p.goto(server.resolvedUrls.local[0] + "?capture&qa&stress");
  await p.waitForFunction(() => window.ready || window.startupError, null, {
    timeout: 120000,
  });
  assert.equal(await p.evaluate(() => window.startupError), undefined);
  assert.equal(await p.evaluate(() => window.TOTAL_FRAMES), 360);
  let output = [];
  for (const f of [0, 60, 119, 120, 180, 239, 240, 277, 312, 359]) {
    const d = await p.evaluate((i) => {
      window.setFrame(i);
      return window.measure();
    }, f);
    for (const k of ["color", "gray"])
      fs.writeFileSync(
        dir + "T" + f + "-" + k + ".png",
        Buffer.from(d[k].split(",")[1], "base64"),
      );
    output.push({ frame: f, results: d.results });
    console.log(
      f,
      d.results.map((r) => [r.label, r.delta, r.pass]),
    );
  }
  const replay = await p.evaluate(() => {
    window.setFrame(180);
    return window.measure().color;
  });
  assert(
    Buffer.from(replay.split(",")[1], "base64").equals(
      fs.readFileSync(dir + "T180-color.png"),
    ),
  );
  assert.deepEqual(errors, []);
  fs.writeFileSync(
    "qc/stress.json",
    JSON.stringify({ output, errors, replay: true }, null, 2),
  );
  if (output.some((o) => o.results.some((r) => !r.pass))) process.exitCode = 1;
} finally {
  await browser?.close();
  await server.close();
}
