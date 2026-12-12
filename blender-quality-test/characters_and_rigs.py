"""characters_and_rigs.py — Dual-Mode Stylized Character Builder (Auto .glb/.fbx loader + procedural rigs)."""
import math
from pathlib import Path
import bpy
from mathutils import Vector

from compat_bpy import (
    create_empty,
    make_box,
    make_sphere,
    make_cylinder,
    make_capsule,
    set_interpolation,
    link_obj,
)
from materials_and_lighting import make_principled_mat, make_emission_mat, make_phone_screen_mat


def _try_import_custom_character(role, target_height, location, collection):
    """Auto-imports assets/characters/<role>.glb or .fbx if dropped in by user."""
    base_dir = Path(__file__).resolve().parent / "assets" / "characters"
    if not base_dir.exists():
        return None
    for ext in (".glb", ".gltf", ".fbx"):
        candidate = base_dir / f"{role}{ext}"
        if candidate.exists():
            before = set(bpy.data.objects)
            try:
                if ext in (".glb", ".gltf"):
                    bpy.ops.import_scene.gltf(filepath=str(candidate))
                else:
                    bpy.ops.import_scene.fbx(filepath=str(candidate))
            except Exception as exc:
                print(f"[characters] Failed importing {candidate.name}: {exc}")
                return None

            imported = [o for o in bpy.data.objects if o not in before]
            if not imported:
                return None

            root = create_empty(f"CTRL_{role}", location=location, collection=collection)
            min_z = 1e9
            max_z = -1e9
            for obj in imported:
                if obj.type == "MESH":
                    for corner in obj.bound_box:
                        wc = obj.matrix_world @ Vector(corner)
                        min_z = min(min_z, wc.z)
                        max_z = max(max_z, wc.z)
                link_obj(obj, collection)
                if obj.parent is None:
                    obj.parent = root

            height = max(0.01, max_z - min_z)
            scale_factor = target_height / height
            for obj in imported:
                if obj.parent == root:
                    obj.scale = obj.scale * scale_factor
                    obj.location.z -= min_z * scale_factor

            print(f"[characters] Loaded custom asset: {candidate.name} (normalized to {target_height:.2f}m)")
            return {"root": root, "custom": True, "parts": {}}
    return None


def build_hero(name="Hero", location=(0, 0, 0), rotation_z=0.0, holding_phone=True, collection=None):
    """
    Signature Stylized Hero (~1.78m):
    Dark spiky sculpted hair, charcoal zip hoodie with electric-blue double stripes, black joggers, white sneakers.
    """
    custom = _try_import_custom_character("hero", 1.78, location, collection)
    if custom is not None:
        custom["root"].rotation_euler.z = rotation_z
        return custom

    mat_skin = make_principled_mat("Mat_Hero_Skin", (0.78, 0.56, 0.44), roughness=0.48, subsurface=0.12)
    mat_hair = make_principled_mat("Mat_Hero_Hair", (0.04, 0.045, 0.06), roughness=0.38, specular=0.6)
    mat_hoodie = make_principled_mat("Mat_Hero_Hoodie", (0.09, 0.10, 0.13), roughness=0.62)
    mat_stripe = make_principled_mat(
        "Mat_Hero_BlueStripe", (0.07, 0.46, 1.0), roughness=0.30,
        emission=(0.07, 0.46, 1.0), emission_strength=0.45,
    )
    mat_pants = make_principled_mat("Mat_Hero_Pants", (0.06, 0.065, 0.08), roughness=0.68)
    mat_shoe = make_principled_mat("Mat_Hero_Shoe", (0.92, 0.94, 0.97), roughness=0.35)
    mat_eye_w = make_principled_mat("Mat_Eye_White", (0.96, 0.97, 0.99), roughness=0.12, specular=0.8)
    mat_eye_d = make_principled_mat("Mat_Eye_Iris", (0.03, 0.05, 0.08), roughness=0.08, specular=0.9)
    mat_zip = make_principled_mat("Mat_Zipper", (0.72, 0.76, 0.82), roughness=0.25, metallic=0.85)
    mat_phone_body = make_principled_mat("Mat_Phone_Body", (0.08, 0.09, 0.11), roughness=0.22, metallic=0.85)
    mat_phone_screen = make_phone_screen_mat()

    root = create_empty(f"CTRL_{name}", location=location, collection=collection)
    root.rotation_euler.z = rotation_z

    pelvis = create_empty(f"{name}_Pelvis", location=(0, 0, 0.94), parent=root, collection=collection)
    make_sphere(f"{name}_HipsMesh", radius=0.16, scale_vec=(1.05, 0.78, 0.75), material=mat_pants, parent=pelvis, collection=collection)

    # Torso & Hoodie
    torso = create_empty(f"{name}_Torso", location=(0, 0, 0.06), parent=pelvis, collection=collection)
    make_capsule(
        f"{name}_HoodieBody", radius_bottom=0.155, radius_top=0.195, length=0.48,
        location=(0, 0, 0.24), scale=(1.12, 0.76, 1.0), material=mat_hoodie, parent=torso, collection=collection
    )
    # Central zipper seam & hoodie collar/hood volume
    make_box(f"{name}_Zipper", size=(0.012, 0.02, 0.42), bevel=0.003, location=(0, -0.145, 0.24), material=mat_zip, parent=torso, collection=collection)
    make_sphere(f"{name}_HoodBack", radius=0.14, location=(0, 0.11, 0.44), scale_vec=(1.25, 0.85, 0.75), material=mat_hoodie, parent=torso, collection=collection)
    make_sphere(f"{name}_HoodCollar", radius=0.115, location=(0, -0.01, 0.46), scale_vec=(1.2, 1.05, 0.42), material=mat_hoodie, parent=torso, collection=collection)
    # Twin blue hood drawstrings
    for side in (-1, 1):
        make_cylinder(
            f"{name}_String_{side}", radius1=0.006, radius2=0.006, depth=0.17,
            location=(side * 0.045, -0.152, 0.36), rotation=(0.08, 0, 0),
            material=mat_stripe, parent=torso, collection=collection
        )

    # Neck & Head
    neck = create_empty(f"{name}_Neck", location=(0, 0, 0.50), parent=torso, collection=collection)
    make_cylinder(f"{name}_NeckMesh", radius1=0.055, radius2=0.052, depth=0.10, location=(0, 0, 0.04), material=mat_skin, parent=neck, collection=collection)
    head = create_empty(f"{name}_Head", location=(0, 0, 0.12), parent=neck, collection=collection)
    make_sphere(f"{name}_HeadMesh", radius=0.125, scale_vec=(0.90, 0.96, 1.12), location=(0, 0, 0.08), material=mat_skin, parent=head, collection=collection)
    # Nose & Ears
    make_sphere(f"{name}_Nose", radius=0.018, scale_vec=(0.75, 1.25, 1.35), location=(0, -0.122, 0.065), material=mat_skin, parent=head, collection=collection)
    for side in (-1, 1):
        make_sphere(f"{name}_Ear_{side}", radius=0.025, scale_vec=(0.55, 0.85, 1.25), location=(side * 0.112, 0.0, 0.075), material=mat_skin, parent=head, collection=collection)
        # Eyes + Iris + Eyebrows
        make_sphere(f"{name}_EyeW_{side}", radius=0.020, location=(side * 0.042, -0.105, 0.095), material=mat_eye_w, parent=head, collection=collection)
        make_sphere(f"{name}_EyeI_{side}", radius=0.011, location=(side * 0.042, -0.121, 0.095), material=mat_eye_d, parent=head, collection=collection)
        make_box(
            f"{name}_Brow_{side}", size=(0.044, 0.012, 0.010), bevel=0.003,
            location=(side * 0.043, -0.118, 0.125), rotation=(0, side * 0.08, 0),
            material=mat_hair, parent=head, collection=collection
        )

    # Stylized Spiky Hair Cap + Swept Spikes
    make_sphere(f"{name}_HairCap", radius=0.132, scale_vec=(0.95, 1.02, 1.02), location=(0, 0.012, 0.115), material=mat_hair, parent=head, collection=collection)
    spike_specs = [
        ((0.0, -0.09, 0.22), (0.65, 0.0, 0.0), (0.042, 0.042, 0.13)),
        ((-0.055, -0.075, 0.21), (0.55, -0.35, 0.15), (0.038, 0.038, 0.12)),
        ((0.058, -0.075, 0.21), (0.52, 0.38, -0.15), (0.038, 0.038, 0.12)),
        ((-0.085, -0.02, 0.20), (0.20, -0.68, 0.10), (0.038, 0.038, 0.11)),
        ((0.085, -0.02, 0.20), (0.20, 0.68, -0.10), (0.038, 0.038, 0.11)),
        ((0.0, 0.02, 0.235), (-0.25, 0.08, 0.0), (0.048, 0.048, 0.13)),
        ((-0.055, 0.06, 0.21), (-0.45, -0.35, 0.0), (0.045, 0.045, 0.12)),
        ((0.055, 0.06, 0.21), (-0.45, 0.35, 0.0), (0.045, 0.045, 0.12)),
    ]
    for idx, (loc, rot, scl) in enumerate(spike_specs):
        make_cylinder(
            f"{name}_Spike_{idx}", radius1=1.0, radius2=0.06, depth=1.0, segments=12,
            location=loc, rotation=rot, scale=scl, material=mat_hair, parent=head, collection=collection
        )

    # Arms with Electric-Blue Double Stripes
    arms = {}
    for side_name, s in (("L", 1), ("R", -1)):
        sh = create_empty(f"{name}_Shoulder_{side_name}", location=(s * 0.235, 0.0, 0.43), parent=torso, collection=collection)
        make_sphere(f"{name}_ShCap_{side_name}", radius=0.072, material=mat_hoodie, parent=sh, collection=collection)
        make_capsule(
            f"{name}_UpperArm_{side_name}", radius_bottom=0.054, radius_top=0.066, length=0.30,
            location=(0, 0, -0.15), material=mat_hoodie, parent=sh, collection=collection
        )
        # Signature electric-blue double stripe along outer upper arm
        for st_off in (-0.015, 0.015):
            make_box(
                f"{name}_StripeU_{side_name}_{st_off:.3f}", size=(0.014, 0.012, 0.25), bevel=0.003,
                location=(s * 0.058, st_off, -0.14), material=mat_stripe, parent=sh, collection=collection
            )

        el = create_empty(f"{name}_Elbow_{side_name}", location=(0, 0, -0.30), parent=sh, collection=collection)
        make_capsule(
            f"{name}_Forearm_{side_name}", radius_bottom=0.046, radius_top=0.054, length=0.27,
            location=(0, 0, -0.135), material=mat_hoodie, parent=el, collection=collection
        )
        for st_off in (-0.013, 0.013):
            make_box(
                f"{name}_StripeF_{side_name}_{st_off:.3f}", size=(0.012, 0.010, 0.22), bevel=0.002,
                location=(s * 0.049, st_off, -0.13), material=mat_stripe, parent=el, collection=collection
            )

        hand = create_empty(f"{name}_Hand_{side_name}", location=(0, 0, -0.27), parent=el, collection=collection)
        make_sphere(f"{name}_HandMesh_{side_name}", radius=0.045, scale_vec=(0.82, 0.65, 1.25), location=(0, 0, -0.04), material=mat_skin, parent=hand, collection=collection)
        arms[side_name] = {"shoulder": sh, "elbow": el, "hand": hand}

    # Legs & White Sneakers
    legs = {}
    for side_name, s in (("L", 1), ("R", -1)):
        hip = create_empty(f"{name}_Hip_{side_name}", location=(s * 0.105, 0.0, -0.05), parent=pelvis, collection=collection)
        make_capsule(f"{name}_Thigh_{side_name}", radius_bottom=0.068, radius_top=0.088, length=0.44, location=(0, 0, -0.22), material=mat_pants, parent=hip, collection=collection)
        knee = create_empty(f"{name}_Knee_{side_name}", location=(0, 0, -0.44), parent=hip, collection=collection)
        make_capsule(f"{name}_Shin_{side_name}", radius_bottom=0.050, radius_top=0.066, length=0.41, location=(0, 0, -0.205), material=mat_pants, parent=knee, collection=collection)
        foot = create_empty(f"{name}_Foot_{side_name}", location=(0, 0, -0.41), parent=knee, collection=collection)
        make_box(f"{name}_Shoe_{side_name}", size=(0.10, 0.24, 0.085), bevel=0.025, location=(0, -0.05, -0.025), material=mat_shoe, parent=foot, collection=collection)
        legs[side_name] = {"hip": hip, "knee": knee, "foot": foot}

    # Pose Hero holding glowing smartphone in front of chest
    phone_obj = None
    if holding_phone:
        arms["L"]["shoulder"].rotation_euler = (math.radians(-42), math.radians(-10), math.radians(-16))
        arms["L"]["elbow"].rotation_euler = (math.radians(-78), math.radians(-22), math.radians(15))
        arms["R"]["shoulder"].rotation_euler = (math.radians(-44), math.radians(10), math.radians(16))
        arms["R"]["elbow"].rotation_euler = (math.radians(-78), math.radians(22), math.radians(-15))
        head.rotation_euler = (math.radians(18), 0.0, 0.0)

        phone_rig = create_empty(f"{name}_PhoneRig", location=(0.0, -0.34, 0.30), parent=torso, collection=collection)
        phone_rig.rotation_euler = (math.radians(-24), 0.0, 0.0)
        make_box(
            f"{name}_PhoneChassis", size=(0.084, 0.011, 0.165), bevel=0.004,
            material=mat_phone_body, parent=phone_rig, collection=collection
        )
        # Screen faces Hero (+Y in phone local space because Hero faces -Y!)
        make_box(
            f"{name}_PhoneDisplay", size=(0.074, 0.002, 0.152), bevel=0.0,
            location=(0.0, 0.006, 0.0), material=mat_phone_screen, parent=phone_rig, collection=collection
        )
        phone_obj = phone_rig

    return {
        "root": root,
        "custom": False,
        "parts": {
            "pelvis": pelvis,
            "torso": torso,
            "head": head,
            "arms": arms,
            "legs": legs,
            "phone": phone_obj,
        },
    }


def build_monster(name="Monster", location=(0, 0, 0), rotation_z=0.0, collection=None):
    """
    Gaunt Hyper-Elongated Horror Entity (~2.35m):
    Pale desaturated skin, exposed sculpted ribcage ridges, long arms past knees, glowing eyes & hinged jaw.
    """
    custom = _try_import_custom_character("monster", 2.35, location, collection)
    if custom is not None:
        custom["root"].rotation_euler.z = rotation_z
        return custom

    mat_skin = make_principled_mat("Mat_Monster_Skin", (0.72, 0.70, 0.66), roughness=0.58, subsurface=0.14)
    mat_dark = make_principled_mat("Mat_Monster_Cavity", (0.04, 0.015, 0.015), roughness=0.40)
    mat_eye = make_emission_mat("Mat_Monster_GlowEye", (0.90, 0.96, 1.0), strength=7.0)

    root = create_empty(f"CTRL_{name}", location=location, collection=collection)
    root.rotation_euler.z = rotation_z

    pelvis = create_empty(f"{name}_Pelvis", location=(0, 0, 1.24), parent=root, collection=collection)
    make_sphere(f"{name}_PelvisMesh", radius=0.13, scale_vec=(1.0, 0.65, 0.72), material=mat_skin, parent=pelvis, collection=collection)

    torso = create_empty(f"{name}_Torso", location=(0, 0, 0.08), parent=pelvis, collection=collection)
    torso.rotation_euler.x = math.radians(14)  # Menacing forward hunch
    make_capsule(
        f"{name}_SpineBody", radius_bottom=0.095, radius_top=0.15, length=0.68,
        location=(0, 0, 0.34), scale=(1.05, 0.64, 1.0), material=mat_skin, parent=torso, collection=collection
    )
    # Sculpted gaunt rib ridges
    for i in range(5):
        z = 0.24 + i * 0.075
        w = 0.135 + (i % 3) * 0.012
        make_sphere(
            f"{name}_Rib_{i}", radius=0.025, scale_vec=(w / 0.025, 0.105 / 0.025, 0.65),
            location=(0, -0.02, z), material=mat_skin, parent=torso, collection=collection
        )

    # Head + Hinged Lower Jaw
    head = create_empty(f"{name}_Head", location=(0, -0.04, 0.76), parent=torso, collection=collection)
    make_sphere(f"{name}_Cranium", radius=0.13, scale_vec=(0.82, 0.95, 1.18), location=(0, 0, 0.10), material=mat_skin, parent=head, collection=collection)
    # Hollow eye sockets + eerie pale glowing pupils
    for side in (-1, 1):
        make_sphere(f"{name}_Socket_{side}", radius=0.032, location=(side * 0.044, -0.102, 0.12), material=mat_dark, parent=head, collection=collection)
        make_sphere(f"{name}_GlowEye_{side}", radius=0.013, location=(side * 0.044, -0.124, 0.12), material=mat_eye, parent=head, collection=collection)
    # Mouth cavity
    make_sphere(f"{name}_MouthVoid", radius=0.055, scale_vec=(0.85, 0.80, 1.25), location=(0, -0.082, 0.015), material=mat_dark, parent=head, collection=collection)

    jaw = create_empty(f"{name}_Jaw", location=(0, -0.02, 0.03), parent=head, collection=collection)
    make_capsule(
        f"{name}_JawMesh", radius_bottom=0.055, radius_top=0.078, length=0.16,
        location=(0, -0.068, -0.06), rotation=(math.radians(15), 0, 0),
        scale=(0.85, 0.85, 1.0), material=mat_skin, parent=jaw, collection=collection
    )

    # Hyper-elongated gaunt arms reaching past knees
    arms = {}
    for side_name, s in (("L", 1), ("R", -1)):
        sh = create_empty(f"{name}_Shoulder_{side_name}", location=(s * 0.21, 0.0, 0.64), parent=torso, collection=collection)
        make_capsule(f"{name}_UpperArm_{side_name}", radius_bottom=0.034, radius_top=0.048, length=0.56, location=(0, 0, -0.28), material=mat_skin, parent=sh, collection=collection)
        el = create_empty(f"{name}_Elbow_{side_name}", location=(0, 0, -0.56), parent=sh, collection=collection)
        make_capsule(f"{name}_Forearm_{side_name}", radius_bottom=0.026, radius_top=0.034, length=0.58, location=(0, 0, -0.29), material=mat_skin, parent=el, collection=collection)
        hand = create_empty(f"{name}_Hand_{side_name}", location=(0, 0, -0.58), parent=el, collection=collection)
        make_sphere(f"{name}_Palm_{side_name}", radius=0.042, scale_vec=(0.85, 0.55, 1.3), location=(0, 0, -0.04), material=mat_skin, parent=hand, collection=collection)
        for fi in range(4):
            fx = (fi - 1.5) * 0.022
            make_capsule(
                f"{name}_Finger_{side_name}_{fi}", radius_bottom=0.006, radius_top=0.009, length=0.14,
                location=(fx, -0.02, -0.12), rotation=(math.radians(-22), 0, 0),
                material=mat_skin, parent=hand, collection=collection
            )
        arms[side_name] = {"shoulder": sh, "elbow": el, "hand": hand}

    # Long gaunt legs
    legs = {}
    for side_name, s in (("L", 1), ("R", -1)):
        hip = create_empty(f"{name}_Hip_{side_name}", location=(s * 0.11, 0, -0.04), parent=pelvis, collection=collection)
        make_capsule(f"{name}_Thigh_{side_name}", radius_bottom=0.042, radius_top=0.062, length=0.60, location=(0, 0, -0.30), material=mat_skin, parent=hip, collection=collection)
        knee = create_empty(f"{name}_Knee_{side_name}", location=(0, 0, -0.60), parent=hip, collection=collection)
        make_capsule(f"{name}_Shin_{side_name}", radius_bottom=0.032, radius_top=0.042, length=0.60, location=(0, 0, -0.30), material=mat_skin, parent=knee, collection=collection)
        legs[side_name] = {"hip": hip, "knee": knee}

    return {
        "root": root,
        "custom": False,
        "parts": {
            "pelvis": pelvis,
            "torso": torso,
            "head": head,
            "jaw": jaw,
            "arms": arms,
            "legs": legs,
        },
    }


def animate_hero_phone_reaction(hero, start_frame=1, end_frame=60):
    """Subtle alive breathing + startled reaction as the phone alerts at Frame 36."""
    if hero["custom"]:
        return
    torso = hero["parts"]["torso"]
    head = hero["parts"]["head"]
    phone = hero["parts"]["phone"]

    torso.rotation_euler = (math.radians(4), 0.0, 0.0)
    torso.keyframe_insert("rotation_euler", frame=start_frame)
    torso.rotation_euler = (math.radians(6), 0.0, math.radians(-2))
    torso.keyframe_insert("rotation_euler", frame=start_frame + 30)
    torso.rotation_euler = (math.radians(-6), 0.0, math.radians(2))
    torso.keyframe_insert("rotation_euler", frame=start_frame + 40)
    torso.rotation_euler = (math.radians(-4), 0.0, math.radians(1))
    torso.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(torso, "BEZIER")

    head.rotation_euler = (math.radians(19), 0.0, math.radians(-3))
    head.keyframe_insert("rotation_euler", frame=start_frame)
    head.rotation_euler = (math.radians(22), 0.0, math.radians(2))
    head.keyframe_insert("rotation_euler", frame=start_frame + 32)
    head.rotation_euler = (math.radians(8), 0.0, math.radians(-1))
    head.keyframe_insert("rotation_euler", frame=start_frame + 42)
    head.rotation_euler = (math.radians(11), 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(head, "BEZIER")

    if phone:
        phone.location = Vector((0.0, -0.34, 0.30))
        phone.keyframe_insert("location", frame=start_frame)
        phone.location = Vector((0.0, -0.36, 0.32))
        phone.keyframe_insert("location", frame=start_frame + 36)
        phone.location = Vector((0.0, -0.31, 0.28))
        phone.keyframe_insert("location", frame=start_frame + 44)
        phone.location = Vector((0.0, -0.32, 0.29))
        phone.keyframe_insert("location", frame=end_frame)


def animate_monster_breach(monster, origin_x, breach_frame=200, end_frame=240):
    """Monster lunges forward through the shattered containment wall, arms clawing & jaw snapping open."""
    root = monster["root"]
    root.location = Vector((origin_x, 5.6, 0.0))
    root.keyframe_insert("location", frame=breach_frame - 2)
    root.location = Vector((origin_x, 3.8, 0.0))
    root.keyframe_insert("location", frame=breach_frame + 10)
    root.location = Vector((origin_x, 1.5, 0.0))
    root.keyframe_insert("location", frame=end_frame)
    set_interpolation(root, "BEZIER")

    if monster["custom"]:
        return

    parts = monster["parts"]
    jaw = parts["jaw"]
    head = parts["head"]
    arms = parts["arms"]
    legs = parts["legs"]

    # Hinged jaw snaps wide open in silent scream
    jaw.rotation_euler.x = 0.0
    jaw.keyframe_insert("rotation_euler", frame=breach_frame)
    jaw.rotation_euler.x = math.radians(-42)
    jaw.keyframe_insert("rotation_euler", frame=breach_frame + 12)
    jaw.rotation_euler.x = math.radians(-48)
    jaw.keyframe_insert("rotation_euler", frame=end_frame)

    # High-tension head tremble while screaming
    for f in range(breach_frame + 8, end_frame + 1, 3):
        sign = 1 if ((f // 3) % 2 == 0) else -1
        head.rotation_euler = (math.radians(-8), math.radians(sign * 3.5), math.radians(sign * 4.5))
        head.keyframe_insert("rotation_euler", frame=f)

    # Clawing arms burst forward & upward
    for side_name, s in (("L", 1), ("R", -1)):
        sh = arms[side_name]["shoulder"]
        el = arms[side_name]["elbow"]
        sh.rotation_euler = (math.radians(-30), math.radians(s * 12), 0.0)
        sh.keyframe_insert("rotation_euler", frame=breach_frame - 1)
        sh.rotation_euler = (math.radians(-105), math.radians(s * 24), math.radians(-s * 14))
        sh.keyframe_insert("rotation_euler", frame=breach_frame + 12)
        sh.rotation_euler = (math.radians(-88), math.radians(s * 18), math.radians(-s * 8))
        sh.keyframe_insert("rotation_euler", frame=end_frame)

        el.rotation_euler = (math.radians(-35), 0, 0)
        el.keyframe_insert("rotation_euler", frame=breach_frame - 1)
        el.rotation_euler = (math.radians(-58), 0, 0)
        el.keyframe_insert("rotation_euler", frame=breach_frame + 14)

    # Stride cycle through the smoke
    for idx, f in enumerate(range(breach_frame, end_frame + 1, 8)):
        phase = 1 if (idx % 2 == 0) else -1
        legs["L"]["hip"].rotation_euler.x = math.radians(26 * phase)
        legs["L"]["hip"].keyframe_insert("rotation_euler", frame=f)
        legs["R"]["hip"].rotation_euler.x = math.radians(-26 * phase)
        legs["R"]["hip"].keyframe_insert("rotation_euler", frame=f)
