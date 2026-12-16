import * as T from "three";
import {
  strikes,
  mulberry32,
  lane,
  floorAt,
  sin,
  cos,
  PI,
  smooth,
  FPS,
  YAW,
} from "./worldState.js";
import { joints } from "./characterRig2D.js";
function preset(
  haze,
  sky,
  sun,
  key,
  fill,
  fog,
  rough,
  wind,
  disc,
  dim,
  fall,
  size,
  color,
  amount,
  breath,
) {
  return {
    haze,
    sky,
    sun,
    key,
    fill,
    fog,
    rough,
    wind,
    disc,
    dim,
    fall,
    size,
    color,
    amount,
    breath,
  };
}
export const PRESETS = {
  CLEAR_SPRING: preset(
    "#e6d8b6",
    "#779db3",
    "#ffdb91",
    4.1,
    1.04,
    0.022,
    0.97,
    0.42,
    1.4,
    0.08,
    -0.065,
    12,
    0xffe8ac,
    440,
    0.05,
  ),
  ASH_VEIL: preset(
    "#adb5bb",
    "#556779",
    "#cae3ff",
    2.25,
    0.94,
    0.038,
    0.85,
    0.28,
    1.1,
    0.54,
    -0.24,
    18,
    0xcdd1d1,
    1950,
    0.48,
  ),
  FREEZING_DRIZZLE: preset(
    "#91a5b1",
    "#435367",
    "#b2d6ee",
    1.62,
    0.79,
    0.05,
    0.42,
    0.86,
    0.37,
    0.2,
    -4.4,
    85,
    0xc2d6e4,
    2650,
    0.55,
  ),
  HEAVY_SNOW: preset(
    "#c6d4da",
    "#8497aa",
    "#e1f4ff",
    1.28,
    1.22,
    0.079,
    0.98,
    1.18,
    0.44,
    0.24,
    -1.04,
    38,
    0xf2f9ff,
    4200,
    0.76,
  ),
  INTERIOR_HEARTH: preset(
    "#47312b",
    "#211b21",
    "#ff963b",
    2.55,
    0.31,
    0.076,
    0.91,
    0.17,
    0,
    0.1,
    0.58,
    23,
    0xff8731,
    570,
    0,
  ),
  SUN_RETURN: preset(
    "#e2d5b5",
    "#79929b",
    "#ffd894",
    3.6,
    0.98,
    0.027,
    0.55,
    0.53,
    1.25,
    -0.31,
    -0.105,
    14,
    0xffdf94,
    680,
    0.22,
  ),
};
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
 v.y=mod(v.y+t*speed*(.86+.28*position.x),5.)-.3;
 v.xz+=wind*(1.1+t*.42)+vec2(.16*sin(2.*t+v.z*4.),.11*cos(1.2*t+v.x*6.));
 vec4 p=modelViewMatrix*vec4(v,1.);
 gl_Position=projectionMatrix*p;gl_PointSize=clamp(size*(.62+position.z*.52)/max(.5,-p.z),1.1,62.);
 opacity=.86*smoothstep(.45,1.8,-p.z)*(1.-smoothstep(8.,17.,-p.z))*(.52+.46*position.y);}`,
      fragmentShader: `varying float opacity;uniform vec3 tint;uniform float rain;
 void main(){vec2 d=gl_PointCoord-.5;
 if(rain>.5)d.x=(d.x+d.y*.19)*10.;
 float a=1.-smoothstep(.14,.5,length(d));
 gl_FragColor=vec4(tint,a*opacity);
 #include <colorspace_fragment>
 }`,
    }),
  );
  particles.frustumCulled = false;
  scene.add(particles);
  const puffCount = 128,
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
  function feedback(s, world) {
    let index = 0;
    function puff(frame, origin, life, cold) {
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
          (cold ? 0.113 * s.p.breath : 0.089) *
          (1 - u) *
          smooth(0, 0.14, u + 0.04);
        radius[k] =
          (cold ? 1 : -1) *
          (0.046 + u * (cold ? 0.24 : 0.155)) *
          (0.67 + dy * 0.55);
      }
    }
    for (let [frame, d] of strikes)
      if (frame >= 0) puff(frame, { ...lane(d), y: floorAt(d) }, 0.43, false);
    for (let frame of [12, 62, 116, 136])
      if (s.frame >= frame && s.frame - frame < 27)
        puff(frame, joints(world.sample(frame)).mouth, 0.88, true);
    fogGeo.setDrawRange(0, index);
    for (let a of Object.values(fogGeo.attributes)) a.needsUpdate = true;
  }
  return (s, world) => {
    let { p, wind } = s;
    uniforms.wind.value.set(wind.x, wind.z);
    uniforms.t.value = s.t;
    uniforms.speed.value = p.fall;
    uniforms.size.value = p.size;
    uniforms.tint.value.set(p.color);
    uniforms.rain.value = +(p === PRESETS.FREEZING_DRIZZLE);
    g.setDrawRange(0, p.amount);
    scene.fog.color.set(p.haze);
    scene.fog.density = p.fog * (1 + 0.14 * s.fade);
    feedback(s, world);
  };
}
