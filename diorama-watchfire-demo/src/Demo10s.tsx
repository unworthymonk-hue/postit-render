import React from "react";
import { AbsoluteFill, Series } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Lineless2DCharacterRig } from "./modules/Lineless2DCharacterRig";
import {
  CampTent3D, BandedBarrel3D, SlattedCrate3D, SnowBoulder3D, LayeredPineTree3D,
  SteppedCliffBlock3D, StorybookCastle3D, MarchingTorchPatrol3D, MountainRange3D,
} from "./modules/Matte3DWorldKit";
import { Cinema3DCameraRig, FastForegroundWipe3D } from "./modules/Cinema3DCameraRig";
import {
  SceneAtmosphere3D, ConcentricMoon3D, AtmosphereParticles3D,
  CinematicVignetteOverlay, OpaqueLuxuryChapterCard,
} from "./modules/AtmosphereAndVfx3D";
import { CinematicLightingRig, CampfireWithLightPool3D } from "./modules/LightingRig3D";

const W = 1920, H = 1080;

const Ground: React.FC<{ color: string; z?: number }> = ({ color, z = -4 }) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, z]} receiveShadow>
    <planeGeometry args={[60, 60]} />
    <meshStandardMaterial color={color} roughness={0.95} metalness={0} flatShading />
  </mesh>
);

const Canvas3D: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <ThreeCanvas width={W} height={H} shadows camera={{ position: [0, 2, 8], fov: 38 }}>
    {children}
  </ThreeCanvas>
);

/* Shot 1 - Twilight Camp (102f) */
const Shot1: React.FC = () => (
  <AbsoluteFill>
    <Canvas3D>
      <SceneAtmosphere3D biome="twilight_camp" />
      <CinematicLightingRig mood="twilight_camp" />
      <Cinema3DCameraRig
        durationInFrames={102} preset="tracking_lead" fov={38}
        fromPos={[-2.2, 2.1, 7.6]} toPos={[0.3, 1.9, 6.8]}
        fromLookAt={[-1.4, 1.1, 0.4]} toLookAt={[0.5, 1.05, 0.2]}
      />
      <Ground color="#3A4A52" />
      <MountainRange3D z={-30} />
      <CampfireWithLightPool3D position={[0.8, 0, 0.1]} />
      <CampTent3D position={[2.8, 0, -2.6]} rotationY={-0.4} />
      <SlattedCrate3D position={[-2.6, 0, -2.2]} />
      <BandedBarrel3D position={[2.1, 0, -1.6]} />
      <LayeredPineTree3D position={[-7.2, 0, 2.2]} scale={1.3} />
      <LayeredPineTree3D position={[7.4, 0, 2.4]} scale={1.3} />
      <LayeredPineTree3D position={[-5, 0, -7]} scale={1.2} />
      <LayeredPineTree3D position={[5.5, 0, -8]} scale={1.4} />
      <Lineless2DCharacterRig
        archetype="kid" garmentStyle="vest" vestOrCloakColor="#9E4234"
        walkFrom={[-3.4, 0, 0.9]} position={[-0.7, 0, 0.5]}
        walkDurationFrames={82} action="walk_and_eat" blinkOffsetFrames={0}
      />
      <Lineless2DCharacterRig
        archetype="elder" garmentStyle="cloak" vestOrCloakColor="#8B6A47" hasBeard
        position={[1.7, 0, -0.15]} action="clasped_warm" lookX={-0.6} blinkOffsetFrames={11}
      />
      <AtmosphereParticles3D mode="embers" count={40} />
      <AtmosphereParticles3D mode="snow" count={50} />
      <FastForegroundWipe3D startFrame={94} durationFrames={8} />
    </Canvas3D>
    <CinematicVignetteOverlay />
  </AbsoluteFill>
);

/* Shot 2 - Stepped Cliffs Overlook (96f) */
const Shot2: React.FC = () => (
  <AbsoluteFill>
    <Canvas3D>
      <SceneAtmosphere3D biome="midnight_snow" />
      <CinematicLightingRig mood="midnight_snow" />
      <Cinema3DCameraRig
        durationInFrames={96} preset="crane_reveal" fov={42}
        fromPos={[-1.2, 2.2, 8.6]} toPos={[0.4, 4.4, 7.4]}
        fromLookAt={[0.5, 1.5, -2.0]} toLookAt={[-0.6, 2.5, -4.5]}
      />
      <Ground color="#C9D6E8" z={-8} />
      <MountainRange3D z={-30} />
      <ConcentricMoon3D position={[-2.5, 11.5, -28]} />
      <StorybookCastle3D position={[-11.5, -2.0, -20.5]} scale={0.78} />
      <MarchingTorchPatrol3D startPos={[-10.5, -2.1, -14.5]} endPos={[-2.2, -0.8, -7.2]} count={6} />
      <SteppedCliffBlock3D position={[0.8, 0.8, 0]} size={[2.6, 1.6, 2.4]} hasIcicles />
      <SteppedCliffBlock3D position={[3.1, 1.45, -0.6]} size={[2.6, 2.9, 2.4]} hasIcicles />
      <SteppedCliffBlock3D position={[5.5, 2.15, -1.2]} size={[2.6, 4.3, 2.4]} hasIcicles />
      <Lineless2DCharacterRig
        archetype="kid" view="back" garmentStyle="vest" vestOrCloakColor="#9E4234"
        position={[1.4, 1.7, 0.4]} action="climb_back" blinkOffsetFrames={5}
      />
      <Lineless2DCharacterRig
        archetype="elder" view="back" garmentStyle="cloak" vestOrCloakColor="#8B6A47" hasBeard
        position={[3.1, 3.0, -0.6]} action="climb_back" blinkOffsetFrames={17}
      />
      <AtmosphereParticles3D mode="snow" count={130} />
    </Canvas3D>
    <CinematicVignetteOverlay />
  </AbsoluteFill>
);

/* Shot 3 - Snowy Forest Confrontation (72f) */
const Shot3: React.FC = () => (
  <AbsoluteFill>
    <Canvas3D>
      <SceneAtmosphere3D biome="midnight_snow" />
      <CinematicLightingRig mood="midnight_snow" />
      <Cinema3DCameraRig
        durationInFrames={72} preset="dialogue_orbit" fov={35}
        fromPos={[-0.4, 1.85, 7.4]} toPos={[0.2, 1.72, 6.2]}
        fromLookAt={[0.1, 1.1, 0.2]} toLookAt={[0.15, 1.12, 0.35]}
        orbitArcDeg={10} impactFrames={[6]}
      />
      <Ground color="#D3DEEE" z={-6} />
      <MountainRange3D z={-30} />
      {[-9, -6, -3, 0, 3, 6, 9].map((x, i) => (
        <LayeredPineTree3D key={i} position={[x * 1.1, 0, -5 - (i % 3) * 3]} scale={1.3} snowy />
      ))}
      <SnowBoulder3D position={[-4.2, 0, -2.5]} />
      <SnowBoulder3D position={[4.5, 0, -3.0]} />
      <Lineless2DCharacterRig
        archetype="kid" garmentStyle="vest" vestOrCloakColor="#9E4234"
        position={[-1.55, 0, -0.75]} action="shiver" eyelidMood="wide_fear"
        mouthMood="clenched_teeth" lookX={0.75} blinkOffsetFrames={3}
      />
      <Lineless2DCharacterRig
        archetype="elder" garmentStyle="cloak" vestOrCloakColor="#8B6A47" hasBeard
        position={[-0.15, 0, 0.25]} action="talk_gesturing" isTalking
        eyelidMood="skeptical" lookX={0.55} blinkOffsetFrames={13}
      />
      <Lineless2DCharacterRig
        archetype="guard" garmentStyle="tabard" vestOrCloakColor="#7C2228"
        hairStyle="helmet" hasBelt position={[1.45, 0, 1.35]} action="hands_on_hips"
        eyelidMood="angry_v" mouthMood="clenched_teeth" lookX={-0.75} blinkOffsetFrames={21}
      />
      <AtmosphereParticles3D mode="snow" count={130} />
    </Canvas3D>
    <CinematicVignetteOverlay />
  </AbsoluteFill>
);

export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
    <Series>
      <Series.Sequence durationInFrames={102}><Shot1 /></Series.Sequence>
      <Series.Sequence durationInFrames={96}><Shot2 /></Series.Sequence>
      <Series.Sequence durationInFrames={72}><Shot3 /></Series.Sequence>
      <Series.Sequence durationInFrames={30}>
        <OpaqueLuxuryChapterCard chapterLabel="CHAPTER I" title="THE WATCHFIRE" />
      </Series.Sequence>
    </Series>
  </AbsoluteFill>
);
