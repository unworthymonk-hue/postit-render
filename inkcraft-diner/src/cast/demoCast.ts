import type { InkCraftCharacterProps } from '../studio/2d-characters/InkCraft2DCharacterRig';

/**
 * Mode A Demo Cast Definitions — The Midnight Diner
 * Matches references/qa-audit-and-demo-blueprint.md exactly.
 */
export const KAI_BASE_PROPS: Partial<InkCraftCharacterProps> = {
  archetype: 'youth',
  skinColor: '#D9A88A',
  hairColor: '#1E1B24',
  jacketColor: '#23314A',
  shirtColor: '#EAE4D8',
  pantsColor: '#1A1F2B',
  shoeColor: '#262228',
  eyeColor: '#2B211B',
  hasBeanie: true,
  beanieColor: '#23314A',
  beanieStripeColor: '#E8B84B',
  hasHoodieStrings: true,
  hasShearlingCollar: false,
  blinkOffsetFrames: 17,
};

export const TALL_MAN_BASE_PROPS: Partial<InkCraftCharacterProps> = {
  archetype: 'brute',
  skinColor: '#B8C2C8',
  hairColor: '#16181F',
  jacketColor: '#243026',
  shirtColor: '#2A272B',
  pantsColor: '#1C1917',
  shoeColor: '#181514',
  eyeColor: '#E6B84C',
  hasBeanie: false,
  hasHoodieStrings: false,
  hasShearlingCollar: true,
  blinkOffsetFrames: 63,
};
