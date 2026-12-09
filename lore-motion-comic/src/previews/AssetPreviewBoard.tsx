import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { CharacterRig, Expression } from "../components/characters/CharacterRig";
import { EnvironmentStack, EnvPreset } from "../components/environments/EnvironmentStack";
import { CalloutTag, RubberStamp, PolaroidCard } from "../components/ui/Overlays";
import { palette, fonts } from "../theme/tokens";

export const PREVIEW_CARDS = 4;
export const PREVIEW_FRAMES_PER_CARD = 90;

const EXPRESSIONS: Expression[] = ["neutral", "stern", "angry", "sad", "shocked", "smirk", "talking"];

const Header: React.FC<{ title: string }> = ({ title }) => (
  <div style={{ position: "absolute", top: 36, left: 56, fontFamily: fonts.label, color: palette.gold, letterSpacing: "0.2em", fontSize: 26, textTransform: "uppercase" }}>
    AssetPreviewBoard — {title}
  </div>
);

// Card 1: adult expression matrix. Card 2: child / adult / silhouette rigs.
const CardCharacters: React.FC = () => (
  <AbsoluteFill style={{ background: "#16161C" }}>
    <Header title="Expression matrix" />
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      {EXPRESSIONS.map((e, i) => (
        <CharacterRig key={e} variant="adult" expression={e} x={60 + i * 260} y={260} scale={1.0} />
      ))}
    </svg>
  </AbsoluteFill>
);

const CardVariants: React.FC = () => (
  <AbsoluteFill style={{ background: "#16161C" }}>
    <Header title="Age variants" />
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
      <CharacterRig variant="child" expression="neutral" x={200} y={260} scale={1.6} />
      <CharacterRig variant="adult" outfit="tactical" expression="stern" x={760} y={200} scale={1.6} rimLightColor="#FF8A2B" />
      <CharacterRig variant="silhouette" x={1300} y={200} scale={1.6} rimLightColor="#60A5FA" rimLightSide="right" />
    </svg>
  </AbsoluteFill>
);

const CardEnvironments: React.FC = () => {
  const frame = useCurrentFrame();
  const presets: EnvPreset[] = ["burningRowhouse", "coldStreet", "warmInterior"];
  const i = Math.min(2, Math.floor(frame / 30));
  return (
    <AbsoluteFill>
      <EnvironmentStack preset={presets[i]} bgBlurPx={frame % 60 < 30 ? 0 : 7} />
      <Header title={`${presets[i]} · ${frame % 60 < 30 ? "wide" : "bokeh 7px"}`} />
    </AbsoluteFill>
  );
};

const CardUIKit: React.FC = () => (
  <AbsoluteFill style={{ background: "#16161C" }}>
    <Header title="Props & motion UI" />
    <PolaroidCard x={120} y={200} rotate={-5} caption="the house" startFrame={0} width={340}><div /></PolaroidCard>
    <CalloutTag text="The Survivor" x={600} y={260} startFrame={0} />
    <RubberStamp text="DECEASED" x={600} y={520} impactFrame={0} />
    <RubberStamp text="EXPOSED" color="#15803D" x={1100} y={520} impactFrame={0} rotate={-8} />
  </AbsoluteFill>
);

export const AssetPreviewBoard: React.FC = () => (
  <AbsoluteFill style={{ background: "#0B0B0D" }}>
    <Sequence from={0} durationInFrames={PREVIEW_FRAMES_PER_CARD}><CardCharacters /></Sequence>
    <Sequence from={90} durationInFrames={PREVIEW_FRAMES_PER_CARD}><CardVariants /></Sequence>
    <Sequence from={180} durationInFrames={PREVIEW_FRAMES_PER_CARD}><CardEnvironments /></Sequence>
    <Sequence from={270} durationInFrames={PREVIEW_FRAMES_PER_CARD}><CardUIKit /></Sequence>
  </AbsoluteFill>
);
