// STORY camera for 02_post_it (v1): one take per shot, a single key each. Push-ins on the words. Refine in v2.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'hook',   why: 'push on the sample', keys: [K(R.hook, ['goldman'], 'MCU', 20, 4, 40, {push: 1.08})]},
  {name: 'walk',   why: 'two-shot walking', keys: [K(R.walk, ['goldman', 'magee'], 'MS', 15, 3, 40, {push: 1.04})]},
  {name: 'laugh',  why: 'the group laughs', keys: [K(R.laugh, ['shopper2', 'man'], 'MS', 10, 3, 40, {push: 1.06})]},
  {name: 'pitch',  why: 'pitch and the banker', keys: [K(R.pitch, ['goldman', 'magee'], 'MS', 15, 3, 40, {push: 1.05})]},
  {name: 'shelf',  why: 'glue on the shelf', keys: [K(R.shelf, 'goldman', 'MS', 20, 3, 40, {push: 1.04})]},
  {name: 'church', why: 'choir sings', keys: [K(R.church, ['youngman', 'grandma'], 'MS', 15, 3, 40, {push: 1.05})]},
  {name: 'memory', why: 'Fry remembers', keys: [K(R.memory, 'youngman', 'MCU', 15, 3, 40, {push: 1.05})]},
  {name: 'press',  why: 'bookmark on the page', keys: [K(R.press, 'youngman', 'CU', 10, 3, 40, {push: 1.08})]},
  {name: 'window', why: 'stack of notes', keys: [K(R.window, 'youngwoman', 'MS', 15, 3, 40, {push: 1.04})]},
  {name: 'desks',  why: 'banker at his desk', keys: [K(R.desks, 'magee', 'MCU', 15, 3, 40, {push: 1.07})]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
