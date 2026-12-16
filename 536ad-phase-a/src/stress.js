export const stressIDs = ["S50", "S48", "S84"];
export function stressCut(timeline) {
  let index = 0;
  const shots = stressIDs.map((id) => {
    const source = timeline.shots.find((s) => s.id === id);
    const start = index;
    index += 120;
    const offset = Math.floor((source.end - source.start - 120) / 2);
    if (offset < 0) throw Error("Stress excerpt exceeds beat " + id);
    return { ...source, start, end: index, source: source.start + offset };
  });
  return {
    shots,
    end: index,
    at: (i) => {
      const q = shots[Math.floor(i / 120)];
      return q.source + i - q.start;
    },
  };
}
