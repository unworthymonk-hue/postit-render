// TEMPLATE light story: [start seconds, 'day' | 'golden' | 'workshop'] and an optional practical-lit interior.
import type {Tod} from '../../engine/look/look';
export const TOD: [number, Tod][] = [[0, 'workshop']];   // v2: the whole story is indoors (lab, church, office, shop): practical-lit interior, not sun
export const INTERIOR = {shots: ['hook', 'walk', 'laugh', 'pitch', 'shelf', 'church', 'memory', 'press', 'window', 'desks'] as string[], centre: [0, 3.5] as [number, number], pool: [0, 0, 3.6] as [number, number, number],
  lamp: [0, 2.3, 3.6] as [number, number, number], lampPt: [0, 2.25, 3.6] as [number, number, number], cool: [0, 2.2, 3.4] as [number, number, number], warm: [0, 2.7, 3.6] as [number, number, number]};
/** night mood 0..1 (0 = none) */
export const MOOD = (_f: number) => 0;
