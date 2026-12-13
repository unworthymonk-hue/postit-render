import type { InkCraftCharacterProps } from '../studio/2d-characters/InkCraft2DCharacterRig';

/**
 * Shared cast design bibles for Mode A: The Midnight Diner v2
 * Ensures 100% visual consistency between AssetPreviewBoard and Demo10s.
 */
export const KAI_BASE: Partial<InkCraftCharacterProps> = {
  archetype: 'youth',
  skinColor: '#DCA98B',
  hairColor: '#1E1B24',
  jacketColor: '#243452',
  shirtColor: '#E2DDD4',
  pantsColor: '#191F2D',
  shoeColor: '#2D2523',
  eyeColor: '#3B2B22',
  hasBeanie: true,
  beanieColor: '#D6A136',
  beanieStripeColor: '#1A2233',
  hasHoodieStrings: true,
  hasZipper: true,
  hasShearlingCollar: false,
  hasGlasses: false,
  hasBeard: false,
  blinkOffsetFrames: 0,
};

export const TALL_MAN_BASE: Partial<InkCraftCharacterProps> = {
  archetype: 'brute',
  skinColor: '#CFA084',
  hairColor: '#221E26',
  jacketColor: '#2E262B',
  shirtColor: '#3B343D',
  pantsColor: '#17151C',
  shoeColor: '#1F1A1D',
  eyeColor: '#2B2420',
  hasBeanie: false,
  hasHoodieStrings: false,
  hasZipper: false,
  hasShearlingCollar: true,
  hasGlasses: false,
  hasBeard: true,
  blinkOffsetFrames: 29,
};
