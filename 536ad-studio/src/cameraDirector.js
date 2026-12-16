import * as T from "three";
import {
  smooth,
  mix,
  PI,
  cos,
  sin,
  exp,
  mulberry32,
  ground,
  sizeOf,
} from "./worldState.js";
let r = mulberry32(903),
  gradients = Array.from({ length: 512 }, () => r() * 2 - 1);
function noise(x) {
  let i = Math.floor(x),
    u = x - i;
  return mix(
    gradients[i & 511] * u,
    gradients[(i + 1) & 511] * (u - 1),
    u ** 3 * (u * (6 * u - 15) + 10),
  );
}
const v = (...x) => new T.Vector3(...x);
function curve(points, u) {
  return new T.CatmullRomCurve3(points.map((p) => v(...p))).getPoint(u);
}
export function direct(camera, s, lead, prop) {
  let { shot: q, t, u, local } = s,
    c = q.camera,
    k = c.coverage,
    move = c.locked ? 0 : smooth(0, 1, u),
    d = c.pull ? 1 - move : move;
  let x = lead?.x || 0,
    z = lead?.z || 0,
    y = lead?.y || 0,
    h = sizeOf(q.actor),
    eye = y + (lead?.eye || 1.63);
  let aim = v(x, eye - 0.045 * h, z),
    span = 0.55 * h,
    rise = 0.04,
    focusOffset = 0,
    arc = c.arc;
  if (k === "wide") {
    aim.set(x * 0.55, y + 0.93, z * 0.48);
    span = 3.45;
    rise = 0.72 - 0.55 * d;
    if (q.motif === "sky") aim.y += 0.92 * d;
    if (q.motif === "survivors") {
      span = 4.7;
      rise = 1.2 + 4.6 * d;
      aim.z = -2.65 * d;
    }
  } else if (k === "twoShot") {
    aim.set(
      q.partner !== "-" ? 0 : x,
      y + 0.94 * (q.partner !== "-" ? Math.max(h, sizeOf(q.partner)) : h),
      z,
    );
    span = 2.39;
    rise = 0.29;
    if (q.state === "kneel" || q.state === "digGrave") {
      aim.y = 0.94;
      span = 2.38;
    }
  } else if (k === "shoulder") {
    span = 1.02 * h;
    aim.x += 0.185;
    aim.y -= 0.125;
    arc = 0.08;
  } else if (k === "tilt") {
    span = 1.97;
    aim.y = y + 0.085 + 2.1 * smooth(0.18, 0.91, u);
    rise = 1.14 - 2.04 * move;
  } else if (k === "insert") {
    aim.copy(prop);
    span = [
      "key",
      "lock",
      "necklace",
      "salt",
      "return",
      "ergot",
      "drop",
    ].includes(q.motif)
      ? 0.38
      : 0.81;
    rise = ["key", "drop", "spill", "water", "wheat", "frost"].includes(q.motif)
      ? 0.78
      : 0.087;
  }
  if (q.motif === "drop") aim.y += (1 - smooth(0.08, 0.7, u)) * 0.94;
  if (q.motif === "pass") aim.y = 1.08;
  if (q.motif === "salt" && q.set === "shutter" && k === "insert") rise = 0.48;
  if (k === "tilt") aim.y += 0.93 * smooth(0.72, 1, u);
  if (q.motif === "shadow") {
    const up = smooth(0.43, 0.98, u);
    aim.set(1.24 * (1 - up), 0.07 + 2.39 * up, 0.44 * (1 - up));
    span = 2.49;
    rise = 2.48 - 3.21 * up;
  }
  if (q.motif === "water" && k === "insert") {
    aim.z = -1.28;
    rise = 2.09;
  }
  if (["latch", "bolt", "knocks"].includes(q.motif) && k === "insert")
    span = 0.56;
  if (c.path) {
    aim = curve(c.path.target, move);
  }
  let mm = c.mm * mix(1, c.zoom, move),
    range = (span * c.mm) / 20.25;
  const offset = curve(
    [
      [-arc * range * 0.53, rise, range * 1.11],
      [arc * range * 0.04, rise + 0.052, range * 1.02],
      [arc * range * 0.58, rise - 0.04, range * 0.91],
    ],
    d,
  );
  if (k === "shoulder") offset.x += 0.73;
  if (c.wipe) offset.x -= 1.23 * (1 - smooth(0, 0.34, u));
  let pos = c.path ? curve(c.path.eye, move) : aim.clone().add(offset);
  if (!c.locked) {
    let shake = q.impacts.reduce((a, b) => {
      let f = s.frame - b;
      return a + (f >= 0 ? 0.043 * exp(-f * 0.16) * sin(f * 1.64 + 0.8) : 0);
    }, 0);
    pos.x += noise(t * 1.22) * 0.021 + shake;
    pos.y += noise(11 + t * 0.7) * 0.023 + shake * 0.5;
    aim.y += 0.011 * noise(t * 1.38 + 77) - 0.43 * shake;
  }
  camera.fov = (360 / PI) * Math.atan(10.125 / mm);
  camera.position.copy(pos);
  camera.lookAt(aim);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  let depth = pos.distanceTo(aim);
  if (c.rack)
    focusOffset = mix(
      k === "shoulder" ? -1.09 : -0.44,
      0,
      smooth(0.12, 0.55, u),
    );
  let heading = Math.atan2(aim.x - pos.x, pos.z - aim.z),
    az = heading + ((q.motif === "shadow" ? -1 : 1) * (s.sun.angle * PI)) / 180;
  s.sun.direction = [sin(az), 0.46, -cos(az)];
  return {
    mm,
    focus: Math.max(0.16, depth + focusOffset),
    aperture: k === "wide" ? 3 : k === "tilt" ? 4 : 10,
    aim,
  };
}
