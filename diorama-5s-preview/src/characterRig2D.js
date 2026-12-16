import * as T from "three";
import { canvas } from "./texturesProcedural.js";
import {
  YAW,
  PI,
  sin,
  cos,
  smooth,
  abs,
  floorAt,
  mulberry32,
  lane,
} from "./worldState.js";
const PX = 460,
  SIZE = 1024,
  BASE = 928,
  INK = "#19191b";
const leather = "#603e2f",
  rust = "#933e26",
  linen = "#c2a47b",
  skin = "#bd815b",
  dark = "#362825";
// Canvas coordinates are in ink pixels with the pelvis as parent of both legs and the torso.
export function joints(state) {
  const { pose: p, frame: f, t } = state;
  const settle = smooth(91, 118, f),
    look = smooth(110, 145, f);
  const pelvis = 0.831 + 0.032 * p.bounce - 0.017 * settle + 0.004 * sin(t * 3);
  const lean = 0.075 + 0.047 * settle + 0.019 * p.swing;
  const pitch = 0.077 - 0.44 * look + 0.02 * sin(t * 2);
  const neck = [17, -261],
    head = [12, -23],
    mouth = [52, -32];
  const turn = ([x, y], a) => [
    x * cos(a) - y * sin(a),
    x * sin(a) + y * cos(a),
  ];
  let m = turn(mouth, pitch);
  let [dx, dy] = turn(
    [neck[0] + head[0] + m[0], neck[1] + head[1] + m[1]],
    lean,
  );
  return {
    pelvis,
    lean,
    pitch,
    neck,
    head,
    mouth: { ...lane(p.root + dx / PX), y: p.origin.y + pelvis - dy / PX },
  };
}
export function createKeeper() {
  let sheet = canvas(SIZE),
    c = sheet.getContext("2d"),
    tex = new T.CanvasTexture(sheet);
  tex.colorSpace = T.SRGBColorSpace;
  tex.anisotropy = 4;
  const mat = new T.MeshStandardMaterial({
    map: tex,
    alphaTest: 0.43,
    side: T.DoubleSide,
    roughness: 1,
  });
  const mesh = new T.Mesh(
    new T.PlaneGeometry(SIZE / PX, SIZE / PX).translate(
      0,
      (BASE - SIZE / 2) / PX,
      0,
    ),
    mat,
  );
  mesh.customDepthMaterial = new T.MeshDepthMaterial({
    depthPacking: T.RGBADepthPacking,
    map: tex,
    alphaTest: 0.43,
    side: T.DoubleSide,
  });
  mesh.castShadow = true;
  mesh.rotation.y = YAW;
  let tile = canvas(128),
    tc = tile.getContext("2d"),
    r = mulberry32(536);
  for (let j = 0; j < 6000; j++) {
    tc.fillStyle = r() < 0.5 ? "#160e0930" : "#f0dcba32";
    tc.fillRect(r() * 128, r() * 128, 1 + r(), 1 + r());
  }
  const paper = c.createPattern(tile, "repeat");
  let light, hatch;
  function bone(x, y, a, draw) {
    c.save();
    c.translate(x, y);
    c.rotate(a);
    draw();
    c.restore();
  }
  function path(d, fill, stroke = INK, width = 5) {
    let p = new Path2D(d);
    if (fill) {
      c.fillStyle = fill;
      c.fill(p);
    }
    if (stroke) {
      c.strokeStyle = stroke;
      c.lineWidth = width;
      c.stroke(p);
    }
    return p;
  }
  function line(d, color = INK, w = 3) {
    path(d, null, color, w);
  }
  function hatchFill(d, x, y, w, h) {
    let shape = new Path2D(d);
    c.save();
    c.clip(shape);
    c.beginPath();
    for (let j = 0; j < w + h; j += hatch) {
      c.moveTo(x + j, y);
      c.lineTo(x + j - h, y + h);
    }
    for (let j = 0; j < h; j += hatch * 2) {
      c.moveTo(x, y + j);
      c.lineTo(x + w, y + j + w * 0.55);
    }
    c.strokeStyle = "#191417bf";
    c.lineWidth = 1.65;
    c.stroke();
    c.restore();
  }
  function leg(foot, far, p, pelvis) {
    let heel = (foot.s - p.root) * PX,
      sole = (pelvis + p.origin.y - foot.y) * PX;
    let slope = -Math.atan2(floorAt(foot.s + 0.206) - floorAt(foot.s), 0.206);
    let ax = heel + 21,
      ay = sole - 36,
      dx = ax,
      dy = ay;
    let bend = Math.sqrt(Math.max(0, 192 ** 2 - (dx * dx + dy * dy) / 4)),
      len = Math.hypot(dx, dy);
    let kx = dx * 0.5 + (dy * bend) / len,
      ky = dy * 0.5 - (dx * bend) / len;
    let a = -Math.atan2(kx, ky),
      b = -Math.atan2(ax - kx, ay - ky);
    // Two-link inverse kinematics. The ankle is the end of the shin, never a free offset.
    bone(0, 0, a, () => {
      path(
        "M-42 -8 L43 -4 32 72 25 125 31 164 20 197 -9 210 -33 185 -28 154 -40 79Z",
        far ? dark : "#705443",
      );
      path("M-31 78 L9 174 -15 155 14 190 -25 174Z", INK, null);
      bone(0, Math.hypot(kx, ky), b - a, () => {
        let l = Math.hypot(ax - kx, ay - ky);
        path(
          "M-24 -10 L23 -10 18 23 24 39 16 65 12 162 18 195 -18 195 -21 134 -33 57 -23 24Z",
          far ? "#3b302a" : "#745136",
        );
        for (let i = 0; i < 6; i++) {
          let y = 43 + i * 20;
          line(
            "M" + (-29 + i * 2) + " " + y + " l" + (49 - i * 3) + " 15",
            far ? INK : "#30221f",
            6,
          );
          if (!far) line("M-17 " + (y + 6) + " l28 8", "#b78954", 2);
        }
        bone(0, l, -b, () =>
          bone(-21, 36, slope, () => {
            path(
              "M1 -2 L-1 -27 5 -52 37 -50 43 -29 60 -20 91 -12 96 -4 88 -2Z",
              far ? INK : leather,
              INK,
              4,
            );
            line("M4 -5 L90 -5", INK, 6);
            if (!far) line("M41 -29 L62 -18 87 -13", light, 3);
          }),
        );
      });
    });
  }
  function arm(near, swing) {
    let a = (near ? 1 : -1) * swing * 0.43 + 0.12;
    bone(near ? -24 : 28, -205, a, () => {
      path(
        "M-26 -11 Q0 -39 28 -10 L32 33 23 101 29 127 16 149 -23 145 -34 114 -27 79Z",
        near ? linen : dark,
      );
      path("M-26 0 L-11 31 -17 99 17 115 -19 110 6 134 -28 114Z", dark, null);
      bone(0, 132, -0.36 - 0.15 * abs(swing), () => {
        path(
          "M-21 -7 L19 -4 26 14 14 98 17 112 -17 116 -24 56Z",
          near ? "#987656" : dark,
        );
        line("M-22 20 L21 13 M-21 28 L20 22 M-17 93 L15 87", INK, 5);
        bone(0, 109, 0.14, () => {
          path(
            "M-14 0 L15 -1 23 22 17 42 7 51 -10 46 -17 25Z",
            near ? skin : dark,
          );
          line("M19 15 L4 24 1 39 M-8 29 L-4 44", INK, 3);
        });
      });
    });
  }
  function head() {
    path(
      "M-31 -77 L-4 -98 34 -89 51 -70 49 -56 64 -40 51 -36 55 -25 47 -5 26 8 -11 0 -31 -33Z",
      skin,
    );
    path(
      "M-44 -31 L-55 -67 -40 -98 -19 -113 11 -109 28 -116 57 -88 65 -73 36 -81 21 -67 14 -39 -4 -34 -17 -13 -35 -5 -31 -25Z",
      dark,
    );
    line(
      "M-41 -81 L-20 -103 4 -100 M-34 -58 L-30 -81 -4 -96 M10 -97 L43 -85",
      "#80513a",
      3,
    );
    path("M10 -62 L27 -69 51 -59 42 -49 24 -47Z", INK, null);
    line("M31 -57 L44 -56", "#e0d1aa", 3);
    line("M42 -57 L42 -53", INK, 3);
    path(
      "M-3 -48 L12 -52 18 -31 32 -26 41 -34 53 -34 48 -27 32 -24 53 -23 50 0 41 15 26 26 19 17 13 23 -10 2 -14 -25Z",
      dark,
      INK,
      4,
    );
    line("M0 -35 L6 -10 M14 -17 L26 11 M31 -14 L34 8 M42 -14 L40 0", INK, 3);
    path("M-7 -50 Q-25 -65 -24 -42 Q-23 -27 -9 -28", "#a8694b", INK, 3);
    line("M-17 -45 L-9 -41 -13 -36", INK, 2.6);
    hatchFill("M-24 -70 L17 -65 22 -28 12 -12 -27 -26Z", -27, -70, 51, 60);
    line("M46 -73 L47 -61 M49 -54 L60 -41 51 -40 M50 -33 L53 -30", light, 4);
  }
  function redraw(s, world) {
    let { pose: p, t, frame: f, sun } = s,
      j = joints(s);
    let strength =
      Math.min(1, 0.24 + 0.18 * sun.power) * sin((sun.angle * PI) / 180);
    light =
      sun.color +
      Math.round(255 * strength)
        .toString(16)
        .padStart(2, "0");
    hatch = 4.2 + strength * 3.8;
    c.clearRect(0, 0, SIZE, SIZE);
    c.lineJoin = "round";
    c.lineCap = "round";
    bone(SIZE / 2, BASE - j.pelvis * PX, 0, () => {
      leg(p.feet[1], true, p, j.pelvis);
      leg(p.feet[0], false, p, j.pelvis);
      bone(0, 0, j.lean, () => {
        arm(false, p.swing);
        // Delayed wind samples give each cloth segment a different phase, even on a seek.
        let tail = [[-32, -232]],
          x = -32,
          y = -232;
        for (let k = 0; k < 6; k++) {
          let w = world.windVector(f - 2 * k),
            a =
              0.27 +
              0.48 * p.walk -
              0.072 * k +
              0.21 * sin(3 * t - k * 0.88) -
              w.x * 0.62;
          x -= sin(a) * 69;
          y += cos(a) * 69;
          tail.push([x, y]);
        }
        let edge = tail.map((q) => q.join(" ")).join(" L");
        path(
          "M" + edge + " l28 -8 11 12 33 -17 14 7 40 -31 L5 -44 L35 -225Z",
          rust,
        );
        path("M" + edge + " l29 -15 17 7 L-64 -107 -80 -70Z", "#4c2922", null);
        line(
          "M-43 -201 L" +
            tail[4].join(" ") +
            " M-55 -151 L" +
            (x + 63) +
            " " +
            (y - 36),
          INK,
          4,
        );
        line(
          "M" + (x + 6) + " " + (y - 9) + " l26 -8 13 9 34 -16",
          "#e29a56",
          3,
        );
        path(
          "M-50 -211 L0 -238 46 -218 62 -146 51 -75 71 -7 91 89 39 104 27 80 21 110 -85 93 -74 47 -58 -69Z",
          linen,
        );
        path(
          "M-49 -190 L-18 -180 7 -84 -15 -69 -12 1 -50 83 -83 90 -57 -62Z",
          "#674634",
          null,
        );
        hatchFill(
          "M-50 -198 L0 -160 23 -56 -27 93 -81 81Z",
          -82,
          -200,
          112,
          300,
        );
        line("M54 -145 L49 -80 M65 -18 L85 85", light, 5);
        line("M-71 79 L12 94 M45 92 L81 80", leather, 6);
        path("M-64 -55 L57 -64 62 -35 -62 -23Z", leather);
        path("M20 -59 L51 -62 54 -38 23 -36Z", "#b58a56", INK, 4);
        // The cord and key swing about the belt buckle.
        bone(43, -39, 0.25 * sin(6.1 * t) * p.walk + 0.054 * sin(t * 3), () => {
          line("M0 0 Q16 20 1 37", INK, 5);
          let d =
            "M0 54 L0 94 14 94 14 85 8 85 M0 54 C-19 52 -12 32 0 34 C16 32 16 53 0 54";
          line(d, INK, 10);
          line(d, "#aaa79b", 4);
        });
        arm(true, p.swing);
        bone(...j.neck, 0, () => {
          path("M-33 -39 L26 -27 21 32 -25 32Z", skin);
          bone(...j.head, j.pitch, head);
        });
        path(
          "M-62 -239 L-29 -260 15 -252 54 -261 67 -228 48 -195 -39 -157 -89 -174Z",
          rust,
        );
        path(
          "M-70 -230 L-24 -215 54 -237 0 -206 -66 -201 -30 -186 -80 -179Z",
          "#51241d",
          null,
        );
        line("M-51 -239 L10 -227 53 -246 M-65 -188 L14 -198", INK, 4);
        line("M51 -254 L62 -229 47 -201 13 -186", light, 6);
        path("M-14 -193 l14 -15 14 15 -14 14Z", "#b78b52", INK, 4);
      });
    });
    c.globalCompositeOperation = "source-atop";
    c.fillStyle = paper;
    c.fillRect(0, 0, SIZE, SIZE);
    c.globalCompositeOperation = "source-over";
    tex.needsUpdate = true;
    mesh.position.copy(p.origin);
    // Painted shading supplies the diffuse component lost on an edge-lit plane.
    mat.emissiveMap = tex;
    mat.emissive.set(sun.color);
    mat.emissiveIntensity = 0.15 + 0.04 * sun.power;
  }
  return { mesh, redraw };
}
