import React from "react";
import { AbsoluteFill, Series, useCurrentFrame } from "remotion";
import { AtmosphereParticles3D, Dynamic3DCameraRig } from "./Matte3DWorldAndCamera";
import { EyelidMood, MouthMood } from "./Lineless2DCharacterRig";
import { CampSet, CliffSet, ClearingSet, Ground3D, SceneLights, Stage } from "./Sets";
import { ElderRig, GuardRig, KidRig } from "./Cast";
import { ChapterCard, SheetLabel } from "./Overlays";

const THREE_Q = { billboardMode: "fixed_standee" as const, baseRotationY: 0.5 };

/* SHEET 1: turnarounds + expression strip + live action cycles */
const EXPRESSIONS: { eyelid: EyelidMood; mouth: MouthMood; action?: "shiver" }[] = [
  { eyelid: "neutral", mouth: "neutral" },
  { eyelid: "skeptical", mouth: "frown" },
  { eyelid: "angry_v", mouth: "clenched_teeth" },
  { eyelid: "wide_fear", mouth: "round_o", action: "shiver" },
  { eyelid: "tired", mouth: "chew_closed" },
  { eyelid: "happy_squint", mouth: "smile" },
];

const Sheet1: React.FC = () => {
  const xs = [-6.4, -4.8, -3.2, -1.6, 0, 1.6, 3.2, 4.8, 6.4];
  return (
    <AbsoluteFill style={{ backgroundColor: "#D8DEE3" }}>
      <Stage bg="#D8DEE3" fog={["#D8DEE3", 30, 90]}>
        <SceneLights mood="day" />
        <Dynamic3DCameraRig durationInFrames={90} fromPos={[0, 4.6, 12.8]} toPos={[0, 4.2, 12]} fromLookAt={[0, 1, 0]} toLookAt={[0, 1, 0]} handheldStrength={0.015} />
        <Ground3D color="#C5CDD3" radius={30} />
        {/* Row 1: Kid / Elder / Guard, each Front + 3/4 (walking) + Back */}
        <KidRig position={[xs[0], 0, -1.8]} action="eat" />
        <KidRig position={[xs[1], 0, -1.8]} action="walk_across" walkFrom={[xs[1], 0, -1.8]} walkDurationFrames={100000} {...THREE_Q} />
        <KidRig position={[xs[2], 0, -1.8]} view="back" action="climb_back" />
        <ElderRig position={[xs[3], 0, -1.8]} action="talk_gesturing" isTalking />
        <ElderRig position={[xs[4], 0, -1.8]} action="clasped_warm" mouthMood="smile" {...THREE_Q} />
        <ElderRig position={[xs[5], 0, -1.8]} view="back" />
        <GuardRig position={[xs[6], 0, -1.8]} action="hands_on_hips" eyelidMood="angry_v" mouthMood="clenched_teeth" />
        <GuardRig position={[xs[7], 0, -1.8]} eyelidMood="skeptical" mouthMood="frown" {...THREE_Q} />
        <GuardRig position={[xs[8], 0, -1.8]} view="back" />
        {/* Row 2: expression strip */}
        {EXPRESSIONS.map((e, i) => (
          <ElderRig
            key={i}
            position={[-5.25 + i * 2.1, 0, 2.6]}
            scale={0.9}
            eyelidMood={e.eyelid}
            mouthMood={e.mouth}
            action={e.action ?? "idle_alive"}
            blinkOffsetFrames={i * 7}
          />
        ))}
      </Stage>
      <SheetLabel
        title="SHEET 1 / 4 - 2D lineless cast"
        lines={[
          "Row 1: Kid, Elder Mentor, Stern Guard. Each shown Front, 3/4, Back (eat, walk, climb, talk, warm hands, hips)",
          "Row 2: expression strip (neutral, skeptical, angry_v, wide_fear + shiver, tired, happy_squint)",
        ]}
      />
    </AbsoluteFill>
  );
};

/* SHEET 2: 3D set turntables */
const Turntable: React.FC<{ children: React.ReactNode; bg: string; mood: "day" | "night"; label: string }> = ({ children, bg, mood, label }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Stage bg={bg} fog={[bg, 30, 90]}>
        <SceneLights mood={mood} />
        <Dynamic3DCameraRig durationInFrames={45} fromPos={[0, 6.5, 17]} toPos={[0, 6, 15.5]} fromLookAt={[0, 1.6, 0]} toLookAt={[0, 1.6, 0]} handheldStrength={0.01} />
        <group rotation={[0, frame * 0.045, 0]} scale={0.7}>{children}</group>
      </Stage>
      <SheetLabel title={label} />
    </AbsoluteFill>
  );
};

const Sheet2: React.FC = () => (
  <Series>
    <Series.Sequence durationInFrames={45}>
      <Turntable bg="#B7C6D3" mood="day" label="SHEET 2 / 4 - 3D matte set: camp clearing (tents, crates, barrel, firelight pool)">
        <CampSet backdrop={false} groundRadius={12} />
      </Turntable>
    </Series.Sequence>
    <Series.Sequence durationInFrames={45}>
      <Turntable bg="#16203A" mood="night" label="SHEET 2 / 4 - 3D matte set: stepped snow cliffs (icicles, caps)">
        <CliffSet backdrop={false} groundRadius={12} />
      </Turntable>
    </Series.Sequence>
  </Series>
);

/* SHEET 3: rigging + real cast shadows under an orbiting camera */
const Sheet3: React.FC = () => (
  <AbsoluteFill>
    <Stage bg="#1B2440" fog={["#1B2440", 14, 65]}>
      <SceneLights mood="night" />
      <Dynamic3DCameraRig durationInFrames={90} fromPos={[-1, 2.4, 9]} toPos={[1, 2.2, 8]} fromLookAt={[0, 1.1, 0]} toLookAt={[0, 1.1, 0]} orbitArcDeg={32} handheldStrength={0.02} />
      <ClearingSet backdrop={false} groundRadius={24} />
      <KidRig position={[4, 0, 1.6]} walkFrom={[-4, 0, 1.6]} walkDurationFrames={90} action="walk_across" />
      <ElderRig position={[0, 0, -0.6]} action="talk_gesturing" isTalking />
      <GuardRig position={[2.8, 0, -0.4]} action="hands_on_hips" eyelidMood="angry_v" mouthMood="clenched_teeth" />
    </Stage>
    <div style={{ position: "absolute", right: 36, top: 28, color: "#EAF0FA", fontFamily: "system-ui, sans-serif", fontSize: 21, lineHeight: 1.45, background: "rgba(11,11,13,0.55)", padding: "14px 20px", borderRadius: 12 }}>
      <div style={{ fontSize: 28, fontWeight: 700, marginBottom: 6 }}>SHEET 3 / 4 - Movable body-part rig</div>
      <div>Head / neck tilt + nod</div>
      <div>Eyes + eyelid masks + pupil gaze + blink</div>
      <div>Brow + 7-state mouth swaps</div>
      <div>Torso breathing / lean / shiver</div>
      <div>L/R upper arm, forearm, soft hand (prop socket)</div>
      <div>L/R legs + flat domed shoes (X/Z walk)</div>
      <div>Back-view swap for climbs</div>
      <div style={{ marginTop: 6, opacity: 0.85 }}>Real cast shadows, soft clamped billboarding</div>
    </div>
  </AbsoluteFill>
);

/* SHEET 4: particles + opaque chapter card */
const Sheet4: React.FC = () => (
  <Series>
    <Series.Sequence durationInFrames={45}>
      <AbsoluteFill>
        <Stage bg="#0F1626" fog={["#0F1626", 10, 40]}>
          <SceneLights mood="night" />
          <Dynamic3DCameraRig durationInFrames={45} fromPos={[0, 2.5, 9]} toPos={[0.6, 2.8, 8]} fromLookAt={[0, 2, 0]} toLookAt={[0, 2, 0]} handheldStrength={0.02} />
          <AtmosphereParticles3D mode="snow" count={140} bounds={[18, 10, 12]} />
          <AtmosphereParticles3D mode="embers" count={50} bounds={[8, 8, 6]} />
          <AtmosphereParticles3D mode="dust" count={40} bounds={[16, 6, 10]} />
        </Stage>
        <div style={{ position: "absolute", top: 28, left: 36, color: "#EAF0FA", fontFamily: "system-ui, sans-serif", fontSize: 30, fontWeight: 700 }}>
          SHEET 4 / 4 - deterministic particles (snow, embers, dust), then opaque chapter card
        </div>
      </AbsoluteFill>
    </Series.Sequence>
    <Series.Sequence durationInFrames={45}>
      <ChapterCard kicker="CHAPTER I" title="THE WATCHFIRE" />
    </Series.Sequence>
  </Series>
);

export const AssetPreviewBoard: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
    <Series>
      <Series.Sequence durationInFrames={90}><Sheet1 /></Series.Sequence>
      <Series.Sequence durationInFrames={90}><Sheet2 /></Series.Sequence>
      <Series.Sequence durationInFrames={90}><Sheet3 /></Series.Sequence>
      <Series.Sequence durationInFrames={90}><Sheet4 /></Series.Sequence>
    </Series>
  </AbsoluteFill>
);
