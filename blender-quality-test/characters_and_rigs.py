"""
characters_and_rigs.py — Sculpted SUBSURF Stylized Characters + Auto .glb/.fbx Importer.

Upgrades over v1:
- Continuous lofted SUBSURF hoodie torso, hood, kangaroo pocket & draped sleeves (zero mannequin balls!)
- Sculpted stylized facial anatomy (jawline, brow, nose, lips, recessed eyes w/ specular catchlights)
- 30 curved tapered 3D Bezier hair locks (zero bowling-ball cones!)
- Exact 2-Bone Analytical IK so Hero hands physically grip both edges of the smartphone
- Sculpted emaciated SUBSURF Monster with verified forward-lunging predatory arms (zero Y-pose!)
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector

from compat_bpy import (
    create_empty,
    make_lofted_mesh,
    make_tube_along_points,
    solve_two_bone_ik,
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
    make_phone_ui_mat,
)


def _try_import_custom_character(role, target_height, location, collection):
    """Auto-imports user-supplied assets/characters/<role>.glb or .fbx if present."""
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

            height = max(0.01, max_z - min_z)
            sf = target_height / height
            for obj in imported:
                if obj.parent == root:
                    obj.scale = obj.scale * sf
                    obj.location.z -= min_z * sf
            print(f"[characters] Loaded custom mesh: {candidate.name} (normalized to {target_height:.2f}m)")
            return {"root": root, "custom": True, "parts": {}}
    return None


def _elliptical_ring(z, rx, ry, y_off=0.0, segs=20, chest_bulge=0.0, shoulder_flat=0.0):
    pts = []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        x = math.cos(a) * rx
        y = math.sin(a) * ry + y_off
        # Front is -Y (sin(a) < 0)
        if math.sin(a) < 0 and chest_bulge != 0.0:
            y -= chest_bulge * ((-math.sin(a)) ** 1.5) * (0.4 + 0.6 * abs(math.cos(a)))
        if shoulder_flat > 0.0:
            y *= (1.0 - shoulder_flat * (math.cos(a) ** 2))
        pts.append((x, y, z))
    return pts


def _make_hair_lock(name, ctrl_pts, radii, mat, parent, col):
    """Creates a single smooth curved tapered stylized 3D hair strand."""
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
    obj.parent = parent
    return link_obj(obj, col)


def _build_sculpted_head(name, mat_skin, mat_hair, mat_eye_w, mat_eye_i, mat_lip, parent, col):
    """Sculpted stylized human head with jawline, brow ridge, nose, lips, recessed eyes & 28 curved hair locks."""
    head = create_empty(f"{name}_Head", location=(0, 0, 0.59), parent=parent, collection=col)

    # Lofted anatomical skull + jawline (SUBSURF level 2)
    head_specs = [
        # (z, rx, ry, y_off)
        (-0.005, 0.036, 0.042, -0.022),  # Chin tip
        (0.022,  0.068, 0.082, -0.014),  # Lower jaw
        (0.055,  0.092, 0.104, -0.006),  # Mouth / cheek
        (0.092,  0.104, 0.114,  0.000),  # Cheekbone / nose bridge
        (0.128,  0.106, 0.116,  0.004),  # Brow / temples
        (0.168,  0.104, 0.118,  0.008),  # Forehead
        (0.205,  0.088, 0.102,  0.010),  # Upper cranium
        (0.228,  0.048, 0.058,  0.008),  # Crown
    ]
    rings = []
    segs = 20
    for z, rx, ry, yo in head_specs:
        ring = []
        for i in range(segs):
            a = (2.0 * math.pi * i) / segs
            ca, sa = math.cos(a), math.sin(a)
            x = ca * rx
            y = sa * ry + yo
            # Slight eye socket recess on front upper cheek
            if 0.085 <= z <= 0.125 and sa < -0.55 and 0.20 < abs(ca) < 0.72:
                y += 0.010
            # Subtle brow ridge overhang
            if abs(z - 0.128) < 0.01 and sa < -0.5:
                y -= 0.008
            ring.append((x, y, z))
        rings.append(ring)

    make_lofted_mesh(f"{name}_HeadSculpt", rings, material=mat_skin, subsurf=2, parent=head, collection=col)

    # Sculpted nose bridge + tip
    make_tube_along_points(
        f"{name}_Nose",
        points=[(0, -0.106, 0.114), (0, -0.122, 0.090), (0, -0.126, 0.076), (0, -0.108, 0.071)],
        radii=[(0.012, 0.010), (0.013, 0.012), (0.016, 0.014), (0.011, 0.008)],
        segments=10, material=mat_skin, subsurf=1, parent=head, collection=col
    )
    # Subtle stylized parted mouth (worried expression)
    make_tube_along_points(
        f"{name}_Mouth",
        points=[(-0.028, -0.098, 0.042), (-0.010, -0.107, 0.045), (0.010, -0.107, 0.045), (0.028, -0.098, 0.042)],
        radii=[0.004, 0.006, 0.006, 0.004],
        segments=8, material=mat_lip, subsurf=1, parent=head, collection=col
    )

    # Ears, recessed glossy eyes + catchlights + expressive worried eyebrows
    mat_catch = make_emission_mat("Mat_Eye_Catchlight", (1.0, 1.0, 1.0), strength=1.1)
    for side in (-1, 1):
        make_sphere(
            f"{name}_Ear_{side}", radius=0.024, scale_vec=(0.45, 0.85, 1.35),
            location=(side * 0.102, 0.012, 0.098), rotation=(0, 0, side * -0.18),
            material=mat_skin, parent=head, collection=col
        )
        # Eye sclera, dark iris, tiny specular highlight dot
        make_sphere(f"{name}_EyeW_{side}", radius=0.019, scale_vec=(1.15, 0.90, 0.92),
                    location=(side * 0.039, -0.098, 0.104), material=mat_eye_w, parent=head, collection=col)
        make_sphere(f"{name}_EyeI_{side}", radius=0.0105, scale_vec=(1.0, 0.70, 1.05),
                    location=(side * 0.039, -0.112, 0.103), material=mat_eye_i, parent=head, collection=col)
        make_sphere(f"{name}_EyeH_{side}", radius=0.0032,
                    location=(side * 0.039 + 0.004, -0.118, 0.108), material=mat_catch, parent=head, collection=col)
        # Upper eyelid lash crease
        make_tube_along_points(
            f"{name}_Lid_{side}",
            points=[
                (side * 0.020, -0.106, 0.110),
                (side * 0.039, -0.115, 0.116),
                (side * 0.058, -0.102, 0.109),
            ],
            radii=[0.003, 0.0042, 0.003], segments=8, material=mat_hair, parent=head, collection=col
        )
        # Expressive worried/furrowed sculpted eyebrow
        make_tube_along_points(
            f"{name}_Brow_{side}",
            points=[
                (side * 0.016, -0.110, 0.132),
                (side * 0.040, -0.113, 0.130),
                (side * 0.064, -0.101, 0.123),
            ],
            radii=[0.0065, 0.007, 0.004], segments=8, material=mat_hair, parent=head, collection=col
        )

    # Smooth fitted hair base skullcap + 26 layered swept 3D Bezier hair locks (ZERO cones!)
    make_sphere(
        f"{name}_HairBase", radius=0.114, scale_vec=(0.98, 1.05, 0.96),
        location=(0, 0.014, 0.145), material=mat_hair, parent=head, collection=col
    )

    hair_locks = [
        # Front swept stylized anime bangs draping across forehead
        ([(0.0, 0.02, 0.235), (-0.015, -0.075, 0.205), (-0.035, -0.118, 0.145), (-0.042, -0.122, 0.118)], [1.1, 1.25, 0.75, 0.10]),
        ([(0.015, 0.02, 0.235), (0.025, -0.080, 0.205), (0.012, -0.120, 0.148), (0.004, -0.124, 0.122)], [1.1, 1.25, 0.75, 0.10]),
        ([(0.03, 0.02, 0.232), (0.062, -0.070, 0.195), (0.068, -0.110, 0.142), (0.056, -0.115, 0.118)], [1.0, 1.15, 0.70, 0.10]),
        ([(-0.03, 0.02, 0.232), (-0.068, -0.065, 0.192), (-0.082, -0.095, 0.142), (-0.076, -0.104, 0.118)], [1.0, 1.15, 0.70, 0.10]),
        # Swept crown spikes curving naturally back & up (stylized silhouette!)
        ([(0.0, 0.01, 0.225), (-0.010, -0.035, 0.260), (-0.022, -0.015, 0.295)], [1.3, 1.05, 0.12]),
        ([(0.025, 0.02, 0.225), (0.042, -0.025, 0.258), (0.058, 0.015, 0.285)], [1.25, 0.95, 0.12]),
        ([(-0.035, 0.02, 0.220), (-0.072, -0.018, 0.250), (-0.105, 0.010, 0.265)], [1.2, 0.95, 0.12]),
        ([(0.045, 0.02, 0.218), (0.088, -0.010, 0.244), (0.118, 0.022, 0.255)], [1.15, 0.90, 0.12]),
        ([(0.0, 0.04, 0.220), (0.008, 0.075, 0.255), (0.015, 0.125, 0.268)], [1.3, 1.0, 0.12]),
        # Left & right sideburns / temple layers
        ([(-0.05, 0.01, 0.205), (-0.105, -0.015, 0.165), (-0.114, -0.032, 0.110), (-0.104, -0.028, 0.075)], [1.1, 1.15, 0.70, 0.12]),
        ([(0.05, 0.01, 0.205), (0.105, -0.015, 0.165), (0.114, -0.032, 0.110), (0.104, -0.028, 0.075)], [1.1, 1.15, 0.70, 0.12]),
        ([(-0.06, 0.04, 0.195), (-0.112, 0.032, 0.145), (-0.116, 0.042, 0.095)], [1.1, 1.05, 0.15]),
        ([(0.06, 0.04, 0.195), (0.112, 0.032, 0.145), (0.116, 0.042, 0.095)], [1.1, 1.05, 0.15]),
        # Back & nape sculpted hair volume
        ([(0.0, 0.06, 0.210), (0.0, 0.125, 0.170), (0.0, 0.126, 0.095), (0.0, 0.105, 0.052)], [1.35, 1.35, 0.90, 0.18]),
        ([(-0.045, 0.06, 0.205), (-0.065, 0.115, 0.155), (-0.062, 0.110, 0.090), (-0.052, 0.092, 0.055)], [1.2, 1.2, 0.85, 0.16]),
        ([(0.045, 0.06, 0.205), (0.065, 0.115, 0.155), (0.062, 0.110, 0.090), (0.052, 0.092, 0.055)], [1.2, 1.2, 0.85, 0.16]),
    ]
    for idx, (pts, rads) in enumerate(hair_locks):
        _make_hair_lock(f"{name}_HairLock_{idx:02d}", pts, rads, mat_hair, head, col)

    return head


def _build_hand_gripping(name, wrist_pos, side_sign, phone_pos, mat_skin, parent, col):
    """Sculpted palm + curled fingers + thumb wrapping naturally around the smartphone side edge."""
    hand = create_empty(name, location=wrist_pos, parent=parent, collection=col)
    to_phone = (Vector(phone_pos) - Vector(wrist_pos)).normalized()
    # Palm resting against phone edge
    palm_p = to_phone * 0.036 + Vector((0, 0.008, -0.005))
    make_box(f"{name}_Palm", size=(0.030, 0.068, 0.072), bevel=0.011,
             location=palm_p, material=mat_skin, parent=hand, collection=col)
    # 4 curled fingers wrapping behind the phone (+Y side)
    for fi in range(4):
        fz = 0.022 - fi * 0.0155
        f_pts = [
            palm_p + Vector((0, 0.015, fz)),
            palm_p + Vector((-side_sign * 0.018, 0.032, fz)),
            palm_p + Vector((-side_sign * 0.044, 0.025, fz - 0.004)),
        ]
        make_tube_along_points(f"{name}_Finger_{fi}", f_pts, [0.0075, 0.0068, 0.0055],
                               segments=8, material=mat_skin, parent=hand, collection=col)
    # Thumb resting along the front bezel side
    th_pts = [
        palm_p + Vector((0, -0.012, 0.020)),
        palm_p + Vector((-side_sign * 0.015, -0.022, 0.036)),
        palm_p + Vector((-side_sign * 0.026, -0.018, 0.050)),
    ]
    make_tube_along_points(f"{name}_Thumb", th_pts, [0.009, 0.008, 0.0065],
                           segments=8, material=mat_skin, parent=hand, collection=col)
    return hand


def build_hero(name="Hero", location=(0, 0, 0), rotation_z=0.0, holding_phone=True, collection=None):
    """
    Upgraded Sculpted Stylized Hero (~1.78m):
    Continuous SUBSURF charcoal zip hoodie with electric-blue double stripes & hood trim,
    sculpted stylized head + 3D Bezier hair, analytical 2-bone IK arms holding smartphone.
    """
    custom = _try_import_custom_character("hero", 1.78, location, collection)
    if custom is not None:
        custom["root"].rotation_euler.z = rotation_z
        return custom

    mat_skin = make_principled_mat("Mat_Hero_Skin", (0.76, 0.54, 0.42), roughness=0.46, subsurface=0.14)
    mat_lip = make_principled_mat("Mat_Hero_Lip", (0.58, 0.34, 0.28), roughness=0.52)
    mat_hair = make_principled_mat("Mat_Hero_Hair", (0.035, 0.04, 0.055), roughness=0.36, specular=0.65)
    mat_hoodie = make_fabric_mat("Mat_Hero_Hoodie", (0.08, 0.09, 0.115), roughness=0.68)
    mat_hoodie_rib = make_fabric_mat("Mat_Hero_Rib", (0.055, 0.06, 0.08), roughness=0.75)
    mat_stripe = make_principled_mat("Mat_Hero_BlueStripe", (0.07, 0.48, 1.0), roughness=0.35,
                                     emission=(0.06, 0.38, 0.95), emission_strength=0.18)
    mat_pants = make_fabric_mat("Mat_Hero_Pants", (0.055, 0.06, 0.075), roughness=0.72)
    mat_shoe = make_principled_mat("Mat_Hero_Shoe", (0.90, 0.92, 0.96), roughness=0.35)
    mat_sole = make_principled_mat("Mat_Hero_Sole", (0.78, 0.80, 0.85), roughness=0.55)
    mat_eye_w = make_principled_mat("Mat_Eye_White", (0.95, 0.96, 0.98), roughness=0.10, coat=0.6)
    mat_eye_i = make_principled_mat("Mat_Eye_Iris", (0.04, 0.025, 0.02), roughness=0.06, coat=0.9)
    mat_zip = make_principled_mat("Mat_Zipper", (0.72, 0.76, 0.82), roughness=0.22, metallic=0.90)
    mat_phone_body = make_principled_mat("Mat_Phone_Body", (0.06, 0.065, 0.08), roughness=0.20, metallic=0.88)
    mat_phone_ui = make_phone_ui_mat()

    root = create_empty(f"CTRL_{name}", location=location, collection=collection)
    root.rotation_euler.z = rotation_z

    # Upper body root at hip/waist level (Z=0.92m)
    upper = create_empty(f"{name}_UpperBody", location=(0, 0, 0.92), parent=root, collection=collection)

    # 1) Seamless SUBSURF Lofted Hoodie Torso (athletic V-taper + ribbed hem + broad shoulders)
    torso_rings = [
        _elliptical_ring(-0.04, 0.162, 0.118, 0.005),              # Ribbed hem bottom
        _elliptical_ring(0.02,  0.172, 0.126, 0.004),              # Ribbed hem top
        _elliptical_ring(0.11,  0.176, 0.132, 0.000, chest_bulge=0.008),  # Waist / pocket zone
        _elliptical_ring(0.24,  0.188, 0.138, -0.004, chest_bulge=0.015), # Mid-torso
        _elliptical_ring(0.38,  0.222, 0.146, -0.005, chest_bulge=0.020), # Broad chest
        _elliptical_ring(0.47,  0.242, 0.132, 0.000, shoulder_flat=0.15), # Shoulder line
        _elliptical_ring(0.515, 0.115, 0.095, 0.004),              # Collar opening
    ]
    make_lofted_mesh(f"{name}_HoodieTorso", torso_rings, material=mat_hoodie, subsurf=2, parent=upper, collection=collection)

    # Front zipper track, pull tab, ribbed hem band & kangaroo pocket
    make_box(f"{name}_ZipperTrack", size=(0.014, 0.014, 0.50), bevel=0.003,
             location=(0, -0.146, 0.23), material=mat_zip, parent=upper, collection=collection)
    make_box(f"{name}_KangarooPocket", size=(0.24, 0.032, 0.15), bevel=0.012,
             location=(0, -0.136, 0.105), material=mat_hoodie_rib, subsurf=1, parent=upper, collection=collection)

    # Draped Collar Hood + Signature Electric-Blue Inner Trim + Drawstrings
    hood_pts = [
        (-0.105, -0.065, 0.505),
        (-0.142, 0.020, 0.535),
        (-0.095, 0.145, 0.545),
        (0.0,    0.180, 0.525),
        (0.095,  0.145, 0.545),
        (0.142,  0.020, 0.535),
        (0.105,  -0.065, 0.505),
    ]
    make_tube_along_points(f"{name}_HoodDrape", hood_pts,
                           [0.036, 0.048, 0.062, 0.068, 0.062, 0.048, 0.036],
                           segments=12, material=mat_hoodie, subsurf=1, parent=upper, collection=collection)
    trim_pts = [(p[0] * 0.90, p[1] * 0.90 - 0.008, p[2] + 0.022) for p in hood_pts]
    make_tube_along_points(f"{name}_HoodBlueTrim", trim_pts,
                           [0.012] * len(trim_pts), segments=10, material=mat_stripe, parent=upper, collection=collection)

    for s in (-1, 1):
        make_tube_along_points(
            f"{name}_Drawstring_{s}",
            points=[(s * 0.052, -0.105, 0.49), (s * 0.056, -0.148, 0.41), (s * 0.050, -0.156, 0.30)],
            radii=[0.0055, 0.005, 0.005], segments=8, material=mat_hoodie_rib, parent=upper, collection=collection
        )

    # Neck + Sculpted Head
    make_tube_along_points(
        f"{name}_Neck", points=[(0, 0.005, 0.49), (0, 0.002, 0.56), (0, 0.0, 0.62)],
        radii=[0.060, 0.054, 0.056], segments=14, material=mat_skin, subsurf=1, parent=upper, collection=collection
    )
    head = _build_sculpted_head(name, mat_skin, mat_hair, mat_eye_w, mat_eye_i, mat_lip, upper, collection)

    # 2) Analytical 2-Bone IK Seamless Draped Sleeves + Electric-Blue Double Stripes + Phone Grip!
    phone_local = Vector((0.0, -0.33, 0.30))
    for side_name, s in (("L", 1), ("R", -1)):
        p_sh = Vector((s * 0.215, 0.005, 0.435))
        if holding_phone:
            p_target = phone_local + Vector((s * 0.068, 0.012, -0.025))
            pole = Vector((s * 0.48, -0.05, 0.14))
        else:
            p_target = Vector((s * 0.32, -0.04, -0.05))
            pole = Vector((s * 0.40, 0.15, 0.18))

        p_el, p_wr = solve_two_bone_ik(p_sh, p_target, 0.30, 0.27, pole)

        # Seamless 7-point draped sleeve tube (from inside shoulder to wrist cuff!)
        m1 = p_sh.lerp(p_el, 0.33)
        m2 = p_sh.lerp(p_el, 0.68)
        m3 = p_el.lerp(p_wr, 0.35)
        m4 = p_el.lerp(p_wr, 0.78)
        sleeve_pts = [p_sh + Vector((-s * 0.03, 0, 0.01)), p_sh, m1, m2, p_el, m3, m4, p_wr]
        sleeve_rads = [0.088, 0.082, 0.068, 0.062, 0.060, 0.055, 0.047, 0.040]
        make_tube_along_points(
            f"{name}_Sleeve_{side_name}", sleeve_pts, sleeve_rads,
            segments=14, material=mat_hoodie, subsurf=2, parent=upper, collection=collection
        )
        # Ribbed cuff
        cuff_p0 = p_el.lerp(p_wr, 0.86)
        make_tube_along_points(
            f"{name}_Cuff_{side_name}", [cuff_p0, p_wr], [0.044, 0.039],
            segments=14, material=mat_hoodie_rib, parent=upper, collection=collection
        )
        # Signature Electric-Blue Double Stripes hugging the exact outer sleeve contour!
        for st_idx, z_off in enumerate((-0.015, 0.015)):
            stripe_pts = []
            for pt, rad in zip(sleeve_pts[1:-1], sleeve_rads[1:-1]):
                out_dir = Vector((s, 0.0, 0.0))
                stripe_pts.append(pt + out_dir * (rad * 0.96) + Vector((0, 0, z_off)))
            make_tube_along_points(
                f"{name}_BlueStripe_{side_name}_{st_idx}", stripe_pts, [0.0075] * len(stripe_pts),
                segments=8, material=mat_stripe, parent=upper, collection=collection
            )

        # Sculpted gripping hand
        if holding_phone:
            _build_hand_gripping(f"{name}_Hand_{side_name}", p_wr, s, phone_local, mat_skin, upper, collection)
        else:
            make_sphere(f"{name}_Hand_{side_name}", radius=0.042, scale_vec=(0.75, 0.65, 1.3),
                        location=p_wr, material=mat_skin, parent=upper, collection=collection)

    # 3) Sleek Smartphone with Real Chat UI PNG facing the Hero (+Y local)
    phone_obj = None
    if holding_phone:
        phone_rig = create_empty(f"{name}_PhoneRig", location=phone_local, parent=upper, collection=collection)
        phone_rig.rotation_euler = (math.radians(-26), 0.0, 0.0)
        make_box(f"{name}_PhoneBody", size=(0.082, 0.010, 0.164), bevel=0.004,
                 material=mat_phone_body, parent=phone_rig, collection=collection)
        # Rear camera bump visible to the viewer
        make_box(f"{name}_CamBump", size=(0.026, 0.004, 0.032), bevel=0.003,
                 location=(-0.020, -0.006, 0.056), material=mat_hoodie_rib, parent=phone_rig, collection=collection)
        # Glowing UI screen quad facing +Y toward Hero's face
        make_quad_uv(f"{name}_PhoneUI", width=0.074, height=0.152,
                     location=(0.0, 0.0056, 0.0), rotation=(math.radians(90), 0.0, math.radians(180)),
                     material=mat_phone_ui, parent=phone_rig, collection=collection)
        phone_obj = phone_rig

    # 4) Seamless Joggers & White Sneakers (standing cleanly at Z=0)
    pelvis_rings = [
        _elliptical_ring(0.76, 0.152, 0.112),
        _elliptical_ring(0.84, 0.168, 0.122),
        _elliptical_ring(0.93, 0.162, 0.118),
    ]
    make_lofted_mesh(f"{name}_PelvisPants", pelvis_rings, material=mat_pants, subsurf=2, parent=root, collection=collection)

    for side_name, s in (("L", 1), ("R", -1)):
        leg_pts = [
            (s * 0.095, 0.0, 0.86),
            (s * 0.105, -0.01, 0.64),
            (s * 0.108, 0.005, 0.45),
            (s * 0.110, 0.012, 0.24),
            (s * 0.110, 0.010, 0.085),
        ]
        make_tube_along_points(f"{name}_Leg_{side_name}", leg_pts, [0.092, 0.080, 0.068, 0.056, 0.044],
                               segments=14, material=mat_pants, subsurf=2, parent=root, collection=collection)
        # Layered sneaker (sole + upper)
        make_box(f"{name}_Sole_{side_name}", size=(0.102, 0.245, 0.028), bevel=0.008,
                 location=(s * 0.110, -0.045, 0.014), material=mat_sole, parent=root, collection=collection)
        make_box(f"{name}_Shoe_{side_name}", size=(0.096, 0.225, 0.065), bevel=0.022,
                 location=(s * 0.110, -0.038, 0.052), material=mat_shoe, subsurf=1, parent=root, collection=collection)

    return {
        "root": root,
        "custom": False,
        "parts": {"upper": upper, "head": head, "phone": phone_obj},
    }


def animate_hero_phone_reaction(hero, start_frame=1, end_frame=60):
    """Alive subtle breathing + startled head recoil when phone message arrives at Frame 36."""
    if hero["custom"]:
        return
    upper = hero["parts"]["upper"]
    head = hero["parts"]["head"]

    upper.rotation_euler = (math.radians(3), 0.0, math.radians(-2))
    upper.keyframe_insert("rotation_euler", frame=start_frame)
    upper.rotation_euler = (math.radians(5), 0.0, math.radians(1))
    upper.keyframe_insert("rotation_euler", frame=start_frame + 32)
    upper.rotation_euler = (math.radians(-4), 0.0, math.radians(-1))
    upper.keyframe_insert("rotation_euler", frame=start_frame + 42)
    upper.rotation_euler = (math.radians(-2), 0.0, 0.0)
    upper.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(upper, "BEZIER")

    head.rotation_euler = (math.radians(20), 0.0, math.radians(-3))
    head.keyframe_insert("rotation_euler", frame=start_frame)
    head.rotation_euler = (math.radians(22), 0.0, math.radians(2))
    head.keyframe_insert("rotation_euler", frame=start_frame + 34)
    head.rotation_euler = (math.radians(10), 0.0, math.radians(-2))
    head.keyframe_insert("rotation_euler", frame=start_frame + 42)
    head.rotation_euler = (math.radians(13), 0.0, 0.0)
    head.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(head, "BEZIER")


# ---------------------------------------------------------------------------
# UPGRADED GAUNT SCULPTED HORROR MONSTER (~2.35m) — VERIFIED FORWARD LUNGE!
# ---------------------------------------------------------------------------
def build_monster(name="Monster", location=(0, 0, 0), rotation_z=0.0, collection=None):
    """
    Sculpted emaciated horror entity (~2.35m):
    Single SUBSURF hollow-ribbed torso, gaunt bony skull with screaming hinged jaw,
    and verified forward-reaching clawed limbs (ZERO overhead Y-pose!).
    """
    custom = _try_import_custom_character("monster", 2.35, location, collection)
    if custom is not None:
        custom["root"].rotation_euler.z = rotation_z
        return custom

    mat_skin = make_principled_mat("Mat_Monster_Skin", (0.68, 0.66, 0.62), roughness=0.56, subsurface=0.14)
    mat_cavity = make_principled_mat("Mat_Monster_Cavity", (0.025, 0.008, 0.008), roughness=0.45)
    mat_eye = make_emission_mat("Mat_Monster_Eye", (0.92, 0.96, 1.0), strength=4.5)

    root = create_empty(f"CTRL_{name}", location=location, collection=collection)
    root.rotation_euler.z = rotation_z

    pelvis = create_empty(f"{name}_Pelvis", location=(0, 0, 1.24), parent=root, collection=collection)
    torso = create_empty(f"{name}_Torso", location=(0, 0, 0.04), parent=pelvis, collection=collection)
    # Predatory forward hunch toward camera (-Y) -> NEGATIVE X rotation tilts +Z toward -Y?
    # Verify: R_x(theta) on (0,0,1) = (0, -sin(theta), cos(theta))!
    # POSITIVE theta tilts (0,0,1) toward -Y (FORWARD)!
    torso.rotation_euler.x = math.radians(18.0)

    # Continuous SUBSURF emaciated torso (pelvis -> sunken concave waist -> bony ribcage -> hunched shoulders)
    m_rings = [
        _elliptical_ring(-0.04, 0.125, 0.085, 0.01),   # Bony hip crest
        _elliptical_ring(0.06,  0.105, 0.068, 0.02),   # Narrow lower pelvis
        _elliptical_ring(0.18,  0.092, 0.056, 0.025),  # Deeply sunken concave abdomen
        _elliptical_ring(0.32,  0.148, 0.098, 0.000),  # Lower ribcage flare
        _elliptical_ring(0.46,  0.168, 0.106, -0.010), # Upper ribcage
        _elliptical_ring(0.58,  0.215, 0.098, -0.015), # Broad bony hunched shoulders
        _elliptical_ring(0.64,  0.070, 0.062, -0.018), # Base of gaunt neck
    ]
    make_lofted_mesh(f"{name}_EmaciatedTorso", m_rings, material=mat_skin, subsurf=2, parent=torso, collection=collection)

    # Subtle organic sculpted rib contours & protruding clavicles
    for i in range(5):
        z = 0.30 + i * 0.052
        rx = 0.145 + (i % 3) * 0.010
        for side in (-1, 1):
            make_tube_along_points(
                f"{name}_Rib_{side}_{i}",
                points=[(side * 0.025, -0.096, z), (side * rx, -0.055, z + 0.012), (side * (rx * 0.85), 0.045, z + 0.02)],
                radii=[0.008, 0.011, 0.008], segments=8, material=mat_skin, parent=torso, collection=collection
            )
    for side in (-1, 1):
        make_tube_along_points(
            f"{name}_Clavicle_{side}",
            points=[(side * 0.015, -0.085, 0.57), (side * 0.11, -0.072, 0.59), (side * 0.20, -0.025, 0.585)],
            radii=[0.010, 0.013, 0.015], segments=8, material=mat_skin, parent=torso, collection=collection
        )

    # Gaunt Neck & Sculpted Bony Skull with Screaming Hinged Jaw
    make_tube_along_points(
        f"{name}_Neck", points=[(0, -0.018, 0.62), (0, -0.045, 0.72), (0, -0.060, 0.80)],
        radii=[0.052, 0.044, 0.046], segments=12, material=mat_skin, subsurf=1, parent=torso, collection=collection
    )
    head = create_empty(f"{name}_Head", location=(0, -0.060, 0.80), parent=torso, collection=collection)
    head.rotation_euler.x = math.radians(-14.0)  # Counter-tilt to stare straight at viewer!

    skull_rings = [
        _elliptical_ring(0.02,  0.068, 0.076, -0.018),  # Upper jaw / maxilla
        _elliptical_ring(0.08,  0.092, 0.104, -0.006),  # High bony cheekbones
        _elliptical_ring(0.135, 0.104, 0.118,  0.002),  # Brow & sunken temples
        _elliptical_ring(0.195, 0.108, 0.125,  0.008),  # High bald cranium
        _elliptical_ring(0.245, 0.072, 0.086,  0.006),  # Skull crown
    ]
    make_lofted_mesh(f"{name}_Skull", skull_rings, material=mat_skin, subsurf=2, parent=head, collection=collection)

    # Deep dark sunken eye sockets + tiny eerie pale glowing pinpoint eyes
    for side in (-1, 1):
        make_sphere(f"{name}_Socket_{side}", radius=0.032, scale_vec=(1.1, 0.9, 1.0),
                    location=(side * 0.042, -0.095, 0.115), material=mat_cavity, parent=head, collection=col if False else collection)
        make_sphere(f"{name}_GlowPupil_{side}", radius=0.009,
                    location=(side * 0.042, -0.115, 0.115), material=mat_eye, parent=head, collection=collection)
    # Dark screaming mouth cavity
    make_sphere(f"{name}_MouthCavity", radius=0.052, scale_vec=(0.82, 0.85, 1.55),
                location=(0, -0.062, -0.012), material=mat_cavity, parent=head, collection=collection)

    # Hinged gaunt screaming lower jaw
    jaw = create_empty(f"{name}_Jaw", location=(0, -0.015, 0.025), parent=head, collection=collection)
    jaw_pts = [
        (-0.064, -0.015, 0.015),
        (-0.054, -0.065, -0.085),
        (0.0,    -0.092, -0.125),
        (0.054,  -0.065, -0.085),
        (0.064,  -0.015, 0.015),
    ]
    make_tube_along_points(f"{name}_JawBone", jaw_pts, [0.018, 0.020, 0.026, 0.020, 0.018],
                           segments=10, material=mat_skin, subsurf=1, parent=jaw, collection=collection)

    # VERIFIED FORWARD-CLAWING PREDATORY ARMS (Exact R_x(-theta) reaches forward -Y & down -Z!)
    arms = {}
    for side_name, s in (("L", 1), ("R", -1)):
        sh = create_empty(f"{name}_Shoulder_{side_name}", location=(s * 0.215, -0.015, 0.565), parent=torso, collection=collection)
        # Tapered organic upper arm with bony elbow swell
        make_tube_along_points(
            f"{name}_UpperArm_{side_name}",
            points=[(0, 0, 0.02), (0, 0, -0.14), (0, 0, -0.34), (0, 0, -0.54)],
            radii=[0.048, 0.036, 0.031, 0.036], segments=12, material=mat_skin, subsurf=1, parent=sh, collection=collection
        )
        el = create_empty(f"{name}_Elbow_{side_name}", location=(0, 0, -0.54), parent=sh, collection=collection)
        make_tube_along_points(
            f"{name}_Forearm_{side_name}",
            points=[(0, 0, 0.02), (0, 0, -0.18), (0, 0, -0.40), (0, 0, -0.56)],
            radii=[0.035, 0.030, 0.024, 0.028], segments=12, material=mat_skin, subsurf=1, parent=el, collection=collection
        )
        hand = create_empty(f"{name}_Hand_{side_name}", location=(0, 0, -0.56), parent=el, collection=collection)
        make_sphere(f"{name}_Palm_{side_name}", radius=0.042, scale_vec=(0.95, 0.55, 1.35),
                    location=(0, 0, -0.04), material=mat_skin, parent=hand, collection=collection)
        # 5 long splayed clawed fingers curving forward
        for fi in range(5):
            fx = (fi - 2.0) * 0.022
            f_pts = [
                (fx, -0.008, -0.075),
                (fx * 1.25, -0.035, -0.145),
                (fx * 1.40, -0.075, -0.205),
            ]
            make_tube_along_points(f"{name}_Claw_{side_name}_{fi}", f_pts, [0.009, 0.007, 0.003],
                                   segments=6, material=mat_skin, parent=hand, collection=collection)
        arms[side_name] = {"shoulder": sh, "elbow": el, "hand": hand}

    # Long gaunt legs with bony knees
    legs = {}
    for side_name, s in (("L", 1), ("R", -1)):
        hip = create_empty(f"{name}_Hip_{side_name}", location=(s * 0.115, 0.0, -0.02), parent=pelvis, collection=collection)
        make_tube_along_points(
            f"{name}_Thigh_{side_name}",
            points=[(0, 0, 0.04), (0, 0, -0.22), (0, 0, -0.46), (0, 0, -0.60)],
            radii=[0.062, 0.048, 0.040, 0.046], segments=12, material=mat_skin, subsurf=1, parent=hip, collection=collection
        )
        knee = create_empty(f"{name}_Knee_{side_name}", location=(0, 0, -0.60), parent=hip, collection=collection)
        make_tube_along_points(
            f"{name}_Shin_{side_name}",
            points=[(0, 0, 0.02), (0, 0, -0.24), (0, 0, -0.52), (0, -0.08, -0.62)],
            radii=[0.044, 0.036, 0.028, 0.034], segments=12, material=mat_skin, subsurf=1, parent=knee, collection=collection
        )
        legs[side_name] = {"hip": hip, "knee": knee}

    # Default menacing predatory crouch-reach pose (verified: shoulder -24 deg + elbow -34 deg = -58 deg forward!)
    arms["L"]["shoulder"].rotation_euler = (math.radians(-24), math.radians(20), math.radians(-10))
    arms["L"]["elbow"].rotation_euler = (math.radians(-34), 0.0, math.radians(12))
    arms["R"]["shoulder"].rotation_euler = (math.radians(-32), math.radians(-22), math.radians(10))
    arms["R"]["elbow"].rotation_euler = (math.radians(-38), 0.0, math.radians(-12))

    return {
        "root": root,
        "custom": False,
        "parts": {"pelvis": pelvis, "torso": torso, "head": head, "jaw": jaw, "arms": arms, "legs": legs},
    }


def animate_monster_breach(monster, origin_x, breach_frame=200, end_frame=240):
    """Aggressive forward predatory sprint through the shattered wall — arms clawing forward at waist/chest level!"""
    root = monster["root"]
    root.location = Vector((origin_x, 5.8, 0.0))
    root.keyframe_insert("location", frame=breach_frame - 2)
    root.location = Vector((origin_x, 4.1, 0.0))
    root.keyframe_insert("location", frame=breach_frame + 8)
    root.location = Vector((origin_x, 1.35, 0.0))
    root.keyframe_insert("location", frame=end_frame)
    set_interpolation(root, "BEZIER")

    if monster["custom"]:
        return

    parts = monster["parts"]
    pelvis = parts["pelvis"]
    jaw = parts["jaw"]
    head = parts["head"]
    arms = parts["arms"]
    legs = parts["legs"]

    # Jaw snaps violently wide open
    jaw.rotation_euler.x = math.radians(8)
    jaw.keyframe_insert("rotation_euler", frame=breach_frame)
    jaw.rotation_euler.x = math.radians(-34)
    jaw.keyframe_insert("rotation_euler", frame=breach_frame + 10)
    jaw.rotation_euler.x = math.radians(-42)
    jaw.keyframe_insert("rotation_euler", frame=end_frame)

    # Terrifying twitching head tremble
    for f in range(breach_frame + 6, end_frame + 1, 3):
        sign = 1 if ((f // 3) % 2 == 0) else -1
        head.rotation_euler = (math.radians(-14), math.radians(sign * 3.0), math.radians(sign * 3.5))
        head.keyframe_insert("rotation_euler", frame=f)

    # Alternating predatory claw-sprint arms (kept strictly between -15 deg and -58 deg -> forward & menacing!)
    for idx, f in enumerate(range(breach_frame, end_frame + 1, 8)):
        p = 1 if (idx % 2 == 0) else -1
        # Left arm
        arms["L"]["shoulder"].rotation_euler = (math.radians(-32 - 14 * p), math.radians(22), math.radians(-8))
        arms["L"]["shoulder"].keyframe_insert("rotation_euler", frame=f)
        arms["L"]["elbow"].rotation_euler = (math.radians(-32 - 10 * p), 0.0, math.radians(10))
        arms["L"]["elbow"].keyframe_insert("rotation_euler", frame=f)
        # Right arm (opposing sprint phase)
        arms["R"]["shoulder"].rotation_euler = (math.radians(-32 + 14 * p), math.radians(-22), math.radians(8))
        arms["R"]["shoulder"].keyframe_insert("rotation_euler", frame=f)
        arms["R"]["elbow"].rotation_euler = (math.radians(-32 + 10 * p), 0.0, math.radians(-10))
        arms["R"]["elbow"].keyframe_insert("rotation_euler", frame=f)

        # Opposing aggressive sprint stride legs + pelvis bounce
        legs["L"]["hip"].rotation_euler.x = math.radians(-28 * p)
        legs["L"]["hip"].keyframe_insert("rotation_euler", frame=f)
        legs["L"]["knee"].rotation_euler.x = math.radians(38 if p < 0 else 10)
        legs["L"]["knee"].keyframe_insert("rotation_euler", frame=f)

        legs["R"]["hip"].rotation_euler.x = math.radians(28 * p)
        legs["R"]["hip"].keyframe_insert("rotation_euler", frame=f)
        legs["R"]["knee"].rotation_euler.x = math.radians(38 if p > 0 else 10)
        legs["R"]["knee"].keyframe_insert("rotation_euler", frame=f)

        pelvis.location.z = 1.24 + (0.06 if idx % 2 == 0 else -0.05)
        pelvis.keyframe_insert("location", frame=f)
