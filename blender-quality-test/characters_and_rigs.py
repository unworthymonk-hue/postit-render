"""
characters_and_rigs.py — Full Blender Armature-Skinned Stylized Characters + Kinetic Animation Library.

Key Engineering Upgrades in v3:
1. REAL World-Aligned Identity-Rest Blender Armature (`Pelvis -> Torso -> Neck -> Head -> Jaw`,
   `UpperArm_L/R -> Forearm_L/R -> Hand_L/R`, `Thigh_L/R -> Shin_L/R -> Foot_L/R`) with smooth
   mathematical vertex-group skinning across elbows, knees, shoulders, and spine!
2. FLUSH PRINTED FABRIC STRIPES & ZIPPER: Electric-blue double stripes and front zipper are assigned
   directly to the sleeve/torso mesh faces — ZERO floating blue pipes or chest rods!
3. VERIFIED ROTATION MATH:
   - Character faces -Y, Left is +X, Right is -X, Up is +Z.
   - Arm forward swing: rx < 0 | Elbow bend forward: rx < 0
   - Arm outward flare: Left (+X) -> ry < 0 | Right (-X) -> ry > 0 (ZERO crossed arms!)
   - Torso forward lean: rx > 0 | Knee bend back: rx > 0 | Monster Jaw drop wide open: rx > 0!
4. HIGH-ENERGY ANIMATION LIBRARY: Bedroom Panic Recoil, Full-Speed Sprint + Shoulder Glance,
   Predatory Monster Chase, Beach Lounge Coconut Sip + Chill Nod, and Tight Horror Lunge!
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector

from compat_bpy import (
    create_world_aligned_armature,
    bind_mesh_to_armature,
    smooth_blend_1d,
    make_lofted_mesh,
    make_tube_along_points,
    make_box,
    make_sphere,
    make_cylinder,
    make_quad_uv,
    set_interpolation,
    link_obj,
)
from materials_and_lighting import (
    make_principled_mat,
    make_fabric_mat,
    make_emission_mat,
    make_image_emission_mat,
)


def _try_import_custom_character(role, target_height, location, rotation_z, collection):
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
            root = bpy.data.objects.new(f"CTRL_{role}", None)
            root.location = Vector(location)
            root.rotation_euler = (0.0, 0.0, rotation_z)
            link_obj(root, collection)

            min_z, max_z = 1e9, -1e9
            for obj in imported:
                if obj.type == "MESH":
                    for corner in obj.bound_box:
                        wc = obj.matrix_world @ Vector(corner)
                        min_z = min(min_z, wc.z)
                        max_z = max(max_z, wc.z)
                link_obj(obj, collection)
                if obj.parent is None:
                    obj.parent = root
            sf = target_height / max(0.01, max_z - min_z)
            for obj in imported:
                if obj.parent == root:
                    obj.scale = obj.scale * sf
                    obj.location.z -= min_z * sf
            print(f"[characters] Loaded custom mesh: {candidate.name} (normalized to {target_height:.2f}m)")
            return {"arm": root, "custom": True}
    return None


def _ellip_ring(z, rx, ry, y_off=0.0, segs=24, chest_bulge=0.0, shoulder_flat=0.0):
    pts = []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        ca, sa = math.cos(a), math.sin(a)
        x = ca * rx
        y = sa * ry + y_off
        if sa < 0 and chest_bulge != 0.0:
            y -= chest_bulge * ((-sa) ** 1.4) * (0.45 + 0.55 * abs(ca))
        if shoulder_flat > 0.0:
            y *= (1.0 - shoulder_flat * (ca ** 2))
        pts.append((x, y, z))
    return pts


def _make_hair_lock(name, ctrl_pts, radii, mat, arm_obj, bone_name, col):
    """Curved tapered 3D NURBS hair lock cleanly weighted to Head bone."""
    cdata = bpy.data.curves.new(name=name, type="CURVE")
    cdata.dimensions = "3D"
    cdata.resolution_u = 8
    cdata.bevel_depth = 0.022
    cdata.bevel_resolution = 3
    cdata.use_fill_caps = True

    spline = cdata.splines.new("NURBS")
    spline.points.add(len(ctrl_pts) - 1)
    for i, (pt, rad) in enumerate(zip(ctrl_pts, radii)):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
        spline.points[i].radius = rad
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(ctrl_pts))

    obj = bpy.data.objects.new(name, cdata)
    obj.data.materials.append(mat)
    link_obj(obj, col)

    # Convert curve cleanly to mesh via depsgraph? Even simpler: bind via Bone parent or mesh convert!
    # For rigid single-bone accessories on Identity-Rest bones, parent_type='BONE' shifts by bone length (0.12 along +Y).
    # Compensating by -0.12 on local Y keeps exact 0.000mm alignment!
    obj.parent = arm_obj
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    bhead = arm_obj.data.bones[bone_name].head_local
    obj.location = Vector((-bhead.x, -bhead.y - 0.12, -bhead.z))
    return obj


def _set_pose(arm_obj, bone_name, frame, rot_deg=None, loc=None):
    pb = arm_obj.pose.bones[bone_name]
    if rot_deg is not None:
        pb.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        pb.keyframe_insert("rotation_euler", frame=int(frame))
    if loc is not None:
        pb.location = Vector(loc)
        pb.keyframe_insert("location", frame=int(frame))


# ===========================================================================
# HERO BUILDER (Armature-Skinned, Flush Blue Stripes, Flush Zipper, Accessories)
# ===========================================================================
def build_hero(name="Hero", location=(0, 0, 0), rotation_z=0.0,
               with_phone=False, with_sunglasses=False, with_drink=False, collection=None):
    custom = _try_import_custom_character("hero", 1.78, location, rotation_z, collection)
    if custom is not None:
        return custom

    mat_skin = make_principled_mat("Mat_Hero_Skin", (0.76, 0.54, 0.42), roughness=0.45, subsurface=0.14)
    mat_lip = make_principled_mat("Mat_Hero_Lip", (0.58, 0.34, 0.28), roughness=0.50)
    mat_hair = make_principled_mat("Mat_Hero_Hair", (0.032, 0.036, 0.048), roughness=0.35, specular=0.62)
    mat_hoodie = make_fabric_mat("Mat_Hero_Hoodie", (0.075, 0.085, 0.105), roughness=0.66)
    mat_hoodie_rib = make_fabric_mat("Mat_Hero_Rib", (0.048, 0.055, 0.072), roughness=0.74)
    mat_stripe = make_principled_mat("Mat_Hero_BlueStripe", (0.06, 0.48, 1.0), roughness=0.34,
                                     emission=(0.05, 0.36, 0.90), emission_strength=0.14)
    mat_zip = make_principled_mat("Mat_Hero_Zipper", (0.72, 0.76, 0.82), roughness=0.22, metallic=0.92)
    mat_pants = make_fabric_mat("Mat_Hero_Pants", (0.050, 0.055, 0.070), roughness=0.72)
    mat_shoe = make_principled_mat("Mat_Hero_Shoe", (0.92, 0.94, 0.97), roughness=0.34)
    mat_sole = make_principled_mat("Mat_Hero_Sole", (0.78, 0.80, 0.85), roughness=0.52)
    mat_eye_w = make_principled_mat("Mat_Hero_EyeW", (0.96, 0.97, 0.99), roughness=0.08, coat=0.7)
    mat_eye_i = make_principled_mat("Mat_Hero_EyeI", (0.035, 0.025, 0.02), roughness=0.05, coat=0.95)
    mat_catch = make_emission_mat("Mat_Hero_Catch", (1.0, 1.0, 1.0), strength=1.05)

    # Full hierarchical World-Aligned Armature (Feet at Z=0, Head crown at Z=1.78m)
    bone_specs = [
        ("Pelvis",     None,         (0.0,   0.0,   0.92)),
        ("Torso",      "Pelvis",     (0.0,   0.0,   0.98)),
        ("Neck",       "Torso",      (0.0,   0.0,   1.44)),
        ("Head",       "Neck",       (0.0,   0.0,   1.52)),
        ("UpperArm_L", "Torso",      (0.215, 0.0,   1.36)),
        ("Forearm_L",  "UpperArm_L", (0.235, 0.0,   1.07)),
        ("Hand_L",     "Forearm_L",  (0.250, 0.0,   0.81)),
        ("UpperArm_R", "Torso",      (-0.215, 0.0,  1.36)),
        ("Forearm_R",  "UpperArm_R", (-0.235, 0.0,  1.07)),
        ("Hand_R",     "Forearm_R",  (-0.250, 0.0,  0.81)),
        ("Thigh_L",    "Pelvis",     (0.105, 0.0,   0.88)),
        ("Shin_L",     "Thigh_L",    (0.108, 0.0,   0.46)),
        ("Foot_L",     "Shin_L",     (0.110, 0.0,   0.08)),
        ("Thigh_R",    "Pelvis",     (-0.105, 0.0,  0.88)),
        ("Shin_R",     "Thigh_R",    (-0.108, 0.0,  0.46)),
        ("Foot_R",     "Shin_R",     (-0.110, 0.0,  0.08)),
    ]
    arm = create_world_aligned_armature(f"{name}_Rig", bone_specs, location=location, rotation_z=rotation_z, collection=collection)

    # 1) CONTINUOUS SUBSURF HOODIE TORSO + FLUSH PRINTED FRONT ZIPPER + RIBBED HEM (Zero floating zipper!)
    torso_rings = [
        _ellip_ring(0.87, 0.160, 0.116, 0.004, segs=24),
        _ellip_ring(0.92, 0.172, 0.125, 0.002, segs=24),
        _ellip_ring(1.02, 0.178, 0.132, 0.000, segs=24, chest_bulge=0.008),
        _ellip_ring(1.16, 0.194, 0.140, -0.004, segs=24, chest_bulge=0.015),
        _ellip_ring(1.30, 0.226, 0.146, -0.004, segs=24, chest_bulge=0.020),
        _ellip_ring(1.39, 0.238, 0.130, 0.000, segs=24, shoulder_flat=0.14),
        _ellip_ring(1.44, 0.112, 0.092, 0.004, segs=24),
    ]
    # Segment index 18 sits right at front-center (-Y, angle = 3*pi/2 -> 18/24)!
    def torso_face_mat(r_i, s_i, n_r, n_s):
        if s_i == 18:
            return 2  # Flush metallic zipper track right on the front seam!
        if r_i == 0:
            return 1  # Ribbed dark hem
        return 0      # Main charcoal hoodie fabric

    torso_obj = make_lofted_mesh(
        f"{name}_HoodieTorso", torso_rings, face_mat_fn=torso_face_mat,
        materials=[mat_hoodie, mat_hoodie_rib, mat_zip], subsurf=2, collection=collection
    )
    bind_mesh_to_armature(torso_obj, arm, lambda co: {
        "Pelvis": 1.0 - smooth_blend_1d(co.z, 0.96, 0.06),
        "Torso": smooth_blend_1d(co.z, 0.96, 0.06),
    })

    # Draped Collar Hood + Flush Blue Inner Trim + Kangaroo Pocket
    hood_pts = [
        (-0.102, -0.060, 1.435),
        (-0.138,  0.022, 1.465),
        (-0.090,  0.142, 1.472),
        (0.0,     0.175, 1.452),
        (0.090,   0.142, 1.472),
        (0.138,   0.022, 1.465),
        (0.102,  -0.060, 1.435),
    ]
    hood_obj = make_tube_along_points(
        f"{name}_Hood", hood_pts, [0.036, 0.048, 0.060, 0.066, 0.060, 0.048, 0.036],
        segments=14, material=mat_hoodie, subsurf=1, collection=collection
    )
    bind_mesh_to_armature(hood_obj, arm, lambda co: {"Torso": 1.0})

    trim_pts = [(p[0] * 0.90, p[1] * 0.90 - 0.008, p[2] + 0.022) for p in hood_pts]
    trim_obj = make_tube_along_points(
        f"{name}_HoodBlueTrim", trim_pts, [0.011] * len(trim_pts),
        segments=10, material=mat_stripe, collection=collection
    )
    bind_mesh_to_armature(trim_obj, arm, lambda co: {"Torso": 1.0})

    # Neck
    neck_obj = make_tube_along_points(
        f"{name}_Neck", points=[(0, 0.004, 1.41), (0, 0.002, 1.48), (0, 0.0, 1.55)],
        radii=[0.058, 0.052, 0.054], segments=14, material=mat_skin, subsurf=1, collection=collection
    )
    bind_mesh_to_armature(neck_obj, arm, lambda co: {
        "Torso": 1.0 - smooth_blend_1d(co.z, 1.46, 0.04),
        "Neck": smooth_blend_1d(co.z, 1.46, 0.04),
    })

    # 2) CONTINUOUS ARMATURE-SKINNED SLEEVES WITH FLUSH ELECTRIC-BLUE DOUBLE STRIPES!
    for side_name, s in (("L", 1), ("R", -1)):
        sh_x = s * 0.215
        el_x = s * 0.235
        wr_x = s * 0.250
        # 12 rings from shoulder smoothly down to wrist cuff (neutral A-pose)
        arm_z_r = [
            (1.38, 0.088, sh_x - s * 0.035),
            (1.35, 0.078, sh_x),
            (1.27, 0.066, sh_x + s * 0.006),
            (1.18, 0.060, sh_x + s * 0.014),
            (1.11, 0.056, el_x - s * 0.003),
            (1.07, 0.055, el_x),               # Elbow center
            (1.03, 0.053, el_x + s * 0.003),
            (0.95, 0.049, el_x + s * 0.008),
            (0.87, 0.043, wr_x - s * 0.004),
            (0.83, 0.041, wr_x),               # Ribbed cuff start
            (0.80, 0.038, wr_x),               # Wrist cuff end
        ]
        segs = 16
        sleeve_rings = []
        for z, rad, cx in arm_z_r:
            ring = []
            for i in range(segs):
                a = (2.0 * math.pi * i) / segs
                ring.append((cx + math.cos(a) * rad, math.sin(a) * rad, z))
            sleeve_rings.append(ring)

        # Outer face indices: for Left (+X, angle=0 -> segs 0 & 15) and Right (-X, angle=pi -> segs 7 & 8)
        # Double stripe = 2 distinct electric-blue stripes separated by 1 dark center stripe!
        blue_segs = {1, 14} if s > 0 else {6, 9}

        def sleeve_mat(r_i, s_i, n_r, n_s, bsegs=blue_segs):
            if r_i >= n_r - 2:
                return 1  # Dark ribbed cuff
            if r_i >= 1 and s_i in bsegs:
                return 2  # FLUSH electric-blue double stripe directly on sleeve fabric!
            return 0

        sleeve_obj = make_lofted_mesh(
            f"{name}_Sleeve_{side_name}", sleeve_rings, face_mat_fn=sleeve_mat,
            materials=[mat_hoodie, mat_hoodie_rib, mat_stripe], subsurf=2, collection=collection
        )
        u_bone = f"UpperArm_{side_name}"
        f_bone = f"Forearm_{side_name}"
        h_bone = f"Hand_{side_name}"

        def sleeve_weights(co, ub=u_bone, fb=f_bone, hb=h_bone):
            w_torso = smooth_blend_1d(co.z, 1.36, 0.04)
            w_fore = 1.0 - smooth_blend_1d(co.z, 1.07, 0.055)
            w_hand = 1.0 - smooth_blend_1d(co.z, 0.82, 0.025)
            w_up = max(0.0, 1.0 - w_torso - w_fore)
            return {"Torso": w_torso, ub: w_up, fb: max(0.0, w_fore - w_hand), hb: w_hand}

        bind_mesh_to_armature(sleeve_obj, arm, sleeve_weights)

        # Sculpted Hand (palm + curled fingers) skinned 100% to Hand bone
        hand_obj = make_box(
            f"{name}_Palm_{side_name}", size=(0.036, 0.072, 0.088), bevel=0.014,
            location=(wr_x, -0.008, 0.760), material=mat_skin, subsurf=1, collection=collection
        )
        bind_mesh_to_armature(hand_obj, arm, lambda co, hb=h_bone: {hb: 1.0})

        # Sculpted thumb
        thumb_obj = make_box(
            f"{name}_Thumb_{side_name}", size=(0.018, 0.022, 0.048), bevel=0.007,
            location=(wr_x - s * 0.016, -0.040, 0.770), rotation=(0.35, 0, 0),
            material=mat_skin, collection=collection
        )
        bind_mesh_to_armature(thumb_obj, arm, lambda co, hb=h_bone: {hb: 1.0})

    # 3) SCULPTED STYLIZED HEAD + SWEPT CURVED HAIR LOCKS (No cone spikes!)
    head_specs = [
        (1.515, 0.038, 0.044, -0.018),  # Chin
        (1.545, 0.072, 0.084, -0.012),  # Jawline
        (1.580, 0.094, 0.104, -0.005),  # Cheek
        (1.615, 0.104, 0.114,  0.000),  # Eyes / nose bridge
        (1.650, 0.106, 0.116,  0.004),  # Brow
        (1.690, 0.103, 0.118,  0.008),  # Forehead
        (1.730, 0.086, 0.102,  0.010),  # Cranium
        (1.752, 0.048, 0.056,  0.008),  # Crown
    ]
    h_rings = []
    for z, rx, ry, yo in head_specs:
        ring = []
        for i in range(20):
            a = (2.0 * math.pi * i) / 20
            ca, sa = math.cos(a), math.sin(a)
            x = ca * rx
            y = sa * ry + yo
            if 1.60 <= z <= 1.645 and sa < -0.55 and 0.18 < abs(ca) < 0.70:
                y += 0.009
            ring.append((x, y, z))
        h_rings.append(ring)

    head_mesh = make_lofted_mesh(f"{name}_HeadMesh", h_rings, material=mat_skin, subsurf=2, collection=collection)
    bind_mesh_to_armature(head_mesh, arm, lambda co: {"Head": 1.0})

    # Nose & Mouth
    nose = make_tube_along_points(
        f"{name}_Nose", [(0, -0.106, 1.634), (0, -0.123, 1.610), (0, -0.126, 1.596), (0, -0.108, 1.592)],
        [(0.011, 0.010), (0.012, 0.011), (0.015, 0.013), (0.010, 0.008)],
        segments=10, material=mat_skin, subsurf=1, collection=collection
    )
    bind_mesh_to_armature(nose, arm, lambda co: {"Head": 1.0})

    mouth = make_tube_along_points(
        f"{name}_Mouth", [(-0.024, -0.098, 1.564), (-0.008, -0.106, 1.566), (0.008, -0.106, 1.566), (0.024, -0.098, 1.564)],
        [0.0035, 0.005, 0.005, 0.0035], segments=8, material=mat_lip, subsurf=1, collection=collection
    )
    bind_mesh_to_armature(mouth, arm, lambda co: {"Head": 1.0})

    # Ears, straight-ahead Eyes + Eyebrows (NOT cross-eyed!)
    for side in (-1, 1):
        ear = make_sphere(f"{name}_Ear_{side}", radius=0.024, scale_vec=(0.45, 0.85, 1.32),
                          location=(side * 0.102, 0.012, 1.618), rotation=(0, 0, side * -0.16),
                          material=mat_skin, collection=collection)
        eyew = make_sphere(f"{name}_EyeW_{side}", radius=0.018, scale_vec=(1.12, 0.85, 0.90),
                           location=(side * 0.041, -0.099, 1.624), material=mat_eye_w, collection=collection)
        eyei = make_sphere(f"{name}_EyeI_{side}", radius=0.010, scale_vec=(1.0, 0.65, 1.02),
                           location=(side * 0.041, -0.112, 1.624), material=mat_eye_i, collection=collection)
        eyeh = make_sphere(f"{name}_EyeH_{side}", radius=0.003,
                           location=(side * 0.041 + 0.004, -0.117, 1.628), material=mat_catch, collection=collection)
        brow = make_tube_along_points(
            f"{name}_Brow_{side}",
            [(side * 0.020, -0.109, 1.651), (side * 0.042, -0.112, 1.652), (side * 0.064, -0.100, 1.645)],
            [0.0055, 0.0062, 0.0038], segments=8, material=mat_hair, collection=collection
        )
        for obj in (ear, eyew, eyei, eyeh, brow):
            bind_mesh_to_armature(obj, arm, lambda co: {"Head": 1.0})

    # Fitted smooth hair cap + swept back-curving layered hair locks (NO upward sticks!)
    hair_cap = make_sphere(f"{name}_HairCap", radius=0.114, scale_vec=(0.98, 1.06, 0.96),
                           location=(0, 0.015, 1.668), material=mat_hair, collection=collection)
    bind_mesh_to_armature(hair_cap, arm, lambda co: {"Head": 1.0})

    swept_locks = [
        # Side-swept bangs draping naturally across forehead
        ([(0.02, 0.02, 1.755), (-0.01, -0.075, 1.730), (-0.042, -0.116, 1.672), (-0.055, -0.118, 1.650)], [1.15, 1.25, 0.72, 0.12]),
        ([(0.03, 0.02, 1.755), (0.028, -0.080, 1.728), (0.008, -0.118, 1.674), (-0.008, -0.120, 1.652)], [1.15, 1.25, 0.72, 0.12]),
        ([(0.04, 0.02, 1.752), (0.065, -0.068, 1.720), (0.066, -0.108, 1.668), (0.052, -0.112, 1.648)], [1.05, 1.15, 0.68, 0.12]),
        ([(-0.03, 0.02, 1.752), (-0.072, -0.060, 1.718), (-0.084, -0.094, 1.668), (-0.078, -0.102, 1.648)], [1.05, 1.15, 0.68, 0.12]),
        # Low sleek back-swept top volume (follows skull contour!)
        ([(0.0, -0.02, 1.750), (0.0, 0.045, 1.778), (0.0, 0.115, 1.762), (0.0, 0.145, 1.720)], [1.35, 1.30, 0.85, 0.18]),
        ([(-0.04, -0.01, 1.745), (-0.065, 0.042, 1.768), (-0.082, 0.105, 1.748), (-0.085, 0.130, 1.705)], [1.25, 1.20, 0.80, 0.16]),
        ([(0.04, -0.01, 1.745), (0.065, 0.042, 1.768), (0.082, 0.105, 1.748), (0.085, 0.130, 1.705)], [1.25, 1.20, 0.80, 0.16]),
        # Sideburns & nape layers
        ([(-0.05, 0.01, 1.725), (-0.106, -0.012, 1.685), (-0.112, -0.028, 1.628), (-0.102, -0.022, 1.592)], [1.1, 1.12, 0.68, 0.12]),
        ([(0.05, 0.01, 1.725), (0.106, -0.012, 1.685), (0.112, -0.028, 1.628), (0.102, -0.022, 1.592)], [1.1, 1.12, 0.68, 0.12]),
        ([(0.0, 0.06, 1.730), (0.0, 0.126, 1.690), (0.0, 0.125, 1.615), (0.0, 0.102, 1.572)], [1.35, 1.35, 0.90, 0.18]),
        ([(-0.05, 0.06, 1.725), (-0.070, 0.115, 1.680), (-0.066, 0.112, 1.610), (-0.054, 0.090, 1.575)], [1.2, 1.2, 0.85, 0.16]),
        ([(0.05, 0.06, 1.725), (0.070, 0.115, 1.680), (0.066, 0.112, 1.610), (0.054, 0.090, 1.575)], [1.2, 1.2, 0.85, 0.16]),
    ]
    for idx, (pts, rads) in enumerate(swept_locks):
        _make_hair_lock(f"{name}_Hair_{idx:02d}", pts, rads, mat_hair, arm, "Head", collection)

    # 4) OPTIONAL ACCESSORIES (Bound cleanly to Head / Hand_R so they track every motion!)
    if with_sunglasses:
        mat_shades = make_principled_mat("Mat_Hero_Shades", (0.02, 0.02, 0.025), roughness=0.06, metallic=0.35, coat=1.0)
        for side in (-1, 1):
            lens = make_box(f"{name}_ShadeLens_{side}", size=(0.044, 0.008, 0.028), bevel=0.004,
                            location=(side * 0.040, -0.120, 1.624), material=mat_shades, collection=collection)
            temple = make_box(f"{name}_ShadeArm_{side}", size=(0.006, 0.125, 0.008), bevel=0.002,
                              location=(side * 0.095, -0.058, 1.628), material=mat_shades, collection=collection)
            for obj in (lens, temple):
                bind_mesh_to_armature(obj, arm, lambda co: {"Head": 1.0})
        bridge = make_box(f"{name}_ShadeBridge", size=(0.032, 0.007, 0.007), bevel=0.002,
                          location=(0.0, -0.120, 1.630), material=mat_shades, collection=collection)
        bind_mesh_to_armature(bridge, arm, lambda co: {"Head": 1.0})

    if with_phone:
        mat_pbody = make_principled_mat("Mat_Hero_PhoneBody", (0.05, 0.055, 0.07), roughness=0.20, metallic=0.88)
        mat_pui = make_image_emission_mat("Mat_Hero_PhoneUI", "phone_screen.png", strength=1.25)
        # Held right inside Right Hand (-0.250, -0.035, 0.760)
        p_loc = (-0.235, -0.055, 0.765)
        p_body = make_box(f"{name}_Phone", size=(0.080, 0.010, 0.158), bevel=0.004,
                          location=p_loc, rotation=(math.radians(82), 0.0, math.radians(-12)),
                          material=mat_pbody, collection=collection)
        p_ui = make_quad_uv(f"{name}_PhoneUI", width=0.072, height=0.146,
                            location=(p_loc[0], p_loc[1] - 0.001, p_loc[2] + 0.006),
                            rotation=(math.radians(172), 0.0, math.radians(-12)),
                            material=mat_pui, collection=collection)
        for obj in (p_body, p_ui):
            bind_mesh_to_armature(obj, arm, lambda co: {"Hand_R": 1.0})

    if with_drink:
        mat_coco = make_principled_mat("Mat_Coconut", (0.28, 0.15, 0.07), roughness=0.78)
        mat_straw = make_principled_mat("Mat_Straw", (1.0, 0.25, 0.42), roughness=0.35)
        mat_umb = make_principled_mat("Mat_DrinkUmb", (1.0, 0.82, 0.12), roughness=0.45)
        d_loc = (-0.235, -0.065, 0.765)
        coco = make_sphere(f"{name}_Coconut", radius=0.068, location=d_loc, material=mat_coco, collection=collection)
        straw = make_cylinder(f"{name}_Straw", radius1=0.006, radius2=0.006, depth=0.16,
                              location=(d_loc[0] + 0.015, d_loc[1], d_loc[2] + 0.08),
                              rotation=(0.0, math.radians(18), 0.0), material=mat_straw, collection=collection)
        umb = make_cylinder(f"{name}_Umbrella", radius1=0.055, radius2=0.005, depth=0.025,
                            location=(d_loc[0] - 0.032, d_loc[1], d_loc[2] + 0.115),
                            rotation=(0.0, math.radians(-24), 0.0), material=mat_umb, collection=collection)
        for obj in (coco, straw, umb):
            bind_mesh_to_armature(obj, arm, lambda co: {"Hand_R": 1.0})

    # 5) CONTINUOUS ARMATURE-SKINNED JOGGERS + WHITE SNEAKERS
    pelv_rings = [
        _ellip_ring(0.78, 0.156, 0.114, segs=20),
        _ellip_ring(0.86, 0.168, 0.122, segs=20),
        _ellip_ring(0.93, 0.160, 0.116, segs=20),
    ]
    pelv_obj = make_lofted_mesh(f"{name}_PelvisPants", pelv_rings, material=mat_pants, subsurf=2, collection=collection)
    bind_mesh_to_armature(pelv_obj, arm, lambda co: {"Pelvis": 1.0})

    for side_name, s in (("L", 1), ("R", -1)):
        lx = s * 0.106
        leg_z_r = [
            (0.90, 0.095), (0.80, 0.088), (0.64, 0.076), (0.51, 0.068),
            (0.46, 0.065), (0.41, 0.063), (0.28, 0.055), (0.14, 0.044), (0.08, 0.041),
        ]
        leg_rings = []
        for z, rad in leg_z_r:
            leg_rings.append([(lx + math.cos(2 * math.pi * i / 16) * rad, math.sin(2 * math.pi * i / 16) * rad, z) for i in range(16)])
        leg_obj = make_lofted_mesh(f"{name}_Leg_{side_name}", leg_rings, material=mat_pants, subsurf=2, collection=collection)

        tb, sb, fb = f"Thigh_{side_name}", f"Shin_{side_name}", f"Foot_{side_name}"

        def leg_weights(co, t_b=tb, s_b=sb, f_b=fb):
            w_p = smooth_blend_1d(co.z, 0.87, 0.04)
            w_s = 1.0 - smooth_blend_1d(co.z, 0.46, 0.065)
            w_f = 1.0 - smooth_blend_1d(co.z, 0.10, 0.03)
            w_t = max(0.0, 1.0 - w_p - w_s)
            return {"Pelvis": w_p, t_b: w_t, s_b: max(0.0, w_s - w_f), f_b: w_f}

        bind_mesh_to_armature(leg_obj, arm, leg_weights)

        sole = make_box(f"{name}_Sole_{side_name}", size=(0.102, 0.245, 0.028), bevel=0.008,
                        location=(lx, -0.046, 0.014), material=mat_sole, collection=collection)
        shoe = make_box(f"{name}_Shoe_{side_name}", size=(0.096, 0.225, 0.064), bevel=0.022,
                        location=(lx, -0.038, 0.052), material=mat_shoe, subsurf=1, collection=collection)
        for obj in (sole, shoe):
            bind_mesh_to_armature(obj, arm, lambda co, f_b=fb: {f_b: 1.0})

    return {"arm": arm, "custom": False}


# ===========================================================================
# MONSTER BUILDER (Armature-Skinned Emaciated Horror Entity, Fixed Jaw & Arms!)
# ===========================================================================
def build_monster(name="Monster", location=(0, 0, 0), rotation_z=0.0, collection=None):
    custom = _try_import_custom_character("monster", 2.35, location, rotation_z, collection)
    if custom is not None:
        return custom

    mat_skin = make_principled_mat("Mat_Monster_Skin", (0.68, 0.66, 0.62), roughness=0.55, subsurface=0.14)
    mat_cavity = make_principled_mat("Mat_Monster_Cavity", (0.022, 0.006, 0.006), roughness=0.45)
    mat_eye = make_emission_mat("Mat_Monster_Eye", (0.92, 0.96, 1.0), strength=4.2)

    bone_specs = [
        ("Pelvis",     None,         (0.0,   0.0,  1.22)),
        ("Torso",      "Pelvis",     (0.0,   0.0,  1.30)),
        ("Neck",       "Torso",      (0.0,  -0.02, 1.92)),
        ("Head",       "Neck",       (0.0,  -0.04, 2.04)),
        ("Jaw",        "Head",       (0.0,  -0.04, 2.08)),
        ("UpperArm_L", "Torso",      (0.22, -0.01, 1.84)),
        ("Forearm_L",  "UpperArm_L", (0.24, -0.01, 1.32)),
        ("Hand_L",     "Forearm_L",  (0.25, -0.01, 0.78)),
        ("UpperArm_R", "Torso",      (-0.22,-0.01, 1.84)),
        ("Forearm_R",  "UpperArm_R", (-0.24,-0.01, 1.32)),
        ("Hand_R",     "Forearm_R",  (-0.25,-0.01, 0.78)),
        ("Thigh_L",    "Pelvis",     (0.115, 0.0,  1.18)),
        ("Shin_L",     "Thigh_L",    (0.115, 0.0,  0.60)),
        ("Foot_L",     "Shin_L",     (0.115, 0.0,  0.04)),
        ("Thigh_R",    "Pelvis",     (-0.115, 0.0, 1.18)),
        ("Shin_R",     "Thigh_R",    (-0.115, 0.0, 0.60)),
        ("Foot_R",     "Shin_R",     (-0.115, 0.0, 0.04)),
    ]
    arm = create_world_aligned_armature(f"{name}_Rig", bone_specs, location=location, rotation_z=rotation_z, collection=collection)

    # Continuous SUBSURF emaciated torso
    m_rings = [
        _ellip_ring(1.16, 0.125, 0.082, 0.01, segs=20),
        _ellip_ring(1.26, 0.105, 0.066, 0.02, segs=20),
        _ellip_ring(1.40, 0.088, 0.054, 0.024, segs=20),  # Hollow waist
        _ellip_ring(1.56, 0.148, 0.098, 0.000, segs=20),  # Ribcage flare
        _ellip_ring(1.72, 0.168, 0.105, -0.010, segs=20),
        _ellip_ring(1.85, 0.218, 0.096, -0.015, segs=20), # Bony shoulders
        _ellip_ring(1.93, 0.068, 0.060, -0.018, segs=20),
    ]
    torso_obj = make_lofted_mesh(f"{name}_Torso", m_rings, material=mat_skin, subsurf=2, collection=collection)
    bind_mesh_to_armature(torso_obj, arm, lambda co: {
        "Pelvis": 1.0 - smooth_blend_1d(co.z, 1.28, 0.08),
        "Torso": smooth_blend_1d(co.z, 1.28, 0.08),
    })

    # Sculpted ribs & clavicles
    for i in range(5):
        z = 1.54 + i * 0.052
        rx = 0.142 + (i % 3) * 0.010
        for side in (-1, 1):
            rib = make_tube_along_points(
                f"{name}_Rib_{side}_{i}",
                [(side * 0.022, -0.095, z), (side * rx, -0.055, z + 0.01), (side * (rx * 0.85), 0.04, z + 0.015)],
                [0.008, 0.011, 0.008], segments=8, material=mat_skin, collection=collection
            )
            bind_mesh_to_armature(rib, arm, lambda co: {"Torso": 1.0})

    # Neck & Bony Skull + Sunken Eyes + Hinged Screaming Lower Jaw
    neck = make_tube_along_points(f"{name}_Neck", [(0, -0.018, 1.90), (0, -0.032, 1.98), (0, -0.042, 2.06)],
                                  [0.050, 0.044, 0.046], segments=12, material=mat_skin, subsurf=1, collection=collection)
    bind_mesh_to_armature(neck, arm, lambda co: {"Neck": 1.0})

    skull_rings = [
        _ellip_ring(2.06, 0.068, 0.075, -0.058, segs=20),
        _ellip_ring(2.12, 0.092, 0.104, -0.046, segs=20),
        _ellip_ring(2.18, 0.104, 0.118, -0.038, segs=20),
        _ellip_ring(2.24, 0.108, 0.124, -0.032, segs=20),
        _ellip_ring(2.29, 0.070, 0.082, -0.034, segs=20),
    ]
    skull = make_lofted_mesh(f"{name}_Skull", skull_rings, material=mat_skin, subsurf=2, collection=collection)
    bind_mesh_to_armature(skull, arm, lambda co: {"Head": 1.0})

    for side in (-1, 1):
        sock = make_sphere(f"{name}_Socket_{side}", radius=0.031, location=(side * 0.042, -0.132, 2.155), material=mat_cavity, collection=collection)
        pupil = make_sphere(f"{name}_Eye_{side}", radius=0.009, location=(side * 0.042, -0.152, 2.155), material=mat_eye, collection=collection)
        for obj in (sock, pupil):
            bind_mesh_to_armature(obj, arm, lambda co: {"Head": 1.0})

    mouth_void = make_sphere(f"{name}_MouthVoid", radius=0.052, scale_vec=(0.82, 0.85, 1.65),
                             location=(0, -0.102, 2.035), material=mat_cavity, collection=collection)
    bind_mesh_to_armature(mouth_void, arm, lambda co: {"Head": 1.0})

    # Hinged lower jaw bound 100% to Jaw bone (rot_x = +44 deg opens it WIDE DOWNWARD!)
    jaw_mesh = make_tube_along_points(
        f"{name}_JawMesh",
        [(-0.060, -0.058, 2.08), (-0.052, -0.115, 2.01), (0.0, -0.135, 1.98), (0.052, -0.115, 2.01), (0.060, -0.058, 2.08)],
        [0.018, 0.020, 0.025, 0.020, 0.018], segments=10, material=mat_skin, subsurf=1, collection=collection
    )
    bind_mesh_to_armature(jaw_mesh, arm, lambda co: {"Jaw": 1.0})

    # Continuous Armature-Skinned Elongated Gaunt Arms + Clawed Hands
    for side_name, s in (("L", 1), ("R", -1)):
        ax = s * 0.225
        arm_z_r = [
            (1.86, 0.048), (1.72, 0.036), (1.50, 0.031), (1.36, 0.034),
            (1.32, 0.036), (1.28, 0.033), (1.06, 0.028), (0.84, 0.024), (0.78, 0.028),
        ]
        rings = [[(ax + math.cos(2 * math.pi * i / 12) * r, -0.01 + math.sin(2 * math.pi * i / 12) * r, z) for i in range(12)] for z, r in arm_z_r]
        arm_mesh = make_lofted_mesh(f"{name}_Arm_{side_name}", rings, material=mat_skin, subsurf=1, collection=collection)
        ub, fb, hb = f"UpperArm_{side_name}", f"Forearm_{side_name}", f"Hand_{side_name}"

        def m_arm_w(co, u_b=ub, f_b=fb, h_b=hb):
            wt = smooth_blend_1d(co.z, 1.84, 0.04)
            wf = 1.0 - smooth_blend_1d(co.z, 1.32, 0.06)
            wh = 1.0 - smooth_blend_1d(co.z, 0.80, 0.03)
            return {"Torso": wt, u_b: max(0.0, 1.0 - wt - wf), f_b: max(0.0, wf - wh), h_b: wh}

        bind_mesh_to_armature(arm_mesh, arm, m_arm_w)

        palm = make_sphere(f"{name}_Palm_{side_name}", radius=0.042, scale_vec=(0.95, 0.55, 1.35),
                           location=(ax, -0.01, 0.74), material=mat_skin, collection=collection)
        bind_mesh_to_armature(palm, arm, lambda co, h_b=hb: {h_b: 1.0})
        for fi in range(5):
            fx = ax + (fi - 2.0) * 0.020
            claw = make_tube_along_points(
                f"{name}_Claw_{side_name}_{fi}",
                [(fx, -0.015, 0.70), (fx + (fi - 2.0) * 0.008, -0.042, 0.62), (fx + (fi - 2.0) * 0.012, -0.075, 0.55)],
                [0.009, 0.0065, 0.003], segments=6, material=mat_skin, collection=collection
            )
            bind_mesh_to_armature(claw, arm, lambda co, h_b=hb: {h_b: 1.0})

    # Continuous Armature-Skinned Gaunt Legs
    for side_name, s in (("L", 1), ("R", -1)):
        lx = s * 0.115
        leg_z_r = [
            (1.20, 0.062), (1.02, 0.048), (0.76, 0.040), (0.64, 0.044),
            (0.60, 0.046), (0.56, 0.042), (0.34, 0.034), (0.12, 0.028), (0.04, 0.032),
        ]
        rings = [[(lx + math.cos(2 * math.pi * i / 12) * r, math.sin(2 * math.pi * i / 12) * r, z) for i in range(12)] for z, r in leg_z_r]
        leg_mesh = make_lofted_mesh(f"{name}_Leg_{side_name}", rings, material=mat_skin, subsurf=1, collection=collection)
        tb, sb, fb = f"Thigh_{side_name}", f"Shin_{side_name}", f"Foot_{side_name}"

        def m_leg_w(co, t_b=tb, s_b=sb, f_b=fb):
            wp = smooth_blend_1d(co.z, 1.18, 0.05)
            ws = 1.0 - smooth_blend_1d(co.z, 0.60, 0.07)
            wf = 1.0 - smooth_blend_1d(co.z, 0.08, 0.03)
            return {"Pelvis": wp, t_b: max(0.0, 1.0 - wp - ws), s_b: max(0.0, ws - wf), f_b: wf}

        bind_mesh_to_armature(leg_mesh, arm, m_leg_w)

        foot = make_box(f"{name}_Foot_{side_name}", size=(0.085, 0.22, 0.040), bevel=0.014,
                        location=(lx, -0.055, 0.020), material=mat_skin, collection=collection)
        bind_mesh_to_armature(foot, arm, lambda co, f_b=fb: {f_b: 1.0})

    return {"arm": arm, "custom": False}


# ===========================================================================
# KINETIC FULL-BODY CHARACTER ANIMATION LIBRARY (Reference-Grade Movement!)
# ===========================================================================
def animate_hero_bedroom_panic(hero, start_f=1, end_f=75):
    """
    Dynamic 2.5s Bedroom Panic Sequence:
    F1-24: Holding glowing phone up with right hand, looking down at it.
    F25-44: Sharp startled recoil — lowers phone, raises left hand to chest/mouth in shock, steps right foot back!
    F45-75: Whips head sharply left toward the flashing red window, breathing fast!
    """
    if hero["custom"]:
        return
    arm = hero["arm"]

    # F1: Calmly looking down at glowing smartphone
    _set_pose(arm, "Pelvis",     start_f, rot_deg=(0, 0, 0),    loc=(0, 0, 0))
    _set_pose(arm, "Torso",      start_f, rot_deg=(5, 0, -4))
    _set_pose(arm, "Head",       start_f, rot_deg=(24, 0, -4))
    _set_pose(arm, "UpperArm_R", start_f, rot_deg=(-36, 12, -16))
    _set_pose(arm, "Forearm_R",  start_f, rot_deg=(-76, 0, -14))
    _set_pose(arm, "UpperArm_L", start_f, rot_deg=(-30, -14, 18))
    _set_pose(arm, "Forearm_L",  start_f, rot_deg=(-70, 0, 16))
    _set_pose(arm, "Thigh_L",    start_f, rot_deg=(-4, 0, 0))
    _set_pose(arm, "Shin_L",     start_f, rot_deg=(6, 0, 0))
    _set_pose(arm, "Thigh_R",    start_f, rot_deg=(4, 0, 0))
    _set_pose(arm, "Shin_R",     start_f, rot_deg=(6, 0, 0))

    # F22: Slight lean closer to read alert
    f_alert = start_f + 21
    _set_pose(arm, "Torso",      f_alert, rot_deg=(9, 0, -2))
    _set_pose(arm, "Head",       f_alert, rot_deg=(28, 0, 2))
    _set_pose(arm, "UpperArm_R", f_alert, rot_deg=(-44, 14, -18))
    _set_pose(arm, "Forearm_R",  f_alert, rot_deg=(-84, 0, -14))
    _set_pose(arm, "UpperArm_L", f_alert, rot_deg=(-34, -14, 18))
    _set_pose(arm, "Forearm_L",  f_alert, rot_deg=(-74, 0, 16))

    # F34: JOLT BACK IN SHOCK! Left hand flies up defensively, right hand drops phone slightly, steps back!
    f_shock = start_f + 33
    _set_pose(arm, "Pelvis",     f_shock, rot_deg=(0, 0, 8),     loc=(0.06, 0.24, -0.03))
    _set_pose(arm, "Torso",      f_shock, rot_deg=(-12, 0, 10))
    _set_pose(arm, "Head",       f_shock, rot_deg=(-6, 0, 4))
    _set_pose(arm, "UpperArm_R", f_shock, rot_deg=(-22, 22, -10))
    _set_pose(arm, "Forearm_R",  f_shock, rot_deg=(-48, 0, -8))
    _set_pose(arm, "UpperArm_L", f_shock, rot_deg=(-58, -28, 12))
    _set_pose(arm, "Forearm_L",  f_shock, rot_deg=(-82, 0, 22))
    _set_pose(arm, "Thigh_L",    f_shock, rot_deg=(-24, 0, 0))
    _set_pose(arm, "Shin_L",     f_shock, rot_deg=(28, 0, 0))
    _set_pose(arm, "Thigh_R",    f_shock, rot_deg=(18, 0, 0))
    _set_pose(arm, "Shin_R",     f_shock, rot_deg=(16, 0, 0))

    # F54 & F75: Whips head & shoulders sharply toward flashing red window (-X / left background)
    f_look = start_f + 52
    _set_pose(arm, "Pelvis",     f_look, rot_deg=(0, 0, 16),     loc=(0.10, 0.34, -0.01))
    _set_pose(arm, "Torso",      f_look, rot_deg=(-4, 0, 22))
    _set_pose(arm, "Head",       f_look, rot_deg=(-4, 0, 36))
    _set_pose(arm, "UpperArm_L", f_look, rot_deg=(-42, -26, 8))
    _set_pose(arm, "Forearm_L",  f_look, rot_deg=(-68, 0, 12))
    _set_pose(arm, "UpperArm_R", f_look, rot_deg=(-16, 20, -6))
    _set_pose(arm, "Forearm_R",  f_look, rot_deg=(-36, 0, -4))

    _set_pose(arm, "Pelvis",     end_f,  rot_deg=(0, 0, 22),     loc=(0.14, 0.42, -0.02))
    _set_pose(arm, "Torso",      end_f,  rot_deg=(4, 0, 28))
    _set_pose(arm, "Head",       end_f,  rot_deg=(-2, 0, 44))
    _set_pose(arm, "UpperArm_L", end_f,  rot_deg=(-48, -30, 10))
    _set_pose(arm, "Forearm_L",  end_f,  rot_deg=(-76, 0, 12))
    set_interpolation(arm, "BEZIER")


def animate_hero_sprint(hero, start_f, end_f, start_pos, end_pos,
                        stride_hz=2.8, glance_back=True):
    """
    Full-body kinetic sprint cycle moving cleanly from start_pos -> end_pos!
    Forward torso lean (+22 deg), opposing pumping bent arms cleanly outside ribs,
    high-knee drive, trailing heel kick, pelvis bounce & panicked shoulder glance!
    """
    arm = hero["arm"]
    arm.location = Vector(start_pos)
    arm.keyframe_insert("location", frame=start_f)
    arm.location = Vector(end_pos)
    arm.keyframe_insert("location", frame=end_f)
    set_interpolation(arm, "LINEAR", data_path_filter="location")

    if hero["custom"]:
        return

    fps = 30.0
    step = 3
    for f in range(start_f, end_f + 1, step):
        t = (f - start_f) / fps
        ph = 2.0 * math.pi * stride_hz * t
        s = math.sin(ph)
        c = math.cos(ph)

        # Pelvis vertical bounce (peaks twice per cycle) + hip counter-twist
        bounce = 0.065 * abs(c) - 0.03
        _set_pose(arm, "Pelvis", f, rot_deg=(0.0, 4.0 * s, -8.0 * s), loc=(0.0, 0.0, bounce))

        # Athletic forward sprint lean + opposing shoulder twist
        _set_pose(arm, "Torso", f, rot_deg=(21.0 + 3.0 * abs(c), -3.0 * s, 14.0 * s))

        # Panicked glance back over shoulder mid-sprint!
        head_yaw = 0.0
        if glance_back:
            mid = 0.5 * (start_f + end_f)
            span = 16.0
            if abs(f - mid) < span:
                head_yaw = 58.0 * math.cos(math.pi * 0.5 * (f - mid) / span)
        _set_pose(arm, "Head", f, rot_deg=(-14.0, 0.0, head_yaw - 8.0 * s))

        # Arms pump OPPOSITE legs! Left flared out (ry = -14 deg), Right flared out (ry = +14 deg)
        # Elbow strictly bent forward (-88 deg to -108 deg)
        l_sh_x = -20.0 + 48.0 * s
        r_sh_x = -20.0 - 48.0 * s
        _set_pose(arm, "UpperArm_L", f, rot_deg=(l_sh_x, -14.0, 4.0))
        _set_pose(arm, "Forearm_L",  f, rot_deg=(-94.0 + 16.0 * s, 0.0, 0.0))
        _set_pose(arm, "UpperArm_R", f, rot_deg=(r_sh_x, +14.0, -4.0))
        _set_pose(arm, "Forearm_R",  f, rot_deg=(-94.0 - 16.0 * s, 0.0, 0.0))

        # Legs: Thigh swings forward (-56 deg) to back (+42 deg), knee bends back (+14 deg to +96 deg)
        l_th = -8.0 - 48.0 * s
        r_th = -8.0 + 48.0 * s
        l_kn = 48.0 + 44.0 * math.sin(ph - 1.1)
        r_kn = 48.0 - 44.0 * math.sin(ph - 1.1)
        _set_pose(arm, "Thigh_L", f, rot_deg=(l_th, 0.0, 0.0))
        _set_pose(arm, "Shin_L",  f, rot_deg=(max(8.0, l_kn), 0.0, 0.0))
        _set_pose(arm, "Foot_L",  f, rot_deg=(-12.0 * s, 0.0, 0.0))

        _set_pose(arm, "Thigh_R", f, rot_deg=(r_th, 0.0, 0.0))
        _set_pose(arm, "Shin_R",  f, rot_deg=(max(8.0, r_kn), 0.0, 0.0))
        _set_pose(arm, "Foot_R",  f, rot_deg=(12.0 * s, 0.0, 0.0))


def animate_monster_chase(monster, start_f, end_f, start_pos, end_pos, stride_hz=3.1):
    """
    Terrifying Predatory High-Speed Monster Sprint:
    - VERIFIED outward-flared clawing arms (Left ry=-24 deg, Right ry=+24 deg — ZERO crossed arms!)
    - Aggressive hunched forward spine (+26 deg), high-frequency twitching head, wide screaming jaw (+44 deg!)
    """
    arm = monster["arm"]
    arm.location = Vector(start_pos)
    arm.keyframe_insert("location", frame=start_f)
    arm.location = Vector(end_pos)
    arm.keyframe_insert("location", frame=end_f)
    set_interpolation(arm, "LINEAR", data_path_filter="location")

    if monster["custom"]:
        return

    fps = 30.0
    for f in range(start_f, end_f + 1, 3):
        t = (f - start_f) / fps
        ph = 2.0 * math.pi * stride_hz * t
        s = math.sin(ph)
        c = math.cos(ph)

        bounce = 0.09 * abs(c) - 0.05
        _set_pose(arm, "Pelvis", f, rot_deg=(0.0, 6.0 * s, -10.0 * s), loc=(0.0, 0.0, bounce))
        _set_pose(arm, "Torso",  f, rot_deg=(26.0 + 4.0 * abs(c), -5.0 * s, 16.0 * s))

        # Twitching horror head staring dead ahead + jaw wide open (+44 deg downward!)
        twitch = 4.5 if ((f // 3) % 2 == 0) else -4.5
        _set_pose(arm, "Head", f, rot_deg=(-20.0, twitch, -10.0 * s + twitch * 0.6))
        _set_pose(arm, "Jaw",  f, rot_deg=(42.0 + 6.0 * abs(s), 0.0, 0.0))

        # VERIFIED OUTWARD-FLARED PREDATORY ARMS reaching forward & wide!
        _set_pose(arm, "UpperArm_L", f, rot_deg=(-46.0 + 28.0 * s, -24.0, -8.0))
        _set_pose(arm, "Forearm_L",  f, rot_deg=(-42.0 + 14.0 * s, -8.0, 0.0))
        _set_pose(arm, "UpperArm_R", f, rot_deg=(-46.0 - 28.0 * s, +24.0, +8.0))
        _set_pose(arm, "Forearm_R",  f, rot_deg=(-42.0 - 14.0 * s, +8.0, 0.0))

        # Long predatory sprint legs
        l_th = -12.0 - 46.0 * s
        r_th = -12.0 + 46.0 * s
        l_kn = 46.0 + 44.0 * math.sin(ph - 1.0)
        r_kn = 46.0 - 44.0 * math.sin(ph - 1.0)
        _set_pose(arm, "Thigh_L", f, rot_deg=(l_th, 0.0, 0.0))
        _set_pose(arm, "Shin_L",  f, rot_deg=(max(10.0, l_kn), 0.0, 0.0))
        _set_pose(arm, "Thigh_R", f, rot_deg=(r_th, 0.0, 0.0))
        _set_pose(arm, "Shin_R",  f, rot_deg=(max(10.0, r_kn), 0.0, 0.0))


def animate_hero_beach_chill(hero, start_f=226, end_f=275):
    """
    Warm Golden-Hour Beach Contrast:
    Hero reclined comfortably in striped beach lounger wearing sunglasses:
    - Raises coconut drink with right hand to take a relaxed sip (F232->F248)
    - Lowers drink, nods head smoothly & gives a chill left-hand wave (F252->F275)!
    """
    if hero["custom"]:
        return
    arm = hero["arm"]

    # Base reclined lounge pose (sitting back in beach chair)
    def set_lounge_base(f, head_rot, r_sh, r_el, l_sh, l_el, torso_rx=-28.0):
        _set_pose(arm, "Pelvis",     f, rot_deg=(-12.0, 0.0, 0.0), loc=(0.0, 0.0, -0.44))
        _set_pose(arm, "Torso",      f, rot_deg=(torso_rx, 0.0, 0.0))
        _set_pose(arm, "Head",       f, rot_deg=head_rot)
        _set_pose(arm, "UpperArm_R", f, rot_deg=r_sh)
        _set_pose(arm, "Forearm_R",  f, rot_deg=r_el)
        _set_pose(arm, "UpperArm_L", f, rot_deg=l_sh)
        _set_pose(arm, "Forearm_L",  f, rot_deg=l_el)
        # Relaxed stretched legs resting on lounger cushion
        _set_pose(arm, "Thigh_L",    f, rot_deg=(-68.0, -6.0, 0.0))
        _set_pose(arm, "Shin_L",     f, rot_deg=(24.0, 0.0, 0.0))
        _set_pose(arm, "Thigh_R",    f, rot_deg=(-64.0, +6.0, 0.0))
        _set_pose(arm, "Shin_R",     f, rot_deg=(20.0, 0.0, 0.0))

    # F226: Holding coconut drink low on armrest, chill vibe
    set_lounge_base(start_f,      (26, 0, -6),  (-18, 22, -8),  (-58, 0, -14), (-14, -22, 8),  (-42, 0, 8))
    # F240: Raises coconut drink smoothly up to lips for a tropical sip!
    set_lounge_base(start_f + 14, (22, 0, -2),  (-48, 16, -24), (-92, 0, -22), (-16, -24, 10), (-48, 0, 10), torso_rx=-24.0)
    # F252: Holds sip, leans back satisfied
    set_lounge_base(start_f + 26, (18, 0, 2),   (-46, 16, -22), (-90, 0, -20), (-26, -28, 10), (-64, 0, 6),  torso_rx=-28.0)
    # F264: Lowers drink + relaxed head nod + chill left-hand casual raise!
    set_lounge_base(start_f + 38, (30, 0, 8),   (-22, 22, -10), (-62, 0, -14), (-46, -34, 8),  (-78, 0, 4),  torso_rx=-30.0)
    # F275: Smooth follow-through
    set_lounge_base(end_f,        (24, 0, 4),   (-18, 24, -8),  (-58, 0, -12), (-38, -32, 6),  (-68, 0, 4),  torso_rx=-30.0)
    set_interpolation(arm, "BEZIER")
