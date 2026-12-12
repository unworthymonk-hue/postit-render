"""environments_and_vfx.py — Four isolated 3D benchmark sets & VFX builders."""
import math
import random
import bpy
from mathutils import Vector

from compat_bpy import (
    ensure_collection,
    create_empty,
    create_shot_camera,
    make_box,
    make_sphere,
    make_cylinder,
    make_ring_disc,
    set_interpolation,
    set_visibility_window,
    link_obj,
)
from materials_and_lighting import (
    make_principled_mat,
    make_emission_mat,
    make_pure_black_mat,
    make_xray_amber_mat,
    make_atmosphere_halo_mat,
    make_starfield_mat,
    make_stylized_globe_mat,
    make_concrete_mat,
    add_light,
)
from characters_and_rigs import (
    build_hero,
    build_monster,
    animate_hero_phone_reaction,
    animate_monster_breach,
)


# ---------------------------------------------------------------------------
# SHOT 1 (F1-F60): Night Room + Stylized Hero + Glowing Smartphone
# ---------------------------------------------------------------------------
def build_shot1_night_room(origin_x=0.0, start_frame=1, end_frame=60):
    col = ensure_collection("Shot1_NightRoom")

    mat_wall = make_principled_mat("Mat_Room_Wall", (0.07, 0.09, 0.14), roughness=0.78)
    mat_floor = make_principled_mat("Mat_Room_Floor", (0.09, 0.07, 0.06), roughness=0.55)
    mat_desk = make_principled_mat("Mat_Desk_Wood", (0.14, 0.09, 0.06), roughness=0.45)
    mat_win = make_emission_mat("Mat_Night_Window", (0.08, 0.16, 0.34), strength=2.2)
    mat_lamp = make_emission_mat("Mat_Warm_Accent", (1.0, 0.56, 0.22), strength=6.0)
    mat_frame = make_principled_mat("Mat_Dark_Metal", (0.06, 0.065, 0.075), roughness=0.35, metallic=0.8)

    # Enclosed bedroom box (4.6m x 5.2m x 3.0m)
    make_box("S1_Floor", size=(4.6, 5.2, 0.12), location=(origin_x, 0.0, -0.06), material=mat_floor, collection=col)
    make_box("S1_Ceiling", size=(4.6, 5.2, 0.12), location=(origin_x, 0.0, 3.06), material=mat_wall, collection=col)
    make_box("S1_BackWall", size=(4.6, 0.15, 3.0), location=(origin_x, 2.5, 1.5), material=mat_wall, collection=col)
    make_box("S1_FrontWall", size=(4.6, 0.15, 3.0), location=(origin_x, -2.5, 1.5), material=mat_wall, collection=col)
    make_box("S1_LeftWall", size=(0.15, 5.2, 3.0), location=(origin_x - 2.3, 0.0, 1.5), material=mat_wall, collection=col)
    make_box("S1_RightWall", size=(0.15, 5.2, 3.0), location=(origin_x + 2.3, 0.0, 1.5), material=mat_wall, collection=col)

    # Background window with cool night sky glow + mullions
    make_box("S1_WindowGlow", size=(1.55, 0.04, 1.35), location=(origin_x - 0.65, 2.40, 1.75), material=mat_win, collection=col)
    make_box("S1_WinBarV", size=(0.05, 0.08, 1.38), location=(origin_x - 0.65, 2.38, 1.75), material=mat_frame, collection=col)
    make_box("S1_WinBarH", size=(1.58, 0.08, 0.05), location=(origin_x - 0.65, 2.38, 1.75), material=mat_frame, collection=col)

    # Background desk + warm silhouette lamp for depth contrast
    make_box("S1_DeskTop", size=(1.4, 0.65, 0.06), bevel=0.01, location=(origin_x + 0.95, 2.05, 0.78), material=mat_desk, collection=col)
    make_box("S1_Monitor", size=(0.68, 0.04, 0.40), bevel=0.008, location=(origin_x + 0.85, 2.18, 1.12), material=mat_frame, collection=col)
    make_cylinder("S1_LampShade", radius1=0.14, radius2=0.09, depth=0.18, location=(origin_x + 1.45, 2.05, 1.15), material=mat_lamp, collection=col)

    # Stylized Hero standing center, facing -Y toward camera
    hero = build_hero("Hero_S1", location=(origin_x, 0.15, 0.0), rotation_z=0.0, holding_phone=True, collection=col)
    animate_hero_phone_reaction(hero, start_frame=start_frame, end_frame=end_frame)

    # Signature Lighting: Phone screen cyan-white key illuminating Hero's face + crisp cool rim
    phone_key = add_light(
        "S1_PhoneKey", "AREA", location=(origin_x, -0.22, 1.32),
        energy=14.0, color=(0.72, 0.88, 1.0), size=0.18,
        target=(origin_x, 0.15, 1.60), collection=col
    )
    # Flash brightness spike at Frame 36 when message arrives
    phone_key.data.energy = 14.0
    phone_key.data.keyframe_insert("energy", frame=start_frame)
    phone_key.data.energy = 16.0
    phone_key.data.keyframe_insert("energy", frame=start_frame + 34)
    phone_key.data.energy = 38.0
    phone_key.data.keyframe_insert("energy", frame=start_frame + 38)
    phone_key.data.energy = 24.0
    phone_key.data.keyframe_insert("energy", frame=end_frame)

    add_light(
        "S1_CoolRim", "AREA", location=(origin_x - 0.95, 1.45, 2.15),
        energy=95.0, color=(0.30, 0.62, 1.0), size=0.9,
        target=(origin_x, 0.15, 1.45), collection=col
    )
    add_light(
        "S1_WarmBackAccent", "POINT", location=(origin_x + 1.35, 1.85, 1.25),
        energy=45.0, color=(1.0, 0.54, 0.20), size=0.25, collection=col
    )
    add_light(
        "S1_SoftFill", "AREA", location=(origin_x + 1.2, -1.6, 2.2),
        energy=18.0, color=(0.35, 0.45, 0.70), size=1.8,
        target=(origin_x, 0.15, 1.3), collection=col
    )

    # 45mm smooth push-in + subtle handheld breathing
    cam, _, _ = create_shot_camera(
        "Cam_S01",
        lens=45.0,
        pos_keys=[(start_frame, (origin_x + 0.18, -1.95, 1.58)), (end_frame, (origin_x + 0.08, -1.48, 1.54))],
        target_keys=[(start_frame, (origin_x, 0.12, 1.44)), (end_frame, (origin_x, 0.12, 1.48))],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.008,
        shake_scale=8.5,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 2 (F61-F120): 3D Stylized Globe + Geodesic Laser Arc + Radar Rings
# ---------------------------------------------------------------------------
def _latlon_vec(lat_deg, lon_deg, radius, center):
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    return center + Vector((
        radius * math.cos(lat) * math.cos(lon),
        radius * math.cos(lat) * math.sin(lon),
        radius * math.sin(lat),
    ))


def _build_geodesic_arc(name, p0, p1, center, radius, lift, color, start_frame, end_frame, col, bevel=0.026):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = bevel
    curve_data.bevel_resolution = 4
    curve_data.bevel_factor_mapping_end = "SPLINE"

    steps = 36
    spline = curve_data.splines.new("POLY")
    spline.points.add(steps)
    v0 = (p0 - center).normalized()
    v1 = (p1 - center).normalized()
    for i in range(steps + 1):
        t = i / steps
        v = v0.slerp(v1, t).normalized()
        r = radius + math.sin(math.pi * t) * lift
        pt = center + v * r
        spline.points[i].co = (pt.x, pt.y, pt.z, 1.0)

    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(make_emission_mat(f"Mat_{name}", color, strength=7.5))
    link_obj(obj, col)

    curve_data.bevel_factor_end = 0.0
    curve_data.keyframe_insert("bevel_factor_end", frame=start_frame)
    curve_data.bevel_factor_end = 1.0
    curve_data.keyframe_insert("bevel_factor_end", frame=end_frame)
    return obj


def build_shot2_globe(origin_x=120.0, start_frame=61, end_frame=120):
    col = ensure_collection("Shot2_Globe")
    center = Vector((origin_x, 0.0, 0.0))
    radius = 2.0

    # Enclosed starry space dome (normals inward)
    make_sphere(
        "S2_StarDome", radius=30.0, u_segs=32, v_segs=20,
        location=center, invert_normals=True, material=make_starfield_mat(), collection=col
    )

    globe_rig = create_empty("S2_GlobeRig", location=center, collection=col)
    make_sphere(
        "S2_Earth", radius=radius, u_segs=64, v_segs=32,
        material=make_stylized_globe_mat(), parent=globe_rig, collection=col
    )
    make_sphere(
        "S2_Atmosphere", radius=radius + 0.085, u_segs=48, v_segs=24,
        material=make_atmosphere_halo_mat(), parent=globe_rig, collection=col
    )

    # Geodesic arcs parented to globe_rig so they rotate cleanly with Earth
    p_start = _latlon_vec(28.0, -110.0, radius, Vector((0, 0, 0)))
    p_end = _latlon_vec(18.0, -52.0, radius, Vector((0, 0, 0)))
    p_alt = _latlon_vec(-16.0, -82.0, radius, Vector((0, 0, 0)))

    arc_red = _build_geodesic_arc(
        "S2_RedArc", p_start, p_end, Vector((0, 0, 0)), radius, lift=0.45,
        color=(1.0, 0.22, 0.16), start_frame=start_frame + 4, end_frame=start_frame + 40, col=col, bevel=0.028
    )
    arc_red.parent = globe_rig

    arc_cyan = _build_geodesic_arc(
        "S2_CyanArc", p_alt, p_end, Vector((0, 0, 0)), radius, lift=0.30,
        color=(0.10, 0.90, 1.0), start_frame=start_frame + 12, end_frame=start_frame + 44, col=col, bevel=0.016
    )
    arc_cyan.parent = globe_rig

    # Pulsing radar target rings sitting tangent to destination on globe surface
    mat_red_glow = make_emission_mat("Mat_S2_TargetRed", (1.0, 0.20, 0.16), strength=8.0)
    normal_end = p_end.normalized()
    ring_rot = normal_end.to_track_quat("Z", "Y").to_euler()
    ring_pos = normal_end * (radius + 0.03)

    # Central glowing beacon dot
    make_sphere("S2_TargetDot", radius=0.06, location=ring_pos, material=mat_red_glow, parent=globe_rig, collection=col)

    for idx in range(2):
        ring = make_ring_disc(
            f"S2_RadarRing_{idx}", inner_r=0.14, outer_r=0.18, thickness=0.01,
            location=ring_pos, rotation=ring_rot, material=mat_red_glow, parent=globe_rig, collection=col
        )
        pulse_f0 = start_frame + 30 + idx * 10
        ring.scale = (0.05, 0.05, 1.0)
        ring.keyframe_insert("scale", frame=pulse_f0)
        ring.scale = (2.2, 2.2, 1.0)
        ring.keyframe_insert("scale", frame=min(end_frame, pulse_f0 + 18))
        set_interpolation(ring, "BEZIER")

    # Floating 3D bold white readout "35 KM/H" hovering near arc apex
    txt_data = bpy.data.curves.new(name="S2_SpeedText", type="FONT")
    txt_data.body = "35 KM/H"
    txt_data.align_x = "CENTER"
    txt_data.align_y = "CENTER"
    txt_data.size = 0.28
    txt_data.extrude = 0.012
    txt_obj = bpy.data.objects.new("S2_SpeedText", txt_data)
    txt_obj.data.materials.append(make_emission_mat("Mat_S2_WhiteText", (1.0, 1.0, 1.0), strength=3.0))
    txt_obj.parent = globe_rig
    apex_dir = (p_start.normalized() + p_end.normalized()).normalized()
    txt_obj.location = apex_dir * (radius + 0.72)
    link_obj(txt_obj, col)

    # Subtle globe spin
    globe_rig.rotation_euler.z = math.radians(-12)
    globe_rig.keyframe_insert("rotation_euler", frame=start_frame)
    globe_rig.rotation_euler.z = math.radians(4)
    globe_rig.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(globe_rig, "LINEAR")

    # Crisp space sunlight + cyan rim light
    add_light("S2_Sun", "AREA", location=(origin_x + 5.5, -7.5, 4.0), energy=1200.0, color=(1.0, 0.96, 0.90), size=4.0, target=center, collection=col)
    add_light("S2_BlueRim", "AREA", location=(origin_x - 6.0, 4.0, 2.5), energy=500.0, color=(0.25, 0.72, 1.0), size=3.5, target=center, collection=col)

    # 50mm orbital camera sweep
    cam, _, _ = create_shot_camera(
        "Cam_S02",
        lens=50.0,
        pos_keys=[
            (start_frame, (origin_x + 2.4, -7.2, 2.2)),
            (start_frame + 30, (origin_x + 0.6, -6.5, 1.9)),
            (end_frame, (origin_x - 1.3, -5.9, 1.6)),
        ],
        target_keys=[(start_frame, (origin_x, 0.0, 0.15)), (end_frame, (origin_x + 0.1, 0.0, 0.25))],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.004,
        shake_scale=10.0,
        collection=col,
    )

    # Keep floating 35 KM/H text facing Cam_S02 cleanly
    trk = txt_obj.constraints.new(type="TRACK_TO")
    trk.target = cam
    trk.track_axis = "TRACK_Z"
    trk.up_axis = "UP_Y"
    return cam


# ---------------------------------------------------------------------------
# SHOT 3 (F121-F180): Amber Fresnel X-Ray Cutaway + Spinning Disc Mechanism
# ---------------------------------------------------------------------------
def build_shot3_xray_cutaway(origin_x=240.0, start_frame=121, end_frame=180):
    col = ensure_collection("Shot3_XRayCutaway")
    center = Vector((origin_x, 0.0, 1.2))

    # Enclosed pitch-black studio sphere (zero light bleed!)
    make_sphere(
        "S3_BlackStudio", radius=22.0, u_segs=24, v_segs=16,
        location=center, invert_normals=True, material=make_pure_black_mat(), collection=col
    )

    mat_xray = make_xray_amber_mat("Mat_S3_XRayAmber", color=(1.0, 0.45, 0.05), strength=3.5)
    mat_steel = make_principled_mat("Mat_S3_BrushedSteel", (0.72, 0.76, 0.82), roughness=0.24, metallic=0.92)
    mat_dark_metal = make_principled_mat("Mat_S3_DarkAlloy", (0.14, 0.16, 0.20), roughness=0.34, metallic=0.88)
    mat_plate = make_principled_mat("Mat_S3_PhotoPlate", (0.86, 0.88, 0.90), roughness=0.32, metallic=0.15)
    mat_cyan_led = make_emission_mat("Mat_S3_CyanDiode", (0.18, 0.95, 0.82), strength=8.0)

    gadget = create_empty("S3_GadgetRoot", location=center, collection=col)
    gadget.rotation_euler = (math.radians(10), math.radians(-14), math.radians(12))

    # Outer Translucent Amber X-Ray Tube Housing (oriented along X)
    make_cylinder(
        "S3_XRayTube", radius1=0.24, radius2=0.24, depth=1.18, segments=48, cap_ends=False,
        rotation=(0.0, math.radians(90), 0.0), material=mat_xray, parent=gadget, collection=col
    )
    # Front muzzle & rear cap collars in glowing amber X-ray
    for x_pos, r_out in ((-0.59, 0.265), (0.59, 0.255), (-0.22, 0.252), (0.22, 0.252)):
        make_ring_disc(
            f"S3_XRayCollar_{x_pos:.2f}", inner_r=0.22, outer_r=r_out, thickness=0.055, segments=48,
            location=(x_pos, 0.0, 0.0), rotation=(0.0, math.radians(90), 0.0),
            material=mat_xray, parent=gadget, collection=col
        )
    # Pistol-style handle & trigger housing below tube (X-ray translucent)
    make_box(
        "S3_XRayGrip", size=(0.14, 0.10, 0.34), bevel=0.025,
        location=(0.16, 0.0, -0.34), rotation=(0.0, math.radians(14), 0.0),
        material=mat_xray, parent=gadget, collection=col
    )

    # Opaque Internal Mechanical Assembly (vividly visible through X-ray shell!)
    make_cylinder(
        "S3_CentralAxle", radius1=0.032, radius2=0.032, depth=0.96, segments=24,
        rotation=(0.0, math.radians(90), 0.0), material=mat_steel, parent=gadget, collection=col
    )
    # Rear motor housing block & glowing strobe diode
    make_cylinder(
        "S3_MotorCore", radius1=0.13, radius2=0.13, depth=0.26, segments=32, bevel=0.015,
        location=(0.34, 0.0, 0.0), rotation=(0.0, math.radians(90), 0.0),
        material=mat_dark_metal, parent=gadget, collection=col
    )
    make_sphere(
        "S3_StrobeLED", radius=0.048, location=(-0.44, 0.0, 0.0),
        material=mat_cyan_led, parent=gadget, collection=col
    )

    # High-Speed Spinning Notched Disc (fast spin -> bullet-time slow-mo!)
    rotor = create_empty("S3_SpinRotor", location=(-0.06, 0.0, 0.0), parent=gadget, collection=col)
    make_cylinder(
        "S3_MainDisc", radius1=0.185, radius2=0.185, depth=0.022, segments=48, bevel=0.004,
        rotation=(0.0, math.radians(90), 0.0), material=mat_steel, parent=rotor, collection=col
    )
    # Center hub nut
    make_cylinder(
        "S3_HubNut", radius1=0.055, radius2=0.055, depth=0.052, segments=6,
        rotation=(0.0, math.radians(90), 0.0), material=mat_dark_metal, parent=rotor, collection=col
    )
    # 8 precision perimeter gear teeth + embedded photo plate target so spin speed reads cleanly
    for i in range(8):
        ang = (2.0 * math.pi * i) / 8.0
        make_box(
            f"S3_Tooth_{i}", size=(0.028, 0.026, 0.038), bevel=0.003,
            location=(0.0, math.cos(ang) * 0.185, math.sin(ang) * 0.185),
            rotation=(ang, 0.0, 0.0), material=mat_dark_metal, parent=rotor, collection=col
        )
    make_box(
        "S3_PhotoCard", size=(0.026, 0.085, 0.105), bevel=0.002,
        location=(0.0, 0.0, 0.10), material=mat_plate, parent=rotor, collection=col
    )
    make_sphere("S3_PhotoSilhouette", radius=0.024, location=(-0.014, 0.0, 0.105), material=mat_dark_metal, parent=rotor, collection=col)

    # Fast spin F121-145, then dramatic bullet-time deceleration F146-180
    rotor.rotation_euler.x = 0.0
    rotor.keyframe_insert("rotation_euler", frame=start_frame)
    rotor.rotation_euler.x = math.radians(1440.0)
    rotor.keyframe_insert("rotation_euler", frame=start_frame + 26)
    rotor.rotation_euler.x = math.radians(1560.0)
    rotor.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(rotor, "BEZIER")

    # Crisp studio top/rim lights isolating the steel mechanism
    add_light("S3_TopKey", "AREA", location=(origin_x, -0.6, 3.2), energy=260.0, color=(1.0, 0.96, 0.90), size=1.4, target=center, collection=col)
    add_light("S3_SideRim", "AREA", location=(origin_x - 2.2, 1.4, 1.6), energy=180.0, color=(1.0, 0.72, 0.38), size=1.2, target=center, collection=col)
    add_light("S3_CoolFill", "AREA", location=(origin_x + 2.0, -1.8, 0.8), energy=95.0, color=(0.55, 0.85, 1.0), size=1.0, target=center, collection=col)

    # 50mm smooth studio 38-degree orbit
    cam, _, _ = create_shot_camera(
        "Cam_S03",
        lens=50.0,
        pos_keys=[
            (start_frame, (origin_x - 0.95, -2.15, 1.48)),
            (start_frame + 30, (origin_x - 0.10, -2.05, 1.32)),
            (end_frame, (origin_x + 0.82, -1.95, 1.24)),
        ],
        target_keys=[(start_frame, center), (end_frame, center)],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.003,
        shake_scale=10.0,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 4 (F181-F240): Red-Alarm Concrete Corridor + Debris Shatter + Monster
# ---------------------------------------------------------------------------
def build_shot4_corridor_breach(origin_x=360.0, start_frame=181, end_frame=240):
    col = ensure_collection("Shot4_CorridorBreach")
    breach_frame = start_frame + 19  # Frame 200!

    mat_concrete = make_concrete_mat("Mat_S4_Concrete", tint=(0.13, 0.14, 0.16))
    mat_floor = make_concrete_mat("Mat_S4_Floor", tint=(0.09, 0.10, 0.12))
    mat_steel = make_principled_mat("Mat_S4_Steel", (0.20, 0.22, 0.26), roughness=0.35, metallic=0.85)
    mat_caution = make_principled_mat("Mat_S4_Yellow", (0.85, 0.62, 0.06), roughness=0.45)
    mat_strip = make_emission_mat("Mat_S4_CeilingStrip", (0.88, 0.94, 1.0), strength=6.5)
    mat_red_beacon = make_emission_mat("Mat_S4_RedBeacon", (1.0, 0.08, 0.08), strength=14.0)
    mat_dust = make_principled_mat("Mat_S4_Dust", (0.36, 0.34, 0.34), roughness=0.95, alpha=0.42)

    # Enclosed concrete tunnel (width=4.4m, height=3.4m, length=22m, Y from -6 to +16)
    make_box("S4_Floor", size=(4.6, 22.0, 0.15), location=(origin_x, 5.0, -0.075), material=mat_floor, collection=col)
    make_box("S4_Ceiling", size=(4.6, 22.0, 0.15), location=(origin_x, 5.0, 3.475), material=mat_concrete, collection=col)
    make_box("S4_WallL", size=(0.18, 22.0, 3.5), location=(origin_x - 2.25, 5.0, 1.7), material=mat_concrete, collection=col)
    make_box("S4_WallR", size=(0.18, 22.0, 3.5), location=(origin_x + 2.25, 5.0, 1.7), material=mat_concrete, collection=col)
    make_box("S4_EndWall", size=(4.6, 0.20, 3.5), location=(origin_x, 15.8, 1.7), material=mat_concrete, collection=col)
    make_box("S4_RearWall", size=(4.6, 0.20, 3.5), location=(origin_x, -5.8, 1.7), material=mat_concrete, collection=col)

    # Structural wall ribs, overhead fluorescent strips, floor caution lines & red alarm beacons
    for idx, y_pos in enumerate((-2.0, 1.5, 5.0, 8.5, 12.0)):
        # Pillars & ceiling beam
        make_box(f"S4_PillarL_{idx}", size=(0.28, 0.32, 3.4), bevel=0.02, location=(origin_x - 2.08, y_pos, 1.7), material=mat_steel, collection=col)
        make_box(f"S4_PillarR_{idx}", size=(0.28, 0.32, 3.4), bevel=0.02, location=(origin_x + 2.08, y_pos, 1.7), material=mat_steel, collection=col)
        make_box(f"S4_Beam_{idx}", size=(4.4, 0.32, 0.24), bevel=0.02, location=(origin_x, y_pos, 3.28), material=mat_steel, collection=col)
        # Overhead white strip light
        make_box(f"S4_Strip_{idx}", size=(1.6, 0.14, 0.04), location=(origin_x, y_pos + 1.4, 3.36), material=mat_strip, collection=col)
        # Floor caution trim along edges
        make_box(f"S4_WarnL_{idx}", size=(0.10, 2.2, 0.008), location=(origin_x - 1.78, y_pos + 1.4, 0.004), material=mat_caution, collection=col)
        make_box(f"S4_WarnR_{idx}", size=(0.10, 2.2, 0.008), location=(origin_x + 1.78, y_pos + 1.4, 0.004), material=mat_caution, collection=col)

    # Pulsing Crimson Alarm Beacons & Lights
    for b_idx, (bx, by) in enumerate(((-2.05, 0.2), (2.05, 3.6), (-2.05, 7.2))):
        make_sphere(f"S4_Beacon_{b_idx}", radius=0.09, location=(origin_x + bx, by, 2.75), material=mat_red_beacon, collection=col)
        red_l = add_light(
            f"S4_RedAlarm_{b_idx}", "POINT", location=(origin_x + bx * 0.88, by, 2.68),
            energy=220.0, color=(1.0, 0.06, 0.06), size=0.18, collection=col
        )
        # Strobe pulse keyframes across the shot
        for step, f in enumerate(range(start_frame, end_frame + 1, 6)):
            red_l.data.energy = 320.0 if ((step + b_idx) % 2 == 0) else 45.0
            red_l.data.keyframe_insert("energy", frame=f)

    # Subtle cool overhead corridor fill
    add_light("S4_TopFill1", "AREA", location=(origin_x, 0.5, 3.1), energy=55.0, color=(0.75, 0.85, 1.0), size=1.4, target=(origin_x, 1.5, 0.0), collection=col)
    add_light("S4_BackRim", "AREA", location=(origin_x, 8.0, 2.6), energy=220.0, color=(1.0, 0.18, 0.14), size=2.2, target=(origin_x, 4.0, 1.4), collection=col)

    # Containment Wall Barrier at Y = 4.4m (intact until Frame 199, shattered at Frame 200!)
    intact_wall = make_box(
        "S4_IntactBarrier", size=(4.2, 0.34, 3.3), bevel=0.02,
        location=(origin_x, 4.4, 1.65), material=mat_concrete, collection=col
    )
    set_visibility_window(intact_wall, start_frame, breach_frame - 1)

    # Outer broken frame left standing after breach (shows jagged opening)
    frame_left = make_box("S4_BreachFrameL", size=(0.95, 0.36, 3.3), bevel=0.03, location=(origin_x - 1.65, 4.4, 1.65), material=mat_concrete, collection=col)
    frame_right = make_box("S4_BreachFrameR", size=(0.95, 0.36, 3.3), bevel=0.03, location=(origin_x + 1.65, 4.4, 1.65), material=mat_concrete, collection=col)
    frame_top = make_box("S4_BreachFrameT", size=(2.5, 0.36, 0.62), bevel=0.03, location=(origin_x, 4.4, 3.05), material=mat_concrete, collection=col)
    for part in (frame_left, frame_right, frame_top):
        set_visibility_window(part, breach_frame, end_frame)

    # 24 Beveled Concrete Debris Chunks bursting outward along ballistic gravity arcs
    rng = random.Random(9604)
    for i in range(24):
        sx = rng.uniform(0.16, 0.44)
        sy = rng.uniform(0.14, 0.32)
        sz = rng.uniform(0.16, 0.42)
        p0 = Vector((
            origin_x + rng.uniform(-1.05, 1.05),
            4.32 + rng.uniform(-0.12, 0.12),
            rng.uniform(0.35, 2.55),
        ))
        vel = Vector((
            rng.uniform(-2.6, 2.6),
            rng.uniform(-9.5, -4.5),  # Blasts aggressively toward camera (-Y)!
            rng.uniform(0.8, 4.6),
        ))
        rot_speed = Vector((rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(-10, 10)))

        chunk = make_box(
            f"S4_Debris_{i:02d}", size=(sx, sy, sz), bevel=0.025,
            location=p0, material=mat_concrete, smooth=False, collection=col
        )
        set_visibility_window(chunk, breach_frame, end_frame)

        for f in range(breach_frame, end_frame + 1, 3):
            dt = (f - breach_frame) / 30.0
            pos = p0 + vel * dt + Vector((0.0, 0.0, -4.9 * dt * dt))
            if pos.z < sz * 0.45:
                pos.z = sz * 0.45
            chunk.location = pos
            chunk.rotation_euler = (rot_speed.x * dt, rot_speed.y * dt, rot_speed.z * dt)
            chunk.keyframe_insert("location", frame=f)
            chunk.keyframe_insert("rotation_euler", frame=f)

    # Expanding translucent dust puffs + 3-frame impact flash light at Frame 200
    impact_flash = add_light("S4_ImpactFlash", "POINT", location=(origin_x, 3.8, 1.6), energy=0.0, color=(1.0, 0.72, 0.45), size=0.6, collection=col)
    impact_flash.data.energy = 0.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame - 1)
    impact_flash.data.energy = 1800.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame)
    impact_flash.data.energy = 0.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame + 4)

    for d_idx in range(7):
        puff = make_sphere(
            f"S4_DustPuff_{d_idx}", radius=0.45, u_segs=14, v_segs=10,
            location=(origin_x + rng.uniform(-0.9, 0.9), 4.1, rng.uniform(0.5, 2.2)),
            material=mat_dust, collection=col
        )
        set_visibility_window(puff, breach_frame, end_frame)
        puff.scale = (0.35, 0.35, 0.35)
        puff.keyframe_insert("scale", frame=breach_frame)
        puff.scale = (2.1, 2.4, 1.8)
        puff.keyframe_insert("scale", frame=min(end_frame, breach_frame + 22))
        puff.location.y = 4.1
        puff.keyframe_insert("location", frame=breach_frame)
        puff.location.y = 1.6 + rng.uniform(-0.6, 0.6)
        puff.keyframe_insert("location", frame=end_frame)

    # Gaunt Towering Monster lunging through the breach
    monster = build_monster("Monster_S4", location=(origin_x, 5.6, 0.0), rotation_z=0.0, collection=col)
    animate_monster_breach(monster, origin_x=origin_x, breach_frame=breach_frame, end_frame=end_frame)

    # 28mm wide dramatic low-angle tracking camera + heavy impact camera shake at Frame 200!
    cam, _, _ = create_shot_camera(
        "Cam_S04",
        lens=28.0,
        pos_keys=[
            (start_frame, (origin_x + 0.15, -1.6, 1.05)),
            (breach_frame, (origin_x, -2.0, 1.00)),
            (end_frame, (origin_x - 0.12, -2.65, 1.12)),
        ],
        target_keys=[
            (start_frame, (origin_x, 4.4, 1.55)),
            (end_frame, (origin_x, 2.0, 1.62)),
        ],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.008,
        shake_scale=7.0,
        impact_shake=(breach_frame, breach_frame + 22, 0.036, 2.4),
        collection=col,
    )
    return cam
