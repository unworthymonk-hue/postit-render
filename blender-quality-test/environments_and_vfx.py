"""environments_and_vfx.py — Pure Character + Background Action Showcase (Zero Machinery!)."""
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
    make_quad_uv,
    make_tube_along_points,
    disable_shadow,
    load_bold_font,
    set_interpolation,
    link_obj,
)
from materials_and_lighting import (
    make_principled_mat,
    make_fabric_mat,
    make_emission_mat,
    make_image_emission_mat,
    make_concrete_mat,
    make_building_windows_mat,
    make_sunset_sky_dome_mat,
    make_ocean_water_mat,
    make_striped_chair_mat,
    add_light,
)
from characters_and_rigs import (
    build_hero,
    build_monster,
    animate_hero_bedroom_panic,
    animate_hero_sprint,
    animate_monster_chase,
    animate_hero_beach_chill,
)


# ---------------------------------------------------------------------------
# SHOT 1 (F1-F75, 2.5s): Night Bedroom — Panic Recoil & Flashing Window Light
# ---------------------------------------------------------------------------
def build_shot1_bedroom_panic(origin_x=0.0, start_frame=1, end_frame=75):
    col = ensure_collection("Shot1_BedroomPanic")

    mat_wall = make_principled_mat("Mat_S1_Wall", (0.075, 0.088, 0.125), roughness=0.82)
    mat_trim = make_principled_mat("Mat_S1_Trim", (0.042, 0.048, 0.068), roughness=0.55)
    mat_floor = make_principled_mat("Mat_S1_Floor", (0.10, 0.072, 0.052), roughness=0.45)
    mat_desk = make_principled_mat("Mat_S1_Desk", (0.13, 0.088, 0.060), roughness=0.42)
    mat_bed = make_fabric_mat("Mat_S1_Bed", (0.09, 0.12, 0.19), roughness=0.80)
    mat_curt = make_fabric_mat("Mat_S1_Curtain", (0.06, 0.075, 0.11), roughness=0.84)
    mat_sky = make_emission_mat("Mat_S1_NightSky", (0.05, 0.10, 0.24), strength=1.2)
    mat_mon = make_emission_mat("Mat_S1_Monitor", (0.12, 0.30, 0.60), strength=1.4)
    mat_lamp = make_emission_mat("Mat_S1_Lamp", (1.0, 0.62, 0.25), strength=3.2)
    mat_metal = make_principled_mat("Mat_S1_Metal", (0.07, 0.075, 0.085), roughness=0.30, metallic=0.85)
    mat_poster = make_principled_mat("Mat_S1_Poster", (0.16, 0.20, 0.32), roughness=0.55)

    # Bedroom shell
    make_box("S1_Floor", size=(5.2, 5.4, 0.12), location=(origin_x, 0.0, -0.06), material=mat_floor, collection=col)
    make_box("S1_Ceiling", size=(5.2, 5.4, 0.12), location=(origin_x, 0.0, 3.06), material=mat_wall, collection=col)
    make_box("S1_BackWall", size=(5.2, 0.16, 3.0), location=(origin_x, 2.55, 1.5), material=mat_wall, collection=col)
    make_box("S1_FrontWall", size=(5.2, 0.16, 3.0), location=(origin_x, -2.55, 1.5), material=mat_wall, collection=col)
    make_box("S1_LeftWall", size=(0.16, 5.4, 3.0), location=(origin_x - 2.55, 0.0, 1.5), material=mat_wall, collection=col)
    make_box("S1_RightWall", size=(0.16, 5.4, 3.0), location=(origin_x + 2.55, 0.0, 1.5), material=mat_wall, collection=col)

    # Night window with skyline silhouette + curtains (left background)
    make_box("S1_WinSky", size=(1.50, 0.04, 1.45), location=(origin_x - 0.90, 2.45, 1.75), material=mat_sky, collection=col)
    make_box("S1_WinBarV", size=(0.05, 0.08, 1.48), location=(origin_x - 0.90, 2.42, 1.75), material=mat_trim, collection=col)
    make_box("S1_WinBarH", size=(1.54, 0.08, 0.05), location=(origin_x - 0.90, 2.42, 1.75), material=mat_trim, collection=col)
    for cx in (-1.70, -0.10):
        make_cylinder(f"S1_Curt_{cx:.2f}", radius1=0.14, radius2=0.12, depth=2.35, segments=16,
                      location=(origin_x + cx, 2.34, 1.38), material=mat_curt, collection=col)

    # Wall poster, desk, monitor, warm lamp & bed
    make_box("S1_Poster", size=(0.56, 0.02, 0.78), bevel=0.008, location=(origin_x + 0.55, 2.45, 1.88), material=mat_poster, collection=col)
    make_box("S1_Desk", size=(1.25, 0.58, 0.05), bevel=0.01, location=(origin_x + 0.85, 2.15, 0.78), material=mat_desk, collection=col)
    make_box("S1_Mon", size=(0.62, 0.03, 0.36), bevel=0.008, location=(origin_x + 0.72, 2.26, 1.12), material=mat_metal, collection=col)
    make_box("S1_MonGlow", size=(0.58, 0.008, 0.32), location=(origin_x + 0.72, 2.24, 1.12), material=mat_mon, collection=col)
    make_cylinder("S1_Lamp", radius1=0.12, radius2=0.075, depth=0.15, location=(origin_x + 1.30, 2.16, 1.16), material=mat_lamp, collection=col)
    make_box("S1_Bed", size=(1.45, 1.9, 0.42), bevel=0.04, location=(origin_x + 1.55, 1.30, 0.24), material=mat_bed, collection=col)

    # Full Armature-Skinned Hero with active panic recoil & window-turn animation!
    hero = build_hero("Hero_S1", location=(origin_x, 0.05, 0.0), rotation_z=math.radians(-14), with_phone=True, collection=col)
    animate_hero_bedroom_panic(hero, start_f=start_frame, end_f=end_frame)

    # Balanced soft lighting (ZERO overexposed face!) + sudden red emergency flash outside window at F45!
    add_light("S1_PhoneGlow", "AREA", location=(origin_x + 0.06, -0.35, 1.24),
              energy=2.8, color=(0.68, 0.86, 1.0), size=0.30, target=(origin_x, 0.05, 1.56), collection=col)
    add_light("S1_MoonRim", "AREA", location=(origin_x - 1.2, 1.7, 2.2),
              energy=46.0, color=(0.30, 0.58, 1.0), size=1.1, target=(origin_x, 0.05, 1.48), collection=col)
    add_light("S1_FrontFill", "AREA", location=(origin_x + 1.3, -1.6, 2.1),
              energy=18.0, color=(0.58, 0.70, 0.94), size=1.8, target=(origin_x, 0.05, 1.44), collection=col)
    add_light("S1_WarmLamp", "POINT", location=(origin_x + 1.30, 2.08, 1.10),
              energy=22.0, color=(1.0, 0.58, 0.24), size=0.22, collection=col)

    # Crimson danger strobe pulsing through bedroom window starting at F40!
    win_red = add_light("S1_WindowAlertRed", "AREA", location=(origin_x - 0.90, 2.15, 1.80),
                        energy=0.0, color=(1.0, 0.12, 0.10), size=1.2, target=(origin_x, 0.15, 1.45), collection=col)
    win_red.data.energy = 0.0
    win_red.data.keyframe_insert("energy", frame=start_frame + 36)
    for step, f in enumerate(range(start_frame + 40, end_frame + 1, 6)):
        win_red.data.energy = 120.0 if (step % 2 == 0) else 15.0
        win_red.data.keyframe_insert("energy", frame=f)

    # 40mm dynamic camera: pushes in gently, then snaps wide slightly on Hero's shock recoil!
    cam, _, _ = create_shot_camera(
        "Cam_S01", lens=40.0,
        pos_keys=[
            (start_frame, (origin_x + 0.36, -1.85, 1.52)),
            (start_frame + 28, (origin_x + 0.26, -1.52, 1.50)),
            (end_frame, (origin_x + 0.44, -1.68, 1.48)),
        ],
        target_keys=[
            (start_frame, (origin_x, 0.05, 1.38)),
            (end_frame, (origin_x + 0.08, 0.30, 1.44)),
        ],
        start_frame=start_frame, end_frame=end_frame,
        shake_strength=0.006, shake_scale=8.5,
        impact_shake=(start_frame + 32, start_frame + 46, 0.016, 4.0),
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 2 (F76-F150, 2.5s): Underground Bank Vault (-100M) Full-Speed Sprint!
# ---------------------------------------------------------------------------
def build_shot2_vault_sprint(origin_x=120.0, start_frame=76, end_frame=150):
    col = ensure_collection("Shot2_VaultSprint")

    mat_conc = make_concrete_mat("Mat_S2_Conc", tint=(0.13, 0.145, 0.165), wet_puddles=False)
    mat_floor = make_concrete_mat("Mat_S2_Floor", tint=(0.09, 0.10, 0.12), wet_puddles=True)
    mat_steel = make_principled_mat("Mat_S2_Steel", (0.28, 0.31, 0.36), roughness=0.28, metallic=0.90)
    mat_dark_steel = make_principled_mat("Mat_S2_DarkSteel", (0.12, 0.14, 0.17), roughness=0.35, metallic=0.86)
    mat_caution = make_principled_mat("Mat_S2_Yellow", (0.85, 0.62, 0.06), roughness=0.45)
    mat_strip = make_emission_mat("Mat_S2_Fluor", (0.88, 0.94, 1.0), strength=5.5)
    mat_amber = make_emission_mat("Mat_S2_AmberLED", (1.0, 0.65, 0.10), strength=3.6)
    mat_red = make_emission_mat("Mat_S2_RedBeacon", (1.0, 0.08, 0.06), strength=10.0)

    # Long underground vault tunnel (width=4.6m, height=3.5m, Y from -10 to +16)
    make_box("S2_Floor", size=(4.8, 28.0, 0.16), location=(origin_x, 3.0, -0.08), material=mat_floor, collection=col)
    make_box("S2_Ceiling", size=(4.8, 28.0, 0.16), location=(origin_x, 3.0, 3.58), material=mat_conc, collection=col)
    make_box("S2_WallL", size=(0.18, 28.0, 3.6), location=(origin_x - 2.35, 3.0, 1.75), material=mat_conc, collection=col)
    make_box("S2_WallR", size=(0.18, 28.0, 3.6), location=(origin_x + 2.35, 3.0, 1.75), material=mat_conc, collection=col)
    make_box("S2_BackWall", size=(4.8, 0.25, 3.6), location=(origin_x, 15.5, 1.75), material=mat_conc, collection=col)
    make_box("S2_FrontWall", size=(4.8, 0.25, 3.6), location=(origin_x, -10.5, 1.75), material=mat_conc, collection=col)

    # Massive circular brushed-steel bank vault door in background (Y = 14.8m)!
    make_cylinder("S2_VaultFrame", radius1=1.65, radius2=1.65, depth=0.35, segments=48,
                  location=(origin_x, 15.2, 1.68), rotation=(math.radians(90), 0, 0), material=mat_dark_steel, collection=col)
    make_cylinder("S2_VaultDoor", radius1=1.42, radius2=1.42, depth=0.28, segments=48, bevel=0.04,
                  location=(origin_x, 15.05, 1.68), rotation=(math.radians(90), 0, 0), material=mat_steel, collection=col)
    # Vault locking wheel spokes
    for k in range(6):
        ang = k * math.pi / 3.0
        make_box(f"S2_WheelSpoke_{k}", size=(0.06, 0.06, 0.95), bevel=0.01,
                 location=(origin_x, 14.86, 1.68), rotation=(0.0, ang, 0.0), material=mat_dark_steel, collection=col)

    # Glowing Amber Digital Sign: "VAULT LEVEL -100 M" mounted above corridor!
    bold_font = load_bold_font()
    make_box("S2_SignBox", size=(2.2, 0.10, 0.36), bevel=0.015, location=(origin_x, 11.2, 3.02), material=mat_dark_steel, collection=col)
    s_data = bpy.data.curves.new(name="S2_VaultTxt", type="FONT")
    s_data.body = "VAULT LEVEL -100 M"
    s_data.align_x = "CENTER"
    s_data.align_y = "CENTER"
    s_data.size = 0.16
    s_data.extrude = 0.006
    if bold_font is not None:
        s_data.font = bold_font
    s_obj = bpy.data.objects.new("S2_VaultTxt", s_data)
    s_obj.location = Vector((origin_x, 11.14, 3.02))
    s_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    s_obj.data.materials.append(mat_amber)
    disable_shadow(s_obj)
    link_obj(s_obj, col)

    # Repeating steel ribs, ceiling fluorescent lights, caution floor lines & strobing red wall beacons
    for idx, y_p in enumerate((-6.0, -2.0, 2.0, 6.0, 10.0, 14.0)):
        make_box(f"S2_RibL_{idx}", size=(0.28, 0.32, 3.5), bevel=0.02, location=(origin_x - 2.15, y_p, 1.75), material=mat_dark_steel, collection=col)
        make_box(f"S2_RibR_{idx}", size=(0.28, 0.32, 3.5), bevel=0.02, location=(origin_x + 2.15, y_p, 1.75), material=mat_dark_steel, collection=col)
        make_box(f"S2_Beam_{idx}", size=(4.6, 0.32, 0.22), bevel=0.02, location=(origin_x, y_p, 3.38), material=mat_dark_steel, collection=col)
        make_box(f"S2_Strip_{idx}", size=(1.55, 0.14, 0.03), location=(origin_x, y_p + 1.8, 3.44), material=mat_strip, collection=col)
        make_box(f"S2_WarnL_{idx}", size=(0.09, 2.5, 0.008), location=(origin_x - 1.85, y_p + 1.8, 0.004), material=mat_caution, collection=col)
        make_box(f"S2_WarnR_{idx}", size=(0.09, 2.5, 0.008), location=(origin_x + 1.85, y_p + 1.8, 0.004), material=mat_caution, collection=col)

    for b_idx, (bx, by) in enumerate(((-2.12, 0.0), (2.12, 4.0), (-2.12, 8.0), (2.12, 12.0))):
        make_sphere(f"S2_Beacon_{b_idx}", radius=0.08, location=(origin_x + bx, by, 2.65), material=mat_red, collection=col)
        rl = add_light(f"S2_RedAlarm_{b_idx}", "POINT", location=(origin_x + bx * 0.85, by, 2.58),
                       energy=180.0, color=(1.0, 0.07, 0.05), size=0.18, collection=col)
        for st, f in enumerate(range(start_frame, end_frame + 1, 6)):
            rl.data.energy = 260.0 if ((st + b_idx) % 2 == 0) else 35.0
            rl.data.keyframe_insert("energy", frame=f)

    # Overhead corridor lights + key tracking Hero
    for ly in (-2.0, 4.0, 10.0):
        add_light(f"S2_TopLight_{ly}", "AREA", location=(origin_x, ly, 3.25),
                  energy=95.0, color=(0.82, 0.90, 1.0), size=1.4, target=(origin_x, ly, 0.0), collection=col)

    # Hero SPRINTING FULL SPEED toward camera (from Y=+9.5m to Y=-1.5m = 4.4 m/s!) with panicked shoulder glance!
    hero = build_hero("Hero_S2", location=(origin_x, 9.5, 0.0), rotation_z=0.0, collection=col)
    animate_hero_sprint(
        hero, start_f=start_frame, end_f=end_frame,
        start_pos=(origin_x, 9.5, 0.0), end_pos=(origin_x, -1.5, 0.0),
        stride_hz=2.9, glance_back=True,
    )

    # Dynamic 30mm low-angle tracking camera pulling backward cleanly ahead of Hero's sprint!
    cam, _, _ = create_shot_camera(
        "Cam_S02", lens=30.0,
        pos_keys=[
            (start_frame, (origin_x + 0.35, 6.4, 1.10)),
            (end_frame,   (origin_x - 0.30, -4.4, 1.05)),
        ],
        target_keys=[
            (start_frame, (origin_x, 9.5, 1.15)),
            (end_frame,   (origin_x, -1.5, 1.15)),
        ],
        start_frame=start_frame, end_frame=end_frame,
        shake_strength=0.011, shake_scale=4.5,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 3 (F151-F225, 2.5s): Wet Neon Tokyo Night Street Chase (Hero + Monster!)
# ---------------------------------------------------------------------------
def build_shot3_tokyo_chase(origin_x=240.0, start_frame=151, end_frame=225):
    col = ensure_collection("Shot3_TokyoChase")

    mat_road = make_concrete_mat("Mat_S3_WetAsphalt", tint=(0.045, 0.050, 0.065), wet_puddles=True)
    mat_walk = make_concrete_mat("Mat_S3_Sidewalk", tint=(0.12, 0.125, 0.14), wet_puddles=False)
    mat_paint = make_principled_mat("Mat_S3_RoadPaint", (0.82, 0.84, 0.86), roughness=0.55)
    mat_bldg = make_building_windows_mat("Mat_S3_TokyoBldg")
    mat_pole = make_principled_mat("Mat_S3_Pole", (0.08, 0.09, 0.11), roughness=0.35, metallic=0.85)
    mat_lamp = make_emission_mat("Mat_S3_StreetLamp", (0.95, 0.98, 1.0), strength=8.0)
    mat_sky = make_emission_mat("Mat_S3_NightIndigo", (0.012, 0.020, 0.055), strength=0.8)

    mat_cyan = make_image_emission_mat("Mat_S3_NeonCyan", "neon_cyan.png", strength=4.2)
    mat_mag = make_image_emission_mat("Mat_S3_NeonMag", "neon_magenta.png", strength=4.2)
    mat_gold = make_image_emission_mat("Mat_S3_NeonGold", "neon_gold.png", strength=4.0)
    mat_horiz = make_image_emission_mat("Mat_S3_NeonHoriz", "neon_horiz.png", strength=3.6)

    # Deep indigo night sky enclosure dome
    make_sphere("S3_NightSky", radius=65.0, u_segs=24, v_segs=16,
                location=(origin_x, 8.0, 0.0), invert_normals=True, material=mat_sky, collection=col)

    # Wet glossy asphalt road + raised sidewalks + crosswalk stripes (Y from -16 to +44)
    make_box("S3_Asphalt", size=(9.2, 62.0, 0.10), location=(origin_x, 14.0, -0.05), material=mat_road, collection=col)
    make_box("S3_SidewalkL", size=(4.5, 62.0, 0.22), bevel=0.02, location=(origin_x - 6.6, 14.0, 0.06), material=mat_walk, collection=col)
    make_box("S3_SidewalkR", size=(4.5, 62.0, 0.22), bevel=0.02, location=(origin_x + 6.6, 14.0, 0.06), material=mat_walk, collection=col)
    for k in range(-3, 4):
        make_box(f"S3_Crosswalk_{k}", size=(0.55, 2.4, 0.008), location=(origin_x + k * 1.15, 2.5, 0.004), material=mat_paint, collection=col)

    # Dense Tokyo night skyscrapers lining BOTH sides of the wet avenue + glowing neon signage!
    rng = random.Random(3030)
    neon_mats = [mat_cyan, mat_mag, mat_gold]
    for side in (-1, 1):
        for b_i in range(9):
            by = -10.0 + b_i * 6.2
            bw = rng.uniform(4.8, 6.0)
            bh = rng.uniform(14.0, 26.0)
            bx = origin_x + side * (7.2 + bw * 0.5)
            make_box(f"S3_Bldg_{side}_{b_i}", size=(bw, 5.6, bh), location=(bx, by, bh * 0.5), material=mat_bldg, collection=col)

            # Vertical projecting Japanese-style neon sign + local colored puddle reflection light!
            n_mat = neon_mats[(b_i + (0 if side < 0 else 1)) % len(neon_mats)]
            sx = origin_x + side * 6.15
            sz = rng.uniform(3.2, 6.2)
            make_box(f"S3_SignBox_{side}_{b_i}", size=(0.92, 0.16, 2.75), bevel=0.02,
                     location=(sx, by, sz), material=mat_pole, collection=col)
            make_quad_uv(f"S3_SignFace_{side}_{b_i}", width=0.86, height=2.66,
                         location=(sx, by - 0.09, sz), rotation=(math.radians(90), 0.0, 0.0),
                         material=n_mat, collection=col)
            # Horizontal shopfront glowing marquee
            make_quad_uv(f"S3_ShopSign_{side}_{b_i}", width=3.4, height=0.88,
                         location=(origin_x + side * 6.9, by, 2.65),
                         rotation=(math.radians(90), 0.0, math.radians(-90 * side)),
                         material=mat_horiz, collection=col)

        # Streetlamps along sidewalk edge
        for l_i in range(5):
            ly = -6.0 + l_i * 10.5
            lx = origin_x + side * 4.85
            make_cylinder(f"S3_LampPole_{side}_{l_i}", radius1=0.06, radius2=0.05, depth=5.6,
                          location=(lx, ly, 2.8), material=mat_pole, collection=col)
            make_box(f"S3_LampHead_{side}_{l_i}", size=(0.55, 0.20, 0.08),
                     location=(lx - side * 0.35, ly, 5.55), material=mat_lamp, collection=col)

    # Rich Saturated Neon Street Lighting (Cyan left + Magenta right + cool street fill -> wet puddles GLOW!)
    add_light("S3_NeonCyanKey", "AREA", location=(origin_x - 4.2, 6.0, 4.2), energy=650.0, color=(0.05, 0.88, 1.0), size=3.5, target=(origin_x, 4.0, 0.5), collection=col)
    add_light("S3_NeonMagKey",  "AREA", location=(origin_x + 4.2, 10.0, 4.5), energy=650.0, color=(1.0, 0.15, 0.58), size=3.5, target=(origin_x, 8.0, 0.5), collection=col)
    add_light("S3_NeonGoldBack","AREA", location=(origin_x - 3.5, 16.0, 5.0), energy=550.0, color=(1.0, 0.78, 0.14), size=3.5, target=(origin_x, 12.0, 1.0), collection=col)
    add_light("S3_FrontKey",    "AREA", location=(origin_x + 1.8, -5.0, 3.2), energy=260.0, color=(0.70, 0.84, 1.0), size=2.8, target=(origin_x, 3.0, 1.2), collection=col)

    # HERO sprinting full-speed foreground (Y: +11.5 -> +0.5) while MONSTER charges aggressively behind him (Y: +17.5 -> +3.6)!
    hero = build_hero("Hero_S3", location=(origin_x - 0.55, 11.5, 0.0), rotation_z=0.0, collection=col)
    animate_hero_sprint(
        hero, start_f=start_frame, end_f=end_frame,
        start_pos=(origin_x - 0.55, 11.5, 0.0), end_pos=(origin_x - 0.55, 0.5, 0.0),
        stride_hz=3.0, glance_back=True,
    )

    monster = build_monster("Monster_S3", location=(origin_x + 0.55, 17.5, 0.0), rotation_z=0.0, collection=col)
    animate_monster_chase(
        monster, start_f=start_frame, end_f=end_frame,
        start_pos=(origin_x + 0.55, 17.5, 0.0), end_pos=(origin_x + 0.45, 3.6, 0.0),
        stride_hz=3.2,
    )

    # Low-angle 28mm front-3/4 chase tracking camera showing BOTH Hero foreground + Monster closing in behind!
    cam, _, _ = create_shot_camera(
        "Cam_S03", lens=28.0,
        pos_keys=[
            (start_frame, (origin_x - 1.55, 8.1, 0.92)),
            (end_frame,   (origin_x - 1.35, -3.1, 0.88)),
        ],
        target_keys=[
            (start_frame, (origin_x - 0.10, 12.8, 1.18)),
            (end_frame,   (origin_x - 0.05, 1.6, 1.18)),
        ],
        start_frame=start_frame, end_frame=end_frame,
        shake_strength=0.012, shake_scale=4.2,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 4A (F226-F275, 1.67s): Golden-Hour Sunset Beach Contrast (Chill Sip!)
# ---------------------------------------------------------------------------
def build_shot4a_beach_chill(origin_x=360.0, start_frame=226, end_frame=275):
    col = ensure_collection("Shot4A_SunsetBeach")

    mat_sky = make_sunset_sky_dome_mat("Mat_S4A_Sky")
    mat_sun = make_emission_mat("Mat_S4A_SunDisc", (1.0, 0.84, 0.42), strength=14.0)
    mat_ocean = make_ocean_water_mat("Mat_S4A_Ocean")
    mat_sand = make_principled_mat("Mat_S4A_Sand", (0.76, 0.58, 0.36), roughness=0.88)
    mat_wood = make_principled_mat("Mat_S4A_ChairWood", (0.48, 0.30, 0.16), roughness=0.55)
    mat_chair = make_striped_chair_mat("Mat_S4A_ChairCloth")
    mat_trunk = make_principled_mat("Mat_S4A_PalmTrunk", (0.28, 0.18, 0.10), roughness=0.85)
    mat_leaf = make_principled_mat("Mat_S4A_PalmLeaf", (0.14, 0.34, 0.12), roughness=0.62)

    # Golden-hour sky dome + glowing setting sun on ocean horizon
    make_sphere("S4A_SkyDome", radius=55.0, u_segs=32, v_segs=20,
                location=(origin_x, 12.0, -1.0), invert_normals=True, material=mat_sky, collection=col)
    sun = make_sphere("S4A_Sun", radius=3.6, location=(origin_x - 2.2, 46.0, 5.2), material=mat_sun, collection=col)
    disable_shadow(sun)

    # Shimmering sunset ocean + warm sloping sand beach
    make_box("S4A_Ocean", size=(100.0, 60.0, 0.1), location=(origin_x, 34.0, -0.15), material=mat_ocean, collection=col)
    make_box("S4A_Sand", size=(40.0, 14.0, 0.30), location=(origin_x, 0.0, -0.15), rotation=(math.radians(-1.5), 0, 0), material=mat_sand, collection=col)

    # Striped Resort Beach Lounger Chair (angled cleanly toward sunset & camera!)
    chair = create_empty("S4A_Chair", location=(origin_x, 0.0, 0.0), collection=col)
    # Wooden lounger rails + legs
    for sx in (-0.36, 0.36):
        make_box(f"S4A_Rail_{sx:.2f}", size=(0.055, 1.55, 0.055), bevel=0.01, location=(sx, -0.15, 0.32), material=mat_wood, parent=chair, collection=col)
        make_box(f"S4A_LegF_{sx:.2f}", size=(0.05, 0.05, 0.34), bevel=0.008, location=(sx, -0.78, 0.17), material=mat_wood, parent=chair, collection=col)
        make_box(f"S4A_LegB_{sx:.2f}", size=(0.05, 0.05, 0.34), bevel=0.008, location=(sx, 0.48, 0.17), material=mat_wood, parent=chair, collection=col)
    # Seat cushion + reclined backrest
    make_box("S4A_Seat", size=(0.68, 1.05, 0.07), bevel=0.02, location=(0.0, -0.35, 0.38), material=mat_chair, parent=chair, collection=col)
    make_box("S4A_Backrest", size=(0.68, 0.85, 0.07), bevel=0.02, location=(0.0, 0.42, 0.70),
             rotation=(math.radians(52), 0.0, 0.0), material=mat_chair, parent=chair, collection=col)

    # Gently swaying tropical palm tree framing the right silhouette!
    palm_root = create_empty("S4A_PalmTree", location=(origin_x + 2.35, 4.2, -0.1), collection=col)
    make_tube_along_points(
        "S4A_PalmTrunk",
        [(0, 0, 0), (-0.18, 0.05, 1.2), (-0.42, 0.08, 2.5), (-0.58, 0.10, 3.7)],
        [0.18, 0.14, 0.11, 0.08], segments=10, material=mat_trunk, parent=palm_root, collection=col
    )
    crown = create_empty("S4A_PalmCrown", location=(-0.58, 0.10, 3.7), parent=palm_root, collection=col)
    for fi in range(7):
        ang = (2.0 * math.pi * fi) / 7.0
        ca, sa = math.cos(ang), math.sin(ang)
        make_tube_along_points(
            f"S4A_Frond_{fi}",
            [(0, 0, 0), (ca * 0.75, sa * 0.75, 0.32), (ca * 1.55, sa * 1.55, 0.08), (ca * 2.15, sa * 2.15, -0.45)],
            [(0.06, 0.02), (0.20, 0.02), (0.16, 0.015), (0.03, 0.01)],
            segments=6, material=mat_leaf, parent=crown, collection=col
        )
    # Gentle ocean breeze sway on palm fronds!
    crown.rotation_euler = (0.0, math.radians(-3), 0.0)
    crown.keyframe_insert("rotation_euler", frame=start_frame)
    crown.rotation_euler = (math.radians(3), math.radians(4), 0.0)
    crown.keyframe_insert("rotation_euler", frame=start_frame + 24)
    crown.rotation_euler = (0.0, math.radians(-2), 0.0)
    crown.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation(crown, "BEZIER")

    # Hero lounging in sunglasses sipping a tropical coconut drink!
    hero = build_hero(
        "Hero_S4A", location=(origin_x, 0.04, 0.0), rotation_z=0.0,
        with_sunglasses=True, with_drink=True, collection=col
    )
    animate_hero_beach_chill(hero, start_f=start_frame, end_f=end_frame)

    # Warm Golden-Hour Sunset Lighting!
    add_light("S4A_SunRim",  "AREA", location=(origin_x - 2.4, 5.5, 2.6), energy=460.0, color=(1.0, 0.62, 0.24), size=2.4, target=(origin_x, 0.0, 0.9), collection=col)
    add_light("S4A_WarmKey", "AREA", location=(origin_x + 2.2, -2.5, 2.2), energy=140.0, color=(1.0, 0.84, 0.62), size=2.2, target=(origin_x, 0.0, 0.9), collection=col)
    add_light("S4A_SkyFill", "AREA", location=(origin_x - 1.5, -2.8, 3.2), energy=65.0,  color=(0.72, 0.66, 0.92), size=3.0, target=(origin_x, 0.0, 0.9), collection=col)

    # 38mm relaxed golden-hour medium glide
    cam, _, _ = create_shot_camera(
        "Cam_S04A", lens=38.0,
        pos_keys=[
            (start_frame, (origin_x + 0.85, -2.15, 1.30)),
            (end_frame,   (origin_x + 0.50, -1.85, 1.24)),
        ],
        target_keys=[
            (start_frame, (origin_x - 0.05, 0.08, 0.98)),
            (end_frame,   (origin_x - 0.08, 0.12, 1.02)),
        ],
        start_frame=start_frame, end_frame=end_frame,
        shake_strength=0.003, shake_scale=11.0,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# SHOT 4B (F276-F300, 0.83s): Smash-Cut Horror Punchline — Monster Lunging at Lens!
# ---------------------------------------------------------------------------
def build_shot4b_smashcut(origin_x=480.0, start_frame=276, end_frame=300):
    col = ensure_collection("Shot4B_SmashCut")

    mat_conc = make_concrete_mat("Mat_S4B_Conc", tint=(0.12, 0.13, 0.15), wet_puddles=False)
    mat_floor = make_concrete_mat("Mat_S4B_Floor", tint=(0.08, 0.09, 0.11), wet_puddles=True)
    mat_strip = make_emission_mat("Mat_S4B_Strip", (0.90, 0.94, 1.0), strength=5.5)
    mat_red = make_emission_mat("Mat_S4B_Red", (1.0, 0.06, 0.05), strength=12.0)

    # Tight red-alarm concrete hallway
    make_box("S4B_Floor", size=(4.4, 16.0, 0.14), location=(origin_x, 4.0, -0.07), material=mat_floor, collection=col)
    make_box("S4B_Ceil",  size=(4.4, 16.0, 0.14), location=(origin_x, 4.0, 3.37), material=mat_conc, collection=col)
    make_box("S4B_WallL", size=(0.18, 16.0, 3.4), location=(origin_x - 2.15, 4.0, 1.65), material=mat_conc, collection=col)
    make_box("S4B_WallR", size=(0.18, 16.0, 3.4), location=(origin_x + 2.15, 4.0, 1.65), material=mat_conc, collection=col)
    make_box("S4B_End",   size=(4.4, 0.18, 3.4),  location=(origin_x, 11.5, 1.65), material=mat_conc, collection=col)
    for ly in (1.5, 5.5, 9.5):
        make_box(f"S4B_Strip_{ly}", size=(1.5, 0.12, 0.03), location=(origin_x, ly, 3.26), material=mat_strip, collection=col)

    make_sphere("S4B_BeaconL", radius=0.08, location=(origin_x - 2.0, 2.5, 2.5), material=mat_red, collection=col)
    make_sphere("S4B_BeaconR", radius=0.08, location=(origin_x + 2.0, 5.5, 2.5), material=mat_red, collection=col)

    add_light("S4B_RedKey",  "POINT", location=(origin_x - 1.5, 1.5, 2.4), energy=320.0, color=(1.0, 0.08, 0.06), size=0.2, collection=col)
    add_light("S4B_BackRim", "AREA",  location=(origin_x, 7.5, 2.6),       energy=280.0, color=(1.0, 0.25, 0.20), size=2.0, target=(origin_x, 2.5, 1.5), collection=col)
    add_light("S4B_FaceKey", "AREA",  location=(origin_x + 0.5, -1.2, 2.1),energy=70.0,  color=(0.85, 0.90, 1.0), size=1.0, target=(origin_x, 1.5, 1.7), collection=col)

    # Monster sprinting explosively straight into the lens!
    monster = build_monster("Monster_S4B", location=(origin_x, 5.2, 0.0), rotation_z=0.0, collection=col)
    animate_monster_chase(
        monster, start_f=start_frame, end_f=end_frame,
        start_pos=(origin_x, 5.2, 0.0), end_pos=(origin_x, 0.75, 0.0),
        stride_hz=3.5,
    )

    # Dramatic tight 52mm zoom-in + heavy adrenaline shake!
    cam, _, _ = create_shot_camera(
        "Cam_S04B", lens=52.0,
        pos_keys=[(start_frame, (origin_x, -1.6, 1.35)), (end_frame, (origin_x, -1.2, 1.55))],
        target_keys=[(start_frame, (origin_x, 4.8, 1.78)), (end_frame, (origin_x, 0.75, 1.88))],
        start_frame=start_frame, end_frame=end_frame,
        shake_strength=0.026, shake_scale=2.6,
        collection=col,
    )
    return cam


# ---------------------------------------------------------------------------
# REAL BLENDER STUDIO TURNAROUND STAGE (X = 620m, for --ref-sheets Mode!)
# ---------------------------------------------------------------------------
def build_blender_ref_stage(origin_x=620.0):
    col = ensure_collection("RefStage_Turnaround")
    mat_bg = make_principled_mat("Mat_Ref_Grey", (0.28, 0.29, 0.31), roughness=0.86)

    # Hero 3-angle lineup
    make_box("RefH_Floor", size=(16.0, 12.0, 0.1), location=(origin_x, 0.0, -0.05), material=mat_bg, collection=col)
    make_box("RefH_Wall",  size=(16.0, 0.1, 8.0),  location=(origin_x, 4.5, 4.0),  material=mat_bg, collection=col)
    add_light("RefH_Key",  "AREA", location=(origin_x - 2.6, -3.5, 3.2), energy=420.0, color=(1.0, 0.98, 0.95), size=2.4, target=(origin_x, 0, 1.0), collection=col)
    add_light("RefH_Fill", "AREA", location=(origin_x + 3.2, -3.0, 2.2), energy=190.0, color=(0.82, 0.90, 1.0), size=2.8, target=(origin_x, 0, 1.0), collection=col)
    add_light("RefH_Rim",  "AREA", location=(origin_x, 3.0, 3.0),        energy=250.0, color=(0.90, 0.95, 1.0), size=2.5, target=(origin_x, 0, 1.0), collection=col)

    build_hero("RefHero_Front", location=(origin_x - 1.15, 0.0, 0.0), rotation_z=0.0, collection=col)
    build_hero("RefHero_3Q",    location=(origin_x,        0.0, 0.0), rotation_z=math.radians(-35), with_phone=True, collection=col)
    build_hero("RefHero_Back",  location=(origin_x + 1.15, 0.0, 0.0), rotation_z=math.radians(180), collection=col)

    cam_hero, _, _ = create_shot_camera(
        "Cam_Ref_Hero", lens=65.0,
        pos_keys=[(1, (origin_x, -5.8, 1.05))], target_keys=[(1, (origin_x, 0.0, 0.96))],
        start_frame=1, end_frame=1, collection=col
    )

    # Monster 3-angle lineup
    mx = origin_x + 24.0
    make_box("RefM_Floor", size=(16.0, 12.0, 0.1), location=(mx, 0.0, -0.05), material=mat_bg, collection=col)
    make_box("RefM_Wall",  size=(16.0, 0.1, 8.0),  location=(mx, 4.5, 4.0),  material=mat_bg, collection=col)
    add_light("RefM_Key",  "AREA", location=(mx - 2.6, -3.5, 3.6), energy=480.0, color=(1.0, 0.97, 0.94), size=2.4, target=(mx, 0, 1.3), collection=col)
    add_light("RefM_Fill", "AREA", location=(mx + 3.2, -3.0, 2.4), energy=210.0, color=(0.82, 0.90, 1.0), size=2.8, target=(mx, 0, 1.3), collection=col)
    add_light("RefM_Rim",  "AREA", location=(mx, 3.0, 3.2),        energy=270.0, color=(0.90, 0.95, 1.0), size=2.5, target=(mx, 0, 1.3), collection=col)

    build_monster("RefMon_Front", location=(mx - 1.35, 0.0, 0.0), rotation_z=0.0, collection=col)
    build_monster("RefMon_3Q",    location=(mx,        0.0, 0.0), rotation_z=math.radians(-35), collection=col)
    build_monster("RefMon_Back",  location=(mx + 1.35, 0.0, 0.0), rotation_z=math.radians(180), collection=col)

    cam_mon, _, _ = create_shot_camera(
        "Cam_Ref_Monster", lens=65.0,
        pos_keys=[(1, (mx, -7.2, 1.32))], target_keys=[(1, (mx, 0.0, 1.24))],
        start_frame=1, end_frame=1, collection=col
    )
    return cam_hero, cam_mon
