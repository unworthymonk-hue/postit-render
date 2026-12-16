import * as THREE from 'three';
import { WorldState, TOTAL_FRAMES, FPS, lerp, smooth01 } from './worldState.js';
import { buildDiorama } from './sceneDiorama.js';
import { createSky } from './skyShader.js';
import { WeatherEngine, PRESETS } from './weatherEngine.js';
import { Keeper2D, buildStepEvents } from './characterRig2D.js';

// Post pass: ACES filmic tone map, gamma, seeded 35mm grain, and a dark edge vignette.
const POST_FRAG = `
uniform sampler2D tDiffuse;
uniform float uFrame;
varying vec2 vUv;
vec3 aces(vec3 x) { return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
  vec3 c = texture2D(tDiffuse, vUv).rgb;
  c = aces(c * 0.9);
  c = pow(c, vec3(1.0 / 2.2));
  float g = hash(gl_FragCoord.xy + vec2(uFrame * 17.0, uFrame * 31.0)) - 0.5;
  c += g * 0.035;
  vec2 v = vUv - 0.5;
  c *= 1.0 - dot(v, v) * 0.9;
  gl_FragColor = vec4(c, 1.0);
}`;

const params = new URLSearchParams(location.search);
const RENDER_ONLY = params.get('render') === '1';
const W = 1920, H = 1080;
if (RENDER_ONLY) document.body.classList.add('render');

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('stage').appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x505866, 0.035);

// 27 degrees vertical is about a 50mm lens on a 35mm (36x24) frame at 16:9.
const camera = new THREE.PerspectiveCamera(27, W / H, 0.1, 300);

const world = buildDiorama(scene);
const sky = createSky();
scene.add(sky.mesh);

WorldState.events = buildStepEvents(world.getTerrainHeight);
const keeper = new Keeper2D(scene, world);
const weather = new WeatherEngine(scene, world, sky);

// Scene renders to a float target, then the post pass writes to the canvas.
const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const postMat = new THREE.ShaderMaterial({
  uniforms: { tDiffuse: { value: rt.texture }, uFrame: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader: POST_FRAG,
  depthTest: false,
  depthWrite: false,
});
const postScene = new THREE.Scene();
postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));
const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

function applyCamera(f) {
  const p = f / (TOTAL_FRAMES - 1);
  // Slow dolly from left to right, sliding past the foreground fence posts
  camera.position.set(lerp(-5.2, 0.8, smooth01(p)), 1.5 + 0.015 * Math.sin(f * 0.07), lerp(6.5, 6.2, p));
  camera.lookAt(lerp(-0.2, 1.6, p), 1.05, 0);
  camera.fov = 27 + 1.5 * smooth01((f - 110) / 40); // subtle FOV creep as the Keeper stops
  camera.updateProjectionMatrix();
}

function setFrame(input) {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.round(input)));
  WorldState.frame = f;
  world.update(f);
  keeper.update(f);
  weather.update(f);
  postMat.uniforms.uFrame.value = f;
  applyCamera(f);
  renderer.setRenderTarget(rt);
  renderer.render(scene, camera);
  renderer.setRenderTarget(null);
  renderer.render(postScene, postCam);
}

// Preview UI (hidden in render mode)
const playBtn = document.getElementById('playBtn');
const scrub = document.getElementById('scrub');
const frameLabel = document.getElementById('frameLabel');
const weatherSelect = document.getElementById('weather');
let current = 0;
let playing = false;
let tick = 0;

function show(f) {
  current = f;
  setFrame(f);
  scrub.value = String(f);
  frameLabel.textContent = `${f} / ${TOTAL_FRAMES - 1}  (${(f / FPS).toFixed(2)}s)`;
}

playBtn.addEventListener('click', () => {
  playing = !playing;
  playBtn.textContent = playing ? 'Pause' : 'Play';
  if (playing && current >= TOTAL_FRAMES - 1) show(0);
});
scrub.addEventListener('input', () => {
  playing = false;
  playBtn.textContent = 'Play';
  show(Number(scrub.value));
});
weatherSelect.addEventListener('change', () => {
  weather.setPreset(weatherSelect.value);
  show(current);
});

// Playback advances one frame every second display refresh (about 30 fps on 60 Hz screens)
function loop() {
  if (playing) {
    tick++;
    if (tick % 2 === 0) {
      if (current >= TOTAL_FRAMES - 1) {
        playing = false;
        playBtn.textContent = 'Play';
      } else {
        show(current + 1);
      }
    }
  }
  requestAnimationFrame(loop);
}

// Initial weather from ?weather=NAME
const requested = (params.get('weather') || 'ASH_VEIL').toUpperCase();
const preset = PRESETS[requested] ? requested : 'ASH_VEIL';
weatherSelect.value = preset;
weather.setPreset(preset);

window.TOTAL_FRAMES = TOTAL_FRAMES;
window.FPS = FPS;
window.setFrame = setFrame;
window.setWeather = (name) => { weather.setPreset(name); weatherSelect.value = name; show(current); };

show(0);
window.READY = true;
if (!RENDER_ONLY) requestAnimationFrame(loop);
