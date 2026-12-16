import * as T from "three";
export function skyDome(scene) {
  const u = {
    clock: { value: 0 },
    haze: { value: new T.Color() },
    zenith: { value: new T.Color() },
    tint: { value: new T.Color() },
    disc: { value: 1 },
    wind: { value: 0 },
  };
  const dome = new T.Mesh(
    new T.SphereGeometry(107, 48, 24),
    new T.ShaderMaterial({
      uniforms: u,
      side: T.BackSide,
      depthWrite: false,
      vertexShader: `varying vec3 ray;
 void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 ray;
 uniform vec3 haze,zenith,tint;
 uniform float clock,disc,wind;
 float hash(vec2 v){return fract(sin(dot(v,vec2(43.73,12.17)))*43241.32);}
 float noise(vec2 p){
 vec2 i=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(i),hash(i+vec2(1,0)),b.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),b.x),b.y);}
 void main(){
 vec3 d=normalize(ray);vec2 p=vec2(atan(d.x,-d.z)*3.2,d.y*14.)+vec2(clock*.024-wind*.025,.0);
 float clouds=0.,a=.53;
 for(int j=0;j<5;j++){clouds+=a*noise(p);p=p*2.13+vec2(1.9,3.);a*=.5;}
 vec3 sky=mix(haze*1.35,zenith,smoothstep(-.05,.54,d.y))*(.62+.74*clouds);
 float dist=length(d-normalize(vec3(.012,.176,-1.)));
 sky+=tint*disc*(.31*exp(-dist*10.)+1.45*(1.-smoothstep(.016,.020,dist)))*(.71+.38*clouds);
 gl_FragColor=vec4(sky,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`,
    }),
  );
  dome.renderOrder = -10;
  scene.add(dome);
  return (s, camera) => {
    dome.position.copy(camera.position);
    u.clock.value = s.t;
    u.wind.value = s.wind.x;
    u.haze.value.set(s.p.haze);
    u.zenith.value.set(s.p.sky);
    u.tint.value.set(s.sun.color);
    u.disc.value = s.p.disc * (1 - s.fade * s.p.dim);
  };
}
export function finishPass() {
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2);
  const tick = { value: 0 };
  scene.add(
    new T.Mesh(
      new T.PlaneGeometry(2, 2),
      new T.ShaderMaterial({
        depthTest: false,
        depthWrite: false,
        transparent: true,
        uniforms: { tick },
        vertexShader: "void main(){gl_Position=vec4(position.xy,0.,1.);}",
        fragmentShader: `uniform float tick;
  void main(){vec2 uv=gl_FragCoord.xy/vec2(1920.,1080.)-.5;
  float n=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))+tick*.017));
  float v=.44*dot(uv,uv);
  gl_FragColor=vec4(vec3(.013,.012,.017)+vec3(.021*n/(v+.024)),v+.024);}`,
      }),
    ),
  );
  return (r, f) => {
    tick.value = f;
    r.render(scene, camera);
  };
}
