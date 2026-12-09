import React from "react";
import { AbsoluteFill, Series } from "remotion";
import { StoryXCharacterRig, EdgeAnchoredReachingArm } from "./references/StoryXCharacterRig";
import { VillageExteriorSet, VectorRifle, WarBurningVillageBackdrop, EditorialEuropeMap, FloatingMemoryHelmet } from "./references/StoryXPropsAndSets";
import { DocumentaryHudLayer, NamePill, RubberStamp, SunburstBackdrop, OpaqueChapterCard } from "./references/StoryXHudAndEnvironments";
import { CameraRig, AtmosphereLayer } from "./references/StoryXCameraAndFx";
import { Stage } from "./Stage";

const SERIES = "STORY OF THE SOLDIER";

// Scene 1: The Village (f0-75)
const SceneVillage: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <CameraRig durationInFrames={75} zoomFrom={1.0} zoomTo={1.04}>
      <Stage>
        <VillageExteriorSet />
        <StoryXCharacterRig
          x={620}
          y={905}
          mode="standing"
          ageStage="child"
          expression="stern"
          action="walk_in"
          walkFromX={420}
          walkDurationFrames={38}
          lookTargetX={0.8}
          topColor="#9A4B2F"
          topStyle="sweater"
        />
        <StoryXCharacterRig
          x={1140}
          y={910}
          mode="standing"
          ageStage="young_adult"
          expression="calm_smile"
          action="idle_alive"
          rightArmPose="wave"
          topColor="#4B5563"
          topStyle="sweater"
        />
        <NamePill text="THE BROTHER" targetHeadX={1140} targetHeadY={330} enterFrame={18} />
      </Stage>
    </CameraRig>
    <DocumentaryHudLayer location="THE VILLAGE" seriesTitle={SERIES} />
  </AbsoluteFill>
);

// Scene 2: The War (f75-156)
const SceneWar: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <Stage>
      <WarBurningVillageBackdrop bgBlurPx={7} />
      <StoryXCharacterRig
        x={760}
        y={725}
        scale={1.48}
        mode="mcu"
        ageStage="young_adult"
        expression="sad"
        expressionAfter={{ frame: 28, expression: "stern" }}
        action="flinch"
        actionFrame={28}
        lookTargetX={0}
        lookShift={{ frame: 22, toX: 0.85 }}
        hasEyebrowScar
        topStyle="uniform"
        helmetColor="#4A5233"
        hairStyle="helmet"
      />
      <EdgeAnchoredReachingArm side="right" enterFrame={18} targetHandX={1275} targetHandY={545}>
        <g transform="rotate(90)">
          <VectorRifle />
        </g>
      </EdgeAnchoredReachingArm>
    </Stage>
    <AtmosphereLayer mode="embers" />
    <DocumentaryHudLayer location="THE WAR" seriesTitle={SERIES} />
  </AbsoluteFill>
);

// Scene 3: The Crossing (f156-234)
const SceneCrossing: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <CameraRig durationInFrames={78} impactFrames={[46]} shakeIntensity={8}>
      <Stage>
        <EditorialEuropeMap routeStartFrame={14} routeDurationFrames={34} />
        <RubberStamp text="MISSING" x={640} y={320} startFrame={46} />
      </Stage>
    </CameraRig>
    <DocumentaryHudLayer location="THE CROSSING" seriesTitle={SERIES} />
  </AbsoluteFill>
);

// Scene 4A: The Survivor Portrait (f234-270)
const SceneSurvivor: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <CameraRig durationInFrames={36} zoomFrom={1.0} zoomTo={1.07}>
      <Stage>
        <SunburstBackdrop />
        <FloatingMemoryHelmet x={580} y={440} />
        <StoryXCharacterRig
          x={960}
          y={725}
          scale={1.52}
          mode="mcu"
          ageStage="weathered"
          expression="stern"
          action="nod"
          actionFrame={8}
          hasStubble
          hasEyebrowScar
          topStyle="jacket"
          lookTargetX={0}
        />
      </Stage>
    </CameraRig>
    <DocumentaryHudLayer location="THE SURVIVOR" seriesTitle={SERIES} />
  </AbsoluteFill>
);

// Scene 4B: Opaque chapter card (f270-300)
const SceneChapter: React.FC = () => (
  <OpaqueChapterCard chapterLabel="CHAPTER I" title="THE SURVIVOR" />
);

export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <Series>
      <Series.Sequence durationInFrames={75}><SceneVillage /></Series.Sequence>
      <Series.Sequence durationInFrames={81}><SceneWar /></Series.Sequence>
      <Series.Sequence durationInFrames={78}><SceneCrossing /></Series.Sequence>
      <Series.Sequence durationInFrames={36}><SceneSurvivor /></Series.Sequence>
      <Series.Sequence durationInFrames={30}><SceneChapter /></Series.Sequence>
    </Series>
  </AbsoluteFill>
);
