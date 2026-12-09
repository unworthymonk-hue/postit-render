export const TOKENS = {
  canvas: {
    width: 1920,
    height: 1080,
    fps: 30,
  },
  ink: "#161412",
  gold: "#D4A843",
  palettes: {
    village: {
      skyTop: "#6E828E",
      skyBottom: "#B8C4BF",
      stucco: "#DDD2BE",
      brick: "#A65E46",
      doorTeal: "#5C8078",
      hills: "#7D8C65",
      ground: "#C9B99B",
      fence: "#876342",
    },
    war: {
      skyTop: "#1E1115",
      skyMid: "#4F211B",
      skyBottom: "#7C3822",
      fire: "#E86A1C",
      fireCore: "#F9C74F",
      olive: "#4D5A49",
      helmet: "#535C4B",
    },
    storm: {
      sky: "#111824",
      waveDeep: "#131D2A",
      waveMid: "#1C2C3F",
      waveCrest: "#647B94",
    },
    map: {
      land: "#D5C5A3",
      sea: "#7D98A8",
      ink: "#1B1E23",
      pinRed: "#B8292F",
    },
    chapter: {
      bg: "#0B0B0D",
      bgCenter: "#191B22",
      text: "#F3EFE6",
    },
  },
  strokes: {
    outer: 2.5,
    interior: 1.7,
    facial: 1.25,
  },
  fonts: {
    sans: "Inter, Montserrat, system-ui, -apple-system, sans-serif",
    serif: "Georgia, Cinzel, 'Times New Roman', serif",
    stamp: "Impact, Inter, system-ui, sans-serif",
  },
  springs: {
    snappy: { damping: 14, stiffness: 220, mass: 0.85 },
    smooth: { damping: 18, stiffness: 120, mass: 1.0 },
    impact: { damping: 12, stiffness: 260, mass: 0.8 },
  },
} as const;
