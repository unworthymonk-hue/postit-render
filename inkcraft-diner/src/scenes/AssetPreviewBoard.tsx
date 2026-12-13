import React from 'react';
import { AbsoluteFill, Series } from 'remotion';
import {
  InkCraft2DCharacterRig,
  type CharacterView,
  type EyelidMood,
  type InkCraftCharacterProps,
} from '../studio/2d-characters/InkCraft2DCharacterRig';
import { RainyNightStreet2D, MidnightDinerInterior2D } from '../studio/2d-world/Detailed2DWorldKit';
import { Cinema2DCameraRig } from '../studio/2d-camera/Cinema2DCameraRig';
import { Lighting2DRig } from '../studio/2d-lighting/Lighting2DRig';
import { CinemaVignetteOverlay } from '../studio/2d-atmosphere/Atmosphere2DVfx';
import { KAI_BASE_PROPS, TALL_MAN_BASE_PROPS } from '../cast/demoCast';

const VIEWS: { view: CharacterView; label: string }[] = [
  { view: 'front', label: 'FRONT' },
  { view: 'three_quarter', label: '3/4 HERO' },
  { view: 'profile', label: 'PROFILE' },
  { view: 'back', label: 'BACK' },
];

const EXPRESSIONS: { mood: EyelidMood; label: string }[] = [
  { mood: 'deadpan', label: 'DEADPAN' },
  { mood: 'skeptical', label: 'SKEPTICAL' },
  { mood: 'angry_v', label: 'ANGRY V' },
  { mood: 'shocked', label: 'SHOCKED' },
  { mood: 'smug', label: 'SMUG' },
];

const CharacterSheetPage: React.FC<{
  title: string;
  subtitle: string;
  baseProps: Partial<InkCraftCharacterProps>;
  scale: number;
}> = ({ title, subtitle, baseProps, scale }) => (
  <AbsoluteFill
    style={{
      background: 'radial-gradient(circle at 50% 30%, #1B1D29 0%, #0D0E14 100%)',
      color: '#F2ECE1',
      fontFamily: 'Georgia, serif',
      padding: '46px 64px',
      boxSizing: 'border-box',
    }}
  >
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
      <div>
        <div style={{ fontSize: 16, letterSpacing: 6, color: '#E0B864' }}>
          INKCRAFT 2D ASSET PREVIEW BOARD
        </div>
        <div style={{ fontSize: 42, fontWeight: 700, marginTop: 6 }}>{title}</div>
      </div>
      <div style={{ fontSize: 18, color: '#B4B8C8', fontFamily: 'sans-serif' }}>{subtitle}</div>
    </div>

    <svg viewBox="0 0 1792 860" width="100%" height="84%" style={{ marginTop: 22 }}>
      {/* Section 1: 4-Angle Turnaround */}
      <text x={24} y={28} fill="#E0B864" fontFamily="sans-serif" fontSize={18} letterSpacing={4}>
        4-ANGLE TURNAROUND SHEET
      </text>
      {VIEWS.map((item, idx) => {
        const cx = 225 + idx * 445;
        return (
          <g key={item.view}>
            <rect
              x={cx - 195}
              y={46}
              width={390}
              height={420}
              rx={14}
              fill="#141722"
              stroke="#2C3246"
              strokeWidth={2}
            />
            <InkCraft2DCharacterRig
              {...baseProps}
              x={cx}
              y={420}
              scale={scale}
              view={item.view}
              action="idle_alive"
              eyelidMood="deadpan"
              lightDirection="right"
              rimLightColor="#FFD79A"
              rimLightOpacity={0.78}
            />
            <text
              x={cx}
              y={454}
              textAnchor="middle"
              fill="#AEB6C8"
              fontFamily="sans-serif"
              fontSize={16}
              letterSpacing={3}
            >
              {item.label}
            </text>
          </g>
        );
      })}

      {/* Section 2: 5-Expression Strip */}
      <text x={24} y={518} fill="#E0B864" fontFamily="sans-serif" fontSize={18} letterSpacing={4}>
        EYELID MASK &amp; EXPRESSION STRIP
      </text>
      {EXPRESSIONS.map((exp, idx) => {
        const cx = 185 + idx * 355;
        return (
          <g key={exp.mood}>
            <rect
              x={cx - 155}
              y={536}
              width={310}
              height={300}
              rx={14}
              fill="#141722"
              stroke="#2C3246"
              strokeWidth={2}
            />
            <clipPath id={`exp-clip-${idx}`}>
              <rect x={cx - 150} y={541} width={300} height={252} rx={10} />
            </clipPath>
            <g clipPath={`url(#exp-clip-${idx})`}>
              <InkCraft2DCharacterRig
                {...baseProps}
                x={cx}
                y={995}
                scale={scale * 1.48}
                view="three_quarter"
                action="idle_alive"
                eyelidMood={exp.mood}
                mouth={exp.mood === 'angry_v' ? 'teeth_grit' : exp.mood === 'smug' ? 'smirk' : 'closed'}
                lightDirection="right"
                rimLightColor="#FFD79A"
                rimLightOpacity={0.82}
                showGroundShadow={false}
              />
            </g>
            <text
              x={cx}
              y={822}
              textAnchor="middle"
              fill="#AEB6C8"
              fontFamily="sans-serif"
              fontSize={15}
              letterSpacing={3}
            >
              {exp.label}
            </text>
          </g>
        );
      })}
    </svg>
  </AbsoluteFill>
);

const SetStillsPage: React.FC = () => (
  <AbsoluteFill
    style={{
      background: 'radial-gradient(circle at 50% 30%, #1B1D29 0%, #0D0E14 100%)',
      color: '#F2ECE1',
      fontFamily: 'Georgia, serif',
      padding: '46px 64px',
      boxSizing: 'border-box',
    }}
  >
    <div style={{ fontSize: 16, letterSpacing: 6, color: '#E0B864' }}>
      CHARACTER-FREE 2D ARCHITECTURAL SET STILLS
    </div>
    <div style={{ fontSize: 40, fontWeight: 700, marginTop: 6, marginBottom: 26 }}>
      5-Plane Parallax Worlds &amp; Cinema Lighting Moods
    </div>

    <div style={{ display: 'flex', gap: 36, height: '78%' }}>
      {/* Set 1 Preview */}
      <div
        style={{
          flex: 1,
          position: 'relative',
          borderRadius: 16,
          overflow: 'hidden',
          border: '2px solid #2C3246',
        }}
      >
        <Cinema2DCameraRig durationInFrames={60} fromZoom={1} toZoom={1} handheldStrength={0}>
          <RainyNightStreet2D width={1080} height={1920} />
          <Lighting2DRig
            mood="rainy_street_noir"
            cones={[
              { x: 367, y: 424, spreadBottom: 470, length: 1060, color: '#FFB35C', opacity: 0.56 },
            ]}
            pools={[{ cx: 365, cy: 1390, rx: 245, ry: 54, color: '#FFB35C', opacity: 0.46 }]}
          />
          <CinemaVignetteOverlay strength={0.48} />
        </Cinema2DCameraRig>
        <div
          style={{
            position: 'absolute',
            bottom: 18,
            left: 20,
            background: 'rgba(10, 12, 20, 0.82)',
            padding: '8px 16px',
            borderRadius: 8,
            fontFamily: 'sans-serif',
            fontSize: 16,
            letterSpacing: 2,
          }}
        >
          SET 01 — RAINY NIGHT STREET (rainy_street_noir)
        </div>
      </div>

      {/* Set 2 Preview */}
      <div
        style={{
          flex: 1,
          position: 'relative',
          borderRadius: 16,
          overflow: 'hidden',
          border: '2px solid #2C3246',
        }}
      >
        <Cinema2DCameraRig durationInFrames={60} fromZoom={1} toZoom={1} handheldStrength={0}>
          <MidnightDinerInterior2D width={1080} height={1920} />
          <Lighting2DRig
            mood="warm_diner_night"
            cones={[
              { x: 540, y: 676, spreadBottom: 680, length: 790, color: '#FFA64D', opacity: 0.62 },
            ]}
            pools={[{ cx: 540, cy: 1345, rx: 325, ry: 72, color: '#FFC375', opacity: 0.54 }]}
          />
          <CinemaVignetteOverlay strength={0.48} />
        </Cinema2DCameraRig>
        <div
          style={{
            position: 'absolute',
            bottom: 18,
            left: 20,
            background: 'rgba(10, 12, 20, 0.82)',
            padding: '8px 16px',
            borderRadius: 8,
            fontFamily: 'sans-serif',
            fontSize: 16,
            letterSpacing: 2,
          }}
        >
          SET 02 — MIDNIGHT DINER INTERIOR (warm_diner_night)
        </div>
      </div>
    </div>
  </AbsoluteFill>
);

export const AssetPreviewBoard: React.FC = () => (
  <AbsoluteFill>
    <Series>
      <Series.Sequence durationInFrames={60}>
        <CharacterSheetPage
          title="KAI — Hero Youth"
          subtitle="Archetype: youth | Navy Utility Hoodie + Gold-Stripe Beanie | Prop Socket: coffee_cup"
          baseProps={KAI_BASE_PROPS}
          scale={0.96}
        />
      </Series.Sequence>
      <Series.Sequence durationInFrames={60}>
        <CharacterSheetPage
          title="THE TALL MAN — Towering Antagonist"
          subtitle="Archetype: brute | Dark Olive Trenchcoat + Shearling Collar | Eerie Amber Eyes"
          baseProps={TALL_MAN_BASE_PROPS}
          scale={0.8}
        />
      </Series.Sequence>
      <Series.Sequence durationInFrames={60}>
        <SetStillsPage />
      </Series.Sequence>
    </Series>
  </AbsoluteFill>
);
