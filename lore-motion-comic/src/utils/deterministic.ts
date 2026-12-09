// Pure hash-based PRNG. Never Math.random(): frames must be reproducible.
export const seededRandom = (seed: number): number => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

export const computeShake = (frame: number, impactFrame: number, intensity = 10) => {
  const t = frame - impactFrame;
  if (t < 0 || t > 14) return { x: 0, y: 0 };
  const decay = Math.exp(-t * 0.34);
  return {
    x: decay * Math.sin(t * 2.9) * intensity,
    y: decay * Math.cos(t * 3.7) * intensity,
  };
};

export const secToFrame = (sec: number, fps: number) => Math.round(sec * fps);
