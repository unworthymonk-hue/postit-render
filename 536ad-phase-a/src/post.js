import * as T from "three";
export function printPass(renderer) {
  const { width: w, height: h } = renderer.domElement;
  const target = new T.WebGLRenderTarget(w, h, {
    type: T.HalfFloatType,
    depthTexture: new T.DepthTexture(w, h),
  });
  const u = {
    beauty: { value: target.texture },
    zMap: { value: target.depthTexture },
    px: { value: new T.Vector2(1 / w, 1 / h) },
    focus: { value: 1 },
    stopSize: { value: 5 },
    tick: { value: 0 },
    shade: { value: 1 },
  };
  const stage = new T.Scene(),
    lens = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2);
  stage.add(
    new T.Mesh(
      new T.PlaneGeometry(2, 2),
      new T.ShaderMaterial({
        uniforms: u,
        depthTest: false,
        depthWrite: false,
        vertexShader:
          "varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}",
        fragmentShader: `varying vec2 coord;
 uniform sampler2D beauty,zMap;
 uniform vec2 px;
 uniform float focus,stopSize,tick,shade;
 float lum(vec2 v){return sqrt(max(0.,dot(texture2D(beauty,v).rgb,vec3(.22,.67,.11))));}
 float depth(vec2 v){return 5./(125.-texture2D(zMap,v).x*124.96);}
 void main(){
 vec2 v=coord;float z=depth(v);float coc=clamp(abs(1.-focus/z)*stopSize,0.,11.)*(.000521/px.x);
 vec3 c=texture2D(beauty,v).rgb;
 if(coc>.65){
 float total=1.;vec2 off=vec2(1.,0.);
 for(int i=0;i<16;i++){
 off=mat2(-.7374,.6755,-.6755,-.7374)*off;
 vec2 sampleUV=v+px*off*coc*sqrt((float(i)+.5)/16.);
 float weight=smoothstep(-.14,.02,depth(sampleUV)-z);
 c+=weight*texture2D(beauty,sampleUV).rgb;total+=weight;
 }c/=total;
 }
 vec2 x=vec2(px.x,0.),y=vec2(0.,px.y);
 float a=lum(v-x-y),b=lum(v-y),d=lum(v+x-y),e=lum(v-x),f=lum(v+x),g=lum(v-x+y),h=lum(v+y),i=lum(v+x+y);
 float contour=length(vec2(d+2.*f+i-a-2.*e-g,g+2.*h+i-a-2.*b-d));
 float l=max(.015,dot(c,vec3(.23,.67,.1)));
 float steps=floor(l*12.)/12.+.04;
 c*=mix(1.,clamp(steps/l,.71,1.25),.15);
 c*=1.-.48*smoothstep(.22,1.28,contour)/(1.+coc);
 c*=1.-.68*dot(v-.5,v-.5);
 gl_FragColor=vec4(c*shade,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb+=.026*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005835))+tick*.041))-.5);
 }`,
      }),
    ),
  );
  return (scene, camera, settings, s) => {
    u.tick.value = s.frame;
    u.focus.value = settings.focus;
    u.stopSize.value = settings.aperture;
    u.shade.value =
      s.shot.id === "S01" && s.u < 0.52 ? 0.025 + 0.975 * (s.u / 0.52) ** 3 : 1;
    renderer.setRenderTarget(target);
    renderer.clear();
    renderer.render(scene, camera);
    renderer.setRenderTarget(null);
    renderer.clear();
    renderer.render(stage, lens);
  };
}
