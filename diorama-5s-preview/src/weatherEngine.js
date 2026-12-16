import * as THREE from 'three';
import { WorldState, FPS, mulberry32, windDisplacement } from './worldState.js';

// Weather presets. Each one sets sun, fog, sky, particles and the hearth light.
export const PRESETS = {
  CLEAR_SPRING: { sunColor: [1, 0.95, 0.84], sunI: 2.4, ash: 0, fog: 0.012, horizon: [0.62, 0.7, 0.76], zenith: [0.28, 0.42, 0.6], motes: 0, moteColor: [1, 1, 1], size: 0.04, fall: 0, sway: 0, breath: false, snow: false, hearthI: 0 },
  ASH_VEIL: { sunColor: [0.8, 0.85, 0.95], sunI: 1.7, ash: 0.85, fog: 0.035, horizon: [0.36, 0.37, 0.4], zenith: [0.14, 0.16, 0.21], motes: 900, moteColor: [0.62, 0.6, 0.58], size: 0.05, fall: 0.35, sway: 0.05, breath: false, snow: false, hearthI: 0 },
  FREEZING_DRIZZLE: { sunColor: [0.7, 0.76, 0.86], sunI: 1.2, ash: 0.3, fog: 0.03, horizon: [0.45, 0.48, 0.52], zenith: [0.2, 0.23, 0.28], motes: 1400, moteColor: [0.75, 0.82, 0.9], size: 0.025, fall: 3.2, sway: 0, breath: true, snow: false, hearthI: 0 },
  HEAVY_SNOW: { sunColor: [0.85, 0.89, 0.95], sunI: 1.3, ash: 0.2, fog: 0.05, horizon: [0.6, 0.63, 0.67], zenith: [0.36, 0.4, 0.46], motes: 1600, moteColor: [0.95, 0.96, 1], size: 0.07, fall: 0.9, sway: 0.12, breath: true, snow: true, hearthI: 0 },
  INTERIOR_HEARTH: { sunColor: [0.3, 0.25, 0.22], sunI: 0.2, ash: 0, fog: 0.06, horizon: [0.12, 0.09, 0.07], zenith: [0.05, 0.04, 0.04], motes: 260, moteColor: [1, 0.7, 0.4], size: 0.03, fall: 0.1, sway: 0.02, breath: false, snow: false, hearthI: 6 },
  SUN_RETURN: { sunColor: [1, 0.8, 0.5], sunI: 2.8, ash: 0.15, fog: 0.02, horizon: [0.9, 0.7, 0.5], zenith: [0.35, 0.42, 0.55], motes: 200, moteColor: [1, 0.9, 0.7], size: 0.04, fall: 0.2, sway: 0.02, breath: false, snow: false, hearthI: 0 },
};

const MAX_MOTES = 1600;
const MAX_PUFF = 2400;
const BOX = { x0: -12, x1: 12, y0: 0, y1: 7, z0: -9, z1: 6 };
const wrap = (v, a, b) => a + ((((v - a) % (b - a)) + (b - a)) % (b - a));

export class WeatherEngine {
  constructor(scene, world, sky) {
    this.scene = scene;
    this.world = world;
    this.sky = sky;
    this.count = 0;

    // Mote base positions (seeded once; positions are recomputed from the frame index)
    const rnd = mulberry32(536);
    this.base = new Float32Array(MAX_MOTES * 4);
    for (let i = 0; i < MAX_MOTES; i++) {
      this.base[i * 4] = BOX.x0 + rnd() * (BOX.x1 - BOX.x0);
      this.base[i * 4 + 1] = BOX.y0 + rnd() * (BOX.y1 - BOX.y0);
      this.base[i * 4 + 2] = BOX.z0 + rnd() * (BOX.z1 - BOX.z0);
      this.base[i * 4 + 3] = rnd();
    }
    this.motePos = new THREE.BufferAttribute(new Float32Array(MAX_MOTES * 3), 3);
    const mg = new THREE.BufferGeometry();
    mg.setAttribute('position', this.motePos);
    this.moteMat = new THREE.PointsMaterial({ size: 0.05, sizeAttenuation: true, transparent: true, opacity: 0.85, depthWrite: false });
    this.motes = new THREE.Points(mg, this.moteMat);
    this.motes.frustumCulled = false;
    scene.add(this.motes);

    // Footstep dust and breath puffs
    this.puffPos = new THREE.BufferAttribute(new Float32Array(MAX_PUFF * 3), 3);
    this.puffCol = new THREE.BufferAttribute(new Float32Array(MAX_PUFF * 3), 3);
    const pg = new THREE.BufferGeometry();
    pg.setAttribute('position', this.puffPos);
    pg.setAttribute('color', this.puffCol);
    this.puffMat = new THREE.PointsMaterial({ size: 0.09, sizeAttenuation: true, vertexColors: true, transparent: true, opacity: 0.9, depthWrite: false });
    this.puffs = new THREE.Points(pg, this.puffMat);
    this.puffs.frustumCulled = false;
    scene.add(this.puffs);

    // Fixed, seeded sub-particle directions per event, so scrubbing reproduces the same puffs
    this.eventSeeds = WorldState.events.map((_, i) => {
      const r = mulberry32(1000 + i * 7919);
      const out = [];
      for (let j = 0; j < 12; j++) out.push([r() - 0.5, 0.3 + r() * 0.7, r() - 0.5, 0.7 + r() * 0.6]);
      return out;
    });

    this.setPreset('ASH_VEIL');
  }

  setPreset(name) {
    const p = PRESETS[name];
    if (!p) throw new Error(`Unknown weather preset "${name}". Options: ${Object.keys(PRESETS).join(', ')}`);
    this.name = name;
    this.p = p;
    WorldState.weather = name;
    WorldState.sun.color = p.sunColor;
    WorldState.sun.intensity = p.sunI;
    WorldState.hearth.intensity = p.hearthI;

    const { sun, hemi, hearthLight } = this.world;
    sun.color.setRGB(p.sunColor[0], p.sunColor[1], p.sunColor[2]);
    sun.intensity = p.sunI;
    hemi.intensity = name === 'INTERIOR_HEARTH' ? 0.05 : 0.22;
    hearthLight.intensity = p.hearthI;

    this.scene.fog.density = p.fog;
    this.scene.fog.color.setRGB(p.horizon[0], p.horizon[1], p.horizon[2]);
    const u = this.sky.uniforms;
    u.uHorizon.value.setRGB(p.horizon[0], p.horizon[1], p.horizon[2]);
    u.uZenith.value.setRGB(p.zenith[0], p.zenith[1], p.zenith[2]);
    u.uSunColor.value.setRGB(p.sunColor[0], p.sunColor[1], p.sunColor[2]);
    u.uSunIntensity.value = p.sunI * 0.5;

    this.moteMat.color.setRGB(p.moteColor[0], p.moteColor[1], p.moteColor[2]);
    this.moteMat.size = p.size;
    this.count = p.motes;
    this.motes.geometry.setDrawRange(0, p.motes);
  }

  update(frame) {
    const t = frame / FPS;
    const disp = windDisplacement(frame);
    const dx = disp[0], dz = disp[2];
    const fall = this.p.fall, sway = this.p.sway;

    // Motes: position is a pure function of the frame (no accumulated state)
    const arr = this.motePos.array;
    for (let i = 0; i < this.count; i++) {
      const b = i * 4;
      const r = this.base[b + 3];
      arr[i * 3] = wrap(this.base[b] + dx * (0.5 + r), BOX.x0, BOX.x1) + sway * Math.sin(t * 1.3 + r * 6.28);
      arr[i * 3 + 1] = wrap(this.base[b + 1] - fall * t * (0.7 + 0.6 * r), BOX.y0, BOX.y1);
      arr[i * 3 + 2] = wrap(this.base[b + 2] + dz * (0.4 + r * 0.6), BOX.z0, BOX.z1);
    }
    this.motePos.needsUpdate = true;

    // Puffs: each active event contributes its seeded sub-particles at this age
    const pa = this.puffPos.array, ca = this.puffCol.array;
    const dispNow = disp[0];
    let n = 0;
    const events = WorldState.events;
    for (let e = 0; e < events.length && n < MAX_PUFF; e++) {
      const ev = events[e];
      const age = frame - ev.frame;
      const isBreath = ev.type === 'exhale';
      const life = isBreath ? 24 : 20;
      if (age < 0 || age >= life) continue;
      if (isBreath && !this.p.breath) continue;
      const a = age / life;
      const drift = dispNow - windDisplacement(ev.frame)[0];
      const col = isBreath ? [0.8, 0.84, 0.9] : this.p.snow ? [0.92, 0.94, 0.98] : [0.34, 0.26, 0.18];
      const fade = (1 - a) * (isBreath ? 0.5 : 0.9);
      const spread = isBreath ? 0.12 : 0.35;
      const seeds = this.eventSeeds[e];
      for (let j = 0; j < seeds.length && n < MAX_PUFF; j++) {
        const s = seeds[j];
        pa[n * 3] = ev.pos[0] + s[0] * spread * a + drift * s[3] * 0.6;
        pa[n * 3 + 1] = ev.pos[1] + s[1] * (isBreath ? 0.25 : 0.18) * a * s[3] + (isBreath ? 0.1 * a : 0.01);
        pa[n * 3 + 2] = ev.pos[2] + s[2] * spread * a;
        ca[n * 3] = col[0] * fade;
        ca[n * 3 + 1] = col[1] * fade;
        ca[n * 3 + 2] = col[2] * fade;
        n++;
      }
    }
    this.puffPos.needsUpdate = true;
    this.puffCol.needsUpdate = true;
    this.puffs.geometry.setDrawRange(0, n);

    // Sky follows the same wind
    const u = this.sky.uniforms;
    u.uTime.value = t;
    u.uDrift.value.set(dx * 0.02, dz * 0.02);
    u.uAsh.value = this.p.ash;
  }
}
