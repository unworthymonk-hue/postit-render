import { bible } from "./presets.js";
import { sin, exp, PI, smooth, FPS } from "./worldState.js";
let cues = [];
export function loadRhubarb(json) {
  if (!Array.isArray(json.mouthCues)) throw Error("Expected Rhubarb mouthCues");
  cues = json.mouthCues
    .map(({ start, end, value }) => {
      if (
        !Number.isFinite(start) ||
        !Number.isFinite(end) ||
        end <= start ||
        !/^[A-HX]$/.test(value)
      )
        throw Error("Invalid Rhubarb mouth cue");
      return { start, end, value };
    })
    .sort((a, b) => a.start - b.start);
}
export function visemeAtFrame(frame) {
  let t = frame / FPS,
    i = 0,
    j = cues.length;
  while (i < j) {
    let k = (i + j) >> 1;
    if (cues[k].start <= t) i = k + 1;
    else j = k;
  }
  return i && cues[i - 1].end > t ? cues[i - 1].value : "X";
}
export const hasCues = () => cues.length > 0;
export function expression(s, role) {
  const f = s.poseFrame,
    shot = s.shot,
    p = shot.face,
    clock = f + role.length * 91;
  let blink = 0;
  for (let i of [26, 147, 318, 388, 554])
    blink = Math.max(blink, exp(-((((clock % 620) - i) / 2.02) ** 2)));
  let dart = sin(Math.floor(clock / 49) * 56) * 0.17;
  let stress = (p.stress || []).reduce(
    (n, a) => n + exp(-(((f - a) / 6) ** 2)),
    0,
  );
  let talking = shot.dialogue && shot.actor === role;
  const demo = "XABCEBDXHFBCGAX";
  const value = !talking
    ? "X"
    : hasCues()
      ? visemeAtFrame(f)
      : demo[Math.floor((f - shot.start) / 3) % demo.length];
  let pulse = Math.sin(Math.PI * smooth(0.12, 0.79, s.local / s.shot.activity));
  return {
    ...p,
    browHeight: p.browHeight + pulse * (talking ? 0.17 : -0.1),
    blink,
    dart,
    stress: talking ? stress : 0,
    value,
  };
}
const forms = {
  A: [19, 0],
  B: [22, 4],
  C: [23, 10],
  D: [21, 18],
  E: [13, 11],
  F: [9, 6],
  G: [21, 3],
  H: [20, 8],
  X: [19, 0],
};
export function face(ctx, tools, angle, role, e, light) {
  const { path, line } = tools,
    old = role === "Gaius",
    child = role === "Livia",
    beard = !["Livia", "Mother", "Younger"].includes(role),
    hair = bible.characters[role].hair,
    skin = old ? "#be8866" : "#d39a71";
  let profile = angle === "profile",
    back = angle === "back",
    turn = angle === "threeQuarter",
    mid = profile ? 43 : turn ? 16 : 0;
  if (back) {
    path(
      "M-50 -31 L-54 -79 -30 -111 10 -118 43 -97 51 -56 36 -11 11 7 -28 3Z",
      hair,
    );
    line(
      "M-33 -92 Q-19 -53 -30 -12 M-12 -104 L-7 -53 7 -18 M12 -111 Q46 -91 29 -22",
      "#1d1717",
      4,
    );
    return;
  }
  path(
    "M-49 -63 Q-51 -115 5 -111 Q55 -109 52 -59 L47 -17 27 7 -14 5 -43 -19Z",
    skin,
  );
  path("M-47 -64 L-7 -82 -16 -55 -34 -43 -27 -17 -43 -21Z", "#885840", null);
  path(
    "M-46 -32 L-56 -57 -52 -88 -59 -87 -32 -114 1 -113 21 -122 50 -103 58 -82 34 -92 22 -83 3 -93 -19 -80 -32 -70 -34 -39Z",
    hair,
  );
  line(
    "M-48 -83 L-29 -104 -13 -107 M-28 -90 L-3 -105 12 -102 M18 -110 L43 -94",
    "#ab7650",
    2,
  );
  path("M-38 -49 Q-57 -65 -53 -39 L-43 -28 -34 -31", skin, undefined, 3);
  const mark = bible.characters[role].feature;
  if (mark === "split brow") line("M-14 -84 L-9 -59 -4 -49", "#825240", 2.6);
  if (mark === "age folds" || mark === "hollow cheeks")
    line(
      "M-33 -48 l16 7 -14 9 M-26 -38 l15 5 M20 -43 l14 6 -14 13 M-17 -86 l26 2",
      "#754433",
      2.1,
    );
  if (mark === "freckles")
    for (let j = 0; j < 8; j++)
      line(
        "M" + (-26 + j * 4) + " " + (-40 + 3 * Math.sin(13 * j)) + "l1 1",
        "#744330",
        2,
      );
  if (mark === "temple cut") line("M-36 -71 l8 11 -2 9", "#ab6243", 3);
  if (mark === "braid")
    for (let j = 0; j < 5; j++)
      path("M-42 " + (-41 + j * 17) + "l11 15 -9 12 -13 -17Z", hair);
  if (mark === "tonsure")
    path("M-37 -94 Q-8 -127 30 -99 L8 -88 -22 -88Z", skin);
  function eye(x, scale, sign) {
    ctx.save();
    ctx.translate(x, -55);
    ctx.scale(scale * bible.characters[role].eyeScale, 1);
    let w = Math.max(0.04, (1 - e.eyelidWeight) * (1 - e.blink)),
      tilt = e.browTilt * sign * 8;
    path("M-16 -7 L11 -10 17 -2 9 9 -11 6Z", "#784535", null);
    ctx.save();
    ctx.scale(1, w);
    path("M-13 0 Q-2 -10 13 -2 Q5 10 -13 0Z", "#eed6a7", "#231c1b", 2);
    let px = 4 * (e.gaze + e.dart);
    ctx.fillStyle = "#161517";
    ctx.beginPath();
    ctx.ellipse(px, 0, 4.8, 6, 0, 0, 2 * PI);
    ctx.fill();
    ctx.fillStyle = "#fff6df";
    ctx.fillRect(px + 1, -3, 2, 2);
    ctx.restore();
    line("M-13 0 Q-3 " + -10 * w + " 13 -2", "#19181a", 3);
    ctx.translate(0, -12 - 7 * e.browHeight - e.stress * 4);
    path(
      "M-17 " +
        tilt +
        " L-7 -6 15 " +
        (-tilt - 3) +
        " 13 " +
        (3 - tilt) +
        " -7 1Z",
      hair,
      "#201b19",
      1,
    );
    ctx.restore();
  }
  eye(profile ? 27 : turn ? -6 : -21, 1, -1);
  if (!profile) eye(turn ? 37 : 21, turn ? 0.68 : 1, 1);
  if (profile) path("M47 -66 L63 -38 43 -34", skin, "#221a18", 3);
  else {
    path("M" + mid + " -58 l9 23 -11 3 -6 -3", "#ad6947", "#40281e", 2);
    line("M" + (mid - 2) + " -53 l6 15", light, 2);
  }
  let [width, gap] = forms[e.value],
    drop = gap * 0.69;
  ctx.save();
  ctx.translate(0, drop);
  if (beard) {
    path(
      "M-37 -44 L-22 -29 -4 -26 26 -25 49 -31 44 -1 28 18 20 13 12 24 -7 19 -13 11 -20 13 -35 -8Z",
      hair,
      "#201919",
      3,
    );
    for (let i = 0; i < 9; i++)
      line(
        "M" +
          (-30 + i * 8) +
          " " +
          (-18 + (i % 3) * 6) +
          " l" +
          (8 - i) +
          " " +
          (13 + (i % 4) * 2),
        old ? "#c7baa0" : "#956445",
        1.8,
      );
  } else path("M-32 -21 L-19 1 Q8 17 33 0 L44 -21", skin, "#291f1d", 3);
  ctx.restore();
  ctx.save();
  ctx.translate(profile ? 40 : mid, -20);
  ctx.scale(profile ? 0.62 : 0.89, 1);
  let tip = -e.smile * 10;
  if (gap) {
    let mouth = path(
      "M" +
        -width / 2 +
        " 0 Q0 -5 " +
        width / 2 +
        " 0 Q0 " +
        gap * 1.8 +
        " " +
        -width / 2 +
        " 0Z",
      "#351b1b",
      "#231719",
      2,
    );
    ctx.save();
    ctx.clip(mouth);
    ctx.fillStyle = "#f7dfbb";
    if (e.value !== "F") ctx.fillRect(-13, -3, 26, e.value === "G" ? 7 : 5);
    ctx.fillStyle = "#c67b6a";
    ctx.fillRect(-7, e.value === "H" ? 2 : gap * 0.53, 14, 6);
    ctx.restore();
  } else
    line("M-11 " + tip + " Q1 1 10 " + tip, "#180f11", e.value === "A" ? 5 : 3);
  line("M-6 " + (gap + 3) + " l10 0", "#b86e57", 2);
  if (beard)
    path(
      "M-19 -1 Q-10 -12 1 -8 L13 -5 16 -1 1 -4 -9 -3Z",
      hair,
      "#2c201d",
      1.5,
    );
  ctx.restore();
  if (!child)
    line(
      "M-29 -44 l10 4 M-27 -39 l9 4 M-26 -74 l14 -2 M-17 -79 L10 -80",
      "#75452f",
      1.7,
    );
  line("M43 -100 L53 -85 M50 -74 L50 -61 M48 -43 L46 -31", light, 3);
}
