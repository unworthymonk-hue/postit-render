import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { mkdir, rename, rm } from "node:fs/promises";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { join, dirname } from "node:path";
import { performance } from "node:perf_hooks";
import { chromium } from "playwright";
import { createServer } from "vite";
import { range, exportMarkers } from "./range.js";
import { FPS } from "../src/worldState.js";

const require = createRequire(import.meta.url);
const root = fileURLToPath(new URL("../", import.meta.url)),
  out = join(root, "out");
const selection = range();
const target = join(
    out,
    selection.stress ? "stress_12s.mp4" : "final_render.mp4",
  ),
  partial = join(
    out,
    selection.stress ? "stress_12s.partial.mp4" : "final_render.partial.mp4",
  );

const { start: first, end, weather } = selection;
const count = end - first;
const audio = join(root, "public", "vo_master.wav");
const audioArgs =
  !selection.stress && existsSync(audio)
    ? [
        "-ss",
        String(first / FPS),
        "-i",
        audio,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-af",
        "apad",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
      ]
    : ["-an"];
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
    for (let i = first; i < end; i++) {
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
        if (index >= 55 && (max < 12 || max - min < 5))
          throw Error("Blank frame " + index);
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
            ...audioArgs,
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-r",
            String(FPS),
            "-t",
            String(count / FPS),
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
      const n = i - first + 1,
        bars = Math.floor((24 * n) / count),
        eta = Math.ceil(((performance.now() - start) / 1000 / n) * (count - n));
      process.stdout.write(
        "\r[" +
          "=".repeat(bars) +
          " ".repeat(24 - bars) +
          "] " +
          n +
          "/" +
          count +
          "  ETA " +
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
  exportMarkers(selection);
  if (!selection.stress && !existsSync(audio))
    console.warn("Missing public/vo_master.wav. Rendering silently.");
  await mkdir(out, { recursive: true });
  await ensureBrowser();
  const server = await createServer({
    root,

    server: { host: "127.0.0.1", port: 0, open: false, hmr: false },
    logLevel: "error",
  });
  try {
    await server.listen();
    const url =
      "http://127.0.0.1:" +
      server.httpServer.address().port +
      "/?capture=1&weather=" +
      weather +
      "&frame=" +
      first +
      (selection.stress ? "&stress" : "");
    console.log("The Keeper • " + weather + " • 1920×1080");
    if (!selection.software) {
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
