import React from "react";
import { AbsoluteFill, Series, useCurrentFrame } from "remotion";
import { AtmosphereParticles3D, Dynamic3DCameraRig, LayeredPineTree3D, Matte3DMaterial } from "./Matte3DWorldAndCamera";
import { Lineless2DCharacterRig } from "./Lineless2DCharacterRig";
import { CampSet, CliffSet, ClearingSet, SceneLights, Stage } from "./Sets";
import { ElderRig, GuardRig, KidRig } from "./Cast";
import { Caption, ChapterCard } from "./Overlays";

/* ---------- SHOT 1 (f0-102): camp clearing, walk + eat, truck + orbit ---------- */
const Shot1: React.FC = () => {
  const frame = useCurrentFrame();
  const kidAction = frame < 66 ? "walk_in" : "eat";
  return (
    <AbsoluteFill>
      <Stage bg="#B7C6D3" fog={["#B7C6D3", 22, 75]}>
        <SceneLights mood="day" />
        <Dynamic3DCameraRig
          durationInFrames={102}
          fromPos={[-6.5, 1.9, 9.5]}
          toPos={[3.5, 2.1, 8.6]}
          fromLookAt={[-2, 1.2, 0]}
          toLookAt={[1, 1.3, 0]}
          orbitArcDeg={14}
          handheldStrength={0.03}
        />
        <CampSet />
        {/* foreground 3D pine the truck pan glides past */}
        <LayeredPineTree3D position={[-0.8, 0, 4.4]} scale={0.95} snowy={false} foliageColor="#2E4A3A" />
        <AtmosphereParticles3D mode="snow" count={60} bounds={[22, 9, 14]} />
        <KidRig
          position={[-1.9, 0, 1.9]}
          walkFrom={[-7.5, 0, 2.6]}
          walkStartFrame={0}
          walkDurationFrames={66}
          action={kidAction}
          actionStartFrame={66}
          lookX={0.3}
        />
        <ElderRig
          position={[1.7, 0, 0.6]}
          action="clasped_warm"
          mouthMood="smile"
          lookX={-0.4}
          blinkOffsetFrames={11}
        />
      </Stage>
      <Caption text="While the others stayed by the fire, the kid packed a crust of bread and walked toward the ridge." />
    </AbsoluteFill>
  );
};

/* ---------- SHOT 2 (f102-198): foreground trunk wipe -> stepped cliffs, back-view climb ---------- */
const TinyPatrol: React.FC<{ i: number }> = ({ i }) => {
  const frame = useCurrentFrame();
  const x0 = -13 + i * 1.3;
  const z = -4 - i * 0.35;
  const x = x0 + (3 * frame) / 96;
  return (
    <>
      <Lineless2DCharacterRig
        position={[x0 + 3, 0, z]}
        walkFrom={[x0, 0, z]}
        walkStartFrame={0}
        walkDurationFrames={96}
        action="walk_across"
        scale={0.3}
        archetype="guard"
        hairStyle="helmet"
        garmentStyle="tabard"
        vestOrCloakColor="#3F5E8C"
        shirtColor="#9AA3AE"
        hasBelt
        blinkOffsetFrames={i * 5}
      />
      {/* warm torch light pool on the snow under each patrol */}
      <mesh position={[x, 0.02, z]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.95, 20]} />
        <meshBasicMaterial color="#FFB86C" transparent opacity={0.3} />
      </mesh>
    </>
  );
};

const Shot2: React.FC = () => (
  <AbsoluteFill>
    <Stage bg="#16203A" fog={["#16203A", 30, 115]}>
      <SceneLights mood="night" />
      <Dynamic3DCameraRig
        durationInFrames={96}
        fromPos={[-2.4, 1.1, 9.5]}
        toPos={[1.2, 4.6, 8.2]}
        fromLookAt={[-1, 1.4, 0]}
        toLookAt={[0.8, 3.4, -2.5]}
        handheldStrength={0.03}
      />
      <CliffSet />
      {/* true 3D foreground occluder: camera trucks past this trunk to reveal the cliffs */}
      <mesh position={[-2.2, 5, 6]} castShadow>
        <cylinderGeometry args={[0.9, 1.05, 10, 7]} />
        <Matte3DMaterial color="#2A1F1A" />
      </mesh>
      {[0, 1, 2, 3].map((i) => (
        <TinyPatrol key={i} i={i} />
      ))}
      <KidRig position={[-0.4, 1.47, -1.0]} view="back" action="climb_back" blinkOffsetFrames={3} />
      <ElderRig position={[1.6, 2.67, -2.9]} view="back" action="climb_back" blinkOffsetFrames={9} />
    </Stage>
    <Caption text="Beyond the frozen ledges, the watch patrols were already climbing the valley road." />
  </AbsoluteFill>
);

/* ---------- SHOT 3A (f198-268): confrontation, impact shake at local f8 (global f206) ---------- */
const Shot3A: React.FC = () => {
  const frame = useCurrentFrame();
  const guardAction = frame < 8 ? "walk_in" : "hands_on_hips";
  const elderTalking = frame >= 16;
  return (
    <AbsoluteFill>
      <Stage bg="#1B2440" fog={["#1B2440", 14, 65]}>
        <SceneLights mood="night" />
        <Dynamic3DCameraRig
          durationInFrames={70}
          fromPos={[0.5, 1.9, 9.4]}
          toPos={[0.3, 1.7, 6.9]}
          fromLookAt={[0, 1.2, 0]}
          toLookAt={[0, 1.3, 0.5]}
          orbitArcDeg={12}
          impactFrames={[8]}
          shakeIntensity={0.12}
          handheldStrength={0.03}
        />
        <ClearingSet />
        <AtmosphereParticles3D mode="snow" count={120} bounds={[18, 10, 14]} />
        <GuardRig
          position={[2.0, 0, 0.2]}
          walkFrom={[2.9, 0, -0.4]}
          walkStartFrame={0}
          walkDurationFrames={8}
          action={guardAction}
          eyelidMood="angry_v"
          mouthMood="clenched_teeth"
          lookX={-0.5}
        />
        <KidRig
          position={[-2.0, 0, 0.9]}
          action="shiver"
          eyelidMood="wide_fear"
          mouthMood="clenched_teeth"
          lookX={0.5}
          blinkOffsetFrames={6}
        />
        <ElderRig
          position={[0, 0, 1.1]}
          walkFrom={[0, 0, -0.3]}
          walkStartFrame={0}
          walkDurationFrames={16}
          action={elderTalking ? "talk_gesturing" : "walk_in"}
          isTalking={elderTalking}
          lookX={0.4}
          blinkOffsetFrames={14}
        />
      </Stage>
      {frame >= 16 ? <Caption speaker="ELDER MENTOR" text="Stay behind me. Let me do the talking." /> : null}
    </AbsoluteFill>
  );
};

/* ---------- Composition: non-overlapping series, 102 + 96 + 70 + 32 = 300 frames ---------- */
export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
    <Series>
      <Series.Sequence durationInFrames={102}><Shot1 /></Series.Sequence>
      <Series.Sequence durationInFrames={96}><Shot2 /></Series.Sequence>
      <Series.Sequence durationInFrames={70}><Shot3A /></Series.Sequence>
      <Series.Sequence durationInFrames={32}><ChapterCard kicker="CHAPTER I" title="THE WATCHFIRE" /></Series.Sequence>
    </Series>
  </AbsoluteFill>
);
