import * as THREE from 'three';
import { WorldState } from './worldState.js';

const VERT = `
varying vec3 vDir;
void main() {
  vDir = position;
  vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  gl_Position = p.xyww; // pin the dome to the far plane
}`;

const FRAG = `
uniform vec3 uSunDir;
uniform vec3 uHorizon;
uniform vec3 uZenith;
uniform vec3 uSunColor;
uniform float uSunIntensity;
uniform float uAsh;
uniform float uTime;
uniform vec2 uDrift;
varying vec3 vDir;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash(i);
  float b = hash(i + vec2(1.0, 0.0));
  float c = hash(i + vec2(0.0, 1.0));
  float d = hash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
  float s = 0.0;
  float a = 0.5;
  for (int i = 0; i < 5; i++) {
    s += a * noise(p);
    p *= 2.02;
    a *= 0.5;
  }
  return s;
}

void main() {
  vec3 d = normalize(vDir);
  float up = clamp(d.y, 0.0, 1.0);
  vec3 col = mix(uHorizon, uZenith, pow(up, 0.6));

  // Drifting ash veil: scrolls with the same wind as the particles.
  vec2 q = d.xz / max(d.y + 0.15, 0.05) * 1.6 + uDrift + vec2(uTime * 0.02, 0.0);
  float veil = fbm(q);
  float ashMask = smoothstep(0.35, 0.8, veil) * uAsh * (1.0 - 0.5 * up);
  col = mix(col, col * 0.7 + vec3(0.12), ashMask);

  // Off-axis dimming sun disc with a soft glow.
  float sd = max(dot(d, normalize(uSunDir)), 0.0);
  col += uSunColor * uSunIntensity * (pow(sd, 900.0) * 3.0 + pow(sd, 24.0) * 0.18);
  gl_FragColor = vec4(col, 1.0);
}`;

export function createSky() {
  const uniforms = {
    uSunDir: { value: new THREE.Vector3(...WorldState.sun.dir) },
    uHorizon: { value: new THREE.Color(0.36, 0.37, 0.4) },
    uZenith: { value: new THREE.Color(0.14, 0.16, 0.21) },
    uSunColor: { value: new THREE.Color(0.8, 0.85, 0.95) },
    uSunIntensity: { value: 0.85 },
    uAsh: { value: 0.85 },
    uTime: { value: 0 },
    uDrift: { value: new THREE.Vector2() },
  };
  const material = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: VERT,
    fragmentShader: FRAG,
    side: THREE.BackSide,
    depthWrite: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(180, 48, 24), material);
  mesh.renderOrder = -10;
  mesh.frustumCulled = false;
  return { mesh, uniforms };
}
