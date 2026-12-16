import * as T from "three";
// Create a depth-tested ID matte through the same camera. Exclude translucent
// particles from the matte, but leave them in the color sample being tested.
const focal = {
  bolt: "bar",
  latch: "lock",
  lock: "lock",
  knocks: "lock",
  necklace: "key",
  seed: "sack",
  bread: "bread",
  ergot: "grain",
  rye: "grain",
  water: "coat",
  frost: "crop",
  wheat: "crop",
  salt: "box",
  return: "box",
  spill: "grain",
  drop: "key",
  key: "key",
  open: "door",
  stores: "sack",
  watch: "crack",
  blanket: "blanket",
};
export function labels(q) {
  if (q.motif === "stores") return ["bread", "lock", "sack"];
  if (q.camera.coverage === "insert") return [focal[q.motif]];
  if (q.actor !== "-") return ["lead"];
  return [focal[q.motif] === "crop" ? "lane" : focal[q.motif] || "village"];
}
export function measure(renderer, info, q) {
  const { scene, camera } = info,
    { width: w, height: h } = renderer.domElement;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d");
  ctx.drawImage(renderer.domElement, 0, 0);
  const pix = ctx.getImageData(0, 0, w, h);
  const gray = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4,
      d = pix.data;
    gray[i] = 0.2126 * d[j] + 0.7152 * d[j + 1] + 0.0722 * d[j + 2];
    d[j] = d[j + 1] = d[j + 2] = gray[i];
  }
  ctx.putImageData(pix, 0, 0);
  const target = new T.WebGLRenderTarget(w, h),
    buf = new Uint8Array(w * h * 4);
  const groups = labels(q),
    undo = [],
    mats = new Map(),
    shadow = renderer.shadowMap.enabled;
  try {
    scene.traverseVisible((o) => {
      if (!o.material) return;
      if (
        !o.isMesh ||
        o.material.transparent ||
        o.geometry.type === "SphereGeometry"
      ) {
        undo.push(() => (o.visible = true));
        o.visible = false;
        return;
      }
      let id = -1;
      for (let a = o; a && id < 0; a = a.parent)
        if (a.userData.focal) id = groups.indexOf(a.userData.focal);
      const orig = o.material,
        cut = orig.alphaTest ? orig.map : null,
        cache = id + ":" + (cut?.id ?? "");
      if (!mats.has(cache))
        mats.set(
          cache,
          new T.ShaderMaterial({
            uniforms: { mask: { value: cut }, code: { value: (id + 1) / 255 } },
            side: T.DoubleSide,
            vertexShader:
              "varying vec2 u;void main(){u=uv;vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*modelViewMatrix*p;}",
            fragmentShader:
              "uniform sampler2D mask;uniform float code;varying vec2 u;void main(){" +
              (cut ? "if(texture2D(mask,u).a<.43)discard;" : "") +
              "gl_FragColor=vec4(code,0.,0.,1.);}",
          }),
        );
      undo.push(() => (o.material = orig));
      o.material = mats.get(cache);
    });
    renderer.shadowMap.enabled = false;
    renderer.setRenderTarget(target);
    renderer.clear();
    renderer.render(scene, camera);
    renderer.readRenderTargetPixels(target, 0, 0, w, h, buf);
  } finally {
    renderer.setRenderTarget(null);
    renderer.shadowMap.enabled = shadow;
    for (const fn of undo) fn();
    for (const m of mats.values()) m.dispose();
    target.dispose();
  }
  const at = (x, y) => buf[4 * ((h - 1 - y) * w + x)];
  const results = groups.map((label, id) => {
    let area = 0,
      n = 0,
      delta = 0,
      a = 0,
      b = 0,
      left = w,
      right = -1,
      top = h,
      bottom = -1;
    const r = Math.round(w / 80);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        if (at(x, y) !== id + 1) continue;
        area++;
        left = Math.min(left, x);
        right = Math.max(right, x);
        top = Math.min(y, top);
        bottom = Math.max(bottom, y);
        for (let [dx, dy] of [
          [0, r],
          [0, -r],
          [r, 0],
          [-r, 0],
        ]) {
          const X = x + dx,
            Y = y + dy;
          if (X < 0 || Y < 0 || X >= w || Y >= h || at(X, Y) === id + 1)
            continue;
          const v = gray[y * w + x],
            l = gray[Y * w + X];
          a += v;
          b += l;
          delta += Math.abs(l - v);
          n++;
        }
      }
    const avg = (x) => (n ? +(x / n).toFixed(2) : 0);
    return {
      label,
      area,
      box: [left, top, right, bottom],
      pairs: n,
      subject: avg(a),
      surround: avg(b),
      delta: avg(delta),
      pass: area >= 30 && n >= 32 && avg(delta) >= 20,
    };
  });
  const gl = renderer.getContext();
  if (gl.getError() || gl.isContextLost()) throw Error("Matte GL failure");
  return {
    gray: c.toDataURL(),
    color: renderer.domElement.toDataURL(),
    results,
  };
}
