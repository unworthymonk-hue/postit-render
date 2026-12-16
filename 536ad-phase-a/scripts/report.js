import fs from "node:fs";
import { timeline } from "../src/worldState.js";
import { bible } from "../src/presets.js";
const read = (k) => JSON.parse(fs.readFileSync("qc/" + k + ".json"));
const g = read("geometry"),
  l = read("ledger"),
  web = read("webgl"),
  stress = read("stress");
const rows = timeline.shots.map((q, i) => {
  const mask = read("frames/" + q.id),
    geom = g[i],
    lock = l.rows[i];
  if (
    mask.frame !== Math.floor((q.start + q.end) / 2) ||
    mask.id !== q.id ||
    geom.id !== q.id ||
    lock.id !== q.id
  )
    throw Error("Stale result " + q.id);
  return {
    id: q.id,
    title: q.title,
    source: q.source,
    start: q.start,
    end: q.end,
    emotion: q.emotion,
    action: q.action,
    eyeline: q.eyeline,
    blocking: q.lock.blocking,
    shot: q.camera.coverage,
    lens: q.camera.mm,
    motivation: q.camera.reason,
    transition: q.transition,
    scene: q.lock.scene,
    geometry: geom,
    contrast: mask,
    continuity: lock,
  };
});
const min = (k) => Math.min(...g.map((v) => v[k]).filter((x) => x !== null));
const max = (k) => Math.max(...g.map((v) => v[k]));
const tests = rows.flatMap((r) => r.contrast.results),
  st = stress.output.flatMap((row) => row.results);
const status = [
  [
    "Camera restraint",
    timeline.shots.every((q) => q.camera.reason) &&
      timeline.shots.filter((q) => q.camera.locked).length > 48,
    timeline.shots.filter((q) => q.camera.locked).length +
      " locked, " +
      timeline.shots.filter((q) => !q.camera.locked).length +
      " motivated moves",
  ],
  [
    "Cut discipline",
    timeline.shots.slice(1).filter((q) => q.transition === "cut").length >= 76,
    "Hard cuts " +
      timeline.shots.slice(1).filter((q) => q.transition === "cut").length +
      " of 95. Doors move within the shot.",
  ],
  [
    "1  Lateral angles",
    max("angle") < 15 && max("axis") < 15,
    "Cutouts " +
      max("angle").toFixed(3) +
      "° • camera " +
      max("axis").toFixed(3) +
      "° peak",
  ],
  [
    "2  Near-plane clearance",
    min("clearance") >= 0.08,
    "Minimum " + min("clearance").toFixed(3) + " m beyond near plane",
  ],
  [
    "3  Camera landing",
    max("settle") < 1e-10 && min("hold") >= 14,
    "Maximum per-frame matrix, lens or focus change " +
      max("settle") +
      " • shortest landing " +
      min("hold") +
      " frames",
  ],
  [
    "4  Framing",
    min("margin") >= 0.012 && g.every((e) => !e.issues.length),
    "Smallest composition margin " +
      (min("margin") * 100).toFixed(2) +
      "% • minimum headroom " +
      (min("headroom") * 100).toFixed(2) +
      "%",
  ],
  [
    "5  Local value separation",
    tests.every((r) => r.pass) && st.every((r) => r.pass),
    tests.length +
      " midpoint readings • minimum ΔY′ " +
      Math.min(...tests.map((r) => r.delta)).toFixed(2) +
      " / 255 • " +
      st.length +
      " additional stress readings",
  ],
  [
    "6  Continuity ledger",
    l.rows.length === 96 && l.rows.every((r) => r.pass),
    "Wardrobe, scale, owner, hand, reserves, set, light, wind, weather and timing locks checked",
  ],
  [
    "Baseline and retiming",
    l.summary.plants === 131 &&
      l.summary.retimedPlants === 131 &&
      l.summary.maxError < 1e-7,
    l.summary.frames +
      " states • 131 contacts • max coordinate error " +
      l.summary.maxError.toExponential(2) +
      " m • 9 visemes",
  ],
  [
    "WebGL and stress",
    web.shots === 96 &&
      !web.errors.length &&
      web.presets.length === 6 &&
      stress.replay &&
      !stress.errors.length,
    web.shots +
      " shot samples • " +
      web.presets.length +
      " weather selections • " +
      web.errors.length +
      " errors • repeated snow frame compared byte for byte",
  ],
  [
    "Install and build",
    fs.readFileSync("qc/regression.txt", "utf8").includes("built in"),
    "Clean install, syntax, imports and Vite build. See regression.txt",
  ],
];
const report = { phase: "A", status, ledger: l.summary, web, stress, rows };
fs.writeFileSync("qc/report.json", JSON.stringify(report, null, 2));
const csvRow = (fields) =>
  fields.map((s) => '"' + String(s).replaceAll('"', '""') + '"').join(",");
const csv = [
  csvRow([
    "ID",
    "Beat",
    "In",
    "Out exclusive",
    "Hold",
    "Card degrees",
    "Camera degrees",
    "Clearance m",
    "End change",
    "Margin fraction",
    "Headroom fraction",
    "Focal samples and delta",
    "Line anchor",
    "Emotion",
    "Action",
    "Eyeline",
    "Screen direction",
    "Coverage",
    "Lens",
    "Reason",
    "Edit",
    "Set",
    "Time / weather",
    "Key angle",
    "Wind x,z",
    "Fog",
    "Wear",
    "Gear",
  ]),
];
for (const r of rows) {
  let m = r.geometry,
    d = r.continuity,
    b = bible.scenes[r.scene];
  csv.push(
    csvRow([
      r.id,
      r.title,
      r.start,
      r.end,
      m.hold,
      m.angle,
      m.axis,
      m.clearance,
      m.settle,
      m.margin,
      m.headroom ?? "detail",
      r.contrast.results.map((t) => t.label + " " + t.delta).join(" / "),
      r.source,
      r.emotion,
      r.action,
      r.eyeline,
      r.blocking,
      r.shot,
      r.lens,
      r.motivation,
      r.transition,
      d.set,
      r.scene,
      d.angle,
      b.wind,
      bible.weather[b.weather].fog,
      d.wear,
      JSON.stringify(d.gear),
    ]),
  );
}
fs.writeFileSync("qc/shots.csv", "\ufeff" + csv.join("\r\n"));
const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>536 AD · Phase A review</title>
<style>body{margin:4% auto;padding:0 5%;max-width:1080px;background:#161a1d;color:#e5e2d9;font:16px/1.6 system-ui}h1,h2{font:normal 36px Georgia;color:#ead2ab}h2{font-size:24px;margin-top:42px}b,a{color:#dab580}img{width:100%;display:block;margin-top:20px}td{padding:10px 12px;border-bottom:1px solid #404649}table{border-collapse:collapse;width:100%}em{font-style:normal;color:#a3d2b9}strong{color:#ffa882}summary{cursor:pointer;padding:12px 0;color:#dab580}</style>
<b>536 AD &nbsp; / &nbsp; THE KEEPER &nbsp; / &nbsp; PHASE A</b><h1>Camera and continuity review</h1>
<p>Six acts · 96 shots · provisional 30 fps edit. <a href="shots.csv">Shot ledger</a> &nbsp; <a href="report.json">Measurements</a> &nbsp; <a href="regression.txt">Regression log</a></p>
<table>${status.map(([label, ok, result]) => "<tr><td>" + label + "</td><td>" + (ok ? "<em>PASS</em>" : "<strong>REVIEW</strong>") + "</td><td>" + result + "</td></tr>").join("")}<tr><td>Phase B</td><td><b>Pending</b></td><td>Voiceover, pause boundaries and final mouth cues</td></tr></table>
<h2>How to read these results</h2><p>Geometry covers every timeline state. The check projects the cutout planes and rig envelopes, measures the camera clearance from timber and set barriers, and compares camera transforms, lens and focus through each landing. Detail shots test the focal object, central specimen or aperture. Tilts test the ground at entry and the sun at landing. Foreground shoulders and intentional crops are framing elements. These checks cannot detect every distracting overlap.</p>
<p>At 480 × 270 the depth-tested subject matte selects pixels inside the silhouette. Each valid neighbor six pixels away outside the matte contributes an absolute Rec. 709 display-luma difference. Our review floor is 20 of 255, with at least 30 visible pixels and 32 pairs. This measures local contrast including texture. It does not prove story clarity. Geometry and ledger results cover the timeline. WebGL and luma are sampled. The ledger checks the declared locks. A viewer still needs to judge gestures and expressions.</p>
<h2>12 seconds · mute review</h2><p>Check the three store details, the direction of Marcus’s gaze and the opening doorway. The camera stays still. Play the excerpt locally with <code>npm run stress</code>. Human approval is open.</p>
<img src="stress-color.png"><img src="stress-gray.png">
<h2>Full sequence · midpoint strips</h2><p>Start with the lowest local contrast scores. Check whether the action reads in grayscale before looking at color.</p><ol>${rows.map(r=>({id:r.id,title:r.title,delta:Math.min(...r.contrast.results.map(t=>t.delta))})).sort((a,b)=>a.delta-b.delta).slice(0,3).map(r=>'<li>'+r.id+' · '+r.title+' · '+r.delta.toFixed(2)+'</li>').join('')}</ol>${Array.from({ length: 6 }, (_, i) => "<details><summary>Shots " + (i * 16 + 1) + " – " + (i * 16 + 16) + '</summary><img loading="lazy" src="sheet-' + (i + 1) + '-color.png"><img loading="lazy" src="sheet-' + (i + 1) + '-gray.png"></details>').join("")}`;
fs.writeFileSync("qc/index.html", html);
for (let line of status) console.log(...line);
if (status.some((v) => !v[1])) process.exitCode = 1;
