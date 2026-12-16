import * as T from "three";
import { mulberry32, sin, cos, mix } from "./worldState.js";
export function canvas(w, h = w) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}
function noiseSource(r) {
  const values = Float32Array.from({ length: 65536 }, r);
  return (x, y, n, m = n) => {
    x *= n;
    y *= m;
    let i = Math.floor(x),
      j = Math.floor(y),
      u = x - i,
      v = y - j;
    u *= u * (3 - 2 * u);
    v *= v * (3 - 2 * v);
    let a = (s, t) => values[((j + t + m) % m) * 256 + ((i + s + n) % n)];
    return mix(mix(a(0, 0), a(1, 0), u), mix(a(0, 1), a(1, 1), u), v);
  };
}
export function surface(kind) {
  const size = 512,
    r = mulberry32({ mud: 44, wood: 123, stone: 876, thatch: 984 }[kind]),
    n = noiseSource(r);
  const maps = [0, 1, 2].map(() => canvas(size).getContext("2d")),
    pixels = maps.map((c) => c.createImageData(size, size));
  const base = {
    mud: [108, 83, 65],
    stone: [154, 146, 132],
    wood: [126, 84, 52],
    thatch: [164, 128, 73],
  }[kind];
  for (let j = 0; j < size; j++)
    for (let i = 0; i < size; i++) {
      let x = i / size,
        y = j / size,
        g = r() - 0.5,
        coarse = n(x, y, 6),
        grain = n(x, y, 92),
        v =
          0.46 * coarse +
          0.26 * n(x, y, 21) +
          0.18 * grain +
          0.1 * n(x, y, 150);
      if (kind === "wood" || kind === "thatch") {
        let u = x + 0.026 * sin(y * 6.283185) + 0.016 * n(x, y, 6, 3);
        v =
          0.35 * n(u, y, 34, 4) +
          0.36 * n(u, y, 142, 12) +
          0.18 * v +
          0.11 * (0.5 + 0.5 * sin(710 * u));
        if (kind === "thatch") v += 0.11 * g;
      } else if (kind === "stone") v += 0.09 * absNoise(n(x, y, 28)) - 0.05;
      let high = v + g * 0.16,
        shade = 0.36 + 1.13 * high + 0.13 * g;
      let rough =
        kind === "mud"
          ? Math.max(0.21, Math.min(0.98, 0.22 + 0.96 * v))
          : 0.65 + 0.32 * v;
      let k = (j * size + i) * 4;
      for (let a = 0; a < 3; a++) {
        pixels[0].data[k + a] = base[a] * shade;
        pixels[1].data[k + a] = high * 255;
        pixels[2].data[k + a] = rough * 255;
      }
      for (let image of pixels) image.data[k + 3] = 255;
    }
  let [map, bumpMap, roughnessMap] = maps.map((c, i) => {
    c.putImageData(pixels[i], 0, 0);
    let t = new T.CanvasTexture(c.canvas);
    t.wrapS = t.wrapT = T.RepeatWrapping;
    t.anisotropy = 4;
    if (i === 0) t.colorSpace = T.SRGBColorSpace;
    return t;
  });
  return new T.MeshStandardMaterial({
    map,
    bumpMap,
    roughnessMap,
    roughness: 0.94,
    bumpScale: kind === "mud" ? 0.042 : kind === "stone" ? 0.024 : 0.012,
  });
}
const absNoise = (x) => Math.abs(2 * x - 1);
