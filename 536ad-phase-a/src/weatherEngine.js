import * as T from "three";
import { mulberry32, smooth, FPS, events, indoor } from "./worldState.js";
import { PRESETS } from "./presets.js";
import { direct, cast } from "./cameraDirector.js";
import { pose } from "./acting.js";
export { PRESETS };
export function makeWeather(scene) {
  const r = mulberry32(705),
    data = new Float32Array(4200 * 3);
  for (let i = 0; i < data.length; i++) data[i] = r();
  let g = new T.BufferGeometry();
  g.setAttribute("position", new T.BufferAttribute(data, 3));
  const uniforms = {
    wind: { value: new T.Vector2() },
    t: { value: 0 },
    speed: { value: 0 },
    size: { value: 0 },
    tint: { value: new T.Color() },
    rain: { value: 0 },
  };
  let particles = new T.Points(
    g,
    new T.ShaderMaterial({
      uniforms,
      transparent: true,
      depthWrite: false,
      vertexShader: `uniform vec2 wind;uniform float t,speed,size;varying float opacity;
 void main(){
 vec3 v=position*vec3(13.,5.,16.)-vec3(5.6,0.,11.);
 v.y=mod(v.y+speed*(.86+.28*position.x),5.)-.3;
 v.xz+=wind*1.6+vec2(.13*sin(t),.04*cos(t))+vec2(.16*sin(2.*t+v.z*4.),.11*cos(1.2*t+v.x*6.));
 vec4 p=modelViewMatrix*vec4(v,1.);
 gl_Position=projectionMatrix*p;gl_PointSize=clamp(size*(.62+position.z*.52)/max(.5,-p.z),1.1,62.);
 opacity=.62*smoothstep(1.1,3.1,-p.z)*(1.-smoothstep(8.,17.,-p.z))*(.52+.46*position.y);}`,
      fragmentShader: `varying float opacity;uniform vec3 tint;uniform float rain;
 void main(){vec2 d=gl_PointCoord-.5;
 d.x=mix(d.x,(d.x+d.y*.19)*10.,rain);
 float a=1.-smoothstep(.14,.5,length(d));
 gl_FragColor=vec4(tint,a*opacity);
 #include <colorspace_fragment>
 }`,
    }),
  );
  particles.frustumCulled = false;
  scene.add(particles);
  const puffCount = 192,
    xyz = new Float32Array(puffCount * 3),
    alpha = new Float32Array(puffCount),
    radius = new Float32Array(puffCount);
  const seed = Array.from({ length: puffCount }, () => [
    r() - 0.5,
    r(),
    r() - 0.5,
  ]);
  let fogGeo = new T.BufferGeometry();
  for (let [k, v, n] of [
    ["position", xyz, 3],
    ["opacity", alpha, 1],
    ["radius", radius, 1],
  ])
    fogGeo.setAttribute(k, new T.BufferAttribute(v, n));
  let fog = new T.Points(
    fogGeo,
    new T.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      vertexShader: `attribute float opacity,radius;varying float a;varying float cold;
 void main(){vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;
 gl_PointSize=clamp(abs(radius)*1750./max(.4,-v.z),1.,112.);a=opacity;cold=step(0.,radius);}`,
      fragmentShader: `varying float a,cold;void main(){float f=1.-smoothstep(.0,.5,length(gl_PointCoord-.5));gl_FragColor=vec4(mix(vec3(.46,.36,.27),vec3(.8,.86,.9),cold),a*f*f);}`,
    }),
  );
  fog.frustumCulled = false;
  scene.add(fog);
  const emissionCamera = new T.PerspectiveCamera();
  function feedback(s, world) {
    let index = 0;
    function puff(frame, origin, life, cold, heel = false) {
      let age = (s.frame - frame) / FPS;
      if (age < 0 || age >= life) return;
      let u = age / life;
      for (let i = 0; i < 20; i++) {
        let k = index++,
          [dx, dy, dz] = seed[k],
          x = age * ((cold ? 0.44 : -0.12) + dx * 0.37 + s.wind.x * 0.32);
        xyz.set(
          [
            origin.x + x,
            origin.y + age * (0.08 + 0.24 * dy) + 0.01,
            origin.z + age * (dz * 0.29 + s.wind.z) - (cold ? age * 0.11 : 0),
          ],
          k * 3,
        );
        alpha[k] =
          (cold ? (heel ? 0.112 : 0.062 * s.p.breath) : 0.089) *
          (1 - u) *
          smooth(0, 0.14, u + 0.04);
        radius[k] =
          (cold ? 1 : -1) *
          (0.046 + u * (cold ? 0.24 : 0.155)) *
          (0.67 + dy * 0.55);
      }
    }
    for (let m of events)
      if (m.type === "heel_strike" && m.frame >= s.shot.start)
        puff(m.frame, m, 0.45, s.weather === "HEAVY_SNOW", true);
    for (let f = s.shot.start + 12; f <= s.frame; f += 76) {
      if (s.frame - f >= 27) continue;
      let at = world.sample(f);
      if (!pose(at) || at.shot.camera.coverage === "insert") continue;
      const { aim } = direct(emissionCamera, at, pose(at));
      const { x, z } = emissionCamera.position;
      let mouth = cast(at, emissionCamera).mouth;
      if (mouth && s.p.breath > 0) puff(f, mouth, 0.87, true);
    }
    if (s.shot.set === "hearth" || s.shot.set === "creek") {
      let smoke = s.shot.set !== "creek";
      for (let k = 0; k < 45; k++) {
        let j = index++,
          [dx, dy, dz] = seed[k],
          a = (s.t * 0.21 + dy) % 1;
        xyz.set(
          [
            smoke ? -1.25 + dx * 0.38 + s.wind.x * a : dx * 8 + s.wind.x,
            smoke ? 0.36 + a * 2.4 : 0.29 + a * 0.48,
            smoke ? 0.85 + dz * 0.31 : -1 + dz,
          ],
          3 * j,
        );
        alpha[j] = smoke ? 0.016 : 0.029;
        alpha[j] *= 1 * Math.sin(a * Math.PI);
        radius[j] = 0.42 + a * 0.46;
      }
    }
    fogGeo.setDrawRange(0, index);
    for (let a of Object.values(fogGeo.attributes)) a.needsUpdate = true;
  }
  return (s, world) => {
    let { p, wind } = s;
    uniforms.wind.value.set(wind.x, wind.z);
    uniforms.t.value = s.t;
    uniforms.speed.value = s.fall;
    uniforms.size.value = p.size;
    uniforms.tint.value.set(p.color);
    uniforms.rain.value = p.rain;
    g.setDrawRange(0, indoor(s.shot) ? Math.min(110, p.amount) : p.amount);
    scene.fog.color.set(p.haze);
    scene.fog.density =
      p.fog *
      (s.shot.set === "granary"
        ? 0.63
        : s.shot.set === "door"
          ? 0.39
          : s.shot.set === "shutter"
            ? 0.55
            : 1);
    feedback(s, world);
  };
}
