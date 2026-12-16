import sheet from "./timeline.json" with { type: "json" };
import timing from "./timing.json" with { type: "json" };
import { bible } from "./presets.js";
export { sheet };
export function compile(overrides = timing) {
  let head = 0;
  const shots = sheet.beats.map((b) => {
    const lock = bible.continuity[b.id],
      scene = bible.scenes[lock.scene];
    const start = head,
      base = Math.round(b.duration * sheet.fps),
      activity = base - Math.round(b.hold * sheet.fps);
    const duration = overrides[b.id]?.duration ?? b.duration;
    const frames = Math.round((duration * sheet.fps) / 2) * 2,
      hold = frames - activity;
    if (
      !Number.isInteger(frames) ||
      hold < 14 ||
      activity < (b.steps || 0) * (b.strideFrames || 0)
    )
      throw Error(
        "Retiming conflicts with protected action or landing at " + b.id,
      );
    head += frames;
    const absolute = (sec) => start + Math.round(sec * sheet.fps);
    const face = {
      ...b.face,
      stress: (overrides[b.id]?.stress ?? b.face.stress ?? []).map(absolute),
    };
    const impacts = b.impacts.map(absolute);
    if ([...impacts, ...face.stress].some((n) => n < start || n >= head))
      throw Error("Cue outside " + b.id);
    return {
      ...b,
      start,
      end: head,
      hold,
      activity,
      face,
      impacts,
      lock,
      scene,
      set: lock.set,
      layout: bible.layouts[lock.set],
      weatherPreset: scene.weather,
      camera: { ...b.camera, locked: b.camera.move === "lock" },
    };
  });
  const acts = sheet.acts.map((title, i) => {
    let list = shots.filter((q) => q.act === i + 1);
    return { id: i + 1, title, start: list[0].start, end: list.at(-1).end };
  });
  return { shots, acts, fps: sheet.fps, end: head };
}
export const timeline = compile();
