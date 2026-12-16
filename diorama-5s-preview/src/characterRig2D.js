import * as THREE from 'three';
import { WorldState, TOTAL_FRAMES, mulberry32, windVector, clamp, lerp, smooth01 } from './worldState.js';

const CW = 1024;            // offscreen canvas size (px)
const PPM = 400;            // pixels per metre
const GROUND = 940;         // canvas row of the ground line
const INK = '#0b0908';
const L1 = 0.45, L2 = 0.45; // thigh and shin (m)
const STRIDE = 0.3;
const STEP_PERIOD = 26;     // frames per gait cycle (about 0.87 s)
const SKIN = '#c49b78';
const TUNIC = '#b9a88a';
const SLEEVE = '#a8967a';
const CLOAK = '#7a3b2a';

// Rig-space shapes in metres: x forward, y up from the ground, origin at the ground under the keeper.
const TORSO = [[-0.13, -0.1], [0.14, -0.08], [0.16, 0.22], [0.12, 0.46], [0.06, 0.55], [-0.05, 0.55], [-0.13, 0.46], [-0.15, 0.2]];
const BELT = [[-0.14, -0.03], [0.15, -0.02], [0.15, 0.03], [-0.14, 0.04]];
const HAIR = [[-0.11, 0.01], [-0.1, 0.085], [-0.04, 0.125], [0.04, 0.105], [0.075, 0.07], [0.02, 0.078], [-0.03, 0.05], [-0.075, 0.02]];
const EYE = [[0.03, 0.03], [0.08, 0.036], [0.085, 0.0], [0.035, -0.012]];
const BEARD = [[-0.1, 0.0], [-0.07, -0.07], [-0.03, -0.115], [0.02, -0.12], [0.07, -0.095], [0.1, -0.05], [0.085, -0.06], [0.05, -0.085], [0.0, -0.085], [-0.04, -0.05], [-0.075, -0.03]];
const BROW = [[0.0, 0.06], [0.07, 0.05], [0.1, 0.035]];
const NOSE = [[0.09, 0.025], [0.105, -0.03], [0.08, -0.035]];
const MOUTH = [[0.04, -0.075], [0.085, -0.07]];

// Keeper's path: walk toward the granary, decelerating to a stop at frame 110.
export function keeperPath(f) {
  const p = clamp(f / 110, 0, 1);
  return { x: -0.9 + 3.3 * (2 * p - p * p), z: lerp(0.25, -0.3, p) };
}
export function walkWeight(f) { return clamp((108 - f) / 22, 0, 1); }
export function gaitPhase(f) { return (f * 2 * Math.PI) / STEP_PERIOD; }
function footRelX(f, off) {
  const w = walkWeight(f);
  return STRIDE * w * Math.sin(gaitPhase(f) + off) + (1 - w) * (off === 0 ? 0.09 : -0.09);
}
function footLift(f, off) {
  return 0.09 * walkWeight(f) * Math.max(0, Math.cos(gaitPhase(f) + off));
}

const toPx = (p) => [CW / 2 + p[0] * PPM, GROUND - p[1] * PPM];

function traceShape(c, px) {
  c.beginPath();
  px.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
  c.closePath();
}

function limbQuad(a, b, w1, w2) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const len = Math.hypot(dx, dy) || 1e-6;
  const nx = -dy / len, ny = dx / len;
  return [
    [a[0] + nx * w1, a[1] + ny * w1],
    [b[0] + nx * w2, b[1] + ny * w2],
    [b[0] - nx * w2, b[1] - ny * w2],
    [a[0] - nx * w1, a[1] - ny * w1],
  ];
}

function circlePts(c, r, n = 18) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    out.push([c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r]);
  }
  return out;
}

const footPoly = (a) => [[a[0] - 0.05, a[1] + 0.03], [a[0] + 0.17, a[1] + 0.02], [a[0] + 0.19, a[1] - 0.03], [a[0] - 0.04, a[1] - 0.05]];

// Two-bone IK: hip to ankle, knee bending forward.
function solveLeg(hip, ankle) {
  const dx = ankle[0] - hip[0], dy = ankle[1] - hip[1];
  const d = clamp(Math.hypot(dx, dy), 0.05, L1 + L2 - 0.004);
  const base = Math.atan2(dx, -dy);
  const a1 = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const th = base + a1;
  const knee = [hip[0] + L1 * Math.sin(th), hip[1] - L1 * Math.cos(th)];
  const foot = [hip[0] + d * Math.sin(base), hip[1] - d * Math.cos(base)];
  return { knee, ankle: foot };
}

// Pure function of the frame: joints, cloak chain and mouth position.
export function computePose(f, terrain) {
  const kp = keeperPath(f);
  const w = walkWeight(f);
  const ph = gaitPhase(f);
  const groundY = terrain(kp.x, kp.z);

  const hip = [0, 0.9 - 0.025 * w * Math.abs(Math.sin(ph))];
  const lean = 0.05 + 0.18 * (1 - w) + 0.02 * w * Math.sin(2 * ph); // heavy shoulders when stopped
  const up = [Math.sin(lean), Math.cos(lean)];
  const fwd = [Math.cos(lean), -Math.sin(lean)];
  const chin = smooth01((f - 112) / 26) * 0.35;
  const facing = [Math.cos(chin), Math.sin(chin)];
  const headUp = [-Math.sin(chin), Math.cos(chin)];

  // Legs: feet follow the terrain under each foot; lift during swing
  const legs = [0, Math.PI].map((off) => {
    const fx = footRelX(f, off);
    const fy = terrain(kp.x + fx, kp.z) - groundY + footLift(f, off) + 0.07;
    return solveLeg(hip, [fx, fy]);
  });

  const shoulder = [hip[0] + 0.5 * up[0], hip[1] + 0.5 * up[1]];
  const arms = [0, Math.PI].map((off) => {
    const ua = 0.12 - 0.42 * w * Math.sin(ph + off);
    const fa = ua + 0.22;
    const elbow = [shoulder[0] + 0.28 * Math.sin(ua), shoulder[1] - 0.28 * Math.cos(ua)];
    const hand = [elbow[0] + 0.25 * Math.sin(fa), elbow[1] - 0.25 * Math.cos(fa)];
    return { shoulder, elbow, hand };
  });

  const neckBase = [hip[0] + 0.56 * up[0], hip[1] + 0.56 * up[1]];
  const headC = [neckBase[0] + 0.12 * headUp[0], neckBase[1] + 0.12 * headUp[1]];

  // Multi-segment cloak: each segment lags the one above, driven by the shared wind
  const wind = windVector(f)[0];
  let cur = [hip[0] - 0.12 * fwd[0] + 0.5 * up[0], hip[1] - 0.12 * fwd[1] + 0.5 * up[1]];
  const pts = [cur];
  const angs = [];
  for (let i = 0; i < 4; i++) {
    const a = -0.22 + (wind - 0.8) * 0.13 * (i + 1) + 0.03 * Math.sin(f * 0.17 + i * 1.3);
    angs.push(a);
    cur = [cur[0] + 0.22 * Math.sin(a), cur[1] - 0.22 * Math.cos(a)];
    pts.push(cur);
  }
  const left = pts.map((p, i) => {
    const a = angs[Math.min(i, angs.length - 1)], hw = 0.05 + 0.025 * i;
    return [p[0] + hw * Math.cos(a), p[1] + hw * Math.sin(a)];
  });
  const right = pts.map((p, i) => {
    const a = angs[Math.min(i, angs.length - 1)], hw = 0.05 + 0.025 * i;
    return [p[0] - hw * Math.cos(a), p[1] - hw * Math.sin(a)];
  }).reverse();
  const cloak = left.concat(right);

  const mouthRig = [headC[0] + 0.09 * facing[0] - 0.02 * headUp[0], headC[1] + 0.09 * facing[1] - 0.02 * headUp[1]];
  const mouthWorld = [kp.x + mouthRig[0], groundY + mouthRig[1], kp.z + 0.03];

  return { kp, groundY, hip, up, fwd, facing, headUp, headC, neckBase, legs, arms, cloak, mouthWorld };
}

// Foot-plant (heel strike) and exhale events, precomputed so scrubbing is repeatable.
export function buildStepEvents(terrain) {
  const events = [];
  for (let f = 1; f < TOTAL_FRAMES; f++) {
    for (const off of [0, Math.PI]) {
      const prev = Math.cos(gaitPhase(f - 1) + off);
      const cur = Math.cos(gaitPhase(f) + off);
      if (prev > 0 && cur <= 0 && walkWeight(f) > 0.5) {
        const kp = keeperPath(f);
        const x = kp.x + footRelX(f, off);
        events.push({ type: 'footstep', frame: f, pos: [x, terrain(x, kp.z), kp.z] });
      }
    }
    if (f > 110 && (f - 110) % 12 === 0) {
      events.push({ type: 'exhale', frame: f, pos: computePose(f, terrain).mouthWorld });
    }
  }
  return events;
}

export class Keeper2D {
  constructor(scene, world) {
    this.getTerrainHeight = world.getTerrainHeight;

    // 2D puppet on an offscreen canvas, shown on an alpha-tested billboard
    this.canvas = document.createElement('canvas');
    this.canvas.width = this.canvas.height = CW;
    this.ctx = this.canvas.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.canvas);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.plane = new THREE.Mesh(
      new THREE.PlaneGeometry(CW / PPM, CW / PPM),
      new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide })
    );
    this.plane.position.y = (GROUND - CW / 2) / PPM; // canvas centre height above ground
    this.group = new THREE.Group();
    this.group.add(this.plane);
    scene.add(this.group);

    // Long ground shadow: the same silhouette sheared along the sun direction
    this.shadowCanvas = document.createElement('canvas');
    this.shadowCanvas.width = this.shadowCanvas.height = 512;
    this.sctx = this.shadowCanvas.getContext('2d');
    this.shadowTex = new THREE.CanvasTexture(this.shadowCanvas);
    this.shadowTex.colorSpace = THREE.SRGBColorSpace;
    this.shadowGeo = new THREE.PlaneGeometry(CW / PPM, CW / PPM, 1, 1);
    this.shadow = new THREE.Mesh(
      this.shadowGeo,
      new THREE.MeshBasicMaterial({ map: this.shadowTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })
    );
    this.shadow.frustumCulled = false;
    scene.add(this.shadow);
    const s = WorldState.sun.dir;
    this.kx = -s[0] / s[1];
    this.kz = -s[2] / s[1];

    // Seeded paper grain (identical every frame)
    const pc = document.createElement('canvas');
    pc.width = pc.height = 256;
    const pctx = pc.getContext('2d');
    const img = pctx.createImageData(256, 256);
    const rnd = mulberry32(77);
    for (let i = 0; i < 256 * 256; i++) img.data[i * 4 + 3] = (rnd() * 0.22 * 255) | 0;
    pctx.putImageData(img, 0, 0);
    this.grain = this.ctx.createPattern(pc, 'repeat');

    this.L = [0, 1];
    this.rim = '#e6c58f';
  }

  update(f) {
    const pose = computePose(f, this.getTerrainHeight);
    this.group.position.set(pose.kp.x, pose.groundY, pose.kp.z);
    this.drawFigure(pose);
    this.tex.needsUpdate = true;
    this.updateShadow(pose);
  }

  // Unit vector (canvas space) toward the dominant light: the 3D sun, plus the hearth when it is lit.
  lightVector(pose) {
    const s = WorldState.sun.dir;
    let lx = s[0], ly = -s[1];
    const h = WorldState.hearth;
    if (h.intensity > 0) {
      const dx = h.pos[0] - pose.kp.x;
      const dy = h.pos[1] - (pose.groundY + 0.9);
      const dd = Math.hypot(dx, dy) || 1;
      const w = Math.min(1.2, h.intensity / 4) / (1 + dd);
      lx += (dx / dd) * w;
      ly += (-dy / dd) * w;
    }
    const n = Math.hypot(lx, ly) || 1;
    return [lx / n, ly / n];
  }

  rimColor() {
    const s = WorldState.sun.color;
    const k = Math.min(1, WorldState.hearth.intensity / 4);
    const r = Math.min(255, (s[0] * (1 - k) + k) * 255);
    const g = Math.min(255, (s[1] * (1 - k) + 0.6 * k) * 255);
    const b = Math.min(255, (s[2] * (1 - k) + 0.25 * k) * 255);
    return `rgb(${r | 0},${g | 0},${b | 0})`;
  }

  // Crosshatch: dense on the side away from the light, clear on the lit side.
  hatch(px, amount) {
    const c = this.ctx;
    const L = this.L;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const [x, y] of px) {
      x0 = Math.min(x0, x); y0 = Math.min(y0, y);
      x1 = Math.max(x1, x); y1 = Math.max(y1, y);
    }
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    const R = Math.max(x1 - x0, y1 - y0) / 2;
    const g = c.createLinearGradient(cx + L[0] * R, cy + L[1] * R, cx - L[0] * R, cy - L[1] * R);
    g.addColorStop(0, 'rgba(11,9,8,0)');
    g.addColorStop(0.45, `rgba(11,9,8,${(0.06 * amount).toFixed(3)})`);
    g.addColorStop(1, `rgba(11,9,8,${Math.min(1, 0.85 * amount).toFixed(3)})`);
    c.save();
    traceShape(c, px);
    c.clip();
    c.strokeStyle = g;
    c.lineWidth = 2;
    const hgt = y1 - y0 + 2;
    c.beginPath();
    for (let x = x0 - hgt; x < x1 + 2; x += 8) { c.moveTo(x, y0); c.lineTo(x + hgt, y1); }
    if (amount > 0.5) {
      for (let x = x0; x < x1 + hgt; x += 8) { c.moveTo(x, y0); c.lineTo(x - hgt, y1); }
    }
    c.stroke();
    c.restore();
  }

  // Draws one ink-outlined part. A lit-colour sliver shows on the light-facing edge.
  part(pts, fill, { hatch = 0.6, lw = 7 } = {}) {
    const c = this.ctx;
    const px = pts.map(toPx);
    const L = this.L;
    traceShape(c, px.map((p) => [p[0] + L[0] * 6, p[1] + L[1] * 6]));
    c.fillStyle = this.rim;
    c.fill();
    traceShape(c, px);
    c.fillStyle = fill;
    c.fill();
    if (hatch > 0) this.hatch(px, hatch);
    traceShape(c, px);
    c.strokeStyle = INK;
    c.lineWidth = lw;
    c.stroke();
  }

  stroke(pts, lw, color = INK) {
    const c = this.ctx;
    c.beginPath();
    pts.map(toPx).forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
    c.strokeStyle = color;
    c.lineWidth = lw;
    c.stroke();
  }

  limbs(hip, leg, fill) {
    this.part(limbQuad(hip, leg.knee, 0.085, 0.07), fill, { hatch: 0.6 });
    this.part(limbQuad(leg.knee, leg.ankle, 0.065, 0.045), fill, { hatch: 0.6 });
    this.part(footPoly(leg.ankle), '#1f1a15', { hatch: 0.2, lw: 6 });
  }

  arm(a, fill) {
    this.part(limbQuad(a.shoulder, a.elbow, 0.05, 0.04), fill, { hatch: 0.5 });
    this.part(limbQuad(a.elbow, a.hand, 0.04, 0.03), fill, { hatch: 0.5 });
    const h = a.hand;
    this.part([[h[0] - 0.03, h[1] - 0.03], [h[0] + 0.03, h[1] - 0.03], [h[0] + 0.03, h[1] + 0.03], [h[0] - 0.03, h[1] + 0.03]], SKIN, { hatch: 0.3, lw: 5 });
  }

  drawFigure(pose) {
    const c = this.ctx;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, CW, CW);
    this.L = this.lightVector(pose);
    this.rim = this.rimColor();
    const { hip, up, fwd, headC, facing, headUp, neckBase, legs, arms, cloak } = pose;
    const T = (u, v) => [hip[0] + fwd[0] * u + up[0] * v, hip[1] + fwd[1] * u + up[1] * v];
    const H = (u, v) => [headC[0] + facing[0] * u + headUp[0] * v, headC[1] + facing[1] * u + headUp[1] * v];
    const mapH = (arr) => arr.map(([u, v]) => H(u, v));

    // Far limbs first (darker, behind the body)
    this.limbs(hip, legs[1], '#3a2f24');
    this.arm(arms[1], '#7d6f58');

    // Cloak, tunic, belt
    this.part(cloak, CLOAK, { hatch: 0.7 });
    this.part(TORSO.map(([u, v]) => T(u, v)), TUNIC, { hatch: 0.55 });
    this.part(BELT.map(([u, v]) => T(u, v)), '#2a1f17', { hatch: 0.2, lw: 5 });

    // Near limbs
    this.limbs(hip, legs[0], '#4a3d2e');
    this.arm(arms[0], SLEEVE);

    // Iron key on a leather cord
    this.stroke([T(0.05, 0.56), T(0.1, 0.36), T(0.13, 0.3)], 4, '#4a2f1d');
    const keyPts = [[0.012, 0.025], [-0.012, 0.025], [-0.012, -0.025], [0.012, -0.025]].map(([du, dv]) => T(0.13 + du, 0.22 + dv));
    this.part(keyPts, '#6b6b70', { hatch: 0.3, lw: 4 });

    // Neck and head
    this.part(limbQuad(neckBase, headC, 0.05, 0.045), SKIN, { hatch: 0.4, lw: 6 });
    this.part(circlePts(headC, 0.11), SKIN, { hatch: 0.5 });
    this.part(mapH(HAIR), '#2a221a', { hatch: 0.6, lw: 5 });
    this.part(mapH(BEARD), '#2d261e', { hatch: 0.5, lw: 5 });
    this.part(mapH(EYE), '#1b1511', { hatch: 0, lw: 3 });
    this.stroke(mapH(BROW), 6);
    this.stroke(mapH(NOSE), 4);
    this.stroke(mapH(MOUTH), 4);

    // Paper grain over the figure only
    c.save();
    c.globalCompositeOperation = 'source-atop';
    c.fillStyle = this.grain;
    c.fillRect(0, 0, CW, CW);
    c.restore();
  }

  // Ground shadow: sheared silhouette. Height h projects to a ground offset of (kx*h, kz*h).
  updateShadow(pose) {
    const sc = this.sctx;
    sc.clearRect(0, 0, 512, 512);
    sc.drawImage(this.canvas, 0, 0, 512, 512);
    sc.globalCompositeOperation = 'source-in';
    sc.fillStyle = 'rgba(12,9,7,0.55)';
    sc.fillRect(0, 0, 512, 512);
    sc.globalCompositeOperation = 'source-over';
    this.shadowTex.needsUpdate = true;

    const pos = this.shadowGeo.attributes.position;
    const uv = this.shadowGeo.attributes.uv;
    for (let i = 0; i < pos.count; i++) {
      const u = uv.getX(i), v = uv.getY(i);
      const h = Math.max(0, (GROUND - (1 - v) * CW) / PPM);
      const wx = pose.kp.x + (u - 0.5) * (CW / PPM) + this.kx * h;
      const wz = pose.kp.z + this.kz * h;
      pos.setXYZ(i, wx, this.getTerrainHeight(wx, wz) + 0.012, wz);
    }
    pos.needsUpdate = true;
  }
}
