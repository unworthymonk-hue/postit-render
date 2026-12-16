import { bible } from "./presets.js";
import { WorldState, timeline } from "./worldState.js";
import { direct, cast } from "./cameraDirector.js";
import { sets } from "./sets.js";
import { pose } from "./acting.js";
import * as T from "three";
import { labels } from "./measure.js";
const degrees = 180 / Math.PI;
const V = (x, y, z) => new T.Vector3(x, y, z);
const square = [
  [-1, -1],
  [1, -1],
  [1, 1],
  [-1, 1],
];
export function geometryQC() {
  const w = new WorldState(),
    cam = new T.PerspectiveCamera(35, 16 / 9, 0.04, 125);
  const scene = new T.Scene();
  // Set geometry is identical to the live scene. No texture baking or GPU draws required.
  const mats = Object.fromEntries(
    ["wood", "stain", "stone", "iron", "straw"].map((k) => [
      k,
      new T.MeshStandardMaterial(),
    ]),
  );
  const stage = sets(scene, mats);
  const rows = [];
  const [[px, pz, ph, pw], [ax, az, bx, bz]] =
    bible.layouts.lane.foregroundTimber;
  const timber = [
    new T.Box3(V(px - pw, -0.6, pz - pw), V(px + pw, ph + 0.6, pz + pw)),
    new T.Box3(V(ax - 0.08, 0.37, bz - 0.08), V(bx + 0.08, 1.1, az + 0.08)),
  ];

  for (const q of timeline.shots) {
    let stats = {
      id: q.id,
      frames: q.end - q.start,
      angle: 0,
      axis: 0,
      clearance: Infinity,
      settle: 0,
      margin: Infinity,
      headroom: Infinity,
      mode: q.camera.coverage,
      hold: q.hold,
      issues: [],
    };
    const warn = (msg, f) => {
      if (!stats.issues.some((e) => e.msg === msg))
        stats.issues.push({ msg, f });
    };
    let previous,
      cards = [],
      barriers = [],
      props = [],
      last;
    for (let f = q.start; f < q.end; f++) {
      const s = w.sample(f),
        prop = stage(s);
      const info = direct(cam, s, pose(s), prop);
      if (q.motif === "pass") stage(s, cam);
      if (f === q.start) {
        stage.root.traverse((o) => {
          if (o.userData.focal && labels(q).includes(o.userData.focal))
            props.push(o);
          if (!o.isMesh) return;
          if (o.material.alphaTest && o.geometry.type === "PlaneGeometry")
            cards.push(o);
          if (
            o.parent.userData.focal === "door" ||
            o.geometry.type === "BoxGeometry"
          )
            barriers.push(o);
        });
      }
      if (!["granary", "hearth"].includes(q.set))
        for (let box of timber) {
          let d = box.distanceToPoint(cam.position) - cam.near;
          stats.clearance = Math.min(stats.clearance, d);
          if (d < 0.08) warn("foreground timber", f);
        }
      const axis = Math.abs(info.yaw * degrees);
      stats.axis = Math.max(stats.axis, axis);
      if (axis >= 15) warn("camera axis", f);
      const view = cam.matrixWorldInverse;
      function clearance(pt) {
        let d = -pt.clone().applyMatrix4(view).z - cam.near;
        stats.clearance = Math.min(stats.clearance, d);
        if (d < 0.08) warn("near plane", f);
      }
      function sheet(origin, yaw, half, bottom, top) {
        const a =
          degrees *
          Math.abs(
            Math.atan2(cam.position.x - origin.x, cam.position.z - origin.z) -
              yaw,
          );
        stats.angle = Math.max(stats.angle, a);
        if (a >= 15) warn("card angle", f);
        for (const [dx, dy] of square)
          clearance(
            V(
              origin.x + dx * half * Math.cos(yaw),
              origin.y + (dy === 1 ? top : bottom),
              origin.z - dx * half * Math.sin(yaw),
            ),
          );
      }
      for (const o of cards) {
        o.rotation.y = Math.atan2(
          cam.position.x - o.position.x,
          cam.position.z - o.position.z,
        );
        const { width, height } = o.geometry.parameters;
        sheet(o.position, o.rotation.y, width / 2, -height / 2, height / 2);
      }
      const elements = [...cam.matrixWorld.elements, cam.fov, info.focus];
      if (previous && (q.camera.locked || f >= q.end - q.hold)) {
        let change = Math.max(
          ...elements.map((e, i) => Math.abs(e - previous[i])),
        );
        stats.settle = Math.max(stats.settle, change);
        if (change > 1e-10) warn("landing", f);
      }
      previous = elements;
      function frameBox(points, head = false) {
        const box = new T.Box3().setFromPoints(
          points.map((p) => p.clone().project(cam)),
        );
        let margin =
          Math.min(1 - box.max.x, 1 + box.min.x, 1 - box.max.y, 1 + box.min.y) /
          2;
        if (head)
          stats.headroom = Math.min(stats.headroom, (1 - box.max.y) / 2);
        stats.margin = Math.min(stats.margin, margin);
        if (margin < 0.012) warn(head ? "headroom" : "bounds", f);
      }
      const k = q.camera.coverage;
      for (const second of [false, true]) {
        const a = cast(s, cam, second);
        if (!a) continue;
        sheet(
          a,
          a.yaw,
          (512 * a.scale) / 460,
          (-96 * a.scale) / 460,
          (928 * a.scale) / 460,
        );
        if (k === "insert" || k === "tilt" || (second && k === "shoulder"))
          continue;
        const head = square.map(([dx, dy]) => {
          let x = dx * 59,
            y = -51 + dy * 72;
          let p = a.position(
            ...a.local(
              a.headX + x * Math.cos(a.pitch) - y * Math.sin(a.pitch),
              a.headY + x * Math.sin(a.pitch) + y * Math.cos(a.pitch),
            ),
          );
          return V(p.x, p.y, p.z);
        });
        frameBox(head, true);
        if (!["face", "shoulder"].includes(k) && q.set !== "shutter") {
          let base = a.feet.flatMap((p) => [
            V(p.x, p.y + p.lift, p.z),
            V(p.x + 0.19 * a.scale, p.y + p.lift, p.z),
          ]);
          frameBox([
            ...base,
            ...[-1, 1].map((i) =>
              V(a.x + i * 0.43 * a.scale, a.y + 0.76 * a.scale, a.z),
            ),
          ]);
        }
      }
      if (k === "tilt") {
        // Ground and sun are the two deliberate framing targets. During the move
        // the camera crosses the figure. Test start and completed hold separately.
        if (!s.local) frameBox([V(-0.22, 0, 0), V(0.22, 0.14, 0)]);
        else if (f >= q.end - q.hold)
          frameBox([cam.position.clone().add(V(0.012, 0.176, -1))]);
      } else if (k === "insert" || q.actor === "-") {
        const label = labels(q)[0];
        const group =
          q.motif === "stores" || label === "sack" || label === "crop";
        const reveal =
          ["bolt", "latch", "knocks", "lock", "open"].includes(q.motif) &&
          s.local > q.activity * 0.67;
        // Full world AABBs for discrete props. With grouped subjects use the
        // closest item to the composition anchor, i.e. the in-focus specimen.
        function projectObject(o) {
          o.updateWorldMatrix(true, true);
          const bb = new T.Box3().setFromObject(o, true);
          if (bb.isEmpty()) throw Error("Empty " + q.id);
          let pts = [];
          for (const x of [bb.min.x, bb.max.x])
            for (const y of [bb.min.y, bb.max.y])
              for (const z of [bb.min.z, bb.max.z]) pts.push(V(x, y, z));
          frameBox(pts);
        }
        if (reveal || label === "door") {
          // The leaf leaves the screen. The new target is the opening.
          const y = q.motif === "bolt" ? 1.31 : 1.1;
          frameBox(
            square.map(([i, j]) => V(0.23 + 0.084 * i, y + 0.072 * j, -0.62)),
          );
        } else if (group) {
          if (!last) {
            const candidates = props.filter((o) =>
              q.motif === "stores"
                ? o.userData.focal === "sack" && o.position.x < 0
                : label === "sack"
                  ? o.position.x > 0
                  : o.geometry.type !== "CylinderGeometry",
            );
            last = candidates.sort(
              (a, b) =>
                a.position.distanceTo(prop) - b.position.distanceTo(prop),
            )[0];
          }
          projectObject(last);
          if (q.motif === "stores")
            for (let o of props.filter((o) =>
              ["bread", "lock"].includes(o.userData.focal),
            ))
              projectObject(o);
        } else if (label === "bar") {
          const p = props[0];
          p.updateWorldMatrix(true, true);
          frameBox(
            square.map(([i, j]) =>
              p.localToWorld(V(0.17 + 0.097 * i, 0.069 * j, 0)),
            ),
          );
        } else if (label === "grain") {
          // The grain scatter expands intentionally beyond the initial focus.
          const o = props[0],
            matrix = new T.Matrix4(),
            v = new T.Vector3();
          let pts = [];
          for (let i = 0; i < o.count; i++) {
            o.getMatrixAt(i, matrix);
            pts.push(v.setFromMatrixPosition(matrix).clone());
          }
          frameBox(pts);
        } else if (label === "village")
          frameBox([cam.position.clone().add(V(0.012, 0.176, -1))]);
        else if (label === "lane") frameBox([V(-0.45, 0, 0), V(0.45, 0, 0)]);
        else if (props.length) projectObject(props[0]);
        else throw Error("Missing focal mesh " + q.id);
      }
      // The complete aperture, including moving door leaves and the wall.
      if (barriers.length) {
        stage.root.updateMatrixWorld(true);
        for (const o of barriers) {
          const g = o.geometry;
          if (!g.boundingBox) g.computeBoundingBox();
          const box = g.boundingBox.clone().applyMatrix4(o.matrixWorld);
          let distance = box.distanceToPoint(cam.position) - cam.near;
          stats.clearance = Math.min(stats.clearance, distance);
          if (distance < 0.08) warn("barrier clearance", f);
        }
      }
    }
    rows.push(stats);
  }
  return rows;
}
