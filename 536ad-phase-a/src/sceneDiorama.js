import { inkShadow } from "./inkShadow.js";
import { bible } from "./presets.js";
import { direct, cast } from "./cameraDirector.js";
import { sets } from "./sets.js";
import { pose } from "./acting.js";
import { indoor } from "./worldState.js";
import { printPass } from "./post.js";
import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import {
  cos,
  sin,
  PI,
  abs,
  STEP,
  getTerrainHeight as H,
  heightSample,
  lateral,
  mulberry32,
  smooth,
} from "./worldState.js";
import { surface } from "./texturesProcedural.js";
import { skyDome } from "./skyShader.js";
import { createKeeper } from "./characterRig2D.js";
import { makeWeather, PRESETS } from "./weatherEngine.js";

export function createDiorama(renderer) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(
      (2 * Math.atan(20.25 / 70) * 180) / PI,
      16 / 9,
      0.04,
      125,
    );
  scene.fog = new T.FogExp2(0xa3abb3, 0.04);
  const r = mulberry32(536),
    V = (...v) => new T.Vector3(...v),
    C = (x) => new T.Color(x);
  const sun = new T.DirectionalLight(),
    fill = new T.HemisphereLight(0xbecfe1, 0x7e6450),
    edge = new T.DirectionalLight(0xc6dcff, 0.57);
  sun.castShadow = true;
  const shadowSize = renderer.domElement.width <= 480 ? 768 : 2048;
  sun.shadow.mapSize.set(shadowSize, shadowSize);
  Object.assign(sun.shadow.camera, {
    left: -6,
    right: 6,
    bottom: -4,
    top: 5,
    near: 1,
    far: 30,
  });
  sun.shadow.normalBias = 0.008;
  sun.shadow.bias = -0.00017;
  edge.position.set(-4, 2, -4);
  scene.add(sun, fill, edge, sun.target);
  const sky = skyDome(scene),
    weather = makeWeather(scene),
    finish = printPass(renderer);
  const actors = [createKeeper(), createKeeper()];
  scene.add(...actors.map((a) => a.group));
  const landscape = new T.Group(),
    forest = new T.Group();
  scene.add(landscape, forest);
  const mud = surface("mud"),
    stone = surface("stone"),
    wood = surface("wood"),
    straw = surface("thatch");
  const stain = wood.clone();
  stain.color.set(0x644834);
  const iron = new T.MeshStandardMaterial({
    color: 0x292729,
    roughness: 0.55,
    metalness: 0.55,
  });
  const recess = new T.MeshLambertMaterial({ color: 0x170f0b });
  function mesh(g, m, cast = true) {
    let o = new T.Mesh(g, m);
    o.castShadow = cast;
    o.receiveShadow = true;
    landscape.add(o);
    return o;
  }
  const land = new T.PlaneGeometry(24, 20, 24 / STEP, 20 / STEP)
    .rotateX(-PI / 2)
    .translate(0, 0, -4);
  const points = land.attributes.position,
    colors = [];
  for (let i = 0; i < points.count; i++) {
    let x = points.getX(i),
      z = points.getZ(i),
      d = abs(lateral(x, z));
    points.setY(i, heightSample(x, z));
    land.attributes.uv.setXY(i, x * 0.54, z * 0.54);
    let tint = C(0xffeede).lerp(C(0x8a904f), smooth(0.9, 1.45, d + r() * 0.19));
    colors.push(
      ...tint
        .multiplyScalar(
          (0.78 + r() * 0.31) *
            (0.61 + 0.39 * smooth(0.01, 0.14, abs(d - 0.59))),
        )
        .toArray(),
    );
  }
  land.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  land.computeVertexNormals();
  mud.vertexColors = true;
  mesh(land, mud, false).userData.focal = "lane";
  const groundInk = inkShadow(mud, actors[0].sprite);
  // Merge static carpentry and masonry by material. Stone courses get independent chipped corners.
  const batches = new Map();
  function part(g, m, x, y, z, rotation = [0, 0, 0], matrix = null) {
    if (g.index) g = g.toNonIndexed();
    if (m === stone) {
      let pos = g.attributes.position,
        uv = g.attributes.uv;
      for (let j = 0; j < pos.count; j++) {
        let a = pos.getX(j),
          b = pos.getY(j),
          c = pos.getZ(j);
        pos.setXYZ(
          j,
          a + 0.009 * sin(27 * b + 19 * c + y),
          b + 0.008 * cos(a * 24 + 15 * c + x),
          c + 0.012 * cos(33 * a + 21 * b + x),
        );
        uv.setXY(j, uv.getX(j) * 0.64 + x, uv.getY(j) * 0.42 + y);
      }
      g.computeVertexNormals();
    }
    g.rotateX(rotation[0]);
    g.rotateY(rotation[1]);
    g.rotateZ(rotation[2]);
    g.translate(x, y, z);
    if (matrix) g.applyMatrix4(matrix);
    if (!batches.has(m)) batches.set(m, []);
    batches.get(m).push(g);
  }
  function beam(m, a, b, radius) {
    let delta = b.clone().sub(a),
      g = new T.CylinderGeometry(0.82 * radius, radius, delta.length(), 8);
    g.applyQuaternion(
      new T.Quaternion().setFromUnitVectors(V(0, 1, 0), delta.normalize()),
    );
    part(g, m, ...a.clone().lerp(b, 0.5).toArray());
  }
  function house(x, z, yaw, granary) {
    const at = new T.Matrix4()
      .makeRotationY(yaw)
      .setPosition(x, H(x, z) - 0.02, z);
    if (granary) at.scale(V(0.84, 1, 0.86));
    const box = (m, i, j, k, w, h, d, tilt = 0, bevel = 0) =>
      part(
        bevel
          ? new RoundedBoxGeometry(w, h, d, 1, bevel)
          : new T.BoxGeometry(w, h, d),
        m,
        i,
        j,
        k,
        [0, 0, tilt],
        at,
      );
    box(recess, 0, 1, -1.75, 3.32, 2.75, 3.07);
    for (let row = -2; row < 11; row++) {
      let y = 0.224 * row + 0.11;
      for (let [left, right] of row < 9
        ? [
            [-1.71, -0.64],
            [0.64, 1.71],
          ]
        : [[-1.71, 1.71]]) {
        for (let i = left; i < right - 0.01;) {
          let w = 0.27 + 0.31 * r();
          if (right - i < w + 0.18) w = right - i;
          box(
            stone,
            i + w / 2,
            y,
            -0.135 + r() * 0.047,
            w - 0.007,
            0.219,
            0.32,
            0.057 * (r() - 0.5),
            0.034,
          );
          i += w;
        }
      }
      for (let j = 0; j < 6; j++)
        box(
          stone,
          -1.64,
          y,
          -0.55 - j * 0.509,
          0.27,
          0.221,
          0.505,
          0.02 * (r() - 0.5),
          0.031,
        );
    }
    for (let sign of [-1, 1]) {
      box(wood, sign * 0.628, 1.035, 0.04, 0.148, 2.18, 0.25, 0, 0.01);
      box(stain, sign * 1.64, 1.22, 0.046, 0.144, 2.55, 0.16);
    }
    box(wood, 0, 2.084, 0.05, 1.65, 0.186, 0.286, 0, 0.017);
    box(stone, 0, 0.028, 0.19, 1.49, 0.151, 0.58, 0, 0.034);
    if (granary)
      for (let k = 0; k < 3; k++)
        box(
          stone,
          -0.15 - k * 0.25,
          -0.01 - k * 0.015,
          0.73 + k * 0.47,
          1.62,
          0.118,
          0.48,
          0.008,
          0.032,
        );
    for (let j = 0; j < 7; j++)
      box(
        j % 3 === 1 ? stain : wood,
        -0.474 + j * 0.158,
        1,
        -0.12,
        0.154,
        1.978,
        0.115,
        0,
        0.006,
      );
    for (let y of [0.42, 1.57]) {
      box(iron, -0.202, y, -0.032, 0.776, 0.079, 0.04);
      box(iron, -0.586, y, 0.012, 0.065, 0.19, 0.145);
      for (let i = 0; i < 4; i++)
        part(
          new T.IcosahedronGeometry(0.022),
          iron,
          -0.49 + i * 0.19,
          y,
          -0.008,
          undefined,
          at,
        );
    }
    box(iron, 0.377, 0.96, -0.035, 0.122, 0.252, 0.046);
    part(
      new T.TorusGeometry(0.069, 0.013, 7, 20),
      iron,
      0.377,
      0.948,
      0.012,
      undefined,
      at,
    );
    box(stain, 0, 2.407, 0.048, 3.83, 0.15, 0.234);
    for (let j = -12; j <= 12; j++) {
      let h = 1.21 - 0.088 * abs(j);
      box(
        j % 4 ? wood : stain,
        j * 0.137,
        2.44 + h / 2,
        -0.063,
        0.134,
        h,
        0.132,
      );
    }
    for (let side of [-1, 1]) {
      for (let i = 0; i < 9; i++)
        box(
          granary ? stone : straw,
          side * 1.014,
          3.036,
          0.41 - i * 0.493,
          2.443,
          0.19 + r() * 0.054,
          0.516,
          -side * 0.558,
          0.011,
        );
      box(stain, side * 1.014, 2.94, 0.657, 2.456, 0.166, 0.165, -side * 0.558);
      if (!granary)
        for (let j = 0; j < 85; j++)
          box(
            straw,
            side * 2.04,
            2.36,
            0.58 - j * 0.05,
            0.1,
            0.19 + r() * 0.26,
            0.049,
            -side * 0.48,
          );
    }
    box(stain, 0, 3.71, -1.53, 0.19, 0.16, 4.5);
    if (granary) {
      for (let i = 0; i < 29; i++) {
        let row = Math.floor(i / 6),
          u = -1.58 + (i % 6) * 0.151 + 0.025 * row,
          h = 0.122 + row * 0.133,
          d = 0.46 + r() * 0.126;
        part(
          new T.CylinderGeometry(0.073, 0.079, d, 10),
          stain,
          u,
          h,
          d / 2 + 0.09,
          [PI / 2, 0, 0],
          at,
        );
        part(
          new T.CylinderGeometry(0.062, 0.064, 0.014, 10),
          wood,
          u,
          h,
          d + 0.096,
          [PI / 2, 0, 0],
          at,
        );
      }
    } else box(stone, -0.77, 3.22, -2, 0.44, 1.48, 0.47, 0, 0.038);
  }
  bible.layouts.lane.houses.forEach((args, i) => house(...args, i === 0));
  function post(x, z, h, w) {
    let y = H(x, z);
    part(
      new RoundedBoxGeometry(w, h + 0.15, w * 0.92, 1, 0.014),
      stain,
      x,
      y + (h - 0.15) / 2,
      z,
      [0.035, 0.14, -0.05],
    );
    return V(x, y, z);
  }
  // The nearest upright starts left of the figure and slides out of frame.
  const [upright, rail] = bible.layouts.lane.foregroundTimber;
  post(...upright);
  for (let j = 0; j < 2; j++)
    beam(
      stain,
      V(rail[0], 0.52 + 0.45 * j, rail[1]),
      V(rail[2], 0.48 + 0.45 * j, rail[3]),
      0.059,
    );
  let prev;
  for (let i = 0; i < 12; i++) {
    let x = -6 + i * 0.71,
      z = -1.77 - 0.245 * x + 0.13 * sin(x * 2);
    if (i === 10) break;
    let p = post(x, z, 0.68 + 0.23 * r(), 0.113);
    if (prev)
      for (let h of [0.31, 0.58])
        beam(
          wood,
          prev.clone().add(V(0, h, 0)),
          p.clone().add(V(0, h + 0.04, 0)),
          0.034,
        );
    prev = p;
  }
  for (let i = 0; i < 1130; i++) {
    let x = r() * 11 - 5.5,
      z = r() * 8 - 5,
      d = abs(lateral(x, z));
    if (d < 0.225) continue;
    let w = 0.008 + r() ** 3 * (d < 1 ? 0.046 : 0.113);
    part(
      new T.DodecahedronGeometry(w).scale(1, 0.47, 0.71),
      r() < 0.54 ? stone : stain,
      x,
      H(x, z),
      z,
      [0, r() * PI, 0],
    );
  }
  for (let [m, list] of batches)
    mesh(mergeGeometries(list), m).userData.focal = "village";
  // Three overlapping, ridged valley walls. The near slope has individual firs.
  for (let j = 0; j < 3; j++) {
    let z = -14 - j * 10,
      g = new T.PlaneGeometry(110, 1, 1370, 14),
      p = g.attributes.position;
    for (let k = 0; k < p.count; k++) {
      let x = p.getX(k),
        u = p.getY(k) + 0.5;
      let y =
        2.34 +
        j * 1.63 +
        (0.77 + j * 0.39) * sin(0.31 * x + j * 4) +
        0.39 * cos(x * 1.1 + j) +
        0.14 * sin(x * 3.7) +
        r() * 0.083 +
        0.038 * sin(26 * x + j) +
        0.093 * sin(9 * x + j * 8) +
        0.18 * sin(4.7 * x + j * 6);
      p.setXYZ(
        k,
        x,
        -4 + u * (y + 4),
        z - 4 * u + 0.85 * sin(0.82 * x + j) + r() * 0.37,
      );
    }
    g.computeVertexNormals();
    mesh(
      g,
      new T.MeshLambertMaterial({
        color: [0x465552, 0x687780, 0x75818b][j],
        flatShading: false,
      }),
      false,
    );
  }
  const gust = { value: new T.Vector2() },
    clock = { value: 0 };
  function foliage(pines) {
    let xyz = [],
      colors = [],
      bend = [];
    function tri(a, b, c, color, wa, wb, wc) {
      xyz.push(...a, ...b, ...c);
      bend.push(wa, wb, wc);
      for (let k of [0.48, 0.78, 1.1])
        colors.push(...color.clone().multiplyScalar(k).toArray());
    }
    if (pines) {
      for (let j = 0; j < 310; j++) {
        let x = r() * 46 - 23,
          z = -9 - r() * 11,
          h = 1.7 + r() * 4.1,
          y = -0.7 + 0.49 * sin(x * 0.9);
        if (x > -1.7 && x < 6.5) h *= 0.55;
        let needles = mulberry32(901 + j);
        let c = C(0x253631).multiplyScalar(0.62 + r());
        for (let k = 0; k < 50; k++) {
          let u = k / 53,
            ang = 2.4 * k,
            w = (1 - u) * h * (0.068 + 0.193 * r()),
            b = y + h * u;
          // Split branch tips and drooping sprays break up the fir contour.
          for (let side of [-1, 1]) {
            const spread = w * (0.7 + needles() * 0.88) * side,
              dip = h * (0.011 + 0.052 * needles()),
              depth = z + 0.15 * cos(ang);
            tri(
              [x, b + 0.071 * h, z],
              [x + spread * 0.55, b, depth],
              [x + spread, b - dip, depth],
              c,
              u * 0.15,
              u * 0.16,
              u * 0.17,
            );
            tri(
              [x + spread * 0.41, b + 0.031 * h, depth],
              [x + spread * 0.73, b - dip * 0.41, depth],
              [x + spread * 0.84, b - dip * 1.6, depth],
              c,
              u * 0.16,
              u * 0.17,
              u * 0.17,
            );
          }
          tri(
            [x + w * cos(ang), b, z + w * sin(ang)],
            [x + w * cos(ang + 2), b - 0.18, z + w * sin(ang + 2)],
            [x, b + h * (0.086 + r() * 0.104), z],
            c,
            u * 0.15,
            u * 0.15,
            (u + 0.16) * 0.15,
          );
        }
      }
    } else {
      for (let i = 0; i < 6000; i++) {
        let x = r() * 13 - 6,
          z = r() * 11 - 6,
          d = abs(lateral(x, z));
        if (d < 0.88 + 0.34 * r() || (x > 1.65 && z < 0.32)) continue;
        let near = z > 2.25;
        let corridor = x > -1.97 && x < 2.28;
        if (corridor && z > 2.82) continue;
        let y = H(x, z) - 0.025,
          h =
            (0.13 + 0.48 * r() ** 2) *
            (corridor && z > 0 ? 0.3 : near ? 1.76 : 1),
          w = (r() - 0.59) * h * 0.43;
        let color = C(near ? 0x584127 : 0xaa8852).multiplyScalar(
          0.42 + r() * 0.75,
        );
        for (let k = 0; k < 4; k++) {
          let dx = (r() - 0.5) * 0.33 * h;
          tri(
            [x - 0.008, y, z],
            [x + 0.008, y, z],
            [x + dx, y + h * (0.46 + 0.32 * r()), z + 0.035],
            color,
            0,
            0,
            h * 0.088,
          );
        }
        if (i % 3 !== 0) continue;
        let stem = (u, dx = 0) => [x + w * u + dx, y + h * u, z];
        tri(
          stem(0, -0.004),
          stem(0, 0.004),
          stem(1, 0.002),
          color,
          0,
          0,
          h * 0.19,
        );
        tri(
          stem(0, -0.004),
          stem(1, -0.002),
          stem(1, 0.002),
          color,
          0,
          h * 0.19,
          h * 0.19,
        );
        for (let j = 0; j < 9; j++) {
          let a = 0.84 + 0.019 * j,
            side = j % 2 ? 1 : -1;
          tri(
            stem(a, -0.004),
            stem(a, 0.005),
            stem(a + 0.07, side * 0.016),
            color,
            a * h * 0.19,
            a * h * 0.19,
            (a + 0.07) * h * 0.19,
          );
        }
      }
    }
    let g = new T.BufferGeometry();
    for (let [k, a, n] of [
      ["position", xyz, 3],
      ["color", colors, 3],
      ["bend", bend, 1],
    ])
      g.setAttribute(k, new T.Float32BufferAttribute(a, n));
    g.computeVertexNormals();
    let m = new T.MeshLambertMaterial({
      side: T.DoubleSide,
      vertexColors: true,
    });
    m.onBeforeCompile = (shader) => {
      shader.uniforms.gust = gust;
      shader.uniforms.clock = clock;
      shader.vertexShader =
        "uniform vec2 gust; uniform float clock; attribute float bend;\n" +
        shader.vertexShader.replace(
          "#include <begin_vertex>",
          "vec3 transformed=position; transformed.xz+=gust*bend*(1.0+.33*sin(position.x*3.+position.z*1.5+clock*3.));",
        );
    };
    let o = mesh(g, m, false);
    if (!pines) forest.add(o);
  }
  foliage(false);
  foliage(true);

  const stage = sets(scene, { wood, stain, stone, iron, straw });
  actors.forEach((a, i) => (a.sprite.userData.focal = i ? "partner" : "lead"));
  // Thin suspended dust behind the actors, lit by the opening at frame right.
  const voile = mesh(
    new T.PlaneGeometry(10, 4),
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { time: clock, amount: { value: 0 } },
      vertexShader:
        "varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
      fragmentShader: `varying vec2 v;uniform float time,amount;void main(){
     float a=sin(22.*v.x-5.*v.y+.26*time)*.18+.63;
     gl_FragColor=vec4(.31,.34,.36,amount*a*smoothstep(.02,.32,v.y)*(1.-smoothstep(.5,.93,v.y)));}`,
    }),
    false,
  );
  scene.add(voile);
  voile.position.set(0, 1.46, -2.19);
  const windowLight = new T.DirectionalLight(0xffdfb5, 0);
  scene.add(windowLight);
  windowLight.position.set(5, 3, 1.45);

  renderer.autoClear = false;
  return (s, world) => {
    const { p, shot: q } = s,
      room = indoor(q);
    const prop = stage(s);
    const info = direct(camera, s, pose(s), prop);
    landscape.visible = !room;
    forest.visible = !room && !["door", "shutter"].includes(q.set);
    if (q.motif === "pass") stage(s, camera);
    stage.root.traverse((o) => {
      if (o.material?.alphaTest && o.geometry.type === "PlaneGeometry")
        o.rotation.y = Math.atan2(
          camera.position.x - o.position.x,
          camera.position.z - o.position.z,
        );
    });
    actors.forEach((actor, i) => actor.redraw(s, cast(s, camera, i === 1)));
    groundInk(s);
    const veil =
      q.lock.veil ??
      q.scene.veil ??
      (room ? (q.set === "hearth" ? 0.1 : 0.13) : 0);
    voile.visible = veil > 0;
    voile.position.z =
      q.set === "door"
        ? -0.38
        : q.set === "field"
          ? -0.88
          : veil > 0.2
            ? -0.32
            : -2.19;
    voile.material.uniforms.amount.value = veil;
    windowLight.intensity =
      q.lock.reflectanceBoost ??
      q.scene.bounce ??
      (room ? 1.63 : ["shutter", "door"].includes(q.set) ? 1.72 : 0.0);
    sun.position.set(...s.sun.direction).multiplyScalar(12);
    sun.intensity = s.sun.power;
    sun.color.set(s.sun.color);
    fill.intensity = room
      ? 1.02
      : q.set === "door" || q.set === "shutter"
        ? 1.04
        : p.fill * 1.25;
    fill.color.set(p.sky).lerp(C(0xe6ecff), 0.66);
    edge.intensity = p.fill * 0.39;
    mud.roughness = p.rough;
    stone.roughness = 0.46 + p.rough * 0.49;
    mud.color.set(0xffffff).lerp(C(0x8a8180), p.rain);
    mud.emissive.set(0x697888).multiplyScalar(p.snow);
    gust.value.set(s.wind.x, s.wind.z);
    clock.value = s.t;
    weather(s, world);
    sky(s, camera);
    finish(scene, camera, info, s);
    return { ...info, camera, scene, stage, actors };
  };
}
