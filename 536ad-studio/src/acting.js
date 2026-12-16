import {
  lane,
  ground,
  gait,
  sizeOf,
  sin,
  cos,
  abs,
  PI,
  YAW,
  smooth,
  mix,
} from "./worldState.js";
import { expression } from "./faceEngine.js";
export const PX = 460;
export function resolveView(cameraYaw, heading) {
  const delta = Math.acos(cos(cameraYaw - heading));
  return delta < 0.32
    ? "front"
    : delta < 1.12
      ? "threeQuarter"
      : delta < 2.06
        ? "profile"
        : "back";
}
export function pose(s, second = false, cameraYaw = 0) {
  const q = s.shot,
    role = second ? q.partner : q.actor;
  if (
    role === "-" ||
    (q.camera.coverage === "insert" && q.motif !== "necklace")
  )
    return null;
  const pair = q.partner !== "-",
    ots = q.camera.coverage === "shoulder",
    walk = q.steps && !second;
  const act = second
    ? q.motif === "hands"
      ? "lookUp"
      : q.motif === "pass"
        ? "handOverKey"
        : "idleBreathe"
    : q.state;
  const view = second
    ? ots
      ? "back"
      : "threeQuarter"
    : q.angle === "auto"
      ? resolveView(cameraYaw, q.heading || 0)
      : q.angle;
  const dir = second ? -1 : 1,
    scale = sizeOf(role),
    frame = s.poseFrame,
    t = frame / 30,
    u = (frame - q.start) / (q.end - q.start);
  const stride = walk ? gait(q, frame) : null;
  const restX =
    q.motif === "hands"
      ? second
        ? 0.263
        : -0.318
      : pair
        ? second
          ? ots
            ? 0.76
            : 0.54
          : ots
            ? -0.24
            : -0.54
        : 0;
  const root = stride
    ? lane(stride.root)
    : {
        x: second && q.steps ? 1.07 : restX,
        z: second ? (ots ? 1.12 : q.steps ? -1.04 : 0.035) : 0,
      };
  const y = ground(q, root.x, root.z),
    yaw = walk
      ? YAW
      : Math.sign(cameraYaw) *
        Math.min(0.82, Math.max(0, Math.abs(cameraYaw) - 0.22));
  const active = q.motif === "hold" ? 0 : 1,
    breath = sin(3 * t + role.length) * active,
    shiver = act === "shiver" ? sin(t * 32) * 0.014 : 0;
  const kneel = act === "kneel" || act === "digGrave",
    collapse =
      act === "buckleKnees"
        ? smooth(0.21, 0.52, u) - 0.71 * smooth(0.66, 1, u)
        : 0;
  const low = kneel ? 0.398 : 0.39 * collapse;
  let feet = [0, 1].map((k) => {
    let side = k ? 1 : -1,
      foot = stride?.feet[k],
      dx = foot
        ? (foot.s - stride.root) / scale
        : kneel
          ? k
            ? 0.224
            : -0.32
          : side * 0.13;
    let x = root.x + dx * cos(yaw) * scale,
      z = root.z - dx * sin(yaw) * scale;
    const lift = (foot?.lift || 0) * scale;
    return { x, z, y: ground(q, x, z), lift, dx: dx * dir * PX };
  });
  // The stance leg is nearly extended at passing position. The other knee folds toward travel.
  let hips = 0.94 + 0.005 * breath - low;
  if (walk) hips = 0.905 + 0.032 * stride.travel;
  let swing = stride?.swing || 0;
  const e = expression(s, role);
  let impact = q.impacts.reduce(
    (n, f) =>
      Math.max(n, smooth(-13, 0, frame - f) * (1 - smooth(1, 19, frame - f))),
    0,
  );
  let dig = act === "digGrave" ? 0.5 + 0.5 * cos(t * 3.7) : 0;
  let lean =
    0.025 +
    0.025 * swing +
    shiver +
    0.41 * collapse +
    dig * 0.37 +
    0.25 * impact +
    (kneel ? 0.13 : 0);
  let pitch =
    0.016 * breath +
    e.stress * 0.077 +
    (act === "lookUp" ? -0.48 * smooth(0, 0.64, u) : 0) +
    (role === "Gaius" ? 0.12 : 0) +
    0.22 * collapse;
  if (view === "front") lean *= 0.32;
  let headX = view === "profile" ? 21 : view === "threeQuarter" ? 8 : 0,
    headY = -255 + 5 * Math.abs(swing);
  let MX = view === "profile" ? 40 : view === "threeQuarter" ? 16 : 0;
  function local(x, y) {
    return [cos(lean) * x - sin(lean) * y, sin(lean) * x + cos(lean) * y];
  }
  function position(xp, yp) {
    return {
      x: root.x + (xp * scale * dir * cos(yaw)) / PX,
      z: root.z - (xp * scale * dir * sin(yaw)) / PX,
      y: y + (hips - yp / PX) * scale,
    };
  }
  let mouth = position(
    ...local(
      headX + MX * cos(pitch) + 20 * sin(pitch),
      headY + MX * sin(pitch) - 20 * cos(pitch),
    ),
  );
  let eye =
    position(...local(headX + 55 * sin(pitch), headY - 55 * cos(pitch))).y - y;
  return {
    ...root,
    y,
    yaw,
    dir,
    scale,
    feet,
    view,
    role,
    act,
    hips,
    swing,
    breath,
    shiver,
    lean,
    pitch,
    headX,
    headY,
    eye,
    mouth,
    e,
    dig,
    impact,
    collapse,
    kneel,
    position,
    local,
  };
}
// A short deterministic history makes seeking equivalent to sequential playback.
export function cloak(state, offset) {
  let chain = Array.from({ length: 8 }, (_, i) => [
      -48 - 16 * i,
      -199 + i * 50,
    ]),
    last = chain.map((v) => v.slice());
  for (let f = state.frame - 32; f <= state.frame; f++) {
    let wind = state.world.windVector(f);
    for (let i = 1; i < chain.length; i++) {
      let [x, y] = chain[i],
        dx = x - last[i][0],
        dy = y - last[i][1];
      last[i] = [x, y];
      chain[i] = [
        x +
          dx * 0.87 +
          wind.x * 3.1 -
          offset +
          0.42 * sin(i * 0.8 - f * 0.19) -
          0.75,
        y + dy * 0.86 + 4.9 + wind.z,
      ];
    }
    for (let rep = 0; rep < 4; rep++)
      for (let i = 1; i < chain.length; i++) {
        let a = chain[i - 1],
          b = chain[i],
          x = b[0] - a[0],
          y = b[1] - a[1],
          d = 1 - 51 / (Math.hypot(x, y) || 1);
        b[0] -= x * d * (i === 1 ? 1 : 0.5);
        b[1] -= y * d * (i === 1 ? 1 : 0.5);
        if (i > 1) {
          a[0] += x * d * 0.5;
          a[1] += y * d * 0.5;
        }
      }
  }
  return chain;
}
// The same wrist targets drive both the sleeve IK and the detached iron key.
export function passTarget(s, p) {
  const phase = (s.poseFrame - s.shot.start) / (s.shot.end - s.shot.start);
  const reach =
    p.dir === 1 ? smooth(0.04, 0.45, phase) : smooth(0.16, 0.45, phase);
  const release =
    p.dir === 1 ? smooth(0.52, 0.9, phase) : 0.54 * smooth(0.6, 1, phase);
  return [89 + 143 * (reach - release), 8 - 77 * (reach - release)];
}
