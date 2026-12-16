import { parseArgs } from "node:util";
import { writeFileSync, mkdirSync } from "node:fs";
import { timeline, events, FPS } from "../src/worldState.js";
import { PRESETS } from "../src/presets.js";
export function range(args = process.argv.slice(2)) {
  const str = { type: "string" };
  const { values: v } = parseArgs({
    args,
    options: {
      start: str,
      end: str,
      act: str,
      weather: str,
      software: { type: "boolean" },
    },
  });
  let act =
    v.act === undefined
      ? { start: 0, end: timeline.end }
      : timeline.acts.find((a) => a.id === Number(v.act));
  if (!act) throw Error("Select act 1 through 6");
  let start = Number(v.start ?? act.start),
    end = Number(v.end ?? act.end);
  if (
    !Number.isInteger(start) ||
    !Number.isInteger(end) ||
    start < act.start ||
    end > act.end ||
    end <= start
  )
    throw RangeError(
      "Use absolute start and exclusive end within " +
        act.start +
        ".." +
        act.end,
    );
  const weather = (v.weather ?? "AUTO").toUpperCase();
  if (weather !== "AUTO" && !Object.hasOwn(PRESETS, weather))
    throw Error("Unknown weather " + weather);
  return { start, end, weather, software: v.software };
}
export function exportMarkers({ start, end }) {
  let directory = new URL("../out/", import.meta.url);
  mkdirSync(directory, { recursive: true });
  let markers = events
    .filter((e) => e.frame >= start && e.frame < end)
    .map((e) => ({
      ...e,
      clipFrame: e.frame - start,
      clipSeconds: (e.frame - start) / FPS,
    }));
  writeFileSync(
    new URL("foley_markers.json", directory),
    JSON.stringify({ fps: FPS, start, end, markers }, null, 2) + "\n",
  );
  console.log(markers.length + " Foley markers written");
}
