"""environments_and_vfx.py — Upgraded 4 isolated cinematic sets + Blender Reference Turnaround Stage."""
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
    make_uv_earth_sphere,
    make_cylinder,
    make_ring_disc,
    make_jagged_rock,
    make_quad_uv,
    make_tube_along_points,
    disable_shadow,
    load_bold_font,
    set_interpolation,
    set_visibility_window,
    link_obj,
)
from materials_and_lighting import (
    make_principled_mat,
    make_fabric_mat,
    make_emission_mat,
    make_pure_black_mat,
    make_xray_amber_mat,
    make_earth_texture_mat,
    make_atmosphere_halo_mat,
    make_starfield_mat,
    make_concrete_mat,
    make_smoke_card_mat,
    add_light,
)
from characters_and_rigs import (
    build_hero,
    build_monster,
    animate_hero_phone_reaction,
    animate_monster_breach,
)


# ---------------------------------------------------------------------------
# SHOT 1 (F1-F60): Night Bedroom + Sculpted Hero + Controlled Phone Lighting
# ---------------------------------------------------------------------------
def build_shot1_night_room(origin_x=0.0, start_frame=1, end_frame=60):
    col = ensure_collection("Shot1_NightRoom")

    mat_wall = make_principled_mat("Mat_S1_Wall", (0.075, 0.088, 0.125), roughness=0.82)
    mat_trim = make_principled_mat("Mat_S1_Trim", (0.045, 0.052, 0.075), roughness=0.55)
    mat_floor = make_principled_mat("Mat_S1_Floor", (0.10, 0.072, 0.052), roughness=0.45)
    mat_desk = make_principled_mat("Mat_S1_Desk", (0.13, 0.088, 0.060), roughness=0.42)
    mat_bed = make_fabric_mat("Mat_S1_Blanket", (0.09, 0.12, 0.18), roughness=0.80)
    mat_pillow = make_fabric_mat("Mat_S1_Pillow", (0.16, 0.18, 0.24), roughness=0.78)
    mat_curtain = make_fabric_mat("Mat_S1_Curtain", (0.06, 0.075, 0.11), roughness=0.85)
    mat_win = make_emission_mat("Mat_S1_NightSky", (0.05, 0.10, 0.24), strength=1.25)
    mat_mon_glow = make_emission_mat("Mat_S1_MonitorGlow", (0.12, 0.28, 0.55), strength=1.4)
    mat_lamp = make_emission_mat("Mat_S1_WarmLamp", (1.0, 0.62, 0.26), strength=3.6)
    mat_metal = make_principled_mat("Mat_S1_Metal", (0.07, 0.075, 0.085), roughness=0.30, metallic=0.85)

    # Enclosed bedroom (4.8m x 5.2m x 3.0m)
    make_box("S1_Floor", size=(4.8, 5.2, 0.12), location=(origin_x, 0.0, -0.06), material=mat_floor, collection=col)
    make_box("S1_Ceiling", size=(4.8, 5.2, 0.12), location=(origin_x, 0.0, 3.06), material=mat_wall, collection=col)
    make_box("S1_BackWall", size=(4.8, 0.16, 3.0), location=(origin_x, 2.5, 1.5), material=mat_wall, collection=col)
    make_box("S1_FrontWall", size=(4.8, 0.16, 3.0), location=(origin_x, -2.5, 1.5), material=mat_wall, collection=col)
    make_box("S1_LeftWall", size=(0.16, 5.2, 3.0), location=(origin_x - 2.4, 0.0, 1.5), material=mat_wall, collection=col)
    make_box("S1_RightWall", size=(0.16, 5.2, 3.0), location=(origin_x + 2.4, 0.0, 1.5), material=mat_wall, collection=col)
    # Baseboard trim
    make_box("S1_Baseboard", size=(4.6, 0.04, 0.14), location=(origin_x, 2.40, 0.07), material=mat_trim, collection=col)

    # Recessed night window + mullions + soft curtain folds (left background)
    make_box("S1_WindowSky", size=(1.45, 0.04, 1.40), location=(origin_x - 0.85, 2.41, 1.75), material=mat_win, collection=col)
    make_box("S1_WinFrameT", size=(1.55, 0.09, 0.07), location=(origin_x - 0.85, 2.38, 2.46), material=mat_trim, collection=col)
    make_box("S1_WinFrameB", size=(1.55, 0.11, 0.07), location=(origin_x - 0.85, 2.37, 1.04), material=mat_trim, collection=col)
    make_box("S1_WinBarV", size=(0.05, 0.08, 1.42), location=(origin_x - 0.85, 2.38, 1.75), material=mat_trim, collection=col)
    make_box("S1_WinBarH", size=(1.48, 0.08, 0.05), location=(origin_x - 0.85, 2.38, 1.75), material=mat_trim, collection=col)
    make_box("S1_CurtainRod", size=(2.0, 0.03, 0.03), location=(origin_x - 0.85, 2.30, 2.56), material=mat_metal, collection=col)
    for cx in (-1.62, -0.08):
        make_cylinder(f"S1_Curtain_{cx:.2f}", radius1=0.14, radius2=0.12, depth=2.35, segments=16,
                      location=(origin_x + cx, 2.28, 1.38), material=mat_curtain, collection=col)

    # Background bed + desk + warm practical desk lamp (right background depth!)
    make_box("S1_BedBase", size=(1.4, 1.9, 0.42), bevel=0.04, location=(origin_x + 1.45, 1.35, 0.24), material=mat_bed, collection=col)
    make_box("S1_Pillow", size=(0.85, 0.45, 0.14), bevel=0.05, location=(origin_x + 1.45, 2.02, 0.50), material=mat_pillow, collection=col)
    make_box("S1_DeskTop", size=(1.25, 0.58, 0.05), bevel=0.01, location=(origin_x + 0.80, 2.10, 0.78), material=mat_desk, collection=col)
    make_box("S1_Monitor", size=(0.62, 0.03, 0.36), bevel=0.008, location=(origin_x + 0.65, 2.22, 1.12), material=mat_metal, collection=col)
    make_box("S1_MonScreen", size=(0.58, 0.008, 0.32), location=(origin_x + 0.65, 2.20, 1.12), material=mat_mon_glow, collection=col)
    make_cylinder("S1_LampStem", radius1=0.015, radius2=0.015, depth=0.32, location=(origin_x + 1.24, 2.12, 0.96), material=mat_metal, collection=col)
    make_cylinder("S1_LampShade", radius1=0.12, radius2=0.075, depth=0.15, location=(origin_x + 1.24, 2.12, 1.16), material=mat_lamp, collection=col)

    # Sculpted Hero rotated slightly 3/4 (-16 deg) for dynamic silhouette & visible electric-blue stripes!
    hero = build_hero("Hero_S1", location=(origin_x, 0.15, 0.0), rotation_z=math.radians(-16), holding_phone=True, collection=col)
    animate_hero_phone_reaction(hero, start_frame=start_frame, end_frame=end_frame)

    # FIXED LIGHTING: Soft controlled 2.2W->4.2W cyan phone glow (ZERO white chin blowout!)
    phone_key = add_light(
        "S1_PhoneKey", "AREA", location=(origin_x + 0.08, -0.22, 1.26),
        energy=2.2, color=(0.68, 0.86, 1.0), size=0.26,
        target=(origin_x, 0.15, 1.56), collection=col
    )
    phone_key.data.energy = 2.2
    phone_key.data.keyframe_insert("energy", frame=start_frame)
    phone_key.data.energy = 2.4
    phone_key.data.keyframe_insert("energy", frame=start_frame + 33)
    phone_key.data.energy = 4.6
    phone_key.data.keyframe_insert("energy", frame=start_frame + 38)
    phone_key.data.energy = 3.2
    phone_key.data.keyframe_insert("energy", frame=end_frame)

    # Cool blue window moonlight rim light separating Hero's shoulders & spiky hair
    add_light("S1_MoonRim", "AREA", location=(origin_x - 1.15, 1.65, 2.15),
              energy=48.0, color=(0.30, 0.58, 1.0), size=1.1,
              target=(origin_x, 0.15, 1.48), collection=col)
    # Soft front ambient fill so hoodie fabric & facial details read cleanly without harsh black shadows
    add_light("S1_SoftKeyFill", "AREA", location=(origin_x + 1.25, -1.55, 2.05),
              energy=16.0, color=(0.55, 0.68, 0.92), size=1.8,
              target=(origin_x, 0.15, 1.45), collection=col)
    # Warm practical desk lamp bounce in background
    add_light("S1_WarmLampLight", "POINT", location=(origin_x + 1.24, 2.05, 1.10),
              energy=22.0, color=(1.0, 0.58, 0.24), size=0.20, collection=col)

    # 45mm portrait lens with subtle shallow depth of field focused on Hero's eyes
    cam, _, _ = create_shot_camera(
        "Cam_S01",
        lens=45.0,
        pos_keys=[(start_frame, (origin_x + 0.34, -1.78, 1.56)), (end_frame, (origin_x + 0.22, -1.42, 1.54))],
        target_keys=[(start_frame, (origin_x, 0.14, 1.44)), (end_frame, (origin_x, 0.14, 1.47))],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.006,
        shake_scale=9.0,
        dof_focus_dist=1.78,
        dof_fstop=2.8,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 2 (F61-F120): Real-Continent 3D Earth Globe + Geodesic Arc + Radar Rings
# ---------------------------------------------------------------------------
def _earth_latlon_vec(lat_deg, lon_deg, radius):
    """EXACT match to make_uv_earth_sphere(): lon=0 faces -Y (camera), lon=-90 is -X (left), lon=+90 is +X (right)."""
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    return Vector((
        radius * math.cos(lat) * math.sin(lon),
        -radius * math.cos(lat) * math.cos(lon),
        radius * math.sin(lat),
    ))


def _build_geodesic_arc(name, p0, p1, radius, lift, color, start_frame, end_frame, col, bevel=0.024):
    curve_data = bpy.data.curves.new(name=name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = bevel
    curve_data.bevel_resolution = 5
    curve_data.bevel_factor_mapping_end = "SPLINE"

    steps = 40
    spline = curve_data.splines.new("POLY")
    spline.points.add(steps)
    v0 = p0.normalized()
    v1 = p1.normalized()
    for i in range(steps + 1):
        t = i / steps
        v = v0.slerp(v1, t).normalized()
        r = radius + math.sin(math.pi * t) * lift
        pt = v * r
        spline.points[i].co = (pt.x, pt.y, pt.z, 1.0)

    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(make_emission_mat(f"Mat_{name}", color, strength=5.5))
    disable_shadow(obj)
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

    # Deep black starry space enclosure
    make_sphere("S2_StarDome", radius=32.0, u_segs=32, v_segs=20,
                location=center, invert_normals=True, material=make_starfield_mat(), collection=col)

    globe_rig = create_empty("S2_GlobeRig", location=center, collection=col)

    # Real recognizable stylized Earth continents (zero seam lines!)
    make_uv_earth_sphere("S2_Earth", radius=radius, lon_segs=96, lat_segs=48,
                         material=make_earth_texture_mat(), parent=globe_rig, collection=col)
    atmo = make_sphere("S2_Atmosphere", radius=radius + 0.075, u_segs=48, v_segs=24,
                       material=make_atmosphere_halo_mat(), parent=globe_rig, collection=col)
    disable_shadow(atmo)

    # Coral-red arc from North America (New York ~41N, -74W) cleanly across Atlantic to Europe (Paris ~48N, 3E)
    p_ny = _earth_latlon_vec(41.0, -74.0, radius)
    p_eu = _earth_latlon_vec(48.0, 5.0, radius)
    arc_red = _build_geodesic_arc(
        "S2_RedArc", p_ny, p_eu, radius, lift=0.42,
        color=(1.0, 0.24, 0.18), start_frame=start_frame + 4, end_frame=start_frame + 36, col=col, bevel=0.024
    )
    arc_red.parent = globe_rig

    # Glowing coral-red beacon & 3 crisp pulsing radar target rings hovering tangent over Europe!
    mat_red = make_emission_mat("Mat_S2_TargetRed", (1.0, 0.22, 0.16), strength=5.2)
    n_eu = p_eu.normalized()
    ring_rot = n_eu.to_track_quat("Z", "Y").to_euler()
    ring_pos = n_eu * (radius + 0.045)

    dot = make_sphere("S2_TargetDot", radius=0.055, location=ring_pos, material=mat_red, parent=globe_rig, collection=col)
    disable_shadow(dot)

    for idx in range(3):
        ring = make_ring_disc(
            f"S2_RadarRing_{idx}", inner_r=0.14, outer_r=0.175, thickness=0.008, segments=48,
            location=ring_pos, rotation=ring_rot, material=mat_red, parent=globe_rig, collection=col
        )
        disable_shadow(ring)
        pf0 = start_frame + 26 + idx * 8
        ring.scale = (0.12, 0.12, 1.0)
        ring.keyframe_insert("scale", frame=pf0)
        ring.scale = (1.85 + idx * 0.45, 1.85 + idx * 0.45, 1.0)
        ring.keyframe_insert("scale", frame=min(end_frame, pf0 + 20))
        set_interpolation(ring, "BEZIER")

    # FIXED "35 KM/H": Compact size (0.14), safely inside frame, bold system font, ZERO shadow casting!
    bold_font = load_bold_font()
    txt_data = bpy.data.curves.new(name="S2_SpeedText", type="FONT")
    txt_data.body = "35 KM/H"
    txt_data.align_x = "CENTER"
    txt_data.align_y = "CENTER"
    txt_data.size = 0.145
    txt_data.extrude = 0.005
    if bold_font is not None:
        txt_data.font = bold_font
    txt_obj = bpy.data.objects.new("S2_SpeedText", txt_data)
    txt_obj.data.materials.append(make_emission_mat("Mat_S2_WhiteText", (1.0, 1.0, 1.0), strength=0.95))
    disable_shadow(txt_obj)
    txt_obj.parent = globe_rig
    apex_dir = (p_ny.normalized() * 0.35 + p_eu.normalized() * 0.65).normalized()
    txt_obj.location = apex_dir * (radius + 0.56) + Vector((0.15, 0.0, 0.20))
    link_obj(txt_obj, col)

    # Rotate globe so North Atlantic / Americas / Europe / Africa sit proudly center-frame!
    globe_rig.rotation_euler = (math.radians(-16), 0.0, math.radians(-22))
    globe_rig.keyframe_insert("rotation_euler", frame=start_frame)
    globe_rig.rotation_euler = (math.radians(-18), 0.0, math.radians(-8))
    globe_rig.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(globe_rig, "LINEAR")

    # Crisp space sunlight + soft cyan atmospheric rim light
    add_light("S2_Sun", "AREA", location=(origin_x - 4.5, -7.8, 4.5), energy=950.0, color=(1.0, 0.97, 0.92), size=4.5, target=center, collection=col)
    add_light("S2_CyanRim", "AREA", location=(origin_x + 5.5, 4.5, 2.5), energy=360.0, color=(0.24, 0.72, 1.0), size=3.5, target=center, collection=col)

    # 50mm pulled cleanly back (~7.8m) so entire Earth sits framed inside 9:16 with generous space!
    cam, _, _ = create_shot_camera(
        "Cam_S02",
        lens=50.0,
        pos_keys=[
            (start_frame, (origin_x - 1.2, -7.9, 1.6)),
            (start_frame + 30, (origin_x - 0.3, -7.4, 1.4)),
            (end_frame, (origin_x + 0.6, -7.0, 1.2)),
        ],
        target_keys=[(start_frame, (origin_x, 0.0, 0.10)), (end_frame, (origin_x, 0.0, 0.18))],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.003,
        shake_scale=10.0,
        collection=col,
    )
    trk = txt_obj.constraints.new(type="TRACK_TO")
    trk.target = cam
    trk.track_axis = "TRACK_Z"
    trk.up_axis = "UP_Y"
    return cam


# ---------------------------------------------------------------------------
# SHOT 3 (F121-F180): Crystal-Clear Amber Fresnel X-Ray + Precision Steel Gear
# ---------------------------------------------------------------------------
def build_shot3_xray_cutaway(origin_x=240.0, start_frame=121, end_frame=180):
    col = ensure_collection("Shot3_XRayCutaway")
    center = Vector((origin_x, 0.0, 1.2))

    # Pure pitch-black enclosed studio dome
    make_sphere("S3_BlackStudio", radius=22.0, u_segs=24, v_segs=16,
                location=center, invert_normals=True, material=make_pure_black_mat(), collection=col)

    mat_xray = make_xray_amber_mat("Mat_S3_XRayGlass", color=(1.0, 0.44, 0.04), strength=2.3)
    mat_xray_rib = make_xray_amber_mat("Mat_S3_XRayRib", color=(1.0, 0.56, 0.12), strength=3.0)
    mat_steel = make_principled_mat("Mat_S3_BrushedSteel", (0.76, 0.80, 0.86), roughness=0.20, metallic=0.95)
    mat_dark_steel = make_principled_mat("Mat_S3_DarkAlloy", (0.16, 0.18, 0.22), roughness=0.30, metallic=0.90)
    mat_brass = make_principled_mat("Mat_S3_BearingBrass", (0.78, 0.60, 0.26), roughness=0.25, metallic=0.92)
    mat_plate = make_principled_mat("Mat_S3_PhotoCard", (0.86, 0.88, 0.90), roughness=0.32, metallic=0.10)
    mat_cyan_led = make_emission_mat("Mat_S3_CyanStrobe", (0.18, 0.95, 0.92), strength=6.5)

    gadget = create_empty("S3_GadgetRoot", location=center, collection=col)
    # Tilted diagonally so entire cylindrical launcher fits cleanly inside vertical 9:16 frame!
    gadget.rotation_euler = (math.radians(14), math.radians(-28), math.radians(16))

    # 1) Crystal-Clear Outer Translucent Amber X-Ray Tube Housing (compact 1.02m length)
    tube = make_cylinder(
        "S3_XRayShell", radius1=0.23, radius2=0.23, depth=1.02, segments=64, cap_ends=False,
        rotation=(0.0, math.radians(90), 0.0), material=mat_xray, parent=gadget, collection=col
    )
    disable_shadow(tube)
    # Machined X-ray muzzle ring, breech ring & structural structural ribs
    for x_pos, r_in, r_out, th in (
        (-0.51, 0.195, 0.255, 0.065),
        (0.51,  0.195, 0.252, 0.065),
        (-0.24, 0.228, 0.244, 0.025),
        (0.24,  0.228, 0.244, 0.025),
    ):
        r_obj = make_ring_disc(
            f"S3_XRayRing_{x_pos:.2f}", inner_r=r_in, outer_r=r_out, thickness=th, segments=48,
            location=(x_pos, 0.0, 0.0), rotation=(0.0, math.radians(90), 0.0),
            material=mat_xray_rib, parent=gadget, collection=col
        )
        disable_shadow(r_obj)
    # 4 lengthwise translucent X-ray guide rails around shell
    for k in range(4):
        ang = k * (math.pi * 0.5) + math.pi * 0.25
        rail = make_box(
            f"S3_XRayRail_{k}", size=(0.94, 0.018, 0.018), bevel=0.004,
            location=(0.0, math.cos(ang) * 0.232, math.sin(ang) * 0.232),
            material=mat_xray_rib, parent=gadget, collection=col
        )
        disable_shadow(rail)

    # 2) High-Detail Opaque Machined Steel Internal Mechanism (Pops crisply inside X-ray shell!)
    # Multi-stepped central drive shaft + bearing collars
    make_cylinder("S3_ShaftCore", radius1=0.036, radius2=0.036, depth=0.88, segments=32,
                  rotation=(0.0, math.radians(90), 0.0), material=mat_steel, parent=gadget, collection=col)
    for x_c, rad, dp, mat in (
        (-0.34, 0.062, 0.055, mat_dark_steel),
        (-0.24, 0.052, 0.042, mat_brass),
        (0.18,  0.068, 0.060, mat_dark_steel),
        (0.35,  0.135, 0.220, mat_dark_steel),
    ):
        make_cylinder(f"S3_Collar_{x_c:.2f}", radius1=rad, radius2=rad, depth=dp, segments=32, bevel=0.006,
                      location=(x_c, 0.0, 0.0), rotation=(0.0, math.radians(90), 0.0),
                      material=mat, parent=gadget, collection=col)
    # Front muzzle optic ring + glowing cyan strobe emitter diode
    make_ring_disc("S3_FrontOptic", inner_r=0.045, outer_r=0.095, thickness=0.045, segments=32,
                   location=(-0.44, 0.0, 0.0), rotation=(0.0, math.radians(90), 0.0),
                   material=mat_dark_steel, parent=gadget, collection=col)
    led = make_sphere("S3_CyanLED", radius=0.036, location=(-0.44, -0.095, -0.04),
                      material=mat_cyan_led, parent=gadget, collection=col)
    disable_shadow(led)

    # 3) Precision Machined Spoked Gear Rotor Wheel (Fast spin -> Bullet-Time Slow-Mo!)
    rotor = create_empty("S3_SpinRotor", location=(-0.03, 0.0, 0.0), parent=gadget, collection=col)
    # Outer precision gear rim ring + inner hub
    make_ring_disc("S3_GearRim", inner_r=0.118, outer_r=0.172, thickness=0.026, segments=48,
                   rotation=(0.0, math.radians(90), 0.0), material=mat_steel, parent=rotor, collection=col)
    make_cylinder("S3_GearHub", radius1=0.068, radius2=0.068, depth=0.048, segments=24, bevel=0.005,
                  rotation=(0.0, math.radians(90), 0.0), material=mat_steel, parent=rotor, collection=col)
    make_cylinder("S3_HexNut", radius1=0.048, radius2=0.048, depth=0.062, segments=6,
                  rotation=(0.0, math.radians(90), 0.0), material=mat_dark_steel, parent=rotor, collection=col)
    # 6 Radial structural spokes connecting hub to rim
    for s_i in range(6):
        ang = (2.0 * math.pi * s_i) / 6.0
        make_box(f"S3_Spoke_{s_i}", size=(0.020, 0.022, 0.135), bevel=0.003,
                 location=(0.0, math.cos(ang) * 0.092, math.sin(ang) * 0.092),
                 rotation=(ang + math.pi * 0.5, 0.0, 0.0), material=mat_dark_steel, parent=rotor, collection=col)
    # 16 Precision Machined Beveled Gear Teeth around outer rim
    for t_i in range(16):
        ang = (2.0 * math.pi * t_i) / 16.0
        make_box(f"S3_Tooth_{t_i:02d}", size=(0.024, 0.018, 0.026), bevel=0.003,
                 location=(0.0, math.cos(ang) * 0.180, math.sin(ang) * 0.180),
                 rotation=(ang + math.pi * 0.5, 0.0, 0.0), material=mat_steel, parent=rotor, collection=col)
    # Mounted miniature monochrome photo plate on rotor
    make_box("S3_PhotoCard", size=(0.028, 0.062, 0.078), bevel=0.002,
             location=(0.0, 0.0, 0.118), material=mat_plate, parent=rotor, collection=col)
    make_sphere("S3_PhotoMark", radius=0.018, location=(-0.015, 0.0, 0.122),
                material=mat_dark_steel, parent=rotor, collection=col)

    # Fast turbine spin F121-145, smoothly slowing into dramatic bullet-time F146-180
    rotor.rotation_euler.x = 0.0
    rotor.keyframe_insert("rotation_euler", frame=start_frame)
    rotor.rotation_euler.x = math.radians(1440.0)
    rotor.keyframe_insert("rotation_euler", frame=start_frame + 26)
    rotor.rotation_euler.x = math.radians(1560.0)
    rotor.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(rotor, "BEZIER")

    # Crisp studio top-key + warm rim + cool metallic fill
    add_light("S3_TopKey", "AREA", location=(origin_x, -0.5, 3.2), energy=260.0, color=(1.0, 0.97, 0.92), size=1.2, target=center, collection=col)
    add_light("S3_WarmRim", "AREA", location=(origin_x - 2.2, 1.4, 1.8), energy=190.0, color=(1.0, 0.65, 0.25), size=1.0, target=center, collection=col)
    add_light("S3_CyanFill", "AREA", location=(origin_x + 2.0, -1.8, 0.9), energy=120.0, color=(0.45, 0.85, 1.0), size=1.0, target=center, collection=col)

    # 50mm studio orbit pulled slightly back (~2.75m) so ENTIRE X-ray tube stays cleanly inside 9:16 frame!
    cam, _, _ = create_shot_camera(
        "Cam_S03",
        lens=50.0,
        pos_keys=[
            (start_frame, (origin_x - 1.15, -2.55, 1.50)),
            (start_frame + 30, (origin_x - 0.10, -2.50, 1.32)),
            (end_frame, (origin_x + 1.05, -2.42, 1.24)),
        ],
        target_keys=[(start_frame, center), (end_frame, center)],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.0025,
        shake_scale=10.0,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 4 (F181-F240): Red-Alarm Concrete Corridor + Jagged Shards + Wispy Smoke + Monster
# ---------------------------------------------------------------------------
def build_shot4_corridor_breach(origin_x=360.0, start_frame=181, end_frame=240):
    col = ensure_collection("Shot4_CorridorBreach")
    breach_frame = start_frame + 19  # Frame 200

    mat_concrete = make_concrete_mat("Mat_S4_Concrete", tint=(0.14, 0.145, 0.16), wet_puddles=False)
    mat_floor = make_concrete_mat("Mat_S4_WetFloor", tint=(0.10, 0.105, 0.12), wet_puddles=True)
    mat_shard = make_concrete_mat("Mat_S4_Shard", tint=(0.18, 0.18, 0.19), wet_puddles=False)
    mat_steel = make_principled_mat("Mat_S4_Steel", (0.18, 0.20, 0.24), roughness=0.32, metallic=0.88)
    mat_rebar = make_principled_mat("Mat_S4_RustRebar", (0.26, 0.12, 0.08), roughness=0.65, metallic=0.75)
    mat_caution = make_principled_mat("Mat_S4_Caution", (0.82, 0.58, 0.05), roughness=0.45)
    mat_strip = make_emission_mat("Mat_S4_FluorStrip", (0.90, 0.95, 1.0), strength=5.5)
    mat_red_beacon = make_emission_mat("Mat_S4_RedBeacon", (1.0, 0.08, 0.06), strength=10.0)

    # Enclosed concrete containment tunnel (4.4m wide x 3.4m tall x 22m long)
    make_box("S4_Floor", size=(4.6, 22.0, 0.16), location=(origin_x, 5.0, -0.08), material=mat_floor, collection=col)
    make_box("S4_Ceiling", size=(4.6, 22.0, 0.16), location=(origin_x, 5.0, 3.48), material=mat_concrete, collection=col)
    make_box("S4_WallL", size=(0.18, 22.0, 3.5), location=(origin_x - 2.25, 5.0, 1.7), material=mat_concrete, collection=col)
    make_box("S4_WallR", size=(0.18, 22.0, 3.5), location=(origin_x + 2.25, 5.0, 1.7), material=mat_concrete, collection=col)
    make_box("S4_EndWall", size=(4.6, 0.20, 3.5), location=(origin_x, 15.8, 1.7), material=mat_concrete, collection=col)
    make_box("S4_RearWall", size=(4.6, 0.20, 3.5), location=(origin_x, -5.8, 1.7), material=mat_concrete, collection=col)

    # Industrial overhead conduit pipes running down the ceiling edges
    for side in (-1, 1):
        for p_idx, (px, pz, r) in enumerate(((1.68, 3.18, 0.055), (1.48, 3.24, 0.038), (1.92, 2.95, 0.032))):
            make_cylinder(
                f"S4_Pipe_{side}_{p_idx}", radius1=r, radius2=r, depth=21.0, segments=12,
                location=(origin_x + side * px, 5.0, pz), rotation=(math.radians(90), 0.0, 0.0),
                material=mat_steel, collection=col
            )

    # Structural wall ribs, recessed blast-door frames, ceiling fluorescent housings & floor trim
    for idx, y_pos in enumerate((-2.0, 1.6, 5.2, 8.8, 12.4)):
        make_box(f"S4_PillarL_{idx}", size=(0.28, 0.30, 3.4), bevel=0.02, location=(origin_x - 2.08, y_pos, 1.7), material=mat_steel, collection=col)
        make_box(f"S4_PillarR_{idx}", size=(0.28, 0.30, 3.4), bevel=0.02, location=(origin_x + 2.08, y_pos, 1.7), material=mat_steel, collection=col)
        make_box(f"S4_Beam_{idx}", size=(4.4, 0.30, 0.22), bevel=0.02, location=(origin_x, y_pos, 3.29), material=mat_steel, collection=col)
        # Caged fluorescent ceiling fixture
        make_box(f"S4_FixBox_{idx}", size=(1.68, 0.22, 0.06), bevel=0.01, location=(origin_x, y_pos + 1.6, 3.37), material=mat_steel, collection=col)
        make_box(f"S4_Strip_{idx}", size=(1.56, 0.12, 0.03), location=(origin_x, y_pos + 1.6, 3.33), material=mat_strip, collection=col)
        # Floor caution lines
        make_box(f"S4_WarnL_{idx}", size=(0.09, 2.4, 0.008), location=(origin_x - 1.82, y_pos + 1.6, 0.004), material=mat_caution, collection=col)
        make_box(f"S4_WarnR_{idx}", size=(0.09, 2.4, 0.008), location=(origin_x + 1.82, y_pos + 1.6, 0.004), material=mat_caution, collection=col)

    # Caged Strobing Crimson Emergency Wall Beacons
    for b_idx, (bx, by) in enumerate(((-2.06, 0.5), (2.06, 0.5), (-2.06, 6.8), (2.06, 6.8))):
        make_cylinder(f"S4_BeaconMount_{b_idx}", radius1=0.09, radius2=0.09, depth=0.10,
                      location=(origin_x + bx, by, 2.55), rotation=(0.0, math.radians(90), 0.0),
                      material=mat_steel, collection=col)
        make_sphere(f"S4_BeaconBulb_{b_idx}", radius=0.075, location=(origin_x + bx * 0.94, by, 2.55),
                    material=mat_red_beacon, collection=col)
        red_l = add_light(
            f"S4_RedAlarm_{b_idx}", "POINT", location=(origin_x + bx * 0.85, by, 2.50),
            energy=160.0, color=(1.0, 0.07, 0.05), size=0.18, collection=col
        )
        for step, f in enumerate(range(start_frame, end_frame + 1, 6)):
            red_l.data.energy = 260.0 if ((step + b_idx) % 2 == 0) else 40.0
            red_l.data.keyframe_insert("energy", frame=f)

    # Balanced corridor overhead fill + strong red-white back-rim to carve Monster silhouette cleanly!
    add_light("S4_TopFill", "AREA", location=(origin_x, 0.6, 3.1), energy=48.0, color=(0.82, 0.88, 1.0), size=1.4, target=(origin_x, 1.8, 0.2), collection=col)
    add_light("S4_BackRim", "AREA", location=(origin_x, 8.2, 2.6), energy=210.0, color=(1.0, 0.28, 0.22), size=2.2, target=(origin_x, 3.5, 1.4), collection=col)
    add_light("S4_FrontFill", "AREA", location=(origin_x, -2.0, 1.8), energy=26.0, color=(0.75, 0.82, 0.95), size=1.6, target=(origin_x, 2.0, 1.3), collection=col)

    # Containment Wall Barrier intact F181-F199, shattered jagged breach opening + bent rebar from F200!
    intact_wall = make_box("S4_IntactBarrier", size=(4.2, 0.34, 3.3), bevel=0.02,
                           location=(origin_x, 4.4, 1.65), material=mat_concrete, collection=col)
    set_visibility_window(intact_wall, start_frame, breach_frame - 1)

    rng = random.Random(9608)
    # Jagged broken left/right/top wall shoulders (made of overlapping fractured rock slabs + bent rebar!)
    breach_parts = []
    for side in (-1, 1):
        base_wall = make_box(f"S4_BreachShoulder_{side}", size=(0.82, 0.36, 3.3), bevel=0.03,
                             location=(origin_x + side * 1.78, 4.4, 1.65), material=mat_concrete, collection=col)
        breach_parts.append(base_wall)
        for j_i in range(5):
            jz = 0.35 + j_i * 0.58
            jag = make_jagged_rock(
                f"S4_JaggedEdge_{side}_{j_i}", size_vec=(0.48, 0.40, 0.62), seed=100 + side * 20 + j_i,
                location=(origin_x + side * (1.28 + rng.uniform(-0.12, 0.14)), 4.4, jz),
                material=mat_concrete, collection=col
            )
            breach_parts.append(jag)
        # Exposed bent rusty rebar rods jutting out of the broken concrete!
        for r_i in range(4):
            rz = 0.45 + r_i * 0.62
            rebar = make_tube_along_points(
                f"S4_Rebar_{side}_{r_i}",
                points=[
                    (origin_x + side * 1.42, 4.4, rz),
                    (origin_x + side * 1.05, 4.25, rz + rng.uniform(-0.08, 0.08)),
                    (origin_x + side * 0.84, 3.92, rz + rng.uniform(-0.18, 0.12)),
                ],
                radii=[0.013, 0.012, 0.010], segments=6, material=mat_rebar, collection=col
            )
            breach_parts.append(rebar)

    top_wall = make_box("S4_BreachTop", size=(2.8, 0.36, 0.55), bevel=0.03,
                        location=(origin_x, 4.4, 3.12), material=mat_concrete, collection=col)
    breach_parts.append(top_wall)
    for part in breach_parts:
        set_visibility_window(part, breach_frame, end_frame)

    # 32 Sharp Jagged Fractured Concrete Shards blasting outward along realistic gravity arcs!
    for i in range(32):
        # Mix of fist-sized gravel chips and jagged slab wedges
        if i < 14:
            sv = (rng.uniform(0.08, 0.18), rng.uniform(0.06, 0.14), rng.uniform(0.08, 0.16))
        else:
            sv = (rng.uniform(0.20, 0.42), rng.uniform(0.12, 0.24), rng.uniform(0.18, 0.36))

        p0 = Vector((
            origin_x + rng.uniform(-1.05, 1.05),
            4.28 + rng.uniform(-0.12, 0.12),
            rng.uniform(0.30, 2.55),
        ))
        # Fan outward toward left/right sides so they frame the Monster rather than blocking his face!
        lateral = rng.uniform(0.7, 2.9) * (1 if (i % 2 == 0) else -1)
        vel = Vector((lateral, rng.uniform(-9.2, -4.4), rng.uniform(0.6, 4.4)))
        rot_spd = Vector((rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(-12, 12)))

        shard = make_jagged_rock(f"S4_Shard_{i:02d}", size_vec=sv, seed=500 + i,
                                 location=p0, material=mat_shard, collection=col)
        set_visibility_window(shard, breach_frame, end_frame)

        for f in range(breach_frame, end_frame + 1, 3):
            dt = (f - breach_frame) / 30.0
            pos = p0 + vel * dt + Vector((0.0, 0.0, -4.9 * dt * dt))
            if pos.z < sv[2] * 0.40:
                pos.z = sv[2] * 0.40
            shard.location = pos
            shard.rotation_euler = (rot_spd.x * dt, rot_spd.y * dt, rot_spd.z * dt)
            shard.keyframe_insert("location", frame=f)
            shard.keyframe_insert("rotation_euler", frame=f)

    # Brief 3-frame impact flash at Frame 200
    impact_flash = add_light("S4_ImpactFlash", "POINT", location=(origin_x, 3.8, 1.6),
                             energy=0.0, color=(1.0, 0.72, 0.45), size=0.6, collection=col)
    impact_flash.data.energy = 0.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame - 1)
    impact_flash.data.energy = 1200.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame)
    impact_flash.data.energy = 0.0
    impact_flash.data.keyframe_insert("energy", frame=breach_frame + 4)

    # Upgraded Sculpted Gaunt Monster sprinting forward through the breach!
    monster = build_monster("Monster_S4", location=(origin_x, 5.8, 0.0), rotation_z=0.0, collection=col)
    animate_monster_breach(monster, origin_x=origin_x, breach_frame=breach_frame, end_frame=end_frame)

    # 28mm wide dramatic low-angle tracking camera + heavy impact shake at Frame 200!
    cam, _, _ = create_shot_camera(
        "Cam_S04",
        lens=28.0,
        pos_keys=[
            (start_frame, (origin_x + 0.14, -1.65, 1.05)),
            (breach_frame, (origin_x, -2.05, 0.98)),
            (end_frame, (origin_x - 0.10, -2.75, 1.08)),
        ],
        target_keys=[
            (start_frame, (origin_x, 4.4, 1.50)),
            (end_frame, (origin_x, 1.8, 1.52)),
        ],
        start_frame=start_frame,
        end_frame=end_frame,
        shake_strength=0.007,
        shake_scale=7.5,
        impact_shake=(breach_frame, breach_frame + 22, 0.032, 2.6),
        collection=col,
    )

    # FIXED DUST: 9 Soft Billowing Radial-Noise Smoke Cards (camera-facing, ZERO solid grey bubbles!)
    for d_idx in range(9):
        mat_smk = make_smoke_card_mat(f"Mat_S4_Smoke_{d_idx}", opacity=0.28, seed_offset=d_idx * 3.7)
        sx = origin_x + rng.uniform(-1.35, 1.35)
        sz = rng.uniform(0.55, 2.25)
        card = make_quad_uv(f"S4_SmokeCard_{d_idx}", width=1.6, height=1.6,
                            location=(sx, 4.2, sz), material=mat_smk, collection=col)
        disable_shadow(card)
        set_visibility_window(card, breach_frame, end_frame)

        trk = card.constraints.new(type="TRACK_TO")
        trk.target = cam
        trk.track_axis = "TRACK_Z"
        trk.up_axis = "UP_Y"

        card.scale = (0.45, 0.45, 1.0)
        card.keyframe_insert("scale", frame=breach_frame)
        card.scale = (1.65, 1.65, 1.0)
        card.keyframe_insert("scale", frame=end_frame)
        card.location = Vector((sx, 4.15, sz))
        card.keyframe_insert("location", frame=breach_frame)
        card.location = Vector((sx * 1.0 + rng.uniform(-0.4, 0.4), 2.3 + rng.uniform(-0.5, 0.6), sz + rng.uniform(0.15, 0.55)))
        card.keyframe_insert("location", frame=end_frame)

    return cam


# ---------------------------------------------------------------------------
# REAL BLENDER STUDIO TURNAROUND STAGE (X = 520m, for --ref-sheets Mode!)
# ---------------------------------------------------------------------------
def build_blender_ref_stage(origin_x=520.0):
    """Creates a clean neutral-grey Blender studio turnaround stage to render actual 3D Hero & Monster ref stills."""
    col = ensure_collection("RefStage_Turnaround")
    mat_bg = make_principled_mat("Mat_Ref_StudioGrey", (0.28, 0.29, 0.31), roughness=0.85)

    # Curved studio floor + back wall
    make_box("Ref_Floor", size=(16.0, 12.0, 0.1), location=(origin_x, 0.0, -0.05), material=mat_bg, collection=col)
    make_box("Ref_BackWall", size=(16.0, 0.1, 8.0), location=(origin_x, 4.5, 4.0), material=mat_bg, collection=col)

    # Studio 3-point softbox lighting
    add_light("Ref_Key", "AREA", location=(origin_x - 2.6, -3.5, 3.2), energy=420.0, color=(1.0, 0.98, 0.95), size=2.4, target=(origin_x, 0, 1.1), collection=col)
    add_light("Ref_Fill", "AREA", location=(origin_x + 3.2, -3.0, 2.2), energy=190.0, color=(0.82, 0.90, 1.0), size=2.8, target=(origin_x, 0, 1.1), collection=col)
    add_light("Ref_Rim", "AREA", location=(origin_x, 3.0, 3.0), energy=260.0, color=(0.90, 0.95, 1.0), size=2.5, target=(origin_x, 0, 1.1), collection=col)

    # Hero 3-angle lineup (Front, 3/4, Back) at X = origin_x - 3.5..
    build_hero("RefHero_Front", location=(origin_x - 1.15, 0.0, 0.0), rotation_z=0.0, holding_phone=False, collection=col)
    build_hero("RefHero_3Q", location=(origin_x, 0.0, 0.0), rotation_z=math.radians(-35), holding_phone=True, collection=col)
    build_hero("RefHero_Back", location=(origin_x + 1.15, 0.0, 0.0), rotation_z=math.radians(180), holding_phone=False, collection=col)

    cam_hero, _, _ = create_shot_camera(
        "Cam_Ref_Hero", lens=65.0,
        pos_keys=[(1, (origin_x, -5.8, 1.05))],
        target_keys=[(1, (origin_x, 0.0, 0.98))],
        start_frame=1, end_frame=1, collection=col
    )

    # Monster 3-angle lineup placed cleanly further right at origin_x + 24m
    mx = origin_x + 24.0
    make_box("RefM_Floor", size=(16.0, 12.0, 0.1), location=(mx, 0.0, -0.05), material=mat_bg, collection=col)
    make_box("RefM_BackWall", size=(16.0, 0.1, 8.0), location=(mx, 4.5, 4.0), material=mat_bg, collection=col)
    add_light("RefM_Key", "AREA", location=(mx - 2.6, -3.5, 3.6), energy=480.0, color=(1.0, 0.97, 0.94), size=2.4, target=(mx, 0, 1.3), collection=col)
    add_light("RefM_Fill", "AREA", location=(mx + 3.2, -3.0, 2.4), energy=210.0, color=(0.82, 0.90, 1.0), size=2.8, target=(mx, 0, 1.3), collection=col)
    add_light("RefM_Rim", "AREA", location=(mx, 3.0, 3.2), energy=280.0, color=(0.90, 0.95, 1.0), size=2.5, target=(mx, 0, 1.3), collection=col)

    build_monster("RefMon_Front", location=(mx - 1.35, 0.0, 0.0), rotation_z=0.0, collection=col)
    build_monster("RefMon_3Q", location=(mx, 0.0, 0.0), rotation_z=math.radians(-35), collection=col)
    build_monster("RefMon_Back", location=(mx + 1.35, 0.0, 0.0), rotation_z=math.radians(180), collection=col)

    cam_mon, _, _ = create_shot_camera(
        "Cam_Ref_Monster", lens=65.0,
        pos_keys=[(1, (mx, -7.2, 1.32))],
        target_keys=[(1, (mx, 0.0, 1.25))],
        start_frame=1, end_frame=1, collection=col
    )

    return cam_hero, cam_mon
