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
Object.assign(window, { FPS, TOTAL_FRAMES, ready: false });
function init() {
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
  const selected = params.get("weather") || "ASH_VEIL";
  if (!Object.hasOwn(PRESETS, selected))
    throw Error("Unknown weather preset " + selected);
  weather.value = selected;
  const world = new WorldState(PRESETS[selected]);
  const renderer = new T.WebGLRenderer({
    canvas: stage,
    antialias: true,
    powerPreference: "high-performance",
    preserveDrawingBuffer: capture,
  });
  renderer.setSize(1920, 1080, false);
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
    clearInterval(timer);
    timer = null;
    play.textContent = "Play";
  }
  function setFrame(i) {
    if (!Number.isInteger(i) || i < 0 || i >= TOTAL_FRAMES)
      throw RangeError("Expected a frame from 0 to 149");
    current = i;
    let state = world.sample(i);
    draw(state, world);
    if (capture) {
      gl.finish();
      const err = gl.getError();
      if (err !== gl.NO_ERROR || gl.isContextLost())
        throw Error("WebGL error " + err + " at frame " + i);
    }
    seek.value = i;
    $("count").textContent = String(i).padStart(3, "0") + " / 149";
    status.textContent =
      "35 mm   ·   30 fps   ·   " +
      state.sun.angle.toFixed(1) +
      "° side light   ·   " +
      (i / FPS).toFixed(2) +
      " s";
    return i;
  }
  window.setFrame = setFrame;
  weather.onchange = () => {
    world.preset = PRESETS[weather.value];
    setFrame(current);
  };
  seek.oninput = () => {
    pause();
    setFrame(Number(seek.value));
  };
  play.onclick = () => {
    if (timer !== null) return pause();
    if (current === 149) setFrame(0);
    play.textContent = "Pause";
    timer = setInterval(() => {
      setFrame(current + 1);
      if (current === 149) pause();
    }, 1000 / FPS);
  };
  stage.addEventListener("webglcontextlost", () => {
    pause();
    status.textContent = "WebGL context lost. Reload the page.";
  });
  setFrame(0);
  window.ready = true;
}
try {
  init();
} catch (e) {
  window.startupError = String(e);
  status.textContent = "Could not start • " + e.message;
  throw e;
}
