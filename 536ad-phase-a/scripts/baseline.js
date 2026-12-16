import fs from "node:fs";
import { spawnSync } from "node:child_process";
import { createRequire } from "node:module";
import { join, dirname } from "node:path";
const require = createRequire(import.meta.url);
const vite = join(
  dirname(require.resolve("vite/package.json")),
  "bin",
  "vite.js",
);
const lines = [];
fs.mkdirSync("qc", { recursive: true });
for (const args of [
  ["scripts/check.js"],
  ["scripts/ledger.js"],
  [vite, "build"],
  ["scripts/markers.js"],
]) {
  const r = spawnSync(process.execPath, args, {
    encoding: "utf8",
    env: { ...process.env, NO_COLOR: "1" },
  });
  console.log(r.stdout);
  if (r.status !== 0) throw Error(r.stderr || r.error?.message);
  lines.push(
    r.stdout.replaceAll(process.cwd(), ".").replace(/\x1b\[[0-9;]*m/g, ""),
  );
}
fs.writeFileSync("qc/regression.txt", lines.join("\n"));
