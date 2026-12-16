import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdir, rename, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { join, dirname } from "node:path";
import { performance } from "node:perf_hooks";
import { chromium } from "playwright";
import { createServer } from "vite";
import { PRESETS } from "../src/weatherEngine.js";
import { FPS, TOTAL_FRAMES } from "../src/worldState.js";

const require = createRequire(import.meta.url);
const root = fileURLToPath(new URL("../", import.meta.url)),
  out = join(root, "out");
const target = join(out, "preview_5s.mp4"),
  partial = join(out, "preview_5s.partial.mp4");
const args = process.argv.slice(2);
const weather = (
  args.find((s) => s.startsWith("--weather="))?.slice(10) ||
  process.env.npm_config_weather ||
  "ASH_VEIL"
).toUpperCase();
function done(child) {
  return new Promise((resolve, reject) => {
    child.once("error", reject);
    child.once("close", (code) =>
      code === 0
        ? resolve()
        : reject(Error("Process exited with code " + code)),
    );
  });
}
async function ensureBrowser() {
  if (existsSync(chromium.executablePath())) return;
  const cli = join(
    dirname(require.resolve("playwright/package.json")),
    "cli.js",
  );
  console.log("Installing the matching Chromium build for local rendering…");
  await done(
    spawn(process.execPath, [cli, "install", "chromium"], { stdio: "inherit" }),
  );
}
async function capture(url, software) {
  const flags = [
    "--enable-webgl",
    "--disable-dev-shm-usage",
    "--ignore-gpu-blocklist",
    "--disable-background-timer-throttling",
  ];
  if (software)
    flags.push(
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--enable-unsafe-swiftshader",
    );
  const browser = await chromium.launch({
    headless: true,
    channel: "chromium",
    args: flags,
  });
  let encoder, finished, encodeError;
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
      deviceScaleFactor: 1,
    });
    let fault;
    page.on("pageerror", (e) => {
      fault = e;
    });
    page.on("console", (m) => {
      if (m.type() === "error") fault = Error(m.text());
    });
    await page.goto(url, { waitUntil: "load", timeout: 120000 });
    await page.waitForFunction(
      () => window.ready || window.startupError,
      null,
      { timeout: 120000 },
    );
    const error = await page.evaluate(() => window.startupError);
    if (error || fault) throw fault || Error(error);
    const start = performance.now();
    for (let i = 0; i < TOTAL_FRAMES; i++) {
      if (encodeError) throw encodeError;
      const png = await page.evaluate((index) => {
        if (window.setFrame(index) !== index) throw Error("Frame mismatch");
        const canvas = document.getElementById("stage");
        // Sample before encoding so a lost or black drawing buffer cannot pass silently.
        const ctx = document
          .createElement("canvas")
          .getContext("2d", { willReadFrequently: true });
        ctx.canvas.width = 32;
        ctx.canvas.height = 18;
        ctx.drawImage(canvas, 0, 0, 32, 18);
        const pixels = ctx.getImageData(0, 0, 32, 18).data;
        let max = 0,
          min = 765;
        for (let p = 0; p < pixels.length; p += 4) {
          const value = pixels[p] + pixels[p + 1] + pixels[p + 2];
          min = Math.min(min, value);
          max = Math.max(max, value);
        }
        if (max < 15 || max - min < 6) throw Error("Blank frame " + index);
        return canvas.toDataURL("image/png").split(",")[1];
      }, i);
      if (fault) throw fault;
      if (!encoder) {
        const binary =
          process.env.FFMPEG_PATH || require("@ffmpeg-installer/ffmpeg").path;
        encoder = spawn(
          binary,
          [
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "image2pipe",
            "-framerate",
            String(FPS),
            "-vcodec",
            "png",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-r",
            String(FPS),
            "-frames:v",
            String(TOTAL_FRAMES),
            "-movflags",
            "+faststart",
            partial,
          ],
          { stdio: ["pipe", "ignore", "inherit"] },
        );
        encoder.stdin.on("error", (e) => {
          encodeError = e;
        });
        finished = done(encoder).catch((e) => {
          encodeError = e;
        });
      }
      await new Promise((resolve, reject) =>
        encoder.stdin.write(Buffer.from(png, "base64"), (e) =>
          e ? reject(e) : resolve(),
        ),
      );
      const n = i + 1,
        bars = Math.floor((24 * n) / TOTAL_FRAMES),
        eta = Math.ceil(
          ((performance.now() - start) / 1000 / n) * (TOTAL_FRAMES - n),
        );
      process.stdout.write(
        "\r[" +
          "=".repeat(bars) +
          " ".repeat(24 - bars) +
          "] " +
          n +
          "/150  ETA " +
          eta +
          "s     ",
      );
    }
    encoder.stdin.end();
    await finished;
    if (encodeError) throw encodeError;
    await rename(partial, target);
    console.log("\nSaved " + target);
  } catch (e) {
    const failedBeforeShutdown = Boolean(encodeError);
    if (encoder) {
      encoder.stdin.destroy();
      encoder.kill();
      await finished;
    }
    await rm(partial, { force: true });
    if (failedBeforeShutdown) e.encodingFailed = true;
    throw e;
  } finally {
    await browser.close();
  }
}
async function run() {
  if (!Object.hasOwn(PRESETS, weather))
    throw Error("Choose one of " + Object.keys(PRESETS).join(", "));
  await mkdir(out, { recursive: true });
  await ensureBrowser();
  const server = await createServer({
    root,
    configFile: false,
    server: { host: "127.0.0.1", port: 0, open: false, hmr: false },
    logLevel: "error",
  });
  try {
    await server.listen();
    const url =
      "http://127.0.0.1:" +
      server.httpServer.address().port +
      "/?capture=1&weather=" +
      weather;
    console.log("The Keeper • " + weather + " • 1920×1080");
    if (!args.includes("--software")) {
      try {
        return await capture(url, false);
      } catch (e) {
        if (e.encodingFailed) throw e;
        console.warn(
          "\nHardware pass failed. Retrying in SwiftShader.",
          e.message,
        );
      }
    }
    await capture(url, true);
  } finally {
    await server.close();
  }
}
run().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
