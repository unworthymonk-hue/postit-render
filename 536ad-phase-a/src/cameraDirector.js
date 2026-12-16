import * as T from "three";
import {
  smooth,
  mix,
  PI,
  cos,
  sin,
  ground,
  sizeOf,
  lane,
  gait,
} from "./worldState.js";
import { pose } from "./acting.js";
const v = (...a) => new T.Vector3(...a);
// Anchor blocking to the set, never to the live head bob. The last segment is constant.
export function direct(camera, s, lead, prop = v()) {
  const q = s.shot,
    c = q.camera,
    k = c.coverage,
    h = sizeOf(q.actor),
    m = c.move;
  const u = c.locked ? 0 : smooth(0, q.activity - 1, s.local),
    group = q.partner !== "-";
  let x = lead?.x || 0,
    z = lead?.z || 0,
    y = lead?.y || 0;
  let aim = v(group ? 0 : x, 0.95 * Math.max(h, sizeOf(q.partner)), z),
    span = 2.37,
    rise = 0.23,
    offset = 0,
    mm = c.mm;
  if (k === "wide") {
    span = 3.48;
    rise = 0.62;
    if (q.motif === "sky") {
      aim.y = 1.56;
      rise = 0.1;
    }
    if (q.motif === "survivors") {
      span = 4.74;
      rise = 1.6 + 4.3 * u;
      aim.z = -2.9 * u;
    }
  } else if (k === "face" || k === "shoulder") {
    span = (k === "face" ? 0.632 : 1.11) * h;
    aim.set(
      x + (k === "face" ? 0.042 : 0.177) * h,
      y + (k === "face" ? 1.53 : 1.41) * h,
      z,
    );
    if (q.id === "S48") aim.y -= 0.021;
    rise = 0.035;
    if (k === "shoulder") offset = 0.21;
  } else if (k === "insert") {
    aim.copy(prop);
    span =
      {
        stores: 1.28,
        necklace: 0.43,
        lock: 0.42,
        key: 0.45,
        salt: 0.42,
        return: 0.51,
        bolt: 0.79,
        latch: 0.54,
        knocks: 0.69,
        open: 1.76,
        drop: 0.6,
        bread: 0.47,
        ergot: 0.49,
        spill: 0.84,
        seed: 1.53,
        last: 1.45,
      }[q.motif] ?? 0.86;
    rise = [
      "drop",
      "key",
      "water",
      "ergot",
      "spill",
      "salt",
      "return",
      "bread",
      "stores",
    ].includes(q.motif)
      ? span * 1.63
      : 0.08;
    if (q.motif === "drop") aim.y += 0.89 * (1 - smooth(0.06, 0.82, u));
    if (q.motif === "open") aim.set(0, 1.13, 0);
  } else if (k === "tilt") {
    const shadow = q.motif === "shadow",
      up = smooth(shadow ? 0.36 : 0.14, 1, u);
    aim.set(
      shadow ? 1.13 * (1 - up) : 0,
      mix(0.11, 2.42, up),
      shadow ? 0.4 * (1 - up) : 0,
    );
    span = shadow ? 2.55 : 1.5;
    rise = mix(shadow ? 2.39 : 1.04, -0.58, up);
  } else if (q.motif === "blanket") {
    aim.set(0, 0.51, 0);
    span = 1.8;
    rise = 0.92;
  } else if (q.motif === "watch") {
    aim.set(0, 1.34, -1.66);
    span = 1.17;
  } else if (q.set === "shutter") {
    aim.set(0, 1, 0);
    span = 1.18;
  } else if (q.state === "kneel" && !group) {
    aim.y = 0.71;
    span = 1.79;
  }
  if (m === "follow") {
    const a = lane(gait(q, q.start).root),
      b = lane(gait(q, q.end - 1).root);
    x = mix(a.x, b.x, u);
    z = mix(a.z, b.z, u);
    span = group ? 3.32 : k === "wide" ? 3.14 : 2.55;
    aim.set(group ? 0.42 * x + 0.51 : x, 0.92, z);
    offset = x - aim.x + span * 0.32;
  }
  if (m === "widen") span *= 0.9 + 0.22 * u;
  if (m === "tighten") span *= 1.12 - 0.15 * u;
  let pos = aim.clone().add(v(offset, rise, (span * mm) / 20.25));
  camera.fov = (360 / PI) * Math.atan(10.125 / mm);
  camera.position.copy(pos);
  camera.lookAt(aim);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  let az = ((q.scene.side === "left" ? -1 : 1) * s.sun.angle * PI) / 180;
  s.sun.direction = [sin(az), 0.46, -cos(az)];
  const yaw = Math.atan2(offset, pos.z - aim.z);
  const focus =
    pos.distanceTo(aim) -
    (c.rack && !c.locked
      ? 0.48 * (1 - smooth(0.08, 0.48, s.local / q.activity))
      : 0);
  return {
    mm,
    focus,
    aim,
    yaw,
    aperture: k === "wide" ? 3 : k === "tilt" ? 4 : 8,
  };
}
// Turn each cutout about its own foot line, rather than a common aim point.
export function cast(s, cam, second = false) {
  let a = pose(s, second);
  if (!a) return null;
  const yaw = Math.atan2(cam.position.x - a.x, cam.position.z - a.z);
  return pose(s, second, yaw);
}
