import React from "react";
import { AbsoluteFill, Series } from "remotion";
import {
  StoryXCharacterRig,
  EdgeAnchoredReachingArm,
} from "../components/characters/StoryXCharacterRig";
import {
  VillageExteriorSet,
  WarBurningVillageBackdrop,
  VectorRifle,
  EditorialEuropeMap,
  FloatingMemoryHelmet,
} from "../components/environments/StoryXPropsAndSets";
import {
  DocumentaryHudLayer,
  NamePill,
  SunburstBackdrop,
  RubberStamp,
  OpaqueChapterCard,
} from "../components/ui/StoryXHudAndEnvironments";
import {
  CameraRig,
  AtmosphereLayer,
} from "../components/camera/StoryXCameraAndFx";

const SERIES_TITLE = "STORY OF THE SOLDIER";

/**
 * Scene 1 (Frames 0-75 | 2.50s): THE VILLAGE
 * - Full 12-prop lived-in stucco village exterior + animated pecking chicken + drifting clouds
 * - Young protagonist walks in from left with leg stride, bounce, arm swing, then glances right
 * - Taller smiling older brother waves warmly and nods as NamePill pops above his head
 */
export const Scene01Village: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#6E828E" }}>
      <CameraRig
        durationInFrames={75}
        zoomFrom={1.0}
        zoomTo={1.045}
        panXFrom={-10}
        panXTo={12}
      >
        <svg viewBox="0 0 1920 1080" width="100%" height="100%">
          <VillageExteriorSet />

          {/* Young Protagonist walking in from left, then glancing toward older brother */}
          <StoryXCharacterRig
            mode="standing"
            ageStage="child"
            x={625}
            y={905}
            scale={1.0}
            expression="stern"
            action="walk_in"
            actionFrame={0}
            walkFromX={410}
            walkDurationFrames={38}
            lookTargetX={0.15}
            lookShift={{ frame: 40, toX: 0.85 }}
            hairStyle="short_crop"
            topStyle="sweater"
            topColor="#8D4B3B"
            pantsColor="#434A54"
            blinkOffsetFrames={12}
          />

          {/* Older Taller Brother waving warmly and nodding */}
          <StoryXCharacterRig
            mode="standing"
            ageStage="young_adult"
            x={1140}
            y={910}
            scale={1.06}
            expression="calm_smile"
            action="nod"
            actionFrame={22}
            rightArmPose="wave"
            lookTargetX={-0.75}
            hairStyle="slick_back"
            topStyle="sweater"
            topColor="#47667C"
            pantsColor="#574D43"
            blinkOffsetFrames={48}
          />

          {/* Anchored Name Pill above brother's head */}
          <NamePill
            text="THE BROTHER"
            targetHeadX={1140}
            targetHeadY={552}
            enterFrame={18}
          />
        </svg>
      </CameraRig>

      <AtmosphereLayer mode="dust" vignetteStrength={0.42} />
      <DocumentaryHudLayer location="THE VILLAGE" seriesTitle={SERIES_TITLE} />
    </AbsoluteFill>
  );
};

/**
 * Scene 2 (Frames 75-156 | 2.70s): THE WAR
 * - 7px bokeh burning village backdrop with flickering firelight + multi-lobed rising smoke
 * - Bottom-edge-anchored adult MCU soldier (bleeds past y=1080, zero cut-off)
 * - Unified EdgeAnchoredReachingArm slides in from off-screen gripping VectorRifle
 * - Soldier's eyes track right toward the rifle, recoils/flinches, expression hardens sad -> stern
 */
export const Scene02War: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#1E1115" }}>
      <CameraRig
        durationInFrames={81}
        zoomFrom={1.0}
        zoomTo={1.055}
        impactFrames={[28]}
        shakeIntensity={5}
      >
        <svg viewBox="0 0 1920 1080" width="100%" height="100%">
          <WarBurningVillageBackdrop bgBlurPx={7} />

          {/* Sharp foreground MCU soldier anchored cleanly off bottom edge */}
          <StoryXCharacterRig
            mode="mcu"
            ageStage="young_adult"
            x={760}
            y={590}
            scale={1.85}
            expression="sad"
            expressionAfter={{ frame: 28, expression: "stern" }}
            action="flinch"
            actionFrame={28}
            lookTargetX={0}
            lookShift={{ frame: 20, toX: 0.88, toY: 0.1 }}
            hairStyle="helmet"
            helmetColor="#535C4B"
            topStyle="uniform"
            topColor="#4D5A49"
            hasEyebrowScar
            blinkOffsetFrames={79}
          />

          {/* Unified edge-anchored arm + gripping fist + detailed rifle */}
          <EdgeAnchoredReachingArm
            side="right"
            enterFrame={16}
            targetHandX={1265}
            targetHandY={515}
            sleeveColor="#687255"
          >
            <VectorRifle scale={1.08} />
          </EdgeAnchoredReachingArm>
        </svg>
      </CameraRig>

      <AtmosphereLayer mode="embers" vignetteStrength={0.58} />
      <DocumentaryHudLayer location="THE WAR" seriesTitle={SERIES_TITLE} />
    </AbsoluteFill>
  );
};

/**
 * Scene 3 (Frames 156-234 | 2.60s): THE CROSSING
 * - Closed recognizable Europe & Adriatic map + wavy sea + mountain ticks
 * - Tilted pinned Polaroid on the Balkans + glossy 3D red pin + animated sea route
 * - Real blurred human head-and-shoulders shadow drifting on right edge
 * - MISSING rubber stamp slams over bright left parchment with damped camera shake
 */
export const Scene03Crossing: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#7D98A8" }}>
      <CameraRig
        durationInFrames={78}
        zoomFrom={1.0}
        zoomTo={1.06}
        panXFrom={0}
        panXTo={-18}
        impactFrames={[46]}
        shakeIntensity={10}
      >
        <svg viewBox="0 0 1920 1080" width="100%" height="100%">
          <EditorialEuropeMap routeStartFrame={14} routeDurationFrames={34} />

          {/* Clean stamp placement over bright open area (NOT over dark shadow) */}
          <RubberStamp
            text="MISSING"
            x={645}
            y={305}
            startFrame={46}
            rotation={-11}
          />
        </svg>
      </CameraRig>

      <AtmosphereLayer mode="dust" vignetteStrength={0.5} />
      <DocumentaryHudLayer location="THE CROSSING" seriesTitle={SERIES_TITLE} />
    </AbsoluteFill>
  );
};

/**
 * Scene 4A (Frames 234-270 | 1.20s): THE SURVIVOR PORTRAIT
 * - Rotating slate-blue sunburst + softly faded floating memory helmet
 * - Bottom-edge-anchored weathered MCU protagonist (stubble, eyebrow scar, dark coat, slow nod)
 * - Persistent LocationBadge + SeriesWatermark active from frame 0
 */
export const Scene04SurvivorPortrait: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#243244" }}>
      <CameraRig durationInFrames={36} zoomFrom={1.0} zoomTo={1.07}>
        <svg viewBox="0 0 1920 1080" width="100%" height="100%">
          <SunburstBackdrop centerX={960} centerY={540} rays={20} />
          <FloatingMemoryHelmet x={535} y={445} scale={1.38} />

          <StoryXCharacterRig
            mode="mcu"
            ageStage="weathered"
            x={960}
            y={595}
            scale={1.88}
            expression="stern"
            action="nod"
            actionFrame={8}
            hairStyle="short_crop"
            topStyle="jacket"
            topColor="#344254"
            hasEyebrowScar
            hasStubble
            blinkOffsetFrames={75}
          />
        </svg>
      </CameraRig>

      <AtmosphereLayer mode="dust" vignetteStrength={0.56} />
      <DocumentaryHudLayer location="THE SURVIVOR" seriesTitle={SERIES_TITLE} />
    </AbsoluteFill>
  );
};

/**
 * Scene 4B (Frames 270-300 | 1.00s): OPAQUE CHAPTER CARD
 * - Non-overlapping Series.Sequence guarantees zero background bleed-through
 */
export const Scene04ChapterCard: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
      <OpaqueChapterCard chapterLabel="CHAPTER I" title="THE SURVIVOR" />
      <AtmosphereLayer mode="dust" vignetteStrength={0.42} />
    </AbsoluteFill>
  );
};

/**
 * Complete 10-Second Studio Quality Demo Composition (300 frames @ 30fps)
 */
export const Demo10s: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
      <Series>
        <Series.Sequence durationInFrames={75}>
          <Scene01Village />
        </Series.Sequence>
        <Series.Sequence durationInFrames={81}>
          <Scene02War />
        </Series.Sequence>
        <Series.Sequence durationInFrames={78}>
          <Scene03Crossing />
        </Series.Sequence>
        <Series.Sequence durationInFrames={36}>
          <Scene04SurvivorPortrait />
        </Series.Sequence>
        <Series.Sequence durationInFrames={30}>
          <Scene04ChapterCard />
        </Series.Sequence>
      </Series>
    </AbsoluteFill>
  );
};
