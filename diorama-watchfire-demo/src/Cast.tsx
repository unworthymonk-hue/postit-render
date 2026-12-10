import React from "react";
import { Lineless2DCharacterProps, Lineless2DCharacterRig } from "./Lineless2DCharacterRig";

type P = Partial<Lineless2DCharacterProps> & Pick<Lineless2DCharacterProps, "position">;

export const KidRig: React.FC<P> = (p) => (
  <Lineless2DCharacterRig
    archetype="kid"
    skinColor="#F3CBA6"
    hairStyle="messy_kid"
    hairColor="#C98A3C"
    garmentStyle="tunic"
    shirtColor="#6F93B8"
    vestOrCloakColor="#6F93B8"
    pantsColor="#4A4F5E"
    shoeColor="#3A2E27"
    hasBelt
    {...p}
  />
);

export const ElderRig: React.FC<P> = (p) => (
  <Lineless2DCharacterRig
    archetype="elder"
    skinColor="#EDB98F"
    hairStyle="bald_fringe"
    hairColor="#8F8C86"
    beardColor="#9A9A98"
    hasBeard
    garmentStyle="vest"
    shirtColor="#E3D8C4"
    vestOrCloakColor="#7A8F5C"
    pantsColor="#5B4A3E"
    shoeColor="#3B2D25"
    hasBelt
    {...p}
  />
);

export const GuardRig: React.FC<P> = (p) => (
  <Lineless2DCharacterRig
    archetype="guard"
    skinColor="#E3B48C"
    hairStyle="helmet"
    hairColor="#4A3426"
    hasStubble
    garmentStyle="tabard"
    shirtColor="#9AA3AE"
    vestOrCloakColor="#3F5E8C"
    pantsColor="#3A3F4A"
    shoeColor="#2B2522"
    hasBelt
    {...p}
  />
);
