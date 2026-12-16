import fs from "node:fs";
import { compile, sheet } from "../src/edit.js";
// Editorial marks refer to the master WAV. Mouth cues alone do not identify cuts.
const input = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const ids = sheet.beats.map((q) => q.id);
if (input.length !== ids.length)
  throw Error("Supply one endSeconds per shot, in order");
let previous = 0,
  overrides = {};
for (const [i, mark] of input.entries()) {
  const head = 2 * Math.round((mark.endSeconds * sheet.fps) / 2);
  if (mark.id !== ids[i] || head <= previous || !Number.isFinite(head))
    throw Error("Invalid boundary for " + ids[i]);
  overrides[mark.id] = {
    duration: (head - previous) / sheet.fps,
    stress: mark.stress,
  };
  previous = head;
}
const next = compile(overrides);
fs.writeFileSync("src/timing.json", JSON.stringify(overrides, null, 2) + "\n");
console.log("Compiled", next.end, "frames. Restart Vite, then rerun QA.");
