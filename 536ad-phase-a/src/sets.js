import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import {
  mulberry32,
  sin,
  cos,
  PI,
  smooth,
  ground,
  indoor,
  mix,
} from "./worldState.js";
import { cast } from "./cameraDirector.js";
import { pose, passTarget } from "./acting.js";
import { canvas } from "./texturesProcedural.js";
const V = (...v) => new T.Vector3(...v);
export function sets(scene, mats) {
  const { wood, stain, stone, iron, straw } = mats;
  let root = new T.Group(),
    r,
    prop,
    actions = [];
  scene.add(root);
  const material = (color) =>
    new T.MeshStandardMaterial({ color, roughness: 0.89, side: T.DoubleSide });
  const flour = material(0xe9d9a7),
    amber = material(0xbc8033),
    pale = material(0xfff1d1),
    black = material(0x231920),
    cloth = material(0x524235),
    burlap = material(0xb49b77);
  const tag = (o, label) => {
    o.userData.focal = label;
    return o;
  };
  const crust = material(0xc6ad84),
    oak = material(0x946f51),
    steel = material(0x29262c);
  const fire = new T.PointLight(0xffa151, 3, 5, 2);
  scene.add(fire);
  function group(x = 0, y = 0, z = 0, parent = root) {
    let g = new T.Group();
    g.position.set(x, y, z);
    parent.add(g);
    return g;
  }
  function obj(g, m, x, y, z, p = root) {
    let a = new T.Mesh(g, m);
    a.position.set(x, y, z);
    a.castShadow = a.receiveShadow = true;
    p.add(a);
    return a;
  }
  function box(m, x, y, z, w, h, d, p = root) {
    return obj(new T.BoxGeometry(w, h, d), m, x, y, z, p);
  }
  function rod(m, x, y, z, rad, h, p = root) {
    return obj(new T.CylinderGeometry(rad, rad, h, 9), m, x, y, z, p);
  }
  function lump(m, x, y, z, w, h, d, p = root) {
    let a = obj(new T.DodecahedronGeometry(1, 1), m, x, y, z, p);
    a.scale.set(w, h, d);
    return a;
  }
  // Tied grain sacks with a woven surface and pleats cut into the neck.
  const weave = canvas(256),
    wc = weave.getContext("2d"),
    wr = mulberry32(736);
  wc.fillStyle = "#ffedd4";
  wc.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 256; i += 3) {
    wc.fillStyle = "rgba(46,29,23," + (0.11 + wr() * 0.41) + ")";
    wc.fillRect(i, 0, 1, 256);
    wc.fillRect(0, i, 256, 1);
  }
  burlap.map = new T.CanvasTexture(weave);
  burlap.map.wrapS = burlap.map.wrapT = T.RepeatWrapping;
  burlap.map.repeat.set(4, 2);
  burlap.bumpMap = burlap.map;
  burlap.bumpScale = 0.014;
  const bounce = new T.PointLight(0xffdfb2, 0, 6);
  scene.add(bounce);
  function bag(x, y, z, p = root) {
    let o = group(x, y, z, p);
    let profile = [
      [0, 0],
      [0.197, 0.005],
      [0.251, 0.072],
      [0.264, 0.24],
      [0.248, 0.377],
      [0.203, 0.46],
      [0.081, 0.548],
      [0.051, 0.58],
      [0.091, 0.66],
      [0, 0.64],
    ];
    let bagMesh = new T.LatheGeometry(
        profile.map((v) => new T.Vector2(...v)),
        42,
      ),
      pos = bagMesh.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let a = Math.atan2(pos.getX(i), pos.getZ(i)),
        y = pos.getY(i),
        d =
          1 +
          0.025 * sin(a * 4 + y * 13) +
          0.109 * smooth(0.24, 0.52, y) * cos(a * 11 + y * 4);
      pos.setXYZ(
        i,
        pos.getX(i) * d + 0.028 * sin(y * 8),
        y + 0.011 * cos(a * 7) * smooth(0.58, 0.64, y),
        pos.getZ(i) * d * 0.88,
      );
    }
    bagMesh.computeVertexNormals();
    obj(bagMesh, burlap, 0, 0, 0, o);
    rod(stain, 0, 0.58, 0, 0.071, 0.034, o);
    rod(cloth, 0, 0.56, 0, 0.078, 0.013, o);
    for (let k = -1; k <= 1; k++)
      box(cloth, k * 0.023, 0.55, 0.088, 0.006, 0.092, 0.009, o).rotation.z =
        k * 0.17;
    o.rotation.y = r() * 0.58;
    return tag(o, "sack");
  }
  function key(x, y, z) {
    let g = group(x, y, z);
    obj(new T.TorusGeometry(0.038, 0.0068, 9, 35), iron, 0, 0, 0, g);
    rod(iron, 0, -0.108, 0, 0.008, 0.151, g);
    for (let a of [-0.041, -0.05, -0.128, -0.136])
      rod(iron, 0, a, 0, 0.011, 0.004, g);
    for (let a of [0, 0.022])
      box(iron, 0.018, -0.154 - a, 0, 0.046, 0.01, 0.014, g);
    box(iron, 0.012, -0.165, 0, 0.021, 0.027, 0.013, g);
    return tag(g, "key");
  }
  function kernels(x, y, z, motion, rye = false) {
    let geom = new T.IcosahedronGeometry(1, 0),
      o = new T.InstancedMesh(geom, amber, 430),
      temp = new T.Object3D();
    root.add(o);
    tag(o, "grain");
    o.frustumCulled = false;
    o.castShadow = true;
    let seed = Array.from({ length: o.count }, () => [r(), r(), r(), r()]);
    function scatter(u) {
      seed.forEach(([a, b, c, d], i) => {
        let v = motion ? smooth(a * 0.51, a * 0.51 + 0.4, u) : 1;
        temp.position.set(
          x + (b - 0.5) * v * (motion ? 1.22 : 0.29),
          y + (1 - v) * 0.42 + 0.016 * c,
          z + d * v * (motion ? 0.56 : 0.16),
        );
        temp.scale.set(0.012 * (rye && i % 6 === 0 ? 1.9 : 1), 0.0045, 0.005);
        temp.rotation.set(a, b * 7, (1 - v) * 17);
        temp.updateMatrix();
        o.setMatrixAt(i, temp.matrix);
        o.setColorAt(
          i,
          new T.Color(rye && i % 6 === 0 ? 0x29112e : 0xffdc99).multiplyScalar(
            0.57 + c * 0.51,
          ),
        );
      });
      o.instanceMatrix.needsUpdate = true;
    }
    scatter(0);
    if (motion) actions.push((s) => scatter(s.u));
  }
  function horse(x, y, z, sign) {
    let c = canvas(512),
      b = c.getContext("2d");
    function fill(path, color) {
      let p = new Path2D(path);
      b.fillStyle = color;
      b.fill(p);
      b.lineWidth = 5;
      b.strokeStyle = "#201a1c";
      b.stroke(p);
    }
    fill(
      "M35 170 L22 318 58 255 80 205 98 270 71 348 76 459 113 460 101 358 137 276 182 301 205 452 233 453 216 273 305 270 344 452 379 452 347 271 401 304 433 410 460 409 428 292 370 225 397 111 462 151 482 130 442 55 429 14 413 39 385 17 380 55 Q327 62 285 146 L99 135Z",
      "#543e32",
    );
    fill("M129 139 L240 141 258 227 164 216Z", "#7e4835");
    if (sign) {
      fill(
        "M159 147 L181 37 223 29 271 150 245 173 235 288 205 288 196 179Z",
        "#373539",
      );
      fill("M180 42 L173 15 200 2 225 8 239 43Z", "#777264");
    }
    const map = new T.CanvasTexture(c);
    map.colorSpace = T.SRGBColorSpace;
    let a = obj(
      new T.PlaneGeometry(2.08, 2.08),
      new T.MeshLambertMaterial({ map, alphaTest: 0.4, side: T.DoubleSide }),
      x,
      y + 0.835,
      z,
    );
    return a;
  }
  function build(q) {
    actions = [];
    prop = V(0, 1, 0);
    r = mulberry32(q.layout.seed);
    let k = q.motif,
      loc = q.set;
    let room = indoor(q),
      h = (x, z) => ground(q, x, z);
    bounce.intensity = room
      ? 5.9
      : loc === "door" || loc === "shutter"
        ? 3.4
        : 0;
    bounce.position.set(1.46, 1.85, room ? 0.51 : -0.15);
    if (room) {
      box(stain, 0, 1.5, -3.08, 14, 5, 0.17);
      for (let side of [-1, 1]) box(wood, side * 4.16, 1.7, 0, 0.24, 4, 7);
      box(stain, 0, 3.54, -0.4, 9, 0.24, 7);
      box(wood, 0, -0.1, 0, 14, 0.2, 17);
      for (let j = 0; j < 17; j++)
        box(
          j % 5 ? wood : stain,
          (j - 8) * 0.43,
          1.82,
          q.layout.back,
          0.422,
          4,
          0.24,
        );
      for (let x of [-3, -1.56, 1.78, 3])
        box(stain, x, 1.76, -2.54, 0.18, 3.7, 0.27);
      for (let y of [0.15, 2.4, 3]) box(stain, 0, y, -2.58, 7, 0.2, 0.23);
      for (let i = 0; i < 25; i++)
        box(stain, -3.03 + i * 0.26, 0.001, 0, 0.009, 0.003, 8);
      for (let i = 0; i < 14; i++)
        box(
          wood,
          2.2,
          0.12 + (i % 4) * 0.174,
          -1.66 + Math.floor(i / 4) * 0.2,
          0.83,
          0.154,
          0.16,
        );
      if (loc === "hearth") {
        for (let i = 0; i < 15; i++) {
          let t = (i * PI * 2) / 15;
          lump(
            stone,
            -1.25 + 0.43 * cos(t),
            0.112,
            0.85 + 0.36 * sin(t),
            0.135,
            0.125,
            0.148,
          );
        }
        for (let j = 0; j < 8; j++) {
          let a = lump(
            new T.MeshBasicMaterial({ color: j % 2 ? 0xffac45 : 0xff682d }),
            -1.34 + r() * 0.23,
            0.19,
            0.77 + r() * 0.2,
            0.09,
            0.18,
            0.08,
          );
          actions.push((s) => {
            a.scale.y = 0.17 + 0.09 * sin(12 * s.t + j);
            a.position.y = 0.1 + a.scale.y;
          });
        }
      } else {
        const count = q.lock.food + q.lock.seed;
        for (let i = 0; i < count; i++) {
          let seed = i < q.lock.seed,
            j = seed ? i : i - q.lock.seed;
          bag(
            seed ? 1.03 + (j % 3) * 0.537 : -2.14 + (j % 5) * 0.54,
            Math.floor(j / (seed ? 3 : 5)) * 0.56,
            seed ? -1.49 : -1.11,
          );
        }
        if (k === "stores") {
          // Adjacent to the remaining ration sacks, just inside the granary.
          prop = V(-1.39, 0.67, -0.58);
          box(stain, -1.32, 0.358, -0.45, 1.88, 0.1, 0.57);
          for (let x of [-2.07, -0.58])
            box(wood, x, 0.165, -0.45, 0.1, 0.33, 0.42);
          const loaf = tag(
            obj(
              new RoundedBoxGeometry(0.48, 0.102, 0.31, 4, 0.03),
              crust,
              -1.46,
              0.46,
              -0.37,
            ),
            "bread",
          );
          for (let i = -1; i <= 1; i++)
            box(
              wood,
              -1.46 + 0.107 * i,
              0.509,
              -0.37,
              0.013,
              0.009,
              0.19,
            ).rotation.y = 0.36;
          for (let i = 0; i < 5; i++)
            box(
              i % 2 ? wood : stain,
              -0.97 + i * 0.13,
              0.807,
              -0.58,
              0.128,
              0.81,
              0.107,
            );
          box(oak, -0.71, 0.846, -0.516, 0.45, 0.39, 0.024);
          tag(box(steel, -0.71, 0.83, -0.486, 0.25, 0.27, 0.047), "lock");
          for (let d of [-1, 1])
            for (let e of [-1, 1])
              lump(
                iron,
                -0.71 + d * 0.098,
                0.83 + e * 0.11,
                -0.455,
                0.015,
                0.015,
                0.015,
              );
          lump(black, -0.71, 0.86, -0.453, 0.029, 0.029, 0.009);
          box(black, -0.71, 0.822, -0.452, 0.023, 0.067, 0.01);
        }
        if (q.lock.concealed)
          for (let i = 0; i < 32; i++)
            lump(
              straw,
              0.6 + r() * 1.9,
              r() * 1.1,
              -1.22 + r() * 0.42,
              0.43,
              0.24,
              0.21,
            );
        if (["seed", "last"].includes(k) && q.camera.coverage === "insert")
          prop = V(k === "seed" ? 1.56 : -1.66, 0.62, -1.14);
      }
    }
    if (loc === "door" || loc === "shutter") {
      const shutter = loc === "shutter";
      for (let side of [-1, 1])
        box(stone, side * 2.28, 1.5, -0.93, 3.06, 3.5, 0.45);
      const opening = ["open", "lock", "latch", "bolt", "knocks"].includes(k);
      if (!opening) box(stain, 0, 1.27, -1.33, 2, 3, 0.1);
      else {
        box(stain, 0, 1.4, -3.88, 4, 3.9, 0.22);
        for (let side of [-1, 1]) {
          box(wood, side * 1.24, 1.35, -2.31, 0.19, 3.24, 3.19);
          box(oak, side * 0.76, 1.23, -0.59, 0.082, 2.85, 0.12);
          box(wood, side * 0.63, 1.36, -3.71, 0.12, 3.15, 0.15);
        }
        box(wood, 0, 0.24, -2.14, 2.52, 0.24, 3);
        for (let i = 0; i < Math.min(6, q.lock.seed); i++)
          bag(-0.51 + (i % 3) * 0.54, 0.36 + Math.floor(i / 3) * 0.56, -2.59);
        const flame = new T.PointLight(0xffbc80, 3.1, 3, 2);
        flame.position.set(0.84, 1.58, -1.91);
        root.add(flame);
        actions.push(
          (s) => (flame.intensity = 2.6 + s.hearth.power + 0.12 * sin(s.t * 8)),
        );
      }
      let g = group(-0.76, 0, q.layout.back);
      for (let i = 0; i < 11; i++)
        box(
          i % 4 ? wood : stain,
          0.071 + i * 0.138,
          1.31,
          0,
          0.134,
          2.75,
          0.13,
          g,
        );
      for (let y of [0.44, 1.11, 1.88]) {
        box(iron, 0.51, y, 0.09, 0.98, 0.078, 0.045, g);
        for (let j = 0; j < 5; j++)
          lump(iron, 0.084 + j * 0.19, y, 0.118, 0.018, 0.018, 0.01, g);
      }
      box(oak, 0.999, 1.11, 0.101, 0.29, 0.32, 0.03, g);
      tag(box(steel, 0.999, 1.11, 0.129, 0.165, 0.219, 0.037, g), "lock");
      for (let x of [-0.058, 0.058])
        for (let y of [-0.085, 0.085])
          lump(iron, 0.999 + x, 1.11 + y, 0.157, 0.011, 0.011, 0.012, g);
      lump(black, 0.999, 1.126, 0.157, 0.023, 0.023, 0.009, g);
      box(black, 0.999, 1.094, 0.157, 0.014, 0.048, 0.013, g);
      const bar = box(stain, 0.74, 1.32, 0.13, 1.35, 0.139, 0.151, g);
      tag(bar, "bar");
      tag(g, "door");
      actions.push((s) => {
        bar.position.y =
          1.32 +
          (k === "open"
            ? 0.54 * smooth(0.02, 0.26, s.u)
            : k === "bolt"
              ? 0.25 * (1 - smooth(0.1, 0.48, s.u))
              : 0);
      });
      actions.push((s) => {
        const t = s.local / q.activity;
        const amount =
          k === "open"
            ? 1.49 * smooth(0.18, 0.91, t)
            : k === "latch" || k === "lock" || k === "knocks" || k === "bolt"
              ? 0.87 * smooth(0.67, 0.98, t)
              : 0;
        g.rotation.y = amount;
        if (["latch", "knocks"].includes(k))
          bar.position.y += 0.16 * smooth(0.52, 0.74, t);
        g.position.z =
          q.layout.back +
          q.impacts.reduce((a, f) => {
            let dt = s.frame - f;
            return (
              a +
              (dt >= 0 ? 0.042 * sin(dt * 1.3 + 0.7) * Math.exp(-dt / 6) : 0)
            );
          }, 0);
      });
      if (shutter) {
        for (let x of [-0.86, 0.86]) box(stain, x, 1.55, 0.48, 0.29, 3.1, 0.31);
        box(stone, 0, 0.76, 0.56, 2, 0.17, 0.49);
      }
      prop = V(0.195, k === "bolt" ? 1.31 : 1.1, -0.62);
      if (k === "lock") {
        let o = key(0.999, 1.12, 0.187);
        g.add(o);
        o.rotation.x = -1.4;
        actions.push((s) => (o.rotation.z = s.u * 1.54));
      }
    }
    if ((k === "salt" && loc === "shutter") || k === "return") {
      let o = tag(group(0, 0.86, 0.51), "box");
      for (let j of [-1, 1]) {
        box(wood, j * 0.118, 0.047, 0, 0.013, 0.087, 0.16, o);
        box(oak, 0, 0.047, j * 0.073, 0.238, 0.09, 0.012, o);
        box(iron, j * 0.082, 0.045, 0.082, 0.012, 0.09, 0.01, o);
      }
      box(stain, 0, 0.005, 0, 0.236, 0.014, 0.15, o);
      box(oak, 0, 0.164, -0.104, 0.25, 0.159, 0.013, o).rotation.x = -0.37;
      prop = V(0, 0.966, 0.5);
      if (k === "return")
        actions.push(
          (s) => (o.position.z = 0.71 - 0.36 * smooth(0.2, 0.76, s.u)),
        );
    }
    if (["necklace", "drop", "pass", "key"].includes(k)) {
      let o = key(0, 0, 0);
      if (k === "necklace") {
        o.position.set(0.05, 1.14, 0.076);
        prop = V(0.04, 1.06, 0.08);
        rod(stain, 0.05, 1.35, 0.076, 0.005, 0.35);
        actions.push((s) => (o.rotation.z = 0.086 * sin(s.t * 4)));
      } else if (k === "pass") {
        actions.push((s, camera) => {
          const hands = [false, true].map((second) => {
            const p = camera ? cast(s, camera, second) : pose(s, second),
              [x, y] = passTarget(s, p);
            return p.position(...p.local(x + 18, y + 12));
          });
          const u = smooth(0.44, 0.52, s.u);
          o.position.lerpVectors(hands[0], hands[1], u);
          o.position.z += 0.034;
          o.rotation.z = 0.105 * sin(s.t * 5);
        });
      } else {
        prop = V(0, h(0, 0) + 0.024, 0);
        actions.push((s) => {
          let u = k === "drop" ? smooth(0.08, 0.7, s.u) : 1;
          o.position.set(-0.068, prop.y + (1 - u) * 1.03, 0);
          o.rotation.set(1.57 * u, 0.63 * u, 1.7 * u);
        });
      }
    }
    if (loc === "creek") {
      let water = obj(
        new T.PlaneGeometry(11, 1.55, 100, 20).rotateX(-PI / 2),
        new T.MeshStandardMaterial({
          color:
            q.motif === "water" && q.camera.coverage === "insert"
              ? 0x8caaab
              : 0x48676d,
          metalness: 0.16,
          roughness: 0.22,
        }),
        0,
        0.147,
        -1.15,
      );
      let p = water.geometry.attributes.position;
      actions.push((s) => {
        for (let i = 0; i < p.count; i++)
          p.setY(i, 0.022 * sin(p.getX(i) * 9 + s.t * 5 + p.getZ(i) * 29));
        p.needsUpdate = true;
        water.geometry.computeVertexNormals();
      });
      for (let i = 0; i < 67; i++) {
        let x = r() * 9 - 4.5;
        lump(stone, x, 0.123, -0.45 - 0.13 * sin(x * 5), 0.17, 0.14, 0.18);
      }
      prop = V(0.4, 0.16, -1.02);
    }
    if (loc === "graves") {
      let count = k === "pair" ? 2 : k === "small" ? 3 : k === "many" ? 14 : 17;
      for (let i = 0; i < count; i++) {
        let x = (i % 6) * 0.97 - (count < 5 ? 0.52 : 2.45),
          z = (k === "survivors" ? -3.3 : -1.24) - Math.floor(i / 6) * 1.7;
        lump(stain, x, h(x, z), z, 0.405, 0.246, i === 2 ? 0.47 : 0.85);
        box(
          wood,
          x,
          h(x, z - 0.64) + 0.19,
          z - 0.64,
          0.135,
          0.66,
          0.069,
        ).rotation.z = (r() - 0.5) * 0.35;
      }
    }
    if (["crowd", "survivors", "watch", "birds", "mist"].includes(k)) {
      if (k === "birds")
        for (let i = 0; i < 7; i++) {
          let g = group(-3, 1.72 + i * 0.13, -2 - r() * 2);
          for (let side of [-1, 1]) {
            let a = box(black, 0.058 * side, 0, 0, 0.14, 0.018, 0.046, g);
            actions.push((s) => {
              g.position.x = -5 + i * 0.41 + 9 * s.u;
              a.rotation.z = side * sin(25 * s.t + i) * 0.8;
            });
          }
        }
      else if (k === "crowd" || k === "survivors") {
        for (let j = 0; j < (k === "survivors" ? 20 : 3); j++) {
          const c = canvas(180, 480),
            b = c.getContext("2d"),
            color = ["#43352d", "#564139", "#455151", "#816147"][j % 4];
          function ink(d, k) {
            let a = new Path2D(d);
            b.fillStyle = k;
            b.strokeStyle = "#221c20";
            b.lineWidth = 5;
            b.fill(a);
            b.stroke(a);
          }
          ink(
            "M49 287 L132 294 143 458 163 471 112 477 93 336 77 470 22 475 46 448Z",
            "#312829",
          );
          ink(
            "M71 71 Q27 83 26 172 L9 357 114 331 166 343 148 152 Q139 69 106 71Z",
            color,
          );
          ink("M45 74 Q31 9 90 4 Q129 8 138 76 L94 108Z", color);
          ink("M67 34 L113 29 122 59 100 86 77 73Z", "#ac7954");
          ink("M69 41 L115 37 109 48 80 50Z", "#2a2221");
          ink("M22 311 L78 104 54 291 126 178 80 317Z", "#27222477");
          let t = new T.CanvasTexture(c);
          t.colorSpace = T.SRGBColorSpace;
          let x = k === "survivors" ? (j % 10) * 0.59 - 2.7 : (j - 1) * 1.28,
            z = k === "survivors" ? -0.52 - Math.floor(j / 10) * 1.44 : -0.48,
            sz = 1.32 + r() * 0.49;
          obj(
            new T.PlaneGeometry(0.38 * sz, sz),
            new T.MeshLambertMaterial({
              map: t,
              alphaTest: 0.47,
              side: T.DoubleSide,
            }),
            x,
            h(x, z) + sz / 2,
            z,
          );
        }
      }
    }
    if (k === "riders" || k === "mule")
      for (let i = 0; i < (k === "riders" ? 4 : 1); i++) {
        let x = -2.64 + i * 1.62,
          z = -1.12 - i * 0.27;
        let o = horse(x, h(x, z), z, k === "riders");
        if (k === "mule") {
          for (let j = 0; j < 3; j++) {
            const load = bag(0, 0, 0);
            load.rotation.z = 1.45;
            actions.push((s) => {
              const px = x + 3.32 * s.u;
              load.position.set(
                px + 0.19,
                h(px, z) + 0.99 + j * 0.18 + 0.035 * sin(s.t * 7),
                z + 0.14 - j * 0.12,
              );
            });
          }
        }
        actions.push((s) => {
          o.position.x = x + 0.32 * s.u + (k === "mule" ? s.u * 3 : 0);
          o.position.y = h(o.position.x, z) + 0.86 + 0.035 * sin(s.t * 7 + i);
        });
      }
    if (
      ["wheat", "frost", "plant"].includes(k) &&
      q.camera.coverage === "insert"
    ) {
      prop = V(0, 0.455, 0);
      for (let i = 0; i < 47; i++) {
        let x = r() * 1.1 - 0.55,
          z = -r() * 0.77,
          l = 0.23 + r() * 0.31;
        tag(rod(k === "frost" ? pale : flour, x, l / 2, z, 0.004, l), "crop");
        for (let j = 0; j < 12; j++)
          tag(
            lump(
              k === "frost" && j % 3 === 0 ? pale : amber,
              x + ((j % 2) - 0.5) * 0.014,
              l + j * 0.009,
              z,
              0.008,
              0.016,
              0.005,
            ),
            "crop",
          );
      }
    }
    if (k === "spill" || k === "drop") {
      for (let side of [-1, 1]) {
        const x = 0.17 * side + (k === "spill" ? 0.31 : 0);
        const boot = group(x, 0, -0.147);
        box(stain, 0, 0.041, 0, 0.127, 0.073, 0.24, boot);
        lump(cloth, 0, 0.061, 0.075, 0.071, 0.046, 0.087, boot);
        rod(stain, 0, 0.19, -0.049, 0.079, 0.3, boot);
        rod(cloth, 0, 0.48, -0.049, 0.088, 0.42, boot);
        for (let j = 0; j < 5; j++)
          rod(
            wood,
            0,
            0.157 + j * 0.039,
            -0.049,
            0.083,
            0.016,
            boot,
          ).rotation.z = side * 0.18;
        boot.rotation.y = 0.42 * side;
      }
    }
    if (k === "spill") {
      bag(-0.47, 0, -0.15);
      kernels(0, 0.017, -0.25, true);
      prop = V(0, 0.17, 0);
    }
    if (k === "ergot" || k === "rye") {
      for (let side of [-1, 1]) {
        box(wood, side * 0.56, 0.259, 0, 0.106, 0.518, 0.57);
        box(wood, side * 0.214, 0.69, 0, 0.019, 0.137, 0.29);
        box(iron, side * 0.15, 0.667, 0.143, 0.023, 0.135, 0.011);
      }
      box(wood, 0, 0.833, -0.182, 0.452, 0.258, 0.032).rotation.x = -0.24;
      box(wood, 0, 0.69, 0.13, 0.44, 0.072, 0.025);
      box(wood, 0, 0.54, 0, 1.7, 0.11, 0.82);
      box(stain, 0, 0.64, 0, 0.43, 0.1, 0.26);
      kernels(0, 0.69, -0.082, false, true);
      prop = V(0, 0.717, 0);
    }
    if (k === "bread" || k === "bowl" || k === "harvest") {
      let y = k === "bread" ? 0.73 : 0.74;
      box(wood, 0, y - 0.083, 0.46, 1.54, 0.116, 0.5);
      for (let x of [-0.64, 0.64])
        for (let z of [0.29, 0.63]) box(stain, x, 0.32, z, 0.077, 0.64, 0.077);
      if (k === "bread")
        tag(
          obj(
            new RoundedBoxGeometry(0.29, 0.073, 0.195, 3, 0.021),
            crust,
            0,
            y + 0.022,
            0.5,
          ),
          "bread",
        );
      else {
        obj(
          new T.CylinderGeometry(0.19, 0.113, 0.134, 16),
          wood,
          0,
          y + 0.04,
          0.51,
        );
        lump(flour, 0, y + 0.11, 0.51, 0.173, 0.038, 0.166);
      }
      prop = V(0, y + 0.07, 0.51);
    }
    if (k === "bread" || k === "stores") {
      const store = k === "stores",
        y = store ? 0.512 : 0.79,
        x = store ? -1.46 : 0,
        z = store ? -0.37 : 0.5;
      const rr = mulberry32(81);
      for (let i = 0; i < 68; i++) {
        const dx = (rr() - 0.5) * (store ? 0.42 : 0.246),
          dz = (rr() - 0.5) * (store ? 0.25 : 0.15);
        lump(
          i % 4 ? burlap : flour,
          x + dx,
          y,
          z + dz,
          0.002 + 0.007 * rr(),
          0.0035,
          0.005,
        );
      }
      for (let i = 0; i < 16; i++)
        lump(
          crust,
          x + rr() * 0.24 - 0.12,
          store ? 0.413 : 0.708,
          z + (store ? 0.178 : 0.124) + rr() * 0.036,
          0.006,
          0.005,
          0.008,
        );
    }
    if (k === "water" && q.camera.coverage === "insert") {
      let coat = tag(
        lump(burlap, 0.45, 0.165, -1.2, 0.52, 0.129, 0.22),
        "coat",
      );
      lump(black, 0.96, 0.178, -1.24, 0.136, 0.117, 0.13);
      for (let j of [-1, 1])
        lump(burlap, 0.04, 0.17, -1.2 + j * 0.082, 0.39, 0.089, 0.081);
      actions.push((s) => (coat.position.y = 0.173 + 0.01 * sin(s.t * 2)));
    }
    if (k === "bowl" && q.act === 6) {
      obj(
        new T.CylinderGeometry(0.154, 0.099, 0.12, 16),
        wood,
        0.39,
        0.779,
        0.49,
      );
      lump(flour, 0.39, 0.836, 0.49, 0.141, 0.031, 0.141);
    }
    if (k === "watch") {
      for (let j = 0; j < 3; j++) {
        let x = -1 + j * 0.9;
        box(wood, x, 1, -1.8, 0.86, 2.4, 0.13);
        if (j !== 1) box(stain, x, 1.37, -1.715, 0.65, 0.62, 0.08);
      }
      box(oak, 0, 1.37, -1.66, 0.64, 0.77, 0.016);
      tag(box(black, 0, 1.37, -1.627, 0.48, 0.58, 0.07), "crack");
      for (let x of [-0.068, 0.068])
        lump(pale, x, 1.39, -1.58, 0.028, 0.009, 0.009);
    }
    if (k === "blanket") {
      box(stain, 0, 0.236, -0.061, 1.87, 0.42, 0.72);
      // A woven pall drapes over the bier. Two darker shuttle stripes follow its folds.
      const wool = new T.PlaneGeometry(1.94, 1.28, 120, 52),
        p = wool.attributes.position,
        colors = [];
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i),
          z = p.getY(i),
          edge = Math.abs(z),
          fold = 0.017 * cos(28 * x + 5 * z) + 0.013 * sin(46 * x - 3 * z);
        const rise =
          0.24 * Math.exp(-(((x + 0.29) / 0.58) ** 2)) +
          0.19 * Math.exp(-(((x + 0.754) / 0.122) ** 2)) +
          0.085 * Math.exp(-(((x - 0.68) / 0.29) ** 2));
        const top = 0.48 + rise * Math.exp(-((z / 0.293) ** 2)) + fold;
        p.setXYZ(
          i,
          x,
          top - Math.max(0, edge - 0.42) * 1.27,
          Math.sign(z) * Math.min(0.43 + fold, edge) - 0.061,
        );
        const stripe = Math.abs(Math.abs(x) - 0.81);
        const color = new T.Color(
          stripe < 0.024 || (stripe > 0.047 && stripe < 0.062)
            ? 0x52463a
            : 0x8b7d6a,
        );
        colors.push(color.r, color.g, color.b);
      }
      wool.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
      wool.computeVertexNormals();
      tag(
        obj(
          wool,
          new T.MeshStandardMaterial({
            vertexColors: true,
            side: T.DoubleSide,
            roughness: 1,
          }),
          0,
          0,
          0,
        ),
        "blanket",
      );
    }
    if (k === "lines")
      for (let j of [0, 1])
        box(
          black,
          -0.37 + j * 0.126,
          0.013,
          0.48,
          0.02,
          0.009,
          0.41,
        ).rotation.y = 0.19;
    if (k === "bark") rod(wood, 0.4, 0.22, 0.64, 0.21, 2.81).rotation.z = 1.52;
    return { prop, actions };
  }
  let last;
  const stage = (s, yaw = null) => {
    let q = s.shot;
    if (q !== last) {
      if (last) {
        root.traverse((o) => {
          o.geometry?.dispose();
          if (o.isLight) o.dispose();
          if (o.isInstancedMesh) o.dispose();
          if (
            o.material &&
            !Object.values(mats).includes(o.material) &&
            ![
              flour,
              amber,
              pale,
              black,
              cloth,
              burlap,
              crust,
              oak,
              steel,
            ].includes(o.material) &&
            !o.material.map
          )
            o.material.dispose();
          if (o.material?.map?.isCanvasTexture && o.material?.alphaTest) {
            o.material.map.dispose();
            o.material.dispose();
          }
        });
        root.clear();
      }
      build(q);
      last = q;
    }
    for (let fn of actions) fn(s, yaw);
    fire.position.set(s.hearth.x, s.hearth.y, s.hearth.z);
    fire.intensity = s.hearth.power;
    return prop;
  };
  stage.root = root;
  return stage;
}
