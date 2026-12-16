import { measure } from "./measure.js";
import { stressCut } from "./stress.js";
import { timeline } from "./worldState.js";
import { loadRhubarb, hasCues } from "./faceEngine.js";
import * as T from "three";
import { WorldState, FPS, TOTAL_FRAMES } from "./worldState.js";
import { PRESETS } from "./weatherEngine.js";
import { createDiorama } from "./sceneDiorama.js";

const $ = (id) => document.getElementById(id);
const status = $("status"),
  stage = $("stage"),
  weather = $("weather"),
  play = $("play"),
  seek = $("seek");
const params = new URLSearchParams(location.search),
  capture = params.has("capture");
document.documentElement.classList.toggle("capture", capture);
const stress = params.has("stress") ? stressCut(timeline) : null;
const length = stress?.end ?? TOTAL_FRAMES;
seek.max = length - 1;
Object.assign(window, { FPS, TOTAL_FRAMES: length, ready: false });
async function init() {
  const audio = new Audio();
  const hasAudio = !stress && import.meta.env.VITE_VO === "yes";
  if (hasAudio) {
    audio.preload = "auto";
    audio.src = "/vo_master.wav";
  }
  if (import.meta.env.VITE_LIPS === "yes")
    loadRhubarb(await (await fetch("/rhubarb.json")).json());
  weather.add(new Option("Follow timeline", "AUTO"));
  const shots = $("shots");
  for (let q of stress?.shots ?? timeline.shots)
    shots.add(
      new Option(
        "Act " +
          q.act +
          " · " +
          Math.floor(q.start / 1800) +
          ":" +
          String(Math.floor((q.start / 30) % 60)).padStart(2, "0") +
          "   " +
          q.title,
        q.start,
      ),
    );
  for (let key of Object.keys(PRESETS))
    weather.add(
      new Option(
        key
          .toLowerCase()
          .replaceAll("_", " ")
          .replace(/\b\w/g, (c) => c.toUpperCase()),
        key,
      ),
    );
  const selected = params.get("weather") || "AUTO";
  if (selected !== "AUTO" && !Object.hasOwn(PRESETS, selected))
    throw Error("Unknown weather preset " + selected);
  weather.value = selected;
  const world = new WorldState();
  world.override = selected;
  const renderer = new T.WebGLRenderer({
    canvas: stage,
    antialias: false,
    powerPreference: "high-performance",
    preserveDrawingBuffer: capture,
  });
  const w = params.has("qa") ? 480 : capture ? 1920 : stress ? 960 : 1280;
  renderer.setSize(w, (w * 9) / 16, false);
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.debug.onShaderError = (gl, program, v, f) => {
    throw Error(
      [
        gl.getProgramInfoLog(program),
        gl.getShaderInfoLog(v),
        gl.getShaderInfoLog(f),
      ].join("\n"),
    );
  };
  const draw = createDiorama(renderer),
    gl = renderer.getContext();
  let timer = null,
    current = 0;
  function pause() {
    audio.pause();
    clearInterval(timer);
    timer = null;
    play.textContent = "Play";
  }
  function setFrame(i) {
    if (!Number.isInteger(i) || i < 0 || i >= length)
      throw RangeError("Expected a frame from 0 to " + (length - 1));
    current = i;
    let state = world.sample(stress ? stress.at(i) : i);
    let info = draw(state, world);
    if (params.has("qa"))
      window.measure = () => measure(renderer, info, state.shot);
    if (capture) {
      gl.finish();
      const err = gl.getError();
      if (err !== gl.NO_ERROR || gl.isContextLost())
        throw Error("WebGL error " + err + " at frame " + i);
    }
    seek.value = i;
    $("count").textContent = String(i).padStart(5, "0") + " / " + (length - 1);
    shots.value = stress
      ? stress.shots[Math.floor(i / 120)].start
      : state.shot.start;
    status.textContent =
      state.shot.camera.coverage +
      "   ·   " +
      info.mm.toFixed(1) +
      " mm   ·   focus " +
      info.focus.toFixed(2) +
      " m   ·   " +
      state.weather +
      "   ·   " +
      (hasAudio ? "WAV" : "Silent") +
      "   ·   " +
      (hasCues() ? "Rhubarb" : "Demo lips") +
      "   ·   " +
      state.sun.angle.toFixed(1) +
      "° side light   ·   " +
      (i / FPS).toFixed(2) +
      " s";
    return i;
  }
  window.setFrame = setFrame;
  weather.onchange = () => {
    world.override = weather.value;
    setFrame(current);
  };
  seek.oninput = () => {
    pause();
    setFrame(Number(seek.value));
  };
  shots.onchange = () => {
    pause();
    setFrame(+shots.value);
  };
  play.onclick = async () => {
    if (timer !== null) return pause();
    if (current === length - 1) setFrame(0);
    if (
      hasAudio &&
      (!Number.isFinite(audio.duration) || current / FPS < audio.duration)
    ) {
      audio.currentTime = current / FPS;
      await audio.play();
    }
    play.textContent = "Pause";
    timer = setInterval(() => {
      let next =
        hasAudio && !audio.paused
          ? Math.floor(audio.currentTime * FPS)
          : current + 1;
      if (next !== current) setFrame(Math.min(next, length - 1));
      if (current === length - 1) pause();
    }, 1000 / FPS);
  };
  stage.addEventListener("webglcontextlost", () => {
    pause();
    status.textContent = "WebGL context lost. Reload the page.";
  });
  setFrame(
    Number(
      params.get("frame") ||
        (capture || stress ? 0 : timeline.shots[9].start + 90),
    ),
  );
  window.ready = true;
}
try {
  await init();
} catch (e) {
  window.startupError = String(e);
  status.textContent = "Could not start • " + e.message;
  throw e;
}
