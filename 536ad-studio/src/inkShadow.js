import * as T from "three";
// Reinforce the depth-map shadow in indirect light, including snow.
// Trace the ray from each displaced mud fragment back to the live ink sheet.
// Sampling the animated alpha avoids a second silhouette or a flat quad.
export function inkShadow(mud, actor) {
  const uniforms = {
    inkSheet: { value: actor.material.map },
    toSheet: { value: new T.Matrix4() },
    rayLocal: { value: new T.Vector3() },
    density: { value: 0 },
  };
  mud.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader =
      "varying vec3 dirt;\n" +
      shader.vertexShader.replace(
        "#include <project_vertex>",
        "#include <project_vertex>\n dirt=(modelMatrix*vec4(transformed,1.)).xyz;",
      );
    shader.fragmentShader =
      `
  varying vec3 dirt;
  uniform sampler2D inkSheet;
  uniform mat4 toSheet;
  uniform vec3 rayLocal;
  uniform float density;
  ` +
      shader.fragmentShader.replace(
        "#include <opaque_fragment>",
        `
    if(density>.001 && abs(rayLocal.z)>.02){
      vec3 pt=(toSheet*vec4(dirt,1.)).xyz;
      float distanceToSheet=-pt.z/rayLocal.z;
      vec2 uvInk=(pt.xy+distanceToSheet*rayLocal.xy)*(460./1024.)+vec2(.5,96./1024.);
      if(distanceToSheet>=0. && all(lessThan(abs(uvInk-.5),vec2(.5)))){
        float a=texture2D(inkSheet,uvInk).a;
        outgoingLight*=1.-density*smoothstep(.14,.8,a);
      }
    }
    #include <opaque_fragment>
  `,
      );
  };
  return (s) => {
    actor.updateMatrixWorld(true);
    uniforms.toSheet.value.copy(actor.matrixWorld).invert();
    uniforms.rayLocal.value
      .set(...s.sun.direction)
      .transformDirection(uniforms.toSheet.value);
    const reveal = s.shot.motif === "shadow";
    uniforms.density.value =
      actor.parent.visible && s.shot.motif !== "bare"
        ? (reveal ? 0.87 : 0.59) *
          T.MathUtils.smoothstep(s.sun.power, 0.46, 3.2)
        : 0;
  };
}
