import { chromium } from "playwright";
import { createServer } from "vite";
import fs from "node:fs";
const server = await createServer({
  server: { port: 5293, host: "127.0.0.1", hmr: false, open: false },
});
let b;
try {
  await server.listen();
  b = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH,
    channel: process.env.CHROMIUM_PATH ? undefined : "chromium",
  });
  const p = await b.newPage();
  await p.goto(server.resolvedUrls.local[0] + "README.txt");
  const rows = await p.evaluate(async () =>
    (await import("/src/geometryQC.js")).geometryQC(),
  );
  fs.mkdirSync("qc", { recursive: true });
  fs.writeFileSync("qc/geometry.json", JSON.stringify(rows, null, 2));
  for (const r of rows)
    if (r.issues.length) {
      console.log(r.id, r.issues, r.angle, r.axis, r.margin);
      process.exitCode = 1;
    }
  console.log(
    "Shots",
    rows.length,
    "frames",
    rows.reduce((s, r) => s + r.frames, 0),
  );
} finally {
  await b?.close();
  await server.close();
}
