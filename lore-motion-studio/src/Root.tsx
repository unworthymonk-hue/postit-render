import React from "react";
import { Composition, Folder } from "remotion";
import {
  Demo10s,
  Scene01Village,
  Scene02War,
  Scene03Crossing,
  Scene04SurvivorPortrait,
  Scene04ChapterCard,
} from "./demo/Demo10s";
import { AssetPreviewBoard } from "./previews/AssetPreviewBoard";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* 1. Primary 10-Second Studio Quality Demo */}
      <Composition
        id="Demo10s"
        component={Demo10s}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
      />

      {/* 2. Mandatory Asset Preview Board (Characters, Environments, Props, HUD) */}
      <Composition
        id="AssetPreviewBoard"
        component={AssetPreviewBoard}
        durationInFrames={360}
        fps={30}
        width={1920}
        height={1080}
      />

      {/* 3. Individual Scene Inspector Compositions */}
      <Folder name="Demo-Scenes">
        <Composition
          id="Scene01-Village"
          component={Scene01Village}
          durationInFrames={75}
          fps={30}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene02-War"
          component={Scene02War}
          durationInFrames={81}
          fps={30}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene03-Crossing"
          component={Scene03Crossing}
          durationInFrames={78}
          fps={30}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene04-SurvivorPortrait"
          component={Scene04SurvivorPortrait}
          durationInFrames={36}
          fps={30}
          width={1920}
          height={1080}
        />
        <Composition
          id="Scene05-ChapterCard"
          component={Scene04ChapterCard}
          durationInFrames={30}
          fps={30}
          width={1920}
          height={1080}
        />
      </Folder>
    </>
  );
};
