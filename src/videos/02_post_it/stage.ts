// STORY staging for 02_post_it (v1): who stands where in each shot. Positions are placeholders until the set is final.
import {TOTAL, shotAt, W, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], Mt: MeterP[] = [];
  const T: V3 = [0, 0, 4];
  switch (s.name) {
    case 'hook':   P.push({who: 'goldman', p: [-0.6, 0, 3.6], ...seq(lf, [[0, 'present', 'proud']]), gaze: 'cam'}); break;
    case 'walk':   P.push({who: 'goldman', p: [-0.6, 0, 3.6], ...seq(lf, [[0, 'present', 'happy']]), gaze: 'cam'}); P.push({who: 'magee', p: [1.2, 0, 4.0], act: 'idle', expr: 'smug'}); break;
    case 'laugh':  P.push({who: 'magee', p: [-1.0, 0, 3.8], ...seq(lf, [[0, 'shrug', 'grin']])}); P.push({who: 'shopper2', p: [0.2, 0, 3.6], ...seq(lf, [[0, 'cheer', 'grin']])}); P.push({who: 'man', p: [1.4, 0, 3.9], act: 'idle', expr: 'happy'}); break;
    case 'pitch':  P.push({who: 'goldman', p: [-0.8, 0, 3.6], act: 'talk', expr: 'worried'}); P.push({who: 'magee', p: [1.0, 0, 3.8], act: 'idle', expr: 'smug'}); break;
    case 'shelf':  P.push({who: 'goldman', p: [-0.4, 0, 3.4], act: 'think', expr: 'neutral'}); break;
    case 'church': P.push({who: 'youngman', p: [-0.6, 0, 3.6], ...seq(lf, [[0, 'talk', 'happy']])}); P.push({who: 'grandma', p: [0.9, 0, 3.8], act: 'talk', expr: 'happy'}); P.push({who: 'woman', p: [1.9, 0, 4.2], act: 'talk', expr: 'happy'}); P.push({who: 'preacher', p: [-1.9, 0, 4.4], act: 'idle', expr: 'neutral'}); break;
    case 'memory': P.push({who: 'youngman', p: [-0.4, 0, 3.6], act: 'think', expr: 'happy'}); break;
    case 'press':  P.push({who: 'youngman', p: [-0.4, 0, 3.6], act: 'eureka', expr: 'surprised'}); break;
    case 'window': P.push({who: 'youngwoman', p: [0.4, 0, 3.9], act: 'idle', expr: 'happy'}); break;
    case 'desks':  P.push({who: 'magee', p: [-0.2, 0, 3.7], ...seq(lf, [[0, 'think', 'worried'], [40, 'slump', 'surprised']]), gaze: 'cam'}); break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: [], meters: Mt, things: {}, clock: 9 + f / 30 / 120, nStoryCars: 0};
}
