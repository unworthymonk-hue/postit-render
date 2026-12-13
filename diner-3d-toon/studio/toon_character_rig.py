import math
import bpy
from .eevee_lighting_rig import (
    make_soft_toon_material,
    make_emissive_material,
    add_toon_outline,
)


def _link_to_col(obj, col):
    if col is None:
        return
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def _set_smooth(obj):
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True


def _make_empty(name, location=(0, 0, 0), parent=None, col=None):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_size = 0.08
    emp.location = location
    target_col = col if col else bpy.context.scene.collection
    target_col.objects.link(emp)
    if parent:
        emp.parent = parent
    return emp


def _make_sphere(name, radius, loc, scale=(1, 1, 1), mat=None, parent=None, col=None, outline=0.013):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    _set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    if outline > 0:
        add_toon_outline(obj, thickness=outline)
    if parent:
        obj.parent = parent
    _link_to_col(obj, col)
    return obj


def _make_cylinder(name, radius, depth, loc, rot=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, col=None, outline=0.013):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    _set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    if outline > 0:
        add_toon_outline(obj, thickness=outline)
    if parent:
        obj.parent = parent
    _link_to_col(obj, col)
    return obj


def _make_box(name, size, loc, rot=(0, 0, 0), scale=(1, 1, 1), bevel=0.015, mat=None, parent=None, col=None, outline=0.012):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if bevel > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel
        bev.segments = 3
    _set_smooth(obj)
    if mat:
        obj.data.materials.append(mat)
    if outline > 0:
        add_toon_outline(obj, thickness=outline)
    if parent:
        obj.parent = parent
    _link_to_col(obj, col)
    return obj


def build_toon_character(
    name="Kai",
    archetype="youth",
    location=(0, 0, 0),
    rotation_z=0.0,
    skin_color=(0.76, 0.50, 0.36),
    hair_color=(0.05, 0.04, 0.07),
    jacket_color=(0.08, 0.14, 0.28),
    shirt_color=(0.82, 0.79, 0.74),
    pants_color=(0.05, 0.07, 0.12),
    shoe_color=(0.12, 0.09, 0.08),
    eye_color=(0.15, 0.09, 0.06),
    emissive_eyes=False,
    has_beanie=True,
    beanie_color=(0.78, 0.52, 0.12),
    beanie_stripe_color=(0.06, 0.09, 0.17),
    has_shearling_collar=False,
    rim_color=(0.95, 0.74, 0.45),
    right_hand_prop="none",
    collection=None,
):
    """Build an articulated, inverted-hull outlined 3D-Toon character and return its rig dictionary."""
    is_brute = archetype == "brute"
    h_scale = 1.32 if is_brute else (0.86 if archetype == "kid" else 1.0)
    shoulder_half = 0.28 if is_brute else 0.185
    torso_h = 0.54 if is_brute else 0.44
    leg_len = 0.58 if is_brute else 0.50
    head_r = 0.215 if is_brute else 0.205
    arm_r = 0.068 if is_brute else 0.048

    # Materials
    m_skin = make_soft_toon_material(f"{name}_Skin", skin_color, roughness=0.68, rim_color=rim_color, rim_strength=0.14)
    m_hair = make_soft_toon_material(f"{name}_Hair", hair_color, roughness=0.58, rim_color=rim_color, rim_strength=0.12)
    m_jacket = make_soft_toon_material(f"{name}_Jacket", jacket_color, roughness=0.78, rim_color=rim_color, rim_strength=0.16)
    m_shirt = make_soft_toon_material(f"{name}_Shirt", shirt_color, roughness=0.75)
    m_pants = make_soft_toon_material(f"{name}_Pants", pants_color, roughness=0.82)
    m_shoe = make_soft_toon_material(f"{name}_Shoe", shoe_color, roughness=0.55)
    m_sole = make_soft_toon_material(f"{name}_Sole", (0.84, 0.81, 0.76), roughness=0.65)
    m_sclera = make_soft_toon_material(f"{name}_Sclera", (0.94, 0.93, 0.90), roughness=0.35)
    m_iris = (
        make_emissive_material(f"{name}_IrisGlow", eye_color, strength=3.6)
        if emissive_eyes
        else make_soft_toon_material(f"{name}_Iris", eye_color, roughness=0.25)
    )
    m_pupil = make_soft_toon_material(f"{name}_Pupil", (0.01, 0.01, 0.015), roughness=0.15)
    m_catch = make_emissive_material(f"{name}_Catchlight", (1.0, 1.0, 1.0), strength=4.5)
    m_mouth = make_soft_toon_material(f"{name}_MouthDark", (0.14, 0.02, 0.04), roughness=0.7)
    m_teeth = make_soft_toon_material(f"{name}_Teeth", (0.94, 0.92, 0.88), roughness=0.4)

    root = _make_empty(f"{name}_ROOT", location=location, col=collection)
    root.rotation_euler = (0.0, 0.0, rotation_z)

    hips = _make_empty(f"{name}_Hips", location=(0.0, 0.0, leg_len), parent=root, col=collection)
    torso_piv = _make_empty(f"{name}_TorsoPivot", location=(0.0, 0.0, 0.0), parent=hips, col=collection)

    # Torso jacket (sculpted tapered trapezoid via scaled sphere + cylinder)
    _make_cylinder(
        f"{name}_TorsoMesh",
        radius=shoulder_half * 0.82,
        depth=torso_h,
        loc=(0.0, 0.0, torso_h * 0.5),
        scale=(1.0, 0.68, 1.0),
        mat=m_jacket,
        parent=torso_piv,
        col=collection,
        outline=0.015,
    )
    # Rounded shoulders cap
    _make_sphere(
        f"{name}_ShoulderCap",
        radius=shoulder_half * 0.84,
        loc=(0.0, 0.0, torso_h * 0.92),
        scale=(1.05, 0.68, 0.42),
        mat=m_jacket,
        parent=torso_piv,
        col=collection,
        outline=0.014,
    )
    # Inner shirt collar V & metallic zipper strip
    _make_box(
        f"{name}_ShirtPanel",
        size=1.0,
        loc=(0.0, -shoulder_half * 0.56, torso_h * 0.72),
        scale=(0.075, 0.03, 0.16),
        bevel=0.008,
        mat=m_shirt,
        parent=torso_piv,
        col=collection,
        outline=0.0,
    )
    m_metal = make_soft_toon_material(f"{name}_Zipper", (0.58, 0.62, 0.68), roughness=0.35, metallic=0.6)
    _make_box(
        f"{name}_ZipperTrack",
        size=1.0,
        loc=(0.0, -shoulder_half * 0.58, torso_h * 0.36),
        scale=(0.014, 0.015, torso_h * 0.68),
        bevel=0.003,
        mat=m_metal,
        parent=torso_piv,
        col=collection,
        outline=0.0,
    )
    # Resting hoodie hood OR plush shearling trenchcoat collar
    if has_shearling_collar:
        m_collar = make_soft_toon_material(f"{name}_Shearling", (0.64, 0.56, 0.44), roughness=0.92, rim_color=rim_color, rim_strength=0.12)
        _make_sphere(
            f"{name}_CollarMesh",
            radius=shoulder_half * 0.64,
            loc=(0.0, 0.02, torso_h + 0.02),
            scale=(1.12, 0.86, 0.36),
            mat=m_collar,
            parent=torso_piv,
            col=collection,
            outline=0.013,
        )
    else:
        _make_sphere(
            f"{name}_HoodMesh",
            radius=shoulder_half * 0.68,
            loc=(0.0, 0.06, torso_h + 0.01),
            scale=(1.05, 0.75, 0.34),
            mat=m_jacket,
            parent=torso_piv,
            col=collection,
            outline=0.013,
        )

    # Neck & Head Pivot
    _make_cylinder(
        f"{name}_Neck",
        radius=0.055,
        depth=0.11,
        loc=(0.0, 0.0, torso_h + 0.05),
        mat=m_skin,
        parent=torso_piv,
        col=collection,
        outline=0.011,
    )
    head_piv = _make_empty(f"{name}_HeadPivot", location=(0.0, 0.0, torso_h + 0.10), parent=torso_piv, col=collection)

    # Sculpted squircle-jaw head (upgraded beyond plain egg!)
    _make_sphere(
        f"{name}_HeadMesh",
        radius=head_r,
        loc=(0.0, 0.0, head_r * 0.96),
        scale=(0.98, 0.95, 1.06),
        mat=m_skin,
        parent=head_piv,
        col=collection,
        outline=0.015,
    )
    # Sculpted ears & subtle 3D nose button
    for side in (-1, 1):
        _make_sphere(
            f"{name}_Ear_{'L' if side < 0 else 'R'}",
            radius=0.044,
            loc=(side * head_r * 0.96, 0.01, head_r * 0.92),
            scale=(0.58, 0.78, 1.1),
            mat=m_skin,
            parent=head_piv,
            col=collection,
            outline=0.010,
        )
    _make_sphere(
        f"{name}_Nose",
        radius=0.022,
        loc=(0.0, -head_r * 0.95, head_r * 0.88),
        scale=(0.82, 0.85, 0.76),
        mat=m_skin,
        parent=head_piv,
        col=collection,
        outline=0.006,
    )

    # Hair or Knit Cuffed Beanie
    if has_beanie:
        m_beanie = make_soft_toon_material(f"{name}_Beanie", beanie_color, roughness=0.88, rim_color=rim_color, rim_strength=0.16)
        m_stripe = make_soft_toon_material(f"{name}_BeanieStripe", beanie_stripe_color, roughness=0.85)
        _make_sphere(
            f"{name}_BeanieCrown",
            radius=head_r * 1.06,
            loc=(0.0, 0.01, head_r * 1.24),
            scale=(1.0, 1.02, 0.92),
            mat=m_beanie,
            parent=head_piv,
            col=collection,
            outline=0.014,
        )
        _make_cylinder(
            f"{name}_BeanieStripeBand",
            radius=head_r * 1.06,
            depth=0.042,
            loc=(0.0, 0.0, head_r * 1.32),
            scale=(1.0, 1.02, 1.0),
            mat=m_stripe,
            parent=head_piv,
            col=collection,
            outline=0.008,
        )
        _make_cylinder(
            f"{name}_BeanieCuff",
            radius=head_r * 1.09,
            depth=0.068,
            loc=(0.0, 0.0, head_r * 1.18),
            scale=(1.0, 1.03, 1.0),
            mat=m_beanie,
            parent=head_piv,
            col=collection,
            outline=0.013,
        )
        # Stray hair locks peeking beneath beanie cuff
        for hx in (-0.11, -0.04, 0.08):
            _make_box(
                f"{name}_HairTuft_{hx:.2f}",
                size=1.0,
                loc=(hx, -head_r * 0.88, head_r * 1.12),
                rot=(0.25, 0.0, hx * 1.5),
                scale=(0.042, 0.025, 0.055),
                bevel=0.008,
                mat=m_hair,
                parent=head_piv,
                col=collection,
                outline=0.008,
            )
    else:
        # Layered sculpted slicked/fluffy hair
        _make_sphere(
            f"{name}_HairCap",
            radius=head_r * 1.06,
            loc=(0.0, 0.025, head_r * 1.14),
            scale=(1.02, 1.04, 0.94),
            mat=m_hair,
            parent=head_piv,
            col=collection,
            outline=0.014,
        )

    # EXPRESSIVE 2.5D EYES, INDEPENDENT EYELIDS, BROWS & LIP-SYNC MOUTH
    face_y = -head_r * 0.93
    eye_z = head_r * 1.02
    eye_sep = head_r * 0.35

    pupils = []
    eyelids = []
    brows = []

    for side, tag in ((-1, "L"), (1, "R")):
        # Almond white sclera
        _make_sphere(
            f"{name}_Sclera_{tag}",
            radius=0.046,
            loc=(side * eye_sep, face_y, eye_z),
            scale=(1.05, 0.42, 0.96),
            mat=m_sclera,
            parent=head_piv,
            col=collection,
            outline=0.006,
        )
        # Pupil + Iris + Dual Emissive Catchlights pivot (for eye-lead glances!)
        p_piv = _make_empty(f"{name}_PupilPiv_{tag}", location=(side * eye_sep, face_y - 0.016, eye_z), parent=head_piv, col=collection)
        _make_sphere(f"{name}_Iris_{tag}", radius=0.027, loc=(0, 0, 0), scale=(1.0, 0.35, 1.0), mat=m_iris, parent=p_piv, col=collection, outline=0.0)
        _make_sphere(f"{name}_Pupil_{tag}", radius=0.015, loc=(0, -0.007, 0), scale=(1.0, 0.3, 1.0), mat=m_pupil, parent=p_piv, col=collection, outline=0.0)
        _make_sphere(f"{name}_Catch1_{tag}", radius=0.008, loc=(-0.009, -0.011, 0.009), scale=(1, 0.4, 1), mat=m_catch, parent=p_piv, col=collection, outline=0.0)
        _make_sphere(f"{name}_Catch2_{tag}", radius=0.004, loc=(0.008, -0.011, -0.007), scale=(1, 0.4, 1), mat=m_catch, parent=p_piv, col=collection, outline=0.0)
        pupils.append(p_piv)

        # Independent Upper Eyelid Hood (rotates or lowers cleanly over sclera!)
        lid_piv = _make_empty(f"{name}_Eyelid_{tag}", location=(side * eye_sep, face_y - 0.012, eye_z + 0.044), parent=head_piv, col=collection)
        _make_box(
            f"{name}_EyelidMesh_{tag}",
            size=1.0,
            loc=(0, 0, -0.018),
            scale=(0.102, 0.035, 0.048),
            bevel=0.008,
            mat=m_skin,
            parent=lid_piv,
            col=collection,
            outline=0.005,
        )
        eyelids.append(lid_piv)

        # Tapered Eyebrow Bar
        brow_piv = _make_empty(f"{name}_Brow_{tag}", location=(side * eye_sep, face_y - 0.022, eye_z + 0.068), parent=head_piv, col=collection)
        _make_box(
            f"{name}_BrowMesh_{tag}",
            size=1.0,
            loc=(0, 0, 0),
            scale=(0.095, 0.024, 0.020),
            bevel=0.006,
            mat=m_hair,
            parent=brow_piv,
            col=collection,
            outline=0.004,
        )
        brows.append(brow_piv)

    # Lip-Sync Mouth Pivot (scales Z for open/closed speech + swaps teeth)
    mouth_piv = _make_empty(f"{name}_MouthPiv", location=(0.0, face_y - 0.008, head_r * 0.56), parent=head_piv, col=collection)
    mouth_mesh = _make_box(
        f"{name}_MouthCavity",
        size=1.0,
        loc=(0, 0, 0),
        scale=(0.072, 0.026, 0.016),
        bevel=0.006,
        mat=m_mouth,
        parent=mouth_piv,
        col=collection,
        outline=0.004,
    )
    _make_box(
        f"{name}_UpperTeeth",
        size=1.0,
        loc=(0, -0.006, 0.005),
        scale=(0.056, 0.014, 0.007),
        bevel=0.002,
        mat=m_teeth,
        parent=mouth_piv,
        col=collection,
        outline=0.0,
    )

    # ARMS + ARTICULATED HANDS + LOCKED PROP SOCKET
    u_arm_l = torso_h * 0.52
    f_arm_l = torso_h * 0.46
    arms = {}
    for side, tag in ((-1, "L"), (1, "R")):
        sh_piv = _make_empty(f"{name}_Shoulder_{tag}", location=(side * (shoulder_half + 0.02), 0.0, torso_h * 0.88), parent=torso_piv, col=collection)
        _make_cylinder(f"{name}_UpperArm_{tag}", radius=arm_r, depth=u_arm_l, loc=(0, 0, -u_arm_l * 0.5), mat=m_jacket, parent=sh_piv, col=collection, outline=0.012)
        _make_sphere(f"{name}_ElbowBall_{tag}", radius=arm_r * 0.96, loc=(0, 0, -u_arm_l), mat=m_jacket, parent=sh_piv, col=collection, outline=0.011)

        el_piv = _make_empty(f"{name}_Elbow_{tag}", location=(0.0, 0.0, -u_arm_l), parent=sh_piv, col=collection)
        _make_cylinder(f"{name}_Forearm_{tag}", radius=arm_r * 0.9, depth=f_arm_l, loc=(0, 0, -f_arm_l * 0.5), mat=m_jacket, parent=el_piv, col=collection, outline=0.012)

        hand_piv = _make_empty(f"{name}_Hand_{tag}", location=(0.0, 0.0, -f_arm_l - 0.025), parent=el_piv, col=collection)
        # Sculpted palm + opposable thumb + fingers block
        _make_sphere(f"{name}_Palm_{tag}", radius=arm_r * 0.98, loc=(0, 0, -0.02), scale=(0.95, 0.72, 1.12), mat=m_skin, parent=hand_piv, col=collection, outline=0.009)
        _make_sphere(f"{name}_Thumb_{tag}", radius=arm_r * 0.44, loc=(-side * arm_r * 0.75, -0.025, -0.015), scale=(0.8, 1.3, 0.8), mat=m_skin, parent=hand_piv, col=collection, outline=0.007)

        if tag == "R" and right_hand_prop == "coffee_cup":
            m_cup = make_soft_toon_material(f"{name}_CupWhite", (0.90, 0.87, 0.82), roughness=0.55)
            m_sleeve = make_soft_toon_material(f"{name}_CupSleeve", (0.58, 0.36, 0.20), roughness=0.85)
            m_lid = make_soft_toon_material(f"{name}_CupLid", (0.09, 0.08, 0.11), roughness=0.45)
            cup_root = _make_empty(f"{name}_CoffeeCupSocket", location=(0.0, -0.055, -0.02), parent=hand_piv, col=collection)
            _make_cylinder(f"{name}_CupBody", radius=0.044, depth=0.135, loc=(0, 0, 0.01), mat=m_cup, parent=cup_root, col=collection, outline=0.007)
            _make_cylinder(f"{name}_CupWrap", radius=0.047, depth=0.052, loc=(0, 0, 0.005), mat=m_sleeve, parent=cup_root, col=collection, outline=0.005)
            _make_cylinder(f"{name}_CupLidMesh", radius=0.049, depth=0.022, loc=(0, 0, 0.082), mat=m_lid, parent=cup_root, col=collection, outline=0.006)

        arms[tag] = {"shoulder": sh_piv, "elbow": el_piv, "hand": hand_piv}

    # LEGS + 3-TONE SNEAKERS
    thigh_l = leg_len * 0.52
    shin_l = leg_len * 0.48
    legs = {}
    for side, tag in ((-1, "L"), (1, "R")):
        hip_piv = _make_empty(f"{name}_Hip_{tag}", location=(side * shoulder_half * 0.48, 0.0, 0.0), parent=hips, col=collection)
        _make_cylinder(f"{name}_Thigh_{tag}", radius=arm_r * 1.18, depth=thigh_l, loc=(0, 0, -thigh_l * 0.5), mat=m_pants, parent=hip_piv, col=collection, outline=0.013)
        knee_piv = _make_empty(f"{name}_Knee_{tag}", location=(0.0, 0.0, -thigh_l), parent=hip_piv, col=collection)
        _make_cylinder(f"{name}_Shin_{tag}", radius=arm_r * 1.05, depth=shin_l, loc=(0, 0, -shin_l * 0.5), mat=m_pants, parent=knee_piv, col=collection, outline=0.013)
        # 3-Tone Sneaker
        _make_box(f"{name}_ShoeUpper_{tag}", size=1.0, loc=(0.0, -0.04, -shin_l + 0.045), scale=(0.11, 0.21, 0.075), bevel=0.022, mat=m_shoe, parent=knee_piv, col=collection, outline=0.010)
        _make_box(f"{name}_ShoeSole_{tag}", size=1.0, loc=(0.0, -0.04, -shin_l + 0.012), scale=(0.116, 0.218, 0.024), bevel=0.008, mat=m_sole, parent=knee_piv, col=collection, outline=0.007)
        legs[tag] = {"hip": hip_piv, "knee": knee_piv}

    return {
        "name": name,
        "root": root,
        "hips": hips,
        "torso": torso_piv,
        "head": head_piv,
        "pupils": pupils,
        "eyelids": eyelids,
        "brows": brows,
        "mouth": mouth_piv,
        "mouth_mesh": mouth_mesh,
        "arms": arms,
        "legs": legs,
        "leg_len": leg_len,
    }


def set_eyelid_mood(rig, mood="deadpan", frame=1):
    """Keyframe independent eyelids & tapered brows for deadpan/skeptical/angry_v/shocked/neutral."""
    lid_l, lid_r = rig["eyelids"]
    br_l, br_r = rig["brows"]

    presets = {
        "neutral":   (0.018, 0.018, 0.0,   0.0,   0.0,   0.0),
        "deadpan":   (-0.004, -0.004, 0.0, 0.0,   0.0,   0.0),
        "skeptical": (-0.006, 0.016, 0.0,  0.0,   0.06, -0.22),
        "angry_v":   (-0.002, -0.002, -0.28, 0.28, -0.32, 0.32),
        "shocked":   (0.024, 0.024, 0.0,   0.0,   0.0,   0.0),
    }
    dz_l, dz_r, r_l, r_r, br_rot_l, br_rot_r = presets.get(mood, presets["deadpan"])

    base_lid_z = lid_l.location.z if frame == 1 else rig["head"].children[0].location.z
    # Use delta_location Z so base location stays intact
    lid_l.delta_location = (0.0, 0.0, dz_l)
    lid_r.delta_location = (0.0, 0.0, dz_r)
    lid_l.rotation_euler = (0.0, r_l, 0.0)
    lid_r.rotation_euler = (0.0, r_r, 0.0)
    br_l.rotation_euler = (0.0, br_rot_l, 0.0)
    br_r.rotation_euler = (0.0, br_rot_r, 0.0)
    br_r.delta_location = (0.0, 0.0, 0.016 if mood == "skeptical" else (0.014 if mood == "shocked" else 0.0))

    for obj in (lid_l, lid_r, br_l, br_r):
        obj.keyframe_insert(data_path="delta_location", frame=frame)
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def animate_eye_glance(rig, frame_start, frame_end, from_x=0.0, to_x=0.016, to_z=0.0):
    """Smooth eye-lead pupil shift firing 4-6 frames before head turns or dialogue."""
    for p in rig["pupils"]:
        p.delta_location = (from_x, 0.0, 0.0)
        p.keyframe_insert(data_path="delta_location", frame=frame_start)
        p.delta_location = (to_x, 0.0, to_z)
        p.keyframe_insert(data_path="delta_location", frame=frame_end)


def animate_lip_sync(rig, frame_start, frame_end, step=7):
    """Deterministic 7-frame syllable lip-sync scaling mouth height naturally."""
    m = rig["mouth"]
    cycle = [1.0, 2.4, 1.3, 2.8, 1.0, 2.0]
    m.scale = (1.0, 1.0, 1.0)
    m.keyframe_insert(data_path="scale", frame=max(1, frame_start - 2))
    idx = 0
    for f in range(frame_start, frame_end + 1, step):
        sz = cycle[idx % len(cycle)]
        sx = 0.82 if sz > 2.5 else 1.06
        m.scale = (sx, 1.0, sz)
        m.keyframe_insert(data_path="scale", frame=f)
        idx += 1
    m.scale = (1.0, 1.0, 1.0)
    m.keyframe_insert(data_path="scale", frame=frame_end + 3)


def animate_blinks_and_breath(rig, frame_start, frame_end, blink_offset=18):
    """Continuous breathing + staggered natural 4-frame blinks so cast never freezes."""
    torso = rig["torso"]
    for f in range(frame_start, frame_end + 1, 15):
        breath = math.sin((f + blink_offset) * 0.14) * 0.012
        torso.delta_location = (0.0, 0.0, breath)
        torso.keyframe_insert(data_path="delta_location", frame=f)

    for b_start in range(frame_start + blink_offset, frame_end - 4, 88):
        for lid in rig["eyelids"]:
            lid.scale = (1.0, 1.0, 1.0)
            lid.keyframe_insert(data_path="scale", frame=b_start)
            lid.scale = (1.0, 1.0, 2.65)
            lid.keyframe_insert(data_path="scale", frame=b_start + 2)
            lid.scale = (1.0, 1.0, 1.0)
            lid.keyframe_insert(data_path="scale", frame=b_start + 5)


def animate_walk_and_hold(rig, start_loc, end_loc, frame_start, frame_end, hold_right=True):
    """Smooth 3D walk cycle along any diagonal vector with opposing stride + held cup."""
    root = rig["root"]
    hips = rig["hips"]
    l_leg, r_leg = rig["legs"]["L"], rig["legs"]["R"]
    l_arm, r_arm = rig["arms"]["L"], rig["arms"]["R"]

    # Face direction of travel (-Y is character forward)
    dx = end_loc[0] - start_loc[0]
    dy = end_loc[1] - start_loc[1]
    yaw = math.atan2(dy, dx) + math.pi * 0.5
    root.rotation_euler = (0.0, 0.0, yaw)
    root.keyframe_insert(data_path="rotation_euler", frame=frame_start)

    root.location = start_loc
    root.keyframe_insert(data_path="location", frame=frame_start)
    root.location = end_loc
    root.keyframe_insert(data_path="location", frame=frame_end)

    for f in range(frame_start, frame_end + 1, 4):
        phase = (f - frame_start) * 0.30
        stride = math.sin(phase) * 0.48
        bob = abs(math.sin(phase)) * 0.032

        hips.location = (0.0, 0.0, rig["leg_len"] + bob)
        hips.keyframe_insert(data_path="location", frame=f)

        l_leg["hip"].rotation_euler = (stride, 0.0, 0.0)
        l_leg["knee"].rotation_euler = (-max(0.0, -math.cos(phase) * 0.55), 0.0, 0.0)
        r_leg["hip"].rotation_euler = (-stride, 0.0, 0.0)
        r_leg["knee"].rotation_euler = (-max(0.0, math.cos(phase) * 0.55), 0.0, 0.0)

        l_arm["shoulder"].rotation_euler = (-stride * 0.75, 0.12, 0.0)
        l_arm["elbow"].rotation_euler = (0.28, 0.0, 0.0)

        if hold_right:
            r_arm["shoulder"].rotation_euler = (0.35 + math.sin(phase) * 0.05, -0.10, 0.0)
            r_arm["elbow"].rotation_euler = (1.18, 0.0, 0.0)
        else:
            r_arm["shoulder"].rotation_euler = (stride * 0.75, -0.12, 0.0)
            r_arm["elbow"].rotation_euler = (0.28, 0.0, 0.0)

        for obj in (
            l_leg["hip"], l_leg["knee"], r_leg["hip"], r_leg["knee"],
            l_arm["shoulder"], l_arm["elbow"], r_arm["shoulder"], r_arm["elbow"],
        ):
            obj.keyframe_insert(data_path="rotation_euler", frame=f)


def pose_seated_booth(rig, frame, lean_forward_rad=0.0):
    """Cleanly seats character on a booth cushion with legs bent 90 deg under the table."""
    rig["hips"].location = (0.0, 0.0, 0.44)
    rig["hips"].keyframe_insert(data_path="location", frame=frame)
    rig["torso"].rotation_euler = (lean_forward_rad, 0.0, 0.0)
    rig["torso"].keyframe_insert(data_path="rotation_euler", frame=frame)

    for tag in ("L", "R"):
        rig["legs"][tag]["hip"].rotation_euler = (1.48, 0.0, 0.0)
        rig["legs"][tag]["knee"].rotation_euler = (-1.45, 0.0, 0.0)
        rig["legs"][tag]["hip"].keyframe_insert(data_path="rotation_euler", frame=frame)
        rig["legs"][tag]["knee"].keyframe_insert(data_path="rotation_euler", frame=frame)

    rig["arms"]["L"]["shoulder"].rotation_euler = (0.48, 0.16, 0.0)
    rig["arms"]["L"]["elbow"].rotation_euler = (0.85, 0.0, 0.0)
    rig["arms"]["R"]["shoulder"].rotation_euler = (0.52, -0.16, 0.0)
    rig["arms"]["R"]["elbow"].rotation_euler = (0.92, 0.0, 0.0)
    for tag in ("L", "R"):
        rig["arms"][tag]["shoulder"].keyframe_insert(data_path="rotation_euler", frame=frame)
        rig["arms"][tag]["elbow"].keyframe_insert(data_path="rotation_euler", frame=frame)


def animate_sip_drink(rig, frame_start):
    """Calm deadpan coffee cup lift -> sip -> lower cycle."""
    sh = rig["arms"]["R"]["shoulder"]
    el = rig["arms"]["R"]["elbow"]
    hd = rig["head"]

    keys = [
        (frame_start,      (0.52, -0.16, 0.0), (0.92, 0.0, 0.0), (0.0, 0.0, 0.0)),
        (frame_start + 14, (0.98, -0.22, 0.18), (1.58, 0.0, 0.0), (-0.12, 0.0, 0.0)),
        (frame_start + 34, (0.98, -0.22, 0.18), (1.58, 0.0, 0.0), (-0.12, 0.0, 0.0)),
        (frame_start + 48, (0.52, -0.16, 0.0), (0.92, 0.0, 0.0), (0.0, 0.0, 0.0)),
    ]
    for f, sr, er, hr in keys:
        sh.rotation_euler = sr
        el.rotation_euler = er
        hd.rotation_euler = hr
        sh.keyframe_insert(data_path="rotation_euler", frame=f)
        el.keyframe_insert(data_path="rotation_euler", frame=f)
        hd.keyframe_insert(data_path="rotation_euler", frame=f)


def animate_table_slam(rig, impact_frame):
    """Anticipated right-fist table slam peaking on exact impact_frame."""
    sh = rig["arms"]["R"]["shoulder"]
    el = rig["arms"]["R"]["elbow"]
    tr = rig["torso"]

    keys = [
        (impact_frame - 12, (0.52, -0.16, 0.0),  (0.92, 0.0, 0.0), (0.18, 0.0, 0.0)),
        (impact_frame - 4,  (1.55, -0.24, 0.0),  (1.25, 0.0, 0.0), (0.05, 0.0, 0.0)),
        (impact_frame,      (0.76, -0.18, 0.0),  (0.42, 0.0, 0.0), (0.34, 0.0, 0.0)),
        (impact_frame + 16, (0.72, -0.18, 0.0),  (0.55, 0.0, 0.0), (0.28, 0.0, 0.0)),
    ]
    for f, sr, er, tr_r in keys:
        sh.rotation_euler = sr
        el.rotation_euler = er
        tr.rotation_euler = tr_r
        sh.keyframe_insert(data_path="rotation_euler", frame=f)
        el.keyframe_insert(data_path="rotation_euler", frame=f)
        tr.keyframe_insert(data_path="rotation_euler", frame=f)
