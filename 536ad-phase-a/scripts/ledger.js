import assert from "node:assert/strict";
import fs from "node:fs";
import { createHash } from "node:crypto";
import { bible } from "../src/presets.js";
import {
  timeline,
  WorldState,
  events,
  gait,
  lane,
  ground,
} from "../src/worldState.js";
import { pose } from "../src/acting.js";
import { compile, sheet } from "../src/edit.js";
import { stressCut } from "../src/stress.js";
import { loadRhubarb, visemeAtFrame } from "../src/faceEngine.js";
import base from "../tests/plants.json" with { type: "json" };
const hash = (x) =>
  createHash("sha256").update(JSON.stringify(x)).digest("hex");
const locks = JSON.parse(fs.readFileSync("tests/locks.json"));
assert.equal(
  hash(bible),
  locks.design,
  "Bible drift. Review the continuity change.",
);
assert.equal(
  hash(sheet),
  locks.edit,
  "Directing manifest changed. Timing edits belong in timing.json.",
);
assert.equal(timeline.shots.length, 96);
const w = new WorldState(),
  rows = [],
  ids = new Set();
let prev = null;
for (let q of timeline.shots) {
  const { scene, lock } = q;
  assert(!ids.has(q.id));
  ids.add(q.id);
  for (let k of [
    "source",
    "eyeline",
    "emotion",
    "action",
    "title",
    "transition",
  ])
    assert(q[k]?.length);
  assert(q.camera.reason && q.hold >= 14 && q.start % 2 === 0);
  assert.equal(q.layout, bible.layouts[lock.set]);
  assert.equal(q.scene, bible.scenes[lock.scene]);
  assert.equal(q.weatherPreset, scene.weather);
  assert(bible.wear[scene.wear] && bible.weather[q.weatherPreset]);
  const cast = [q.actor, q.partner].filter((r) => r !== "-");
  for (let role of cast) {
    let design = bible.characters[role];
    assert(
      design.scale > 0 &&
        design.feature &&
        /^#[0-9a-f]{6}$/i.test(design.cloak),
    );
  }
  for (let [key, entries] of Object.entries(lock.gear)) {
    assert(Object.hasOwn(bible.props, key));
    for (let entry of entries.split(">")) {
      const [owner, hand] = entry.split(":");
      assert(["right", "left", "both", "none", "belt", "cord"].includes(hand));
      assert(hand === "none" || Object.hasOwn(bible.characters, owner));
    }
  }
  const id = Number(q.id.slice(1));
  if (id === 85) assert.equal(lock.gear.key, "Keeper:right>Marcus:right");
  else if (id === 90) assert.equal(lock.gear.key, "Marcus:right>ground:none");
  else
    assert.equal(
      lock.gear.key.split(":")[0],
      id < 85 ? "Keeper" : id < 90 ? "Marcus" : "ground",
    );
  if (q.state === "carryBuckets" || q.state === "buckleKnees")
    assert.equal(lock.gear.buckets, q.actor + ":both");
  if (["swingSpade", "digGrave"].includes(q.state))
    assert.equal(lock.gear.spade, q.actor + ":both");
  if (prev) {
    assert.equal(q.start, prev.end);
    assert(lock.food <= prev.lock.food && lock.seed <= prev.lock.seed);
    if (q.scene.time === prev.scene.time) {
      const firstFrost =
        prev.weatherPreset === "FREEZING_DRIZZLE" &&
        q.weatherPreset === "HEAVY_SNOW";
      assert.equal(scene.wear, prev.scene.wear + (firstFrost ? 1 : 0));
    }
    if (scene.side !== prev.scene.side)
      assert.equal(q.weatherPreset, "SUN_RETURN");
    if (q.scene === prev.scene && q.set === prev.set)
      assert.equal(q.layout.seed, prev.layout.seed);
  }
  for (let f = q.start; f < q.end; f++) {
    const s = w.sample(f);
    assert.equal(s.sun.angle, scene.angle);
    assert(s.wind.x * scene.wind[0] >= 0 && s.wind.z * scene.wind[1] >= 0);
    assert.equal(s.weather, scene.weather);
    if (s.local >= 36 || ![20, 45, 92].includes(id))
      assert.equal(s.p.fog, bible.weather[scene.weather].fog);
    for (const secondary of [false, true]) {
      const p = pose(s, secondary);
      if (p) {
        assert.equal(p.scale, bible.characters[p.role].scale);
        assert.equal(p.dir, secondary ? -1 : 1);
      }
    }
  }
  rows.push({
    id: q.id,
    from: prev?.id,
    scene: lock.scene,
    gear: lock.gear,
    wear: bible.wear[scene.wear].name,
    set: q.set,
    food: lock.food,
    seed: lock.seed,
    angle: scene.angle,
    weather: scene.weather,
    pass: true,
  });
  prev = q;
}
const feet = events.filter((e) => e.type === "heel_strike");
assert.equal(feet.length, 131);
assert.equal(base.length, 131);
let maxError = 0;
const changed = compile(
  Object.fromEntries(
    sheet.beats.map((b) => [b.id, { duration: b.duration + 0.4 }]),
  ),
);
for (let [i, [title, offset, side, x, y, z]] of base.entries()) {
  let m = feet[i],
    q = timeline.shots.find((s) => s.title === title);
  assert.equal(m.shot, title);
  assert.equal(m.frame - q.start, offset);
  assert.equal(m.side, side);
  maxError = Math.max(maxError, Math.hypot(m.x - x, m.y - y, m.z - z));
  const alt = changed.shots.find((s) => s.id === q.id);
  const f = alt.start + offset;
  const foot = pose(
    { ...w.sample(q.start + offset), shot: alt, frame: f, poseFrame: f },
    false,
  ).feet[side === "near" ? 0 : 1];
  maxError = Math.max(
    maxError,
    Math.hypot(foot.x - x, foot.y - y, foot.z - z, foot.lift),
  );
}
assert(maxError < 1e-7);
assert.throws(() => compile({ S07: { duration: 1 } }));
const symbols = "ABCDEFGHX".split("");
loadRhubarb({
  mouthCues: symbols.map((value, i) => ({ start: i, end: i + 1, value })),
});
assert.deepEqual(
  symbols.map((_, i) => visemeAtFrame(i * 30)),
  symbols,
);
const st = stressCut(timeline);
assert.equal(st.end, 360);
for (let i = 0; i < 360; i++)
  assert.equal(w.sample(st.at(i)).shot.id, st.shots[Math.floor(i / 120)].id);
const summary = {
  shots: rows.length,
  frames: timeline.end,
  plants: feet.length,
  maxError,
  retimedFrames: changed.end,
  retimedPlants: base.length,
  visemes: symbols,
  locks,
};
fs.mkdirSync("qc", { recursive: true });
fs.writeFileSync("qc/ledger.json", JSON.stringify({ summary, rows }, null, 2));
console.log(summary);
