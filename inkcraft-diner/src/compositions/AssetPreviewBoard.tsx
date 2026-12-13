import React from 'react';
import { AbsoluteFill } from 'remotion';
import {
  InkCraft2DCharacterRig,
  type CharacterView,
} from '../studio/2d-characters/InkCraft2DCharacterRig';
import { Cinema2DCameraRig } from '../studio/2d-camera/Cinema2DCameraRig';
import {
  RainyAlleyStreet2D,
  MidnightDinerInterior2D,
} from '../studio/2d-world/Detailed2DWorldKit';
import { CinemaPostGrade2D } from '../studio/2d-lighting/Lighting2DRig';
import { KAI_BASE, TALL_MAN_BASE } from '../characters/cast';

const VIEWS: Array<{ view: CharacterView; label: string }> = [
  { view: 'front', label: 'FRONT' },
  { view: 'three_quarter', label: '3/4 HERO' },
  { view: 'profile', label: 'PROFILE' },
  { view: 'back', label: 'BACK' },
];

/**
 * Studio AssetPreviewBoard (1920x1080)
 * Shows 4-angle character turnarounds, close-up face/eye shading inspection,
 * and character-free 2D perspective sets with full volumetric lighting.
 */
export const AssetPreviewBoard: React.FC = () => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0E1019',
        color: '#F5EFE6',
        fontFamily: 'system-ui, -apple-system, Segoe UI, sans-serif',
        padding: 36,
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        gap: 24,
      }}
    >
      {/* Header */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'baseline',
          borderBottom: '1px solid rgba(255, 216, 155, 0.22)',
          paddingBottom: 14,
        }}
      >
        <div>
          <div
            style={{
              fontSize: 13,
              letterSpacing: 4,
              color: '#D9A638',
              fontWeight: 700,
            }}
          >
            INKCRAFT 2D CINEMA STUDIO V2 — ASSET PREVIEW BOARD
          </div>
          <div style={{ fontSize: 30, fontWeight: 800, marginTop: 4 }}>
            The Midnight Diner v2 · Cast Turnarounds, Detail Sheet & Perspective Sets
          </div>
        </div>
        <div style={{ fontSize: 14, color: '#A5A8BA' }}>
          100% Pure 2D Vector + SVG Shaders · Spherical 3D-Illusion Volume
        </div>
      </div>

      {/* Main Grid */}
      <div
        style={{
          flex: 1,
          display: 'grid',
          gridTemplateColumns: '1.35fr 0.75fr 0.9fr',
          gap: 24,
          minHeight: 0,
        }}
      >
        {/* Left Column: 4-Angle Turnarounds (Kai + Tall Man) */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {/* Kai Turnaround */}
          <div
            style={{
              flex: 1,
              background: 'linear-gradient(180deg, #171B2A 0%, #121521 100%)',
              borderRadius: 14,
              border: '1px solid rgba(255,255,255,0.08)',
              padding: 16,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <div style={{ fontSize: 14, fontWeight: 700, color: '#FFD89B', letterSpacing: 2 }}>
              KAI (PROTAGONIST) — 4-ANGLE TURNAROUND
            </div>
            <svg viewBox="0 0 820 380" width="100%" height="100%">
              {VIEWS.map((item, idx) => (
                <g key={item.view}>
                  <InkCraft2DCharacterRig
                    {...KAI_BASE}
                    x={110 + idx * 200}
                    y={325}
                    scale={0.72}
                    view={item.view}
                    action="idle_alive"
                    eyelidMood="deadpan"
                    rightHandProp={item.view === 'three_quarter' ? 'coffee_cup' : 'none'}
                    lightDirection="top"
                    ambientLightTint="#3B5B8C"
                    rimLightColor="#FFD89B"
                    hideLegsWhenSeated={false}
                  />
                  <text
                    x={110 + idx * 200}
                    y={366}
                    textAnchor="middle"
                    fill="#9EA4B8"
                    fontSize={13}
                    fontWeight={700}
                    letterSpacing={2}
                  >
                    {item.label}
                  </text>
                </g>
              ))}
            </svg>
          </div>

          {/* Tall Man Turnaround */}
          <div
            style={{
              flex: 1,
              background: 'linear-gradient(180deg, #1B1722 0%, #14111A 100%)',
              borderRadius: 14,
              border: '1px solid rgba(255,255,255,0.08)',
              padding: 16,
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <div style={{ fontSize: 14, fontWeight: 700, color: '#FFB86C', letterSpacing: 2 }}>
              THE TALL MAN (ANTAGONIST) — 4-ANGLE TURNAROUND
            </div>
            <svg viewBox="0 0 820 380" width="100%" height="100%">
              {VIEWS.map((item, idx) => (
                <g key={item.view}>
                  <InkCraft2DCharacterRig
                    {...TALL_MAN_BASE}
                    x={110 + idx * 200}
                    y={330}
                    scale={0.68}
                    view={item.view}
                    action="idle_alive"
                    eyelidMood="angry_v"
                    mouth="frown"
                    lightDirection="top"
                    ambientLightTint="#6B4226"
                    rimLightColor="#FFB86C"
                    hideLegsWhenSeated={false}
                  />
                  <text
                    x={110 + idx * 200}
                    y={366}
                    textAnchor="middle"
                    fill="#9EA4B8"
                    fontSize={13}
                    fontWeight={700}
                    letterSpacing={2}
                  >
                    {item.label}
                  </text>
                </g>
              ))}
            </svg>
          </div>
        </div>

        {/* Center Column: Tight Face, Eye & Clothing Shader Inspection */}
        <div
          style={{
            background: 'linear-gradient(180deg, #1B1926 0%, #111018 100%)',
            borderRadius: 14,
            border: '1px solid rgba(255, 216, 155, 0.16)',
            padding: 16,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ fontSize: 14, fontWeight: 700, color: '#FFD89B', letterSpacing: 2 }}>
            CLOSE-UP SHADER & EYE DETAIL
          </div>
          <svg viewBox="0 0 420 680" width="100%" height="84%">
            <InkCraft2DCharacterRig
              {...KAI_BASE}
              x={210}
              y={760}
              scale={1.82}
              view="three_quarter"
              action="sit_relaxed"
              eyelidMood="skeptical"
              mouth="smirk"
              lookX={0.45}
              lightDirection="top"
              ambientLightTint="#6B4226"
              rimLightColor="#FFD89B"
              hideLegsWhenSeated={true}
              showGroundShadow={false}
            />
          </svg>
          <div style={{ fontSize: 13, color: '#B4B7C9', lineHeight: 1.5 }}>
            Spherical radial skin/hoodie volume · Under-beanie &amp; under-chin cast shadows ·
            Multi-ring glossy irises + eyelid sclera shadow + dual catchlights · Zipper &amp; knit ribs
          </div>
        </div>

        {/* Right Column: Character-Free 2D Perspective Sets */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {/* Set 1: Rainy Alley */}
          <div
            style={{
              flex: 1,
              position: 'relative',
              borderRadius: 14,
              overflow: 'hidden',
              border: '1px solid rgba(255,255,255,0.1)',
            }}
          >
            <Cinema2DCameraRig preset="establishing_pan" durationInFrames={180} fromZoom={1.0} toZoom={1.0}>
              <RainyAlleyStreet2D width={1080} height={1920} />
            </Cinema2DCameraRig>
            <CinemaPostGrade2D mood="rainy_street_noir" />
            <div
              style={{
                position: 'absolute',
                left: 14,
                bottom: 12,
                zIndex: 80,
                backgroundColor: 'rgba(8, 10, 18, 0.82)',
                padding: '6px 12px',
                borderRadius: 6,
                fontSize: 12,
                fontWeight: 700,
                letterSpacing: 1.5,
                color: '#8CE2FF',
              }}
            >
              SET 1: 1-PT PERSPECTIVE RAINY ALLEY
            </div>
          </div>

          {/* Set 2: Midnight Diner */}
          <div
            style={{
              flex: 1,
              position: 'relative',
              borderRadius: 14,
              overflow: 'hidden',
              border: '1px solid rgba(255,255,255,0.1)',
            }}
          >
            <Cinema2DCameraRig preset="dialogue_drift" durationInFrames={180} fromZoom={1.0} toZoom={1.0}>
              <MidnightDinerInterior2D width={1080} height={1920} />
            </Cinema2DCameraRig>
            <CinemaPostGrade2D mood="warm_diner_night" />
            <div
              style={{
                position: 'absolute',
                left: 14,
                bottom: 12,
                zIndex: 80,
                backgroundColor: 'rgba(18, 12, 16, 0.82)',
                padding: '6px 12px',
                borderRadius: 6,
                fontSize: 12,
                fontWeight: 700,
                letterSpacing: 1.5,
                color: '#FFD89B',
              }}
            >
              SET 2: MIDNIGHT DINER BOOTH (WORLD-SPACE BLOOM)
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
