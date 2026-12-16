import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readdirSync } from "node:fs";
import { timeline, WorldState, events, FPS } from "../src/worldState.js";
import { pose, cloak } from "../src/acting.js";
import { range } from "./range.js";
import { loadRhubarb, visemeAtFrame } from "../src/faceEngine.js";
import { direct } from "../src/cameraDirector.js";
import { PerspectiveCamera, Vector3 } from "three";
for (const dir of ["src", "scripts"])
  for (const f of readdirSync(dir))
    if (f.endsWith(".js"))
      execFileSync(process.execPath, ["--check", dir + "/" + f]);
execFileSync(process.execPath, ["--check", "vite.config.js"]);
assert.equal(FPS, timeline.fps);
assert.equal(timeline.end, timeline.acts.at(-1).end);
let next = 0;
for (const q of timeline.shots) {
  assert.equal(q.start, next);
  assert(q.end > q.start + 1);
  let a = range(["--act", String(q.act)]);
  assert(q.start >= a.start && q.end <= a.end);
  if (q.steps)
    assert(
      q.start % 2 === 0 &&
        q.strideFrames % 2 === 0 &&
        q.steps * q.strideFrames < q.end - q.start,
    );
  next = q.end;
}
assert.equal(next, timeline.end);
assert.throws(() => range(["--start", "-1"]));
assert.equal(range(["--act=3"]).start, timeline.acts[2].start);
const world = new WorldState(),
  cam = new PerspectiveCamera();
let plants = 0;
for (let f = 0; f < next; f++) {
  const s = world.sample(f),
    a = pose(s),
    b = pose(s, true);
  const d = direct(cam, s, a, new Vector3());
  assert(d.focus > 0 && Number.isFinite(cam.fov));
  assert(s.sun.angle >= 60 && s.sun.angle <= 110);
  for (const p of [a, b])
    if (p) assert(Number.isFinite(p.mouth.y + p.eye + p.lean + p.mouth.x));
  if (s.shot.steps) {
    let k = Math.min(s.shot.steps, Math.floor(s.local / s.shot.strideFrames)),
      foot = a.feet[k % 2];
    let m = events.find(
      (e) =>
        e.type === "heel_strike" &&
        e.frame === s.shot.start + k * s.shot.strideFrames,
    );
    assert(
      Math.hypot(foot.x - m.x, foot.y - m.y, foot.z - m.z, foot.lift) < 1e-7,
      "Foot drift at " + f,
    );
    if (m.frame === f) plants++;
  }
}
assert.equal(plants, events.filter((e) => e.type === "heel_strike").length);
const first = cloak(world.sample(2202), 1);
cloak(world.sample(5999), 0);
assert.deepEqual(first, cloak(world.sample(2202), 1));
loadRhubarb({ mouthCues: [{ start: 1, end: 2, value: "D" }] });
assert.deepEqual([29, 30, 59, 60].map(visemeAtFrame), ["X", "D", "D", "X"]);
console.log(
  "Passed syntax, ranges, " +
    next +
    " timeline states, " +
    plants +
    " locked plants, cloth replay and mouth cue checks.",
);
