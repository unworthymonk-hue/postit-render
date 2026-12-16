import * as THREE from 'three';
import { fbm, mulberry32, windVector, WorldState } from './worldState.js';
import { makePBRSet } from './texturesProcedural.js';

// Sculpted heightfield: rolling hills, a rutted lane along z ~ 0, and a rising far ridge.
export function getTerrainHeight(x, z) {
  const rolling = (fbm(x * 0.16 + 3.1, z * 0.16 - 1.7, 5, 4) - 0.5) * 0.7;
  const micro = (fbm(x * 0.9, z * 0.9, 9, 3) - 0.5) * 0.08;
  const laneDip = -0.16 * Math.exp(-Math.pow((z - 0.25) / 0.85, 2));
  const ruts = -0.05 * (Math.exp(-Math.pow((z - 0.65) / 0.1, 2)) + Math.exp(-Math.pow((z + 0.15) / 0.1, 2)));
  const ridge = z < -11 ? (-11 - z) * 0.35 : 0;
  return rolling + micro + laneDip + ruts + ridge + 0.02 * Math.sin(x * 0.5);
}

function mesh(geo, mat, p, cast = true) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(p[0], p[1], p[2]);
  m.castShadow = cast;
  m.receiveShadow = true;
  return m;
}

export function buildDiorama(scene) {
  const rng = mulberry32(536);

  // Terrain
  const mud = makePBRSet('mud', 512, [5, 4]);
  const tGeo = new THREE.PlaneGeometry(60, 46, 240, 160);
  tGeo.rotateX(-Math.PI / 2);
  tGeo.translate(0, 0, -8);
  const tp = tGeo.attributes.position;
  for (let i = 0; i < tp.count; i++) tp.setY(i, getTerrainHeight(tp.getX(i), tp.getZ(i)));
  tGeo.computeVertexNormals();
  const terrain = new THREE.Mesh(
    tGeo,
    new THREE.MeshStandardMaterial({
      map: mud.map, bumpMap: mud.bumpMap, bumpScale: 0.05,
      roughnessMap: mud.roughnessMap, roughness: 1,
    })
  );
  terrain.receiveShadow = true;
  scene.add(terrain);

  // Materials
  const stone = makePBRSet('stone', 512, [2, 2]);
  const wood = makePBRSet('wood', 512, [1, 2]);
  const thatch = makePBRSet('thatch', 512, [3, 2]);
  const stoneMat = new THREE.MeshStandardMaterial({
    map: stone.map, bumpMap: stone.bumpMap, bumpScale: 0.08,
    roughnessMap: stone.roughnessMap, roughness: 1, color: 0xbfb8ad,
  });
  const plasterMat = stoneMat.clone();
  plasterMat.color.set(0x9c8a70);
  const oakMat = new THREE.MeshStandardMaterial({
    map: wood.map, bumpMap: wood.bumpMap, bumpScale: 0.03,
    roughnessMap: wood.roughnessMap, roughness: 1,
  });
  const darkOakMat = oakMat.clone();
  darkOakMat.color.set(0x3a2b20); // darkened foreground timber
  const thatchMat = new THREE.MeshStandardMaterial({
    map: thatch.map, bumpMap: thatch.bumpMap, bumpScale: 0.06, roughness: 1,
  });
  const ironMat = new THREE.MeshStandardMaterial({ color: 0x2b2a2a, roughness: 0.55, metalness: 0.6 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x120d09, roughness: 1 });
  const wheatMat = new THREE.MeshStandardMaterial({ color: 0x8a7a4e, roughness: 1 });
  const rockMat = new THREE.MeshStandardMaterial({ color: 0x4f5862, roughness: 1, flatShading: true });
  const snowMat = new THREE.MeshStandardMaterial({ color: 0xc9d1da, roughness: 0.9, flatShading: true });
  const pineMat = new THREE.MeshStandardMaterial({ color: 0x1b2a20, roughness: 1, flatShading: true });

  // Stone granary with recessed oak door, iron hinges and an overhanging stone roof
  const GX = 3.6, GZ = -2.0;
  const granary = new THREE.Group();
  granary.position.set(GX, getTerrainHeight(GX, GZ), GZ);
  granary.add(mesh(new THREE.BoxGeometry(3.2, 2.4, 2.6), stoneMat, [0, 1.2, 0]));
  granary.add(mesh(new THREE.BoxGeometry(1.25, 2.0, 0.05), darkMat, [0, 1.0, 1.3]));
  granary.add(mesh(new THREE.BoxGeometry(0.95, 1.75, 0.08), oakMat, [0, 0.9, 1.33]));
  for (const y of [0.45, 1.35]) {
    granary.add(mesh(new THREE.BoxGeometry(0.42, 0.06, 0.04), ironMat, [-0.2, y, 1.37]));
  }
  const slab = new THREE.BoxGeometry(3.9, 0.14, 1.7);
  const roofF = mesh(slab, stoneMat, [0, 2.78, 0.85]);
  roofF.rotation.x = 0.42;
  const roofB = mesh(slab, stoneMat, [0, 2.78, -0.85]);
  roofB.rotation.x = -0.42;
  granary.add(roofF, roofB);
  scene.add(granary);

  // Timber-and-thatch cottage with a glowing hearth window
  const CX = -3.4, CZ = -4.6;
  const cottage = new THREE.Group();
  cottage.position.set(CX, getTerrainHeight(CX, CZ), CZ);
  cottage.add(mesh(new THREE.BoxGeometry(2.4, 1.6, 2.0), plasterMat, [0, 0.8, 0]));
  const thatchSlab = new THREE.BoxGeometry(2.9, 0.18, 1.6);
  const tR1 = mesh(thatchSlab, thatchMat, [0, 2.05, 0.75]);
  tR1.rotation.x = 0.55;
  const tR2 = mesh(thatchSlab, thatchMat, [0, 2.05, -0.75]);
  tR2.rotation.x = -0.55;
  cottage.add(tR1, tR2);
  cottage.add(mesh(new THREE.BoxGeometry(0.55, 0.9, 0.06), oakMat, [0.35, 0.45, 1.03]));
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.5), new THREE.MeshBasicMaterial({ color: 0xff9a4a }));
  glow.position.set(-0.6, 0.9, 1.01);
  cottage.add(glow);
  scene.add(cottage);

  // Stacked firewood
  const FX = -1.3, FZ = -4.4;
  const firewood = new THREE.Group();
  firewood.position.set(FX, getTerrainHeight(FX, FZ), FZ);
  const logGeo = new THREE.CylinderGeometry(0.1, 0.1, 1.0, 8);
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 4 - r; c++) {
      const log = mesh(logGeo, oakMat, [(c - 1.5 + r * 0.5) * 0.21, 0.1 + r * 0.17, 0]);
      log.rotation.z = Math.PI / 2;
      firewood.add(log);
    }
  }
  scene.add(firewood);

  // Foreground fence posts and rail (parallax layer)
  const postGeo = new THREE.CylinderGeometry(0.07, 0.08, 2.2, 8);
  for (const [x, z] of [[-2.4, 3.2], [1.1, 3.2]]) {
    scene.add(mesh(postGeo, darkOakMat, [x, getTerrainHeight(x, z) + 1.1, z]));
  }
  scene.add(mesh(new THREE.BoxGeometry(3.5, 0.09, 0.06), darkOakMat,
    [-0.65, getTerrainHeight(-0.65, 3.2) + 1.7, 3.2]));

  // Foreground wheat stalks. Each stalk pivots at its base and sways with the shared wind.
  const stalkGeo = new THREE.CylinderGeometry(0.006, 0.01, 1, 4);
  stalkGeo.translate(0, 0.5, 0);
  const earGeo = new THREE.ConeGeometry(0.022, 0.12, 4);
  earGeo.translate(0, 0.06, 0);
  const stalks = [];
  for (let i = 0; i < 90; i++) {
    const x = -5 + rng() * 10;
    const z = 1.4 + rng() * 1.3;
    const h = 1.0 + rng() * 0.5;
    const g = new THREE.Group();
    g.position.set(x, getTerrainHeight(x, z), z);
    const stem = new THREE.Mesh(stalkGeo, wheatMat);
    stem.scale.y = h;
    g.add(stem);
    const ear = new THREE.Mesh(earGeo, wheatMat);
    ear.position.y = h;
    g.add(ear);
    scene.add(g);
    stalks.push({ g, ph: rng() * Math.PI * 2 });
  }

  // Far background: layered ridgeline with snow caps
  for (let i = 0; i < 12; i++) {
    const x = -50 + i * 8.6 + (rng() - 0.5) * 3;
    const z = -38 - rng() * 4;
    const h = 9 + rng() * 8;
    const r = 6 + rng() * 4;
    scene.add(mesh(new THREE.ConeGeometry(r, h, 7), rockMat, [x, h / 2 - 0.5, z], false));
    scene.add(mesh(new THREE.ConeGeometry(r * 0.35, h * 0.28, 7), snowMat, [x, h - 0.5 - h * 0.14, z], false));
  }

  // Pine silhouettes standing on the terrain
  for (let i = 0; i < 70; i++) {
    const x = -22 + rng() * 44;
    const z = -15 - rng() * 9;
    const h = 1.4 + rng() * 1.8;
    scene.add(mesh(new THREE.ConeGeometry(0.3 + rng() * 0.2, h, 6), pineMat,
      [x, getTerrainHeight(x, z) + h / 2 - 0.05, z], false));
  }

  // Lights: low side sun (never behind the camera), restrained hemisphere fill, hearth practical
  const sun = new THREE.DirectionalLight(0xffffff, 1.7);
  const sd = WorldState.sun.dir;
  sun.position.set(sd[0] * 30, sd[1] * 30, sd[2] * 30);
  sun.target.position.set(1.5, 0, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -14, right: 14, top: 10, bottom: -10, near: 1, far: 90 });
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  scene.add(sun, sun.target);

  const hemi = new THREE.HemisphereLight(0x8fa0b5, 0x2a2118, 0.22);
  scene.add(hemi);

  const hearthLight = new THREE.PointLight(0xff8a3a, 0, 7, 1.6);
  hearthLight.position.set(...WorldState.hearth.pos);
  scene.add(hearthLight);

  function update(frame) {
    const [wx] = windVector(frame);
    for (const s of stalks) {
      s.g.rotation.z = -(wx - 0.8) * 0.22 + 0.035 * Math.sin(frame * 0.13 + s.ph);
      s.g.rotation.x = 0.02 * Math.sin(frame * 0.09 + s.ph);
    }
  }

  return { getTerrainHeight, sun, hemi, hearthLight, update };
}
