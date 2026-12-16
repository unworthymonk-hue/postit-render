import { bible } from "./presets.js";
import { ground } from "./worldState.js";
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
let leather = "#603e2f",
  rustBase = "#933e26",
  linen = "#c2a47b",
  skin = "#bd815b",
  dark = "#362825";
import { cloak, passTarget } from "./acting.js";
import { face } from "./faceEngine.js";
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
  const shadowTex = canvas(128),
    ctx = shadowTex.getContext("2d"),
    grad = ctx.createRadialGradient(64, 64, 1, 64, 64, 63);
  grad.addColorStop(0, "#0e0908fa");
  grad.addColorStop(0.5, "#100908a3");
  grad.addColorStop(1, "#160d0900");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  const contact = [0, 1].map(
    () =>
      new T.Mesh(
        new T.PlaneGeometry(0.39, 0.22, 10, 6).rotateX(-PI / 2),
        new T.MeshBasicMaterial({
          transparent: true,
          map: new T.CanvasTexture(shadowTex),
          depthWrite: false,
          polygonOffset: true,
          polygonOffsetFactor: -2,
        }),
      ),
  );
  const group = new T.Group();
  group.add(mesh, ...contact);
  function chain(x, y, tx, ty, len, sign, first, second, end) {
    let dx = tx - x,
      dy = ty - y,
      d = Math.max(0.001, Math.hypot(dx, dy));
    let height = Math.sqrt(Math.max(0, len * len - d * d * 0.25)) * sign;
    const a = dx / 2 + (dy * height) / d,
      b = dy / 2 - (dx * height) / d;
    const u = -Math.atan2(a, b),
      v = -Math.atan2(dx - a, dy - b);
    bone(x, y, u, () => {
      first(Math.hypot(a, b));
      bone(0, Math.hypot(a, b), v - u, () => {
        let l = Math.hypot(dx - a, dy - b);
        second(l);
        bone(0, l, -v, end);
      });
    });
  }
  function scaled(l, base, draw) {
    c.save();
    c.scale(1, l / base);
    draw();
    c.restore();
  }
  function leg(p, k, s) {
    let foot = p.feet[k],
      far = k === 1,
      profile = p.view === "profile";
    let dx = foot.dx,
      dy = (p.hips + (p.y - foot.y - foot.lift) / p.scale) * PX;
    let side = profile ? 0 : (k ? 1 : -1) * 34 * p.dir;
    let shoe = profile ? 1 : (k ? 1 : -1) * p.dir;
    let x = dx + shoe * (profile ? 17 : 1);
    chain(
      side,
      0,
      x,
      dy - 32,
      199,
      profile ? 1 : side > 0 ? -1 : 1,
      (l) =>
        scaled(l, 200, () => {
          path(
            "M-40 -12 L45 -9 26 164 29 186 17 210 -19 211 -28 180 -24 155 -38 83Z",
            far ? dark : "#694b39",
          );
          path("M-32 50 L10 172 -18 151 12 188 -24 179Z", INK, null);
        }),
      (l) =>
        scaled(l, 200, () => {
          path(
            "M-24 -11 L23 -8 19 19 25 42 13 169 19 208 -18 207 -23 133 -32 42Z",
            far ? "#45332c" : "#78543b",
          );
          for (let i = 0; i < 6; i++) {
            let y = 39 + i * 22;
            line(
              "M" + (-28 + i * 2) + " " + y + " l" + (47 - i * 3) + " 16",
              INK,
              5,
            );
            if (!far) line("M-14 " + (y + 7) + " l24 9", "#b68d60", 2);
          }
        }),
      () => {
        c.translate(dx - x, 32);
        c.scale(shoe, 1);
        let d = (profile ? 0.19 : 0.105) * p.scale * shoe * p.dir;
        let endHeight = ground(
          s.shot,
          foot.x + d * cos(p.yaw),
          foot.z - d * sin(p.yaw),
        );
        c.rotate(-Math.atan2(endHeight - foot.y, Math.abs(d)));
        if (s.shot.motif === "bare") {
          path("M-7 -2 L-5 -40 24 -40 26 -19 62 -10 70 -3 53 -2Z", skin);
          line("M51 -10 L49 -3 M59 -8 L58 -2", INK, 2);
        } else {
          path(
            profile
              ? "M-6 -3 L-4 -46 34 -48 41 -28 61 -17 83 -12 88 -4 81 -2Z"
              : "M-19 -3 L-18 -45 18 -43 24 -24 45 -14 49 -3Z",
            far ? INK : leather,
          );
          line(
            profile ? "M42 -28 L66 -16 81 -13" : "M19 -26 L40 -16",
            light,
            3,
          );
        }
      },
    );
    let shadow = contact[k],
      g = shadow.geometry.attributes.position;
    for (let i = 0; i < g.count; i++) {
      let a =
          ((i % 11) / 10 - 0.5) * 0.39 * p.scale +
          p.dir * shoe * (profile ? 0.083 : 0.029) * p.scale,
        b = (Math.floor(i / 11) / 6 - 0.5) * 0.22 * p.scale;
      let x = foot.x + a * cos(p.yaw) + b * sin(p.yaw),
        z = foot.z - a * sin(p.yaw) + b * cos(p.yaw);
      g.setXYZ(i, x, ground(s.shot, x, z) + 0.006, z);
    }
    g.needsUpdate = true;
    shadow.frustumCulled = false;
    shadow.material.opacity = 0.97 - foot.lift * 5;
  }
  function key(x, y, angle) {
    bone(x, y, angle, () => {
      let d =
        "M0 18 L0 70 16 70 16 60 7 60 M0 18 C-22 16 -18 -14 0 -14 C18 -14 22 16 0 18";
      line(d, INK, 12);
      line(d, "#b5ad9e", 5);
      line("M-7 23 L8 23 M-6 30 L7 30", INK, 3);
    });
  }
  function bucket(x, y, slope, amount) {
    bone(x, y, slope, () => {
      line("M-65 70 Q-25 -68 0 0 Q25 -68 65 70", INK, 6);
      path("M-68 66 L-51 189 52 189 68 66Z", "#885834");
      for (let i = -2; i <= 2; i++)
        line("M" + i * 24 + " 70 L" + i * 18 + " 183", "#442d24", 4);
      line("M-65 90 L65 90 M-56 166 L56 166", INK, 12);
      path("M-68 66 Q0 43 68 66 Q0 88 -68 66Z", amount ? "#86a3ad" : dark);
    });
  }
  function arm(p, k, s) {
    const far = k === 1,
      side = far ? 1 : -1,
      profile = p.view === "profile",
      state = p.act;
    let x = side * (profile ? 31 : 64),
      y = -183;
    let tx = x + side * (profile ? 121 * p.swing : 16),
      ty = 64 - abs(p.swing) * 31 + p.breath * 4;
    if (s.shot.motif === "hands" && far) {
      // Bring both IK wrists to a single world point between father and daughter.
      const a = (-p.x * p.dir * PX) / p.scale,
        b = (p.hips - (0.831 - p.y) / p.scale) * PX;
      tx = a * cos(p.lean) + b * sin(p.lean);
      ty = b * cos(p.lean) - a * sin(p.lean) - 16;
    }
    if (state === "shiver") {
      tx = -side * 53;
      ty = -123 + p.shiver * 420;
    }
    if (state === "handOverKey" && !far) {
      [tx, ty] = passTarget(s, p);
    }
    if (
      s.shot.lock.gear.spade === p.role + ":both" &&
      !["digGrave", "swingSpade"].includes(state)
    ) {
      tx = 110 + (far ? -7 : 0);
      ty = far ? -143 : -49;
    }
    if (s.shot.lock.gear.buckets === p.role + ":both") {
      tx = side * 147;
      ty = 44 - 36 * p.collapse;
      if (s.shot.motif === "drag") {
        tx = -138 + side * 14;
        ty = 57;
      }
    }
    if (p.kneel) {
      tx = 130 + side * 28;
      ty = 124;
    }
    if (
      s.shot.lock.gear.spade === p.role + ":both" &&
      ["digGrave", "swingSpade"].includes(state)
    ) {
      let v = p.dig + p.impact;
      tx = 119 + side * 22 + 42 * v;
      ty = -192 + side * 43 + (state === "digGrave" ? 219 : 73) * v;
      if (!far)
        bone(
          tx,
          ty,
          state === "digGrave" ? -0.3 - v * 0.38 : -0.42 - 1.05 * v,
          () => {
            line("M0 -146 L0 259", INK, 19);
            line("M0 -146 L0 259", "#956336", 10);
            path("M-34 233 L34 233 30 322 0 339 -32 314Z", "#62646a");
            line("M-27 307 L0 332 25 320", light, 4);
          },
        );
    }
    if (s.shot.lock.gear.buckets === p.role + ":both") {
      if (s.shot.motif !== "drag" || !far)
        bucket(
          tx,
          ty,
          -p.lean + 0.12 * p.swing + (far ? 1.32 * p.collapse : 0),
          !far || p.collapse < 0.6,
        );
    }
    chain(
      x,
      y,
      tx,
      ty,
      133,
      -1,
      (l) =>
        scaled(l, 130, () => {
          path(
            "M-26 -6 Q0 -39 28 -6 L31 40 22 83 26 118 18 143 -24 140 -33 98Z",
            far ? dark : linen,
          );
          path(
            "M-26 4 L-10 43 -18 91 15 107 -18 101 8 128 -28 109Z",
            dark,
            null,
          );
        }),
      (l) =>
        scaled(l, 115, () => {
          path(
            "M-21 -9 L18 -5 24 15 14 94 19 110 -17 117 -24 49Z",
            far ? "#50382c" : "#987656",
          );
          line("M-22 22 L21 13 M-22 29 L20 23 M-18 96 L16 87", INK, 4);
        }),
      () => {
        c.rotate(state === "handOverKey" ? -1.18 : 0);
        path("M-14 -4 L14 -4 22 17 17 34 8 40 -9 38 -17 22Z", skin);
        line("M16 12 L5 18 1 33 M-8 25 L-5 35", INK, 3);
      },
    );
    const held = s.shot.lock.gear;
    if (!far && held.box === p.role + ":right") {
      bone(tx, ty, -0.4 * smooth(0.09, 0.46, s.u), () => {
        path("M-34 0 h79 v-38 h-79Z", "#945431");
        line("M-22 0 v-38 M32 0 v-38", INK, 6);
        line("M-32 -24 l21 3 M10 -15 l14 -2", "#c98952", 2);
      });
    }
    if (!far && held.key === p.role + ":right" && s.shot.motif !== "necklace")
      key(tx + 6, ty + 24, -p.lean);
    if (
      !far &&
      held.spade === p.role + ":both" &&
      !["digGrave", "swingSpade"].includes(state)
    ) {
      bone(tx, ty, -p.lean - 0.08, () => {
        line("M0 -194 L0 258", INK, 16);
        line("M0 -194 L0 258", "#905e3d", 9);
        path("M-30 241 L30 241 29 312 0 326 -31 307Z", "#646061");
      });
    }
  }
  function redraw(s, p) {
    group.visible = !!p;
    if (!p) return;
    let { sun, hearth } = s;
    let rake = sin((sun.angle * PI) / 180) * sun.power,
      delta = hearth.x - p.x,
      fire = hearth.power / (0.5 + delta ** 2 + (hearth.z - p.z) ** 2);
    let edge =
      ((sun.direction[0] * cos(p.yaw) - sun.direction[2] * sin(p.yaw)) * rake +
        delta * fire) *
      p.dir;
    light =
      (fire > rake ? "#ffad58" : sun.color) +
      Math.min(255, Math.round(50 + abs(edge) * 13))
        .toString(16)
        .padStart(2, "0");
    hatch = 4.9 + 2 * Math.min(1, rake * 0.33);
    const design = bible.characters[p.role],
      wear = bible.wear[s.shot.scene.wear];
    const wrap = p.role === "Livia" && s.shot.lock.wrap;
    const rust = new T.Color(wrap ? design.blanket : design.cloak)
      .multiplyScalar(wear.shade)
      .getStyle();
    linen = new T.Color(design.linen).multiplyScalar(wear.shade).getStyle();
    leather = design.leather;
    c.clearRect(0, 0, SIZE, SIZE);
    c.lineJoin = "round";
    c.lineCap = "round";
    bone(SIZE / 2, BASE - p.hips * PX, 0, () => {
      c.scale(p.dir, 1);
      leg(p, 1, s);
      leg(p, 0, s);
      bone(0, 0, p.lean, () => {
        const back = p.view === "back",
          profile = p.view === "profile";
        let cloth = cloak(s, s.shot.steps ? 1.16 : 0),
          edgePath = cloth.map((pt) => pt.join(" ")).join(" L");
        function mantle() {
          path(
            "M" +
              edgePath +
              " l33 -10 9 11 29 -15 L" +
              (back ? "108 110 74 -191" : "33 52 16 -179") +
              "Z",
            rust,
          );
          for (let j = 0; j < 4; j++)
            line(
              "M-39 -185 Q" +
                (-70 + j * 18) +
                " -79 " +
                (cloth[7][0] + j * 22) +
                " " +
                (cloth[7][1] - 18 - j * 6),
              "#241a1c93",
              5,
            );
          if (edge < 0) line("M" + edgePath, light, 5);
        }
        if (!back) mantle();
        arm(p, 1, s);
        path(
          "M-61 -196 L0 -228 62 -201 69 -141 58 -62 90 74 38 89 19 68 9 98 -90 83 -56 -52Z",
          linen,
        );
        path(
          "M-57 -174 L-23 -153 5 -90 -11 -63 -15 11 -48 77 -82 76 -53 -67Z",
          "#73503b",
          null,
        );
        c.save();
        if (edge < 0) c.scale(-1, 1);
        hatchFill(
          "M-52 -183 L1 -154 21 -54 -29 87 -81 75Z",
          -83,
          -190,
          107,
          288,
        );
        line("M63 -140 L54 -72 M74 3 L84 68", light, 5);
        c.restore();
        line("M-82 69 L7 81 M41 79 L82 66", leather, 5);
        path("M-63 -53 L61 -61 65 -33 -65 -25Z", leather);
        path("M4 -56 L36 -60 38 -33 5 -32Z", "#b58a56");
        if (
          p.role === "Keeper" &&
          s.shot.lock.gear.key === "Keeper:cord" &&
          !["necklace", "pass"].includes(s.shot.motif) &&
          !back
        ) {
          line("M-31 -189 L25 -93 43 -183", leather, 4);
          key(25, -82, p.swing * 0.31 + 0.041 * sin(s.poseFrame * 0.14));
        }
        arm(p, 0, s);
        if (back) mantle();
        if (s.shot.scene.wear >= 2) {
          path("M-46 18 l39 7 -8 43 -41 -8Z", "#6d5545", INK, 2);
          line(
            "M-44 14 l-2 9 M-32 17 l-2 9 M-19 20 l-2 9 M-9 22 l-2 9",
            "#b59872",
            2,
          );
        }
        if (wrap) {
          path("M-87 -212 L-55 -231 86 -207 124 -7 98 82 -101 65Z", rust);
          line(
            "M-79 -179 L86 -4 M-82 -153 L69 18 M-86 -116 L28 22 M-97 41 L96 62",
            "#a99677",
            5,
          );
        }
        if (s.p.snow > 0.2 && !back)
          for (let j = 0; j < 22; j++) {
            let x = (j % 2 ? 1 : -1) * (52 + 27 * Math.sin(j * 53) ** 2);
            line("M" + x + " " + (-200 + (j % 6) * 3) + "l5 2", "#b8bec1", 3);
          }
        path("M-32 -289 L30 -282 22 -186 -27 -184Z", skin);
        bone(p.headX, p.headY, p.pitch, () => {
          face(
            c,
            { path, line },
            p.view,
            p.role,
            p.e,
            edge > 0 ? light : "#704638",
          );
          if (edge < 0) line("M-48 -85 L-54 -57 -46 -35", light, 4);
          if (p.role === "Captain")
            path("M-55 -72 Q-10 -162 56 -84 L58 -65 -54 -58Z", "#59606a");
        });
        path(
          "M-68 -215 L-34 -237 11 -221 55 -236 74 -203 43 -173 -43 -152 -86 -173Z",
          rust,
        );
        path(
          "M-69 -211 L-21 -192 58 -214 3 -186 -63 -182 -29 -165 -76 -169Z",
          "#271d1aab",
          null,
        );
        line("M-54 -217 L8 -204 53 -224 M-65 -171 L16 -183", INK, 4);
        line(
          edge > 0
            ? "M54 -228 L70 -201 44 -177 15 -170"
            : "M-66 -211 L-81 -175 -49 -159",
          light,
          5,
        );
        path("M-14 -181 l14 -15 14 15 -14 14Z", "#b78b52", INK, 4);
      });
    });
    c.globalCompositeOperation = "source-atop";
    c.fillStyle = paper;
    c.fillRect(0, 0, SIZE, SIZE);
    c.globalCompositeOperation = "source-over";
    mesh.position.set(p.x, p.y, p.z);
    mesh.rotation.y = p.yaw;
    mesh.scale.setScalar(p.scale);

    mat.color.setScalar(s.p.snow > 0.5 ? 1.05 : 1.46);
    tex.needsUpdate = true;
  }
  return { group, redraw, sprite: mesh };
}
