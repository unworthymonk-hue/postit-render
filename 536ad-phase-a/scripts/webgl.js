import { chromium } from "playwright";
import { createServer } from "vite";
import { timeline } from "../src/worldState.js";
import { PRESETS } from "../src/presets.js";
import assert from "node:assert/strict";
const server = await createServer({
  server: { host: "127.0.0.1", port: 5238, hmr: false, open: false },
});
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
  const inspect = (f) =>
    p.evaluate((i) => {
      window.setFrame(i);
      const c = document.createElement("canvas");
      c.width = 32;
      c.height = 18;
      const ctx = c.getContext("2d");
      ctx.drawImage(document.getElementById("stage"), 0, 0, 32, 18);
      const data = ctx.getImageData(0, 0, 32, 18).data;
      let min = 765,
        max = 0;
      for (let k = 0; k < data.length; k += 4) {
        let l = data[k] + data[k + 1] + data[k + 2];
        min = Math.min(l, min);
        max = Math.max(l, max);
      }
      if (i >= 55 && (max < 12 || max - min < 5))
        throw Error("Blank frame " + i);
      return c.toDataURL();
    }, f);
  const start = await inspect(1740);
  for (const q of timeline.shots) {
    await inspect(Math.floor((q.start + q.end) / 2));
    console.log(q.act, q.title);
  }
  await inspect(timeline.end - 1);
  for (const value of [...Object.keys(PRESETS), "AUTO"])
    await p.selectOption("#weather", value, { force: true });
  assert.equal(
    (await inspect(1740)) === start,
    true,
    "Frame changed on replay",
  );
  assert.deepEqual(errors, []);
  console.log(
    "All shot midpoints, weather controls and replay passed. No browser or WebGL errors.",
  );
} finally {
  await browser?.close();
  await server.close();
}
