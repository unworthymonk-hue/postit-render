import * as THREE from 'three';
import { fbm, valueNoise } from './worldState.js';

// Palettes: dark RGB, light RGB, base roughness, noise seed, pattern mode.
const PALETTES = {
  mud: { a: [50, 38, 27], b: [120, 96, 68], rough: 0.95, seed: 11, mode: 'noise' },
  stone: { a: [80, 78, 74], b: [160, 154, 144], rough: 0.88, seed: 23, mode: 'block' },
  wood: { a: [42, 28, 18], b: [116, 80, 50], rough: 0.75, seed: 37, mode: 'grain' },
  thatch: { a: [100, 82, 44], b: [190, 160, 98], rough: 0.96, seed: 41, mode: 'noise' },
};

const to255 = (v) => (v < 0 ? 0 : v > 255 ? 255 : v | 0);

function makeCanvas(size) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  return c;
}

// Generates albedo, bump and roughness maps entirely in code (no image files).
export function makePBRSet(kind, size = 512, repeat = [1, 1]) {
  const pal = PALETTES[kind];
  const cA = makeCanvas(size), cB = makeCanvas(size), cR = makeCanvas(size);
  const ctxA = cA.getContext('2d'), ctxB = cB.getContext('2d'), ctxR = cR.getContext('2d');
  const dA = ctxA.createImageData(size, size);
  const dB = ctxB.createImageData(size, size);
  const dR = ctxR.createImageData(size, size);

  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = x / size, v = y / size;
      let t;
      if (pal.mode === 'grain') {
        t = 0.5 + 0.5 * Math.sin((v * 60 + fbm(u * 3, v * 3, pal.seed, 3) * 8) * Math.PI);
      } else if (pal.mode === 'block') {
        const row = Math.floor(y / 64);
        const xo = x + (row % 2 ? 64 : 0);
        const grout = xo % 128 < 3 || y % 64 < 3;
        t = 0.55 * fbm(u * 6, v * 6, pal.seed, 4) + 0.45 * valueNoise(x * 0.3, y * 0.3, pal.seed + 5);
        if (grout) t *= 0.35;
      } else {
        t = 0.85 * fbm(u * 6, v * 6, pal.seed, 5) + 0.15 * valueNoise(x * 0.7, y * 0.7, pal.seed + 3);
      }
      t = Math.min(1, Math.max(0, t));
      const fine = valueNoise(x * 0.5, y * 0.5, pal.seed + 9);
      const n = (fine - 0.5) * 18;
      const i = (y * size + x) * 4;
      dA.data[i] = to255(pal.a[0] + (pal.b[0] - pal.a[0]) * t + n);
      dA.data[i + 1] = to255(pal.a[1] + (pal.b[1] - pal.a[1]) * t + n);
      dA.data[i + 2] = to255(pal.a[2] + (pal.b[2] - pal.a[2]) * t + n);
      dA.data[i + 3] = 255;
      const bump = to255(t * 255);
      dB.data[i] = bump; dB.data[i + 1] = bump; dB.data[i + 2] = bump; dB.data[i + 3] = 255;
      const rough = to255((pal.rough + (fine - 0.5) * 0.25) * 255);
      dR.data[i] = rough; dR.data[i + 1] = rough; dR.data[i + 2] = rough; dR.data[i + 3] = 255;
    }
  }
  ctxA.putImageData(dA, 0, 0);
  ctxB.putImageData(dB, 0, 0);
  ctxR.putImageData(dR, 0, 0);

  const map = new THREE.CanvasTexture(cA);
  map.colorSpace = THREE.SRGBColorSpace;
  const bumpMap = new THREE.CanvasTexture(cB);
  const roughnessMap = new THREE.CanvasTexture(cR);
  for (const tex of [map, bumpMap, roughnessMap]) {
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeat[0], repeat[1]);
  }
  return { map, bumpMap, roughnessMap };
}
