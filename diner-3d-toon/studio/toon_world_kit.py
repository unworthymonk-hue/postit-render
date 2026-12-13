import math
import random
import bpy
from .eevee_lighting_rig import (
    make_soft_toon_material,
    make_emissive_material,
    add_toon_outline,
    add_cinema_light,
    create_volumetric_mist_box,
)


def _link(obj, col):
    if col is None:
        return
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def _box(name, loc, scale, mat, col, bevel=0.02, outline=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    if mat:
        obj.data.materials.append(mat)
    if outline > 0:
        add_toon_outline(obj, thickness=outline)
    _link(obj, col)
    return obj


def _cyl(name, r, depth, loc, mat, col, rot=(0, 0, 0), outline=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    if outline > 0:
        add_toon_outline(obj, thickness=outline)
    _link(obj, col)
    return obj


def _make_wet_asphalt_material(name="WetAsphaltMat"):
    """Procedural wet night asphalt with glossy puddle reflections via multi-scale noise."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.55
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.62

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.36
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1.0)  # Mirror-wet puddles!
    ramp.color_ramp.elements[1].position = 0.66
    ramp.color_ramp.elements[1].color = (0.44, 0.44, 0.44, 1.0)  # Damp asphalt

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.032, 0.048, 1.0)
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _make_checkered_diner_floor_material(name="DinerCheckerMat"):
    """Glossy waxed black-and-cream 3D checkered diner floor catching overhead lamp pools."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    tex = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 18.0
    chk.inputs["Color1"].default_value = (0.032, 0.028, 0.042, 1.0)
    chk.inputs["Color2"].default_value = (0.42, 0.37, 0.32, 1.0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.14

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_rainy_street_set(origin=(0.0, 0.0, 0.0), frame_end=96):
    """Build a rich 3D rainy night street + Midnight Diner facade with real EEVEE volumetrics."""
    ox, oy, oz = origin
    col = bpy.data.collections.new("Set_RainyStreet")
    bpy.context.scene.collection.children.link(col)

    m_asphalt = _make_wet_asphalt_material()
    m_sidewalk = make_soft_toon_material("SidewalkMat", (0.10, 0.12, 0.17), roughness=0.32)
    m_brick = make_soft_toon_material("BrickBuilding", (0.06, 0.075, 0.12), roughness=0.82)
    m_diner_wall = make_soft_toon_material("DinerExtWall", (0.11, 0.10, 0.14), roughness=0.65)
    m_red_canopy = make_soft_toon_material("DinerCanopyRed", (0.46, 0.06, 0.08), roughness=0.45)
    m_chrome = make_soft_toon_material("ChromeTrim", (0.68, 0.72, 0.78), roughness=0.18, metallic=0.85)
    m_pole = make_soft_toon_material("PoleDark", (0.04, 0.05, 0.07), roughness=0.55)
    m_warm_win = make_emissive_material("WarmWindowGlow", (1.0, 0.72, 0.34), strength=7.5)
    m_dark_win = make_soft_toon_material("DarkWindow", (0.02, 0.03, 0.06), roughness=0.12)
    m_neon_red = make_emissive_material("NeonDinerRed", (1.0, 0.16, 0.24), strength=14.0)
    m_lamp_bulb = make_emissive_material("StreetlampBulb", (1.0, 0.84, 0.56), strength=16.0)
    m_hydrant = make_soft_toon_material("HydrantRed", (0.52, 0.07, 0.09), roughness=0.42)
    m_rain = make_emissive_material("RainStreakMat", (0.65, 0.82, 1.0), strength=1.8)

    # Wet Asphalt Road & Elevated Sidewalks along Y axis
    _box("Street_Road", (ox + 1.5, oy + 4.0, oz - 0.10), (14.0, 32.0, 0.20), m_asphalt, col, bevel=0.0)
    _box("Street_SidewalkLeft", (ox - 2.6, oy + 4.0, oz + 0.06), (3.4, 32.0, 0.16), m_sidewalk, col, bevel=0.02)
    # Dashed yellow center road lines
    m_stripe = make_soft_toon_material("RoadStripe", (0.45, 0.38, 0.16), roughness=0.4)
    for sy in (-4.0, 0.0, 4.0, 8.0, 12.0):
        _box(f"RoadDash_{sy}", (ox + 2.2, oy + sy, oz + 0.005), (0.16, 1.8, 0.01), m_stripe, col, bevel=0.0)

    # Midnight Diner Exterior Facade (Left Side, X = -4.5)
    _box("Diner_Building", (ox - 6.4, oy + 3.2, oz + 2.4), (4.2, 10.5, 4.8), m_diner_wall, col, bevel=0.03)
    _box("Diner_Canopy", (ox - 4.1, oy + 3.2, oz + 3.1), (0.85, 10.6, 0.38), m_red_canopy, col, bevel=0.02, outline=0.015)
    _box("Diner_ChromeBand", (ox - 4.05, oy + 3.2, oz + 2.86), (0.88, 10.65, 0.10), m_chrome, col, bevel=0.01)
    # Warm Panoramic Diner Window spilling amber light onto sidewalk
    _box("Diner_WarmWindow", (ox - 4.26, oy + 3.2, oz + 1.55), (0.08, 7.6, 1.9), m_warm_win, col, bevel=0.01)
    # 3D Glowing Red Neon DINER Sign mounted on roof
    _box("Diner_SignBoard", (ox - 4.2, oy + 3.2, oz + 4.05), (0.28, 3.6, 0.85), m_pole, col, bevel=0.03)
    bpy.ops.object.text_add(location=(ox - 4.02, oy + 1.85, oz + 3.82), rotation=(math.pi * 0.5, 0.0, math.pi * 0.5))
    txt = bpy.context.active_object
    txt.name = "Diner_NeonText"
    txt.data.body = "DINER"
    txt.data.size = 0.72
    txt.data.extrude = 0.04
    txt.data.materials.append(m_neon_red)
    _link(txt, col)

    # Receding Apartment Blocks down the street (+Y) with Glowing & Dark Windows
    for idx, ay in enumerate((12.5, 20.5)):
        _box(f"AptBlock_{idx}", (ox - 6.8, oy + ay, oz + 4.8), (4.8, 7.6, 9.6), m_brick, col, bevel=0.03)
        for wz in (2.2, 4.6, 7.0):
            for wy in (-2.0, 0.0, 2.0):
                lit = ((idx + int(wz) + int(wy)) % 2 == 0)
                _box(f"AptWin_{idx}_{wz}_{wy}", (ox - 4.38, oy + ay + wy, oz + wz), (0.08, 1.05, 1.35), m_warm_win if lit else m_dark_win, col, bevel=0.01)

    # Opposite Distant Building Silhouette (Right side of road)
    _box("RightFarBlock", (ox + 10.2, oy + 11.0, oz + 4.2), (4.5, 24.0, 8.4), m_brick, col, bevel=0.02)

    # Hero Streetlamp + Receding Streetlamps along Sidewalk Curb (X = -1.1)
    for l_idx, ly in enumerate((0.2, 9.5)):
        _cyl(f"LampPost_{l_idx}", 0.07, 4.6, (ox - 1.15, oy + ly, oz + 2.3), m_pole, col, outline=0.012)
        _box(f"LampArm_{l_idx}", (ox - 0.55, oy + ly, oz + 4.55), (1.25, 0.12, 0.12), m_pole, col, bevel=0.02)
        _box(f"LampHood_{l_idx}", (ox + 0.02, oy + ly, oz + 4.46), (0.48, 0.28, 0.14), m_pole, col, bevel=0.02)
        _box(f"LampBulb_{l_idx}", (ox + 0.02, oy + ly, oz + 4.36), (0.38, 0.20, 0.06), m_lamp_bulb, col, bevel=0.01)
        # Real Volumetric EEVEE Spotlight!
        add_cinema_light(
            f"StreetSpot_{l_idx}",
            light_type="SPOT",
            location=(ox + 0.02, oy + ly, oz + 4.25),
            rotation=(0.0, 0.18, 0.0),
            color=(1.0, 0.74, 0.40),
            energy=1450.0 if l_idx == 0 else 950.0,
            spot_size_deg=62.0,
            spot_blend=0.65,
            shadow_soft_size=0.28,
            collection=col,
        )

    # Practical neon & diner window bounce lights
    add_cinema_light("DinerNeonLight", "POINT", (ox - 3.6, oy + 3.2, oz + 4.0), color=(1.0, 0.22, 0.30), energy=360.0, shadow_soft_size=0.6, collection=col)
    add_cinema_light("DinerWindowSpill", "AREA", (ox - 3.9, oy + 3.2, oz + 1.6), rotation=(0.0, math.pi * 0.5, 0.0), color=(1.0, 0.68, 0.35), energy=260.0, shadow_soft_size=0.9, collection=col)

    # Fire Hydrant & Curb Details
    _cyl("FireHydrant", 0.13, 0.62, (ox - 1.25, oy + 3.8, oz + 0.42), m_hydrant, col, outline=0.012)

    # Bounded Volumetric Mist Box (Creates genuine soft light beams!)
    create_volumetric_mist_box(
        "Street_MistVolume",
        location=(ox + 0.0, oy + 6.0, oz + 2.8),
        scale=(14.0, 24.0, 6.2),
        density=0.020,
        anisotropy=0.64,
        color=(0.74, 0.84, 1.0),
        collection=col,
    )

    # Deterministic 3D Falling Rain Streaks (fast & crisp in EEVEE)
    rng = random.Random(2026)
    for i in range(42):
        rx = ox + rng.uniform(-3.8, 3.8)
        ry = oy + rng.uniform(-3.0, 12.0)
        z_phase = rng.uniform(0.0, 6.0)
        drop = _cyl(f"RainDrop_{i}", 0.0045, 0.42, (rx, ry, oz + z_phase), m_rain, col, rot=(0.08, 0.06, 0.0))
        for f in range(1, frame_end + 1, 3):
            z_cur = oz + ((z_phase - (f * 0.34)) % 6.0)
            drop.location = (rx - (f * 0.015 % 0.6), ry, z_cur)
            drop.keyframe_insert(data_path="location", frame=f)

    return col


def build_midnight_diner_set(origin=(40.0, 0.0, 0.0)):
    """Build a full 3D Midnight Diner booth interior at X=+40m with volumetric pendant spotlight."""
    ox, oy, oz = origin
    col = bpy.data.collections.new("Set_MidnightDiner")
    bpy.context.scene.collection.children.link(col)

    m_floor = _make_checkered_diner_floor_material()
    m_wall = make_soft_toon_material("DinerWallUpper", (0.18, 0.13, 0.14), roughness=0.78)
    m_wood = make_soft_toon_material("DinerWainscot", (0.09, 0.055, 0.055), roughness=0.58)
    m_chrome = make_soft_toon_material("DinerChrome", (0.72, 0.75, 0.80), roughness=0.16, metallic=0.88)
    m_booth_red = make_soft_toon_material("DinerBoothRed", (0.42, 0.055, 0.07), roughness=0.42, rim_color=(1.0, 0.72, 0.42), rim_strength=0.10)
    m_table = make_soft_toon_material("DinerTableTop", (0.68, 0.62, 0.54), roughness=0.24)
    m_lamp_red = make_soft_toon_material("PendantRed", (0.54, 0.06, 0.08), roughness=0.35)
    m_bulb = make_emissive_material("PendantBulb", (1.0, 0.86, 0.58), strength=16.0)
    m_night_bg = make_soft_toon_material("NightOutside", (0.012, 0.024, 0.052), roughness=0.95)
    m_bokeh_amber = make_emissive_material("ExtBokehAmber", (1.0, 0.72, 0.34), strength=14.0)
    m_bokeh_red = make_emissive_material("ExtBokehRed", (1.0, 0.20, 0.28), strength=12.0)

    # Room Shell: Floor, Ceiling, Back Window Wall (Y = +1.45), Side Walls
    _box("Diner_Floor", (ox, oy, oz - 0.05), (9.0, 8.0, 0.10), m_floor, col, bevel=0.0)
    _box("Diner_Ceiling", (ox, oy, oz + 3.45), (9.0, 8.0, 0.12), m_wood, col, bevel=0.0)
    # Lower wainscoting beneath panoramic window
    _box("Diner_BackWainscot", (ox, oy + 1.45, oz + 0.52), (9.0, 0.18, 1.04), m_wood, col, bevel=0.01)
    _box("Diner_ChromeRail", (ox, oy + 1.35, oz + 1.05), (9.0, 0.06, 0.05), m_chrome, col, bevel=0.005)
    # Upper wall above window + window mullions
    _box("Diner_BackUpper", (ox, oy + 1.45, oz + 2.85), (9.0, 0.18, 1.20), m_wall, col, bevel=0.01)
    for mx in (-3.2, -1.1, 1.1, 3.2):
        _box(f"WinMullion_{mx}", (ox + mx, oy + 1.44, oz + 1.65), (0.10, 0.16, 1.30), m_wood, col, bevel=0.01)
    # Left & Right enclosing walls
    _box("Diner_LeftWall", (ox - 4.4, oy, oz + 1.7), (0.18, 8.0, 3.4), m_wall, col, bevel=0.01)
    _box("Diner_RightWall", (ox + 4.4, oy, oz + 1.7), (0.18, 8.0, 3.4), m_wall, col, bevel=0.01)

    # Night Backdrop & Distant Glowing Streetlight Spheres outside window (creates real bokeh!)
    _box("Diner_ExtNight", (ox, oy + 8.5, oz + 2.0), (18.0, 0.2, 8.0), m_night_bg, col, bevel=0.0)
    for bx, bz, mat in ((-2.4, 2.1, m_bokeh_amber), (1.8, 1.9, m_bokeh_red), (0.2, 2.3, m_bokeh_amber)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(ox + bx, oy + 6.5, oz + bz))
        sp = bpy.context.active_object
        sp.name = f"ExtLight_{bx}"
        sp.data.materials.append(mat)
        _link(sp, col)

    # Tufted Red Vinyl Booths (Left at X = -1.12 facing +X, Right at X = +1.12 facing -X)
    for side, tag in ((-1, "L"), (1, "R")):
        _box(f"BoothBase_{tag}", (ox + side * 1.12, oy + 0.15, oz + 0.22), (0.68, 1.45, 0.44), m_booth_red, col, bevel=0.04, outline=0.014)
        _box(f"BoothBack_{tag}", (ox + side * 1.40, oy + 0.15, oz + 0.78), (0.22, 1.48, 1.12), m_booth_red, col, bevel=0.05, outline=0.015)

    # Chrome-Trimmed Booth Table (Center X = 0, Y = 0.15)
    _cyl("TablePedestal", 0.055, 0.74, (ox, oy + 0.15, oz + 0.37), m_chrome, col, outline=0.010)
    _cyl("TableFoot", 0.32, 0.04, (ox, oy + 0.15, oz + 0.02), m_chrome, col, outline=0.010)
    _box("TableTop", (ox, oy + 0.15, oz + 0.76), (1.12, 1.38, 0.06), m_table, col, bevel=0.02, outline=0.014)

    # Tabletop Rule-of-3s Prop Cluster (Burger Plate, Ketchup, Mustard, Napkin Dispenser)
    m_plate = make_soft_toon_material("PlateWhite", (0.90, 0.88, 0.84), roughness=0.35)
    m_bun = make_soft_toon_material("BurgerBun", (0.68, 0.42, 0.18), roughness=0.72)
    m_patty = make_soft_toon_material("BurgerPatty", (0.20, 0.09, 0.06), roughness=0.8)
    m_ketchup = make_soft_toon_material("KetchupRed", (0.58, 0.06, 0.07), roughness=0.32)
    m_mustard = make_soft_toon_material("MustardGold", (0.76, 0.56, 0.10), roughness=0.35)

    _cyl("BurgerPlate", 0.16, 0.018, (ox - 0.22, oy + 0.05, oz + 0.80), m_plate, col, outline=0.007)
    _cyl("BurgerPatty", 0.085, 0.028, (ox - 0.22, oy + 0.05, oz + 0.835), m_patty, col, outline=0.006)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(ox - 0.22, oy + 0.05, oz + 0.855))
    bun = bpy.context.active_object
    bun.name = "BurgerTopBun"
    bun.scale = (1.0, 1.0, 0.55)
    bun.data.materials.append(m_bun)
    add_toon_outline(bun, 0.006)
    _link(bun, col)

    _cyl("KetchupBottle", 0.032, 0.18, (ox + 0.12, oy + 0.56, oz + 0.88), m_ketchup, col, outline=0.006)
    _cyl("MustardBottle", 0.030, 0.16, (ox + 0.21, oy + 0.58, oz + 0.87), m_mustard, col, outline=0.006)
    _box("NapkinDispenser", (ox - 0.04, oy + 0.58, oz + 0.86), (0.12, 0.08, 0.14), m_chrome, col, bevel=0.01, outline=0.006)

    # Hanging Red Enamel Pendant Lamp + Real Volumetric Spotlight!
    _cyl("LampCord", 0.012, 1.35, (ox, oy + 0.15, oz + 2.75), m_wood, col)
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=0.30, radius2=0.07, depth=0.22, location=(ox, oy + 0.15, oz + 2.02))
    shade = bpy.context.active_object
    shade.name = "PendantShade"
    for p in shade.data.polygons:
        p.use_smooth = True
    shade.data.materials.append(m_lamp_red)
    add_toon_outline(shade, 0.012)
    _link(shade, col)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(ox, oy + 0.15, oz + 1.92))
    bulb = bpy.context.active_object
    bulb.name = "PendantBulbObj"
    bulb.data.materials.append(m_bulb)
    _link(bulb, col)

    # Hero Warm Pendant Spotlight + Soft Warm Bounce Point + Cool Window Rim Fill
    add_cinema_light("Diner_PendantSpot", "SPOT", (ox, oy + 0.15, oz + 1.88), rotation=(0.0, 0.0, 0.0), color=(1.0, 0.72, 0.40), energy=680.0, spot_size_deg=72.0, spot_blend=0.62, shadow_soft_size=0.18, collection=col)
    add_cinema_light("Diner_TableBounce", "POINT", (ox, oy + 0.15, oz + 1.05), color=(1.0, 0.68, 0.36), energy=42.0, shadow_soft_size=0.45, collection=col)
    add_cinema_light("Diner_WindowCoolRim", "AREA", (ox, oy + 1.18, oz + 1.65), rotation=(math.pi * 0.5, 0.0, 0.0), color=(0.45, 0.72, 1.0), energy=68.0, shadow_soft_size=1.2, collection=col)

    # Bounded Diner Volumetric Mist Box
    create_volumetric_mist_box(
        "Diner_MistVolume",
        location=(ox, oy + 0.15, oz + 1.6),
        scale=(6.5, 5.5, 3.2),
        density=0.018,
        anisotropy=0.60,
        color=(1.0, 0.88, 0.72),
        collection=col,
    )
    return col


def build_chapter_card_slate(
    origin=(80.0, 0.0, 0.0),
    chapter_label="EPISODE I",
    title="THE MIDNIGHT DINER",
    start_frame=269,
):
    """Build an opaque luxury gold-accented 3D chapter card slate at X=+80m."""
    ox, oy, oz = origin
    col = bpy.data.collections.new("Set_ChapterCard")
    bpy.context.scene.collection.children.link(col)

    m_bg = make_emissive_material("CardObsidianBG", (0.012, 0.011, 0.018), strength=1.0)
    m_gold = make_emissive_material("CardGoldGlow", (0.92, 0.70, 0.32), strength=2.6)
    m_cream = make_emissive_material("CardCreamText", (0.96, 0.93, 0.87), strength=1.8)

    _box("Card_Backdrop", (ox, oy + 0.2, oz), (10.0, 0.1, 14.0), m_bg, col, bevel=0.0)
    _box("Card_Diamond", (ox, oy, oz + 0.78), (0.14, 0.04, 0.14), m_gold, col, bevel=0.0, rot=(0.0, math.pi * 0.25, 0.0))

    bpy.ops.object.text_add(location=(ox, oy, oz + 0.36), rotation=(math.pi * 0.5, 0.0, 0.0))
    t_sub = bpy.context.active_object
    t_sub.name = "Card_SubLabel"
    t_sub.data.body = chapter_label
    t_sub.data.align_x = "CENTER"
    t_sub.data.size = 0.20
    t_sub.data.space_character = 1.45
    t_sub.data.materials.append(m_gold)
    _link(t_sub, col)

    bpy.ops.object.text_add(location=(ox, oy, oz - 0.14), rotation=(math.pi * 0.5, 0.0, 0.0))
    t_main = bpy.context.active_object
    t_main.name = "Card_MainTitle"
    t_main.data.body = title
    t_main.data.align_x = "CENTER"
    t_main.data.size = 0.34
    t_main.data.materials.append(m_cream)
    _link(t_main, col)

    rule = _box("Card_GoldRule", (ox, oy, oz - 0.46), (0.01, 0.03, 0.024), m_gold, col, bevel=0.0)
    rule.scale = (0.01, 0.03, 0.024)
    rule.keyframe_insert(data_path="scale", frame=start_frame + 2)
    rule.scale = (2.2, 0.03, 0.024)
    rule.keyframe_insert(data_path="scale", frame=start_frame + 18)
    return col
