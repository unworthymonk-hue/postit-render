import React from "react";
import { AbsoluteFill } from "remotion";
import { StoryXCharacterRig, ExpressionType } from "./references/StoryXCharacterRig";
import { VillageExteriorSet, WarBurningVillageBackdrop, EditorialEuropeMap } from "./references/StoryXPropsAndSets";
import { OpaqueChapterCard } from "./references/StoryXHudAndEnvironments";
import { Stage } from "./Stage";

const EXPRESSIONS: ExpressionType[] = ["stern", "angry", "sad", "smirk", "calm_smile", "shocked"];

// Each tile is a full 1920x1080 scene scaled to half size inside a 2x2 grid.
const Tile: React.FC<{ col: number; row: number; children: React.ReactNode }> = ({ col, row, children }) => (
  <div
    style={{
      position: "absolute",
      left: col * 960,
      top: row * 540,
      width: 960,
      height: 540,
      overflow: "hidden",
    }}
  >
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transform: "scale(0.5)", transformOrigin: "top left" }}>
      {children}
    </div>
  </div>
);

export const AssetPreviewBoard: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#111" }}>
    <Tile col={0} row={0}>
      <Stage><VillageExteriorSet /></Stage>
    </Tile>
    <Tile col={1} row={0}>
      <Stage><WarBurningVillageBackdrop bgBlurPx={7} /></Stage>
    </Tile>
    <Tile col={0} row={1}>
      <Stage><EditorialEuropeMap /></Stage>
    </Tile>
    <Tile col={1} row={1}>
      <Stage>
        <rect x={0} y={0} width={1920} height={1080} fill="#0B0B0D" />
        {EXPRESSIONS.map((expr, i) => (
          <StoryXCharacterRig
            key={expr}
            x={160 + i * 320}
            y={1000}
            scale={1.35}
            mode="mcu"
            ageStage="young_adult"
            expression={expr}
            action="talk_gesturing"
            isTalking
            lookTargetX={i % 2 === 0 ? 0.6 : -0.6}
          />
        ))}
      </Stage>
    </Tile>
  </AbsoluteFill>
);

export const ChapterPreview: React.FC = () => (
  <OpaqueChapterCard chapterLabel="CHAPTER I" title="THE SURVIVOR" />
);
