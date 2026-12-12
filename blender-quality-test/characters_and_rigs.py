"""characters_and_rigs.py — procedural stylized rigs + automatic .glb/.fbx override.

Dual Character Mode:
  1. If assets/characters/hero.glb|.gltf|.fbx (or monster.*) exists it is imported, height-normalised,
     feet placed at Z=0 and parented to a CTRL_<role> empty.
  2. Otherwise a clean pivot-hierarchy stylized humanoid is built from beveled/subdivided capsules.

Conventions: characters face -Y (toward a camera placed at negative Y). Pivots rest along -Z for limbs.
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

import materials_and_lighting as ML
import environments_and_vfx as E

HERO_SPEC = dict(
    pelvis_h=0.95, spine_len=0.05, chest_off=0.18, neck_off=0.30, head_base=0.04, head_c=0.10,
    head_r=0.11, head_scale=(0.92, 1.0, 1.08), torso=(0.40, 0.22, 0.48), torso_c=0.05,
    pelvis_size=(0.34, 0.21, 0.22), shoulder_x=0.20, shoulder_z=0.27, hip_x=0.09,
    upper_arm=0.27, fore_arm=0.25, thigh=0.43, shin=0.41,
    arm_r=(0.058, 0.046), fore_r=(0.046, 0.036), thigh_r=(0.085, 0.062), shin_r=(0.062, 0.045),
    neck_r=0.045, hand_scale=1.0, foot_size=(0.10, 0.26, 0.07),
)

MONSTER_SPEC = dict(
    pelvis_h=1.22, spine_len=0.05, chest_off=0.28, neck_off=0.42, head_base=0.05, head_c=0.16,
    head_r=0.13, head_scale=(0.80, 0.95, 1.30), torso=(0.32, 0.20, 0.80), torso_c=-0.05,
    pelvis_size=(0.26, 0.17, 0.20), shoulder_x=0.22, shoulder_z=0.36, hip_x=0.10,
    upper_arm=0.62, fore_arm=0.66, thigh=0.60, shin=0.52,
    arm_r=(0.045, 0.032), fore_r=(0.032, 0.024), thigh_r=(0.065, 0.045), shin_r=(0.045, 0.032),
    neck_r=0.04, hand_scale=1.35, foot_size=(0.09, 0.28, 0.06),
)


# ====================================================================
# External model loader (Mixamo / Sketchfab / Tripo)
# ====================================================================
def try_load_external(role, project_dir, target_height, origin):
    folder = Path(project_dir) / "assets" / "characters"
    fp = None
    for ext in (".glb", ".gltf", ".fbx"):
        cand = folder / f"{role}{ext}"
        if cand.exists():
            fp = cand
            break
    if fp is None:
        return None
    before = set(o.name for o in bpy.data.objects)
    try:
        if fp.suffix.lower() == ".fbx":
            bpy.ops.import_scene.fbx(filepath=str(fp))
        else:
            bpy.ops.import_scene.gltf(filepath=str(fp))
    except Exception as exc:
        print(f"[characters] Could not import {fp.name}: {exc} — using procedural {role}")
        return None
    bpy.context.view_layer.update()
    new_objs = [o for o in bpy.data.objects if o.name not in before]
    meshes = [o for o in new_objs if o.type == "MESH"]
    if not meshes:
        return None
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    min_z = min(p.z for p in pts)
    height = max(p.z for p in pts) - min_z
    if height < 1e-4:
        return None
    cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2.0
    cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2.0
    scale = target_height / height
    root = ML.make_empty(f"CTRL_{role}", origin, size=0.3)
    for o in [o for o in new_objs if o.parent is None]:
        o.parent = root
    root.scale = (scale, scale, scale)
    root.location = Vector(origin) + Vector((-cx * scale, -cy * scale, -min_z * scale))
    print(f"[characters] Imported {fp.name} for '{role}' (scale {scale:.3f})")
    return root


def _external_rig(role, root, origin, chest_z, head_z):
    ox, oy, oz = origin
    chest = ML.make_empty(f"{role}_chest", (ox, oy, oz + chest_z))
    head = ML.make_empty(f"{role}_head", (ox, oy, oz + head_z))
    return {"role": role, "root": root, "chest": chest, "head": head, "external": True,
            "phone_rest": (0.0, -0.28, 0.17), "pivots": {}, "arms": {}, "legs": {}}


# ====================================================================
# Materials
# ====================================================================
def hero_mats():
    return {
        "skin": ML.mat_principled("Hero_Skin", (0.78, 0.56, 0.45, 1.0), roughness=0.55),
        "cloth": ML.mat_principled("Hero_HoodieCharcoal", (0.055, 0.06, 0.07, 1.0), roughness=0.85),
        "pants": ML.mat_principled("Hero_Pants", (0.03, 0.04, 0.075, 1.0), roughness=0.8),
        "shoe": ML.mat_principled("Hero_Shoe", (0.8, 0.8, 0.82, 1.0), roughness=0.5),
        "stripe": ML.mat_principled("Hero_BlueStripe", (0.0, 0.28, 1.0, 1.0), roughness=0.5,
                                    emission=(0.0, 0.35, 1.0, 1.0), emission_strength=1.4),
        "hair": ML.mat_principled("Hero_Hair", (0.02, 0.02, 0.025, 1.0), roughness=0.6),
        "eye": ML.mat_principled("Hero_EyeWhite", (0.9, 0.9, 0.92, 1.0), roughness=0.3),
        "pupil": ML.mat_principled("Hero_Pupil", (0.01, 0.01, 0.012, 1.0), roughness=0.2),
        "mouth": ML.mat_principled("Hero_Mouth", (0.25, 0.08, 0.08, 1.0), roughness=0.5),
        "string": ML.mat_principled("Hero_Drawstring", (0.7, 0.72, 0.78, 1.0), roughness=0.7),
    }


def monster_mats():
    return {
        "skin": ML.mat_principled("Mon_Skin", (0.50, 0.48, 0.46, 1.0), roughness=0.65),
        "cloth": ML.mat_principled("Mon_Rags", (0.03, 0.03, 0.035, 1.0), roughness=0.95),
        "pants": ML.mat_principled("Mon_Legs", (0.42, 0.40, 0.39, 1.0), roughness=0.7),
        "shoe": ML.mat_principled("Mon_Feet", (0.42, 0.40, 0.39, 1.0), roughness=0.7),
        "bone": ML.mat_principled("Mon_Bone", (0.62, 0.60, 0.55, 1.0), roughness=0.55),
        "eye": ML.mat_emission("Mon_Eye", (0.75, 1.0, 0.85, 1.0), 9.0),
        "teeth": ML.mat_principled("Mon_Teeth", (0.85, 0.83, 0.75, 1.0), roughness=0.4),
        "mouth": ML.mat_principled("Mon_Mouth", (0.01, 0.0, 0.0, 1.0), roughness=0.9),
    }


# ====================================================================
# Pivot-hierarchy humanoid builder
# ====================================================================
def _pivot(role, name, parent, loc, store):
    e = bpy.data.objects.new(f"{role}_{name}", None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.04
    ML.link_object(e)
    e.parent = parent
    e.location = loc
    store[name] = e
    return e


def build_hand(role, parent, skin, sx, s=1.0):
    E.prim_sphere(f"{role}_Palm", 0.04 * s, (0, 0, -0.045 * s), skin, parent, scale=(1.0, 0.45, 1.15), u=14, v=10)
    for x in (-0.027, -0.009, 0.009, 0.027):
        E.prim_cone(f"{role}_Finger", 0.0085 * s, 0.0065 * s, 0.05 * s, (x * s, -0.010 * s, -0.095 * s),
                    skin, parent, rot=(0.30, 0, 0), seg=8)
    E.prim_cone(f"{role}_Thumb", 0.010 * s, 0.007 * s, 0.045 * s, (sx * 0.042 * s, -0.016 * s, -0.045 * s),
                skin, parent, rot=(0.35, 0, -sx * 0.6), seg=8)


def build_humanoid(role, origin, spec, mats):
    s = spec
    P = {}
    root = _pivot(role, "root", None, origin, P)
    pelvis = _pivot(role, "pelvis", root, (0, 0, s["pelvis_h"]), P)
    spine = _pivot(role, "spine", pelvis, (0, 0, s["spine_len"]), P)
    chest = _pivot(role, "chest", spine, (0, 0, s["chest_off"]), P)
    neck = _pivot(role, "neck", chest, (0, 0, s["neck_off"]), P)
    head = _pivot(role, "head", neck, (0, 0, s["head_base"]), P)

    E.prim_box(f"{role}_Pelvis", s["pelvis_size"], (0, 0, 0), mats["pants"], pelvis, bevel=0.03, subsurf=1, smooth=True)
    E.prim_box(f"{role}_Torso", s["torso"], (0, 0, s["torso_c"]), mats["cloth"], chest, bevel=0.06, subsurf=1, smooth=True)
    E.prim_cone(f"{role}_Neck", s["neck_r"] * 0.9, s["neck_r"], 0.12, (0, 0, 0.0), mats["skin"], neck)
    E.prim_sphere(f"{role}_Head", s["head_r"], (0, 0, s["head_c"]), mats["skin"], head,
                  scale=s["head_scale"], u=32, v=20)

    arms = {}
    for side, sx in (("R", 1.0), ("L", -1.0)):
        sh_pos = (sx * s["shoulder_x"], 0.0, s["shoulder_z"])
        sh = _pivot(role, f"shoulder_{side}", chest, sh_pos, P)
        up = _pivot(role, f"upper_{side}", sh, (0, 0, 0), P)
        fo = _pivot(role, f"fore_{side}", up, (0, 0, -s["upper_arm"]), P)
        ha = _pivot(role, f"hand_{side}", fo, (0, 0, -s["fore_arm"]), P)
        E.prim_sphere(f"{role}_ShoulderBall_{side}", s["arm_r"][0] * 1.15, (0, 0, 0), mats["cloth"], sh, u=16, v=10)
        E.prim_cone(f"{role}_UpperArm_{side}", s["arm_r"][1], s["arm_r"][0], s["upper_arm"],
                    (0, 0, -s["upper_arm"] / 2), mats["cloth"], up, seg=16)
        E.prim_sphere(f"{role}_Elbow_{side}", s["arm_r"][1] * 1.05, (0, 0, 0), mats["cloth"], fo, u=14, v=10)
        E.prim_cone(f"{role}_Forearm_{side}", s["fore_r"][1], s["fore_r"][0], s["fore_arm"],
                    (0, 0, -s["fore_arm"] / 2), mats["cloth"], fo, seg=16)
        build_hand(role, ha, mats["skin"], sx, s["hand_scale"])
        arms[side] = {"shoulder": sh, "upper": up, "fore": fo, "hand": ha, "a": s["upper_arm"],
                      "b": s["fore_arm"], "shoulder_pos": sh_pos, "sx": sx}

    legs = {}
    fz = s["foot_size"][2]
    for side, sx in (("R", 1.0), ("L", -1.0)):
        hip = _pivot(role, f"hip_{side}", pelvis, (sx * s["hip_x"], 0, -0.04), P)
        knee = _pivot(role, f"knee_{side}", hip, (0, 0, -s["thigh"]), P)
        ankle = _pivot(role, f"ankle_{side}", knee, (0, 0, -s["shin"]), P)
        E.prim_cone(f"{role}_Thigh_{side}", s["thigh_r"][1], s["thigh_r"][0], s["thigh"],
                    (0, 0, -s["thigh"] / 2), mats["pants"], hip, seg=16)
        E.prim_sphere(f"{role}_Knee_{side}", s["thigh_r"][1], (0, 0, 0), mats["pants"], knee, u=14, v=10)
        E.prim_cone(f"{role}_Shin_{side}", s["shin_r"][1], s["shin_r"][0], s["shin"],
                    (0, 0, -s["shin"] / 2), mats["pants"], knee, seg=16)
        E.prim_box(f"{role}_Shoe_{side}", s["foot_size"], (0, -0.04, -fz / 2), mats["shoe"], ankle,
                   bevel=0.02, subsurf=1, smooth=True)
        legs[side] = {"hip": hip, "knee": knee, "ankle": ankle}

    return {"role": role, "root": root, "chest": chest, "head": head, "pivots": P, "arms": arms,
            "legs": legs, "spec": s, "mats": mats, "external": False}


# ====================================================================
# Hero + monster decoration
# ====================================================================
def decorate_hero(rig):
    P, m, s = rig["pivots"], rig["mats"], rig["spec"]
    chest, neck, head = P["chest"], P["neck"], P["head"]
    hc = s["head_c"]

    # hoodie: collar ring, bunched hood, kangaroo pocket, drawstrings
    E.prim_torus("Hero_Collar", 0.115, 0.045, (0, 0, -0.01), m["cloth"], neck, scale=(1.0, 0.9, 1.0), major_seg=32, minor_seg=10)
    E.prim_sphere("Hero_Hood", 0.12, (0, 0.085, -0.03), m["cloth"], head, scale=(1.15, 0.8, 0.75), u=20, v=12)
    E.prim_box("Hero_Pocket", (0.30, 0.04, 0.14), (0, -0.115, -0.07), m["cloth"], chest, bevel=0.02, smooth=False)
    for sx in (-1, 1):
        E.prim_cylinder("Hero_String", 0.005, 0.15, (sx * 0.032, -0.118, 0.215), m["string"], chest, seg=8)
        E.prim_sphere("Hero_StringTip", 0.009, (sx * 0.032, -0.118, 0.135), m["string"], chest, u=8, v=6)

    # electric-blue double sleeve stripes (upper arm + cuff)
    for side, arm in rig["arms"].items():
        for frac, limb in ((0.36, "upper"), (0.50, "upper"), (0.78, "fore"), (0.92, "fore")):
            if limb == "upper":
                r = s["arm_r"][0] + (s["arm_r"][1] - s["arm_r"][0]) * frac
                E.prim_cylinder(f"Hero_Stripe_{side}", r * 1.05, 0.016, (0, 0, -frac * s["upper_arm"]),
                                m["stripe"], arm["upper"], seg=20)
            else:
                r = s["fore_r"][0] + (s["fore_r"][1] - s["fore_r"][0]) * frac
                E.prim_cylinder(f"Hero_Stripe_{side}", r * 1.06, 0.016, (0, 0, -frac * s["fore_arm"]),
                                m["stripe"], arm["fore"], seg=20)

    # sculpted spiky hair
    E.prim_sphere("Hero_HairCap", 0.113, (0, 0.008, hc + 0.028), m["hair"], head, scale=(1.0, 1.0, 0.85), u=24, v=14)
    spikes = 11
    for i in range(spikes):
        a = 2.0 * math.pi * i / spikes
        base = Vector((0.07 * math.cos(a), 0.07 * math.sin(a), hc + 0.085))
        d = Vector((0.55 * math.cos(a), 0.55 * math.sin(a), 1.0)).normalized()
        rot = Vector((0, 0, 1)).rotation_difference(d).to_euler()
        E.prim_cone(f"Hero_Spike_{i}", 0.028, 0.0, 0.11, base + d * 0.045, m["hair"], head, rot=rot, seg=8)

    # face
    for sx in (-1, 1):
        E.prim_sphere("Hero_Eye", 0.019, (sx * 0.042, -0.098, hc + 0.02), m["eye"], head, scale=(1.0, 0.6, 1.1), u=12, v=8)
        E.prim_sphere("Hero_Pupil", 0.010, (sx * 0.042, -0.108, hc + 0.016), m["pupil"], head, scale=(1.0, 0.5, 1.0), u=10, v=6)
        E.prim_box("Hero_Brow", (0.042, 0.008, 0.008), (sx * 0.042, -0.100, hc + 0.058), m["hair"], head,
                   rot=(0, 0, -sx * 0.18), bevel=0.002)
        E.prim_sphere("Hero_Ear", 0.022, (sx * 0.103, 0.0, hc), m["skin"], head, scale=(0.5, 0.8, 1.0), u=10, v=8)
    E.prim_sphere("Hero_Nose", 0.015, (0, -0.108, hc - 0.012), m["skin"], head, u=10, v=8)
    E.prim_box("Hero_Mouth", (0.035, 0.006, 0.007), (0, -0.100, hc - 0.045), m["mouth"], head, bevel=0.002)


def decorate_monster(rig):
    P, m, s = rig["pivots"], rig["mats"], rig["spec"]
    chest, head = P["chest"], P["head"]
    hc = s["head_c"]

    for i in range(5):
        E.prim_torus(f"Mon_Rib_{i}", 0.16, 0.012, (0, 0, -0.30 + 0.12 * i), m["bone"], chest,
                     scale=(1.0, 0.72, 1.0), major_seg=28, minor_seg=6)
    for i in range(7):
        E.prim_cone(f"Mon_Spike_{i}", 0.03, 0.0, 0.09, (0, 0.12, -0.32 + 0.12 * i), m["bone"], chest,
                    rot=(-math.pi / 2, 0, 0), seg=8)

    for sx in (-1, 1):
        E.prim_sphere("Mon_Eye", 0.026, (sx * 0.05, -0.100, hc + 0.03), m["eye"], head, scale=(1.0, 0.5, 1.3), u=12, v=8)
    E.prim_sphere("Mon_MouthCavity", 0.05, (0, -0.085, hc - 0.07), m["mouth"], head, scale=(1.0, 0.6, 0.8), u=12, v=8)

    jaw = ML.make_empty("Mon_Jaw", (0, -0.02, hc - 0.09), parent=head, size=0.05)
    E.prim_box("Mon_JawMesh", (0.11, 0.15, 0.04), (0, -0.065, -0.03), m["skin"], jaw, bevel=0.01)
    for i in range(6):
        E.prim_cone(f"Mon_Tooth_{i}", 0.008, 0.0, 0.03, (-0.04 + 0.016 * i, -0.12, -0.005), m["teeth"], jaw, seg=6)
    rig["jaw"] = jaw


def build_hero(origin, project_dir):
    ext = try_load_external("hero", project_dir, 1.78, origin)
    if ext is not None:
        return _external_rig("hero", ext, origin, 1.18, 1.62)
    rig = build_humanoid("hero", origin, HERO_SPEC, hero_mats())
    decorate_hero(rig)
    rig["phone_rest"] = (0.0, -0.28, 0.17)
    return rig


def build_monster(origin, project_dir):
    ext = try_load_external("monster", project_dir, 2.35, origin)
    if ext is not None:
        return _external_rig("monster", ext, origin, 1.55, 2.18)
    rig = build_humanoid("monster", origin, MONSTER_SPEC, monster_mats())
    decorate_monster(rig)
    return rig


# ====================================================================
# Two-bone IK (chest-space) + phone
# ====================================================================
def ik_arm(rig, side, target, pole=None, frame=None):
    arm = rig["arms"][side]
    S = Vector(arm["shoulder_pos"])
    a, b = arm["a"], arm["b"]
    T = Vector(target)
    v = T - S
    d = v.length
    d = max(abs(a - b) + 1e-3, min(a + b - 1e-3, d))
    dirn = v.normalized()
    p = Vector(pole) if pole is not None else Vector((0, 0, -1))
    perp = p - dirn * p.dot(dirn)
    if perp.length < 1e-5:
        perp = Vector((0, -1, 0))
    perp.normalize()
    x = (a * a - b * b + d * d) / (2.0 * d)
    h = math.sqrt(max(a * a - x * x, 0.0))
    Elbow = S + dirn * x + perp * h
    Tip = S + dirn * d
    u = (Elbow - S).normalized()
    f = (Tip - Elbow).normalized()
    rest = Vector((0, 0, -1))
    q_up = rest.rotation_difference(u)
    q_fore = rest.rotation_difference(q_up.inverted() @ f)
    arm["upper"].rotation_euler = q_up.to_euler("XYZ", arm["upper"].rotation_euler)
    arm["fore"].rotation_euler = q_fore.to_euler("XYZ", arm["fore"].rotation_euler)
    if frame is not None:
        arm["upper"].keyframe_insert("rotation_euler", frame=frame)
        arm["fore"].keyframe_insert("rotation_euler", frame=frame)


def attach_phone(rig):
    body_mat = ML.mat_principled("Phone_Body", (0.02, 0.02, 0.025, 1.0), roughness=0.25, metallic=0.8)
    screen_mat = ML.mat_phone_screen()
    pivot = ML.make_empty("Phone_Pivot", rig["phone_rest"], parent=rig["chest"], size=0.05)
    pivot.rotation_euler = (-1.05, 0.0, 0.0)
    E.prim_box("Phone_Body", (0.075, 0.155, 0.008), (0, 0, 0), body_mat, parent=pivot, bevel=0.004)
    E.prim_box("Phone_Screen", (0.067, 0.146, 0.0015), (0, 0, 0.0045), screen_mat, parent=pivot)
    return {"pivot": pivot, "screen_mat": screen_mat}


def animate_phone_glow(phone, key_light, f0, f1):
    """Phone screen + face key light fade up in the first half-second."""
    em = ML.emission_node(phone["screen_mat"])
    for fr, val in ((f0, 0.2), (f0 + 12, 1.8), (f1, 2.0)):
        em.inputs["Strength"].default_value = val
        em.inputs["Strength"].keyframe_insert("default_value", frame=fr)
    for fr, val in ((f0, 0.5), (f0 + 12, ML.LIGHT_NIGHT_ROOM["phone_key_on"]), (f1, ML.LIGHT_NIGHT_ROOM["phone_key_on"] * 1.1)):
        key_light.data.energy = val
        key_light.data.keyframe_insert("energy", frame=fr)


# ====================================================================
# Animation
# ====================================================================
def animate_hero_phone(rig, phone, f0, f1):
    """Phone raise, two-handed IK hold, breathing, and a head turn toward the glowing screen."""
    P = Vector(rig["phone_rest"])
    piv = phone["pivot"]
    poses = ((f0, P + Vector((0, 0.05, -0.22))), (f0 + 14, P), (f1, P + Vector((0, -0.04, 0.02))))
    for f, pos in poses:
        piv.location = pos
        piv.keyframe_insert("location", frame=f)
        if not rig["external"]:
            for side, sx in (("R", 1.0), ("L", -1.0)):
                ik_arm(rig, side, pos + Vector((sx * 0.085, 0.045, -0.085)), pole=(sx * 0.7, 0.3, -1.0), frame=f)

    if rig["external"]:
        root = rig["root"]
        base = Vector(root.location)
        for f in range(f0, f1 + 1, 6):
            root.location = base + Vector((0, 0, 0.006 * math.sin((f - f0) / 20.0 * math.pi)))
            root.keyframe_insert("location", frame=f)
        root.location = base
        return

    chest = rig["chest"]
    for f in range(f0, f1 + 1, 4):
        chest.rotation_euler = (0.012 * math.sin((f - f0) / 40.0 * 2.0 * math.pi), 0, 0.01 * math.sin((f - f0) / 55.0 * 2.0 * math.pi))
        chest.keyframe_insert("rotation_euler", frame=f)
    head = rig["head"]
    for f, rot in ((f0, (0.15, 0, 0.45)), (f0 + 22, (0.30, 0, -0.05)), (f1, (0.28, 0, -0.08))):
        head.rotation_euler = rot
        head.keyframe_insert("rotation_euler", frame=f)


def animate_monster_burst(rig, f0, hit, f1, y_back, y_front):
    """Idle behind the wall, then lunges through the breach, hands to temples, jaw snapping open."""
    root = rig["root"]
    base = Vector(root.location)
    for f, u in ((f0, 0.0), (hit - 1, 0.0), (hit + 12, 0.55), (f1, 1.0)):
        root.location = (base.x, y_back + (y_front - y_back) * u, base.z)
        root.keyframe_insert("location", frame=f)
    if rig["external"]:
        return

    S = rig["spec"]
    # arms: hang -> temples
    for f, pose in ((f0, "hang"), (hit - 1, "hang"), (hit + 8, "temples")):
        for side, sx in (("R", 1.0), ("L", -1.0)):
            if pose == "hang":
                ik_arm(rig, side, (sx * 0.30, -0.10, -0.75), pole=(sx * 0.3, 0.5, -0.5), frame=f)
            else:
                ik_arm(rig, side, (sx * 0.20, -0.07, 0.68), pole=(sx * 1.0, 0.3, 0.1), frame=f)

    # forward lunge lean
    chest = rig["chest"]
    for f, lean in ((f0, 0.0), (hit - 1, 0.0), (hit + 10, 0.25), (f1, 0.18)):
        chest.rotation_euler = (lean, 0, 0)
        chest.keyframe_insert("rotation_euler", frame=f)

    # stride
    for f in range(hit, f1 + 1, 3):
        ph = (f - hit) / 30.0 * 2.0 * math.pi * 1.6
        for side, sgn in (("R", 1.0), ("L", -1.0)):
            leg = rig["legs"][side]
            leg["hip"].rotation_euler = (-0.55 * math.sin(ph) * sgn, 0, 0)
            leg["hip"].keyframe_insert("rotation_euler", frame=f)
            leg["knee"].rotation_euler = (max(0.0, 0.7 * math.sin(ph * sgn + math.pi / 2)), 0, 0)
            leg["knee"].keyframe_insert("rotation_euler", frame=f)

    # head: idle twitch -> scream tilt + tremble
    head = rig["head"]
    head.rotation_euler = (0.0, 0, 0.0)
    head.keyframe_insert("rotation_euler", frame=f0)
    head.rotation_euler = (0.05, 0, 0.10)
    head.keyframe_insert("rotation_euler", frame=hit - 1)
    for f in range(hit + 8, f1 + 1, 2):
        head.rotation_euler = (-0.25 + 0.04 * math.sin(f * 2.3), 0, 0.06 * math.sin(f * 1.7))
        head.keyframe_insert("rotation_euler", frame=f)

    # jaw snap
    jaw = rig["jaw"]
    for f, ang in ((hit - 1, 0.0), (hit + 3, 0.75), (hit + 8, 0.60), (hit + 13, 0.78), (f1, 0.70)):
        jaw.rotation_euler = (ang, 0, 0)
        jaw.keyframe_insert("rotation_euler", frame=f)
