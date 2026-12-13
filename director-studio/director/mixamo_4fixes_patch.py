"""
mixamo_4fixes_patch.py
----------------------
Drop-in Blender 4.2 - 5.3+ patch for Mixamo/Asset Shorts projects.
Fixes the 4 major visual & staging issues:
  1. 3D Parallax Sets & Forward Sprint Motion (kills treadmill & flat HDRI horizon)
  2. Non-Boxed Lower-Third Outlined Captions (keeps pills strictly for top HUD)
  3. Shot 1 (Phone Prop + 45mm Chest-Up) & Shot 3 (2.2m Chase Separation + 28mm Angle)
  4. Mixamo Hair Alpha & Skin/Cloth Roughness Repair (fixes patchy hair & plastic shine)

Integrated into viral-blender-shorts-studio v3.2 (director/shots.py) with
direction-aware adaptations: this project's Mixamo heading is -Y, shots are
staged 120 m apart on X with per-shot Track-To cameras, so corridors/sprint
accept a direction vector and staging accepts origin/right/fwd vectors.
Corridor materials carry a Parallax_ prefix so look.py leaves their wet-floor
roughness alone. Original usage inside your build_scene.py:
    import mixamo_4fixes_patch as patch
    patch.fix_mixamo_hair_and_roughness(hero_obj)
    patch.build_vault_parallax_corridor(origin=(0, 0, 0), length=45.0)
    patch.build_street_parallax_corridor(origin=(100, 0, 0), length=55.0)
    patch.animate_forward_sprint(hero_rig, cam_obj, start_f=76, end_f=150, speed_mps=5.0)
    patch.stage_shot1_phone_and_camera(hero_rig, cam_obj, start_f=1, end_f=75)
    patch.stage_shot3_chase_separation(hero_rig, zombie_rig, cam_obj, start_f=151, end_f=225)
    patch.add_lower_third_caption(cam_obj, "DON'T LOOK", start_f=151, end_f=175)
"""

import math
import os
import bpy
from mathutils import Vector, Euler


# ==============================================================================
# INTERNAL HELPERS (Blender 4.2 - 5.3+ Safe)
# ==============================================================================

def _get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def _make_principled_mat(name, base_color=(0.1, 0.1, 0.1, 1.0), roughness=0.75,
                         metallic=0.0, specular=0.25, emission_color=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    for spec_key in ("Specular IOR Level", "Specular"):
        if spec_key in bsdf.inputs:
            bsdf.inputs[spec_key].default_value = specular

    if emission_color is not None and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_color

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _find_bold_font():
    candidates = [
        # Windows
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return bpy.data.fonts.load(path, check_existing=True)
            except Exception:
                pass
    return None


def _keyframe_visibility(obj, start_f, end_f):
    """Show object strictly between start_f and end_f (inclusive)."""
    for frame, hidden in ((start_f - 1, True), (start_f, False), (end_f, False), (end_f + 1, True)):
        if frame < 1:
            continue
        obj.hide_viewport = hidden
        obj.hide_render = hidden
        obj.keyframe_insert(data_path="hide_viewport", frame=frame)
        obj.keyframe_insert(data_path="hide_render", frame=frame)


def _flip_collection_y(col, pivot):
    """Rotate a +Y-built corridor 180 degrees about Z through pivot, so it runs -Y."""
    px, py = pivot[0], pivot[1]
    for obj in col.objects:
        obj.location.x = 2.0 * px - obj.location.x
        obj.location.y = 2.0 * py - obj.location.y
        obj.rotation_euler.z += math.pi


# ==============================================================================
# FIX 1: 3D PARALLAX SETS & FORWARD SPRINT MOTION (KILLS TREADMILL FEEL)
# ==============================================================================

def build_vault_parallax_corridor(origin=(0.0, 0.0, 0.0), length=45.0, width=4.6, height=3.4,
                                  pillar_spacing=3.5, collection_name="Set_Vault_Parallax",
                                  direction=(0.0, 1.0, 0.0)):
    """
    Builds a repeating 3D underground vault corridor along +Y so that when the
    character and camera translate forward, pillars, ceiling lights, and red
    warning beacons rush past the lens for real 3D parallax.
    """
    col = _get_or_create_collection(collection_name)
    ox, oy, oz = origin

    mat_floor = _make_principled_mat("Parallax_Vault_WetFloor", (0.045, 0.048, 0.055, 1.0), roughness=0.22, metallic=0.1)
    mat_wall = _make_principled_mat("Parallax_Vault_ConcreteWall", (0.08, 0.085, 0.095, 1.0), roughness=0.82)
    mat_pillar = _make_principled_mat("Parallax_Vault_SteelPillar", (0.06, 0.065, 0.075, 1.0), roughness=0.42, metallic=0.75)
    mat_strip = _make_principled_mat("Parallax_Vault_OverheadStrip", (1.0, 0.96, 0.90, 1.0),
                                     emission_color=(1.0, 0.95, 0.88, 1.0), emission_strength=4.5)
    mat_red = _make_principled_mat("Parallax_Vault_RedBeacon", (1.0, 0.08, 0.05, 1.0),
                                   emission_color=(1.0, 0.06, 0.04, 1.0), emission_strength=8.0)

    def _add_box(name, loc, scale, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(mat)
        _link_to_collection(obj, col)
        return obj

    # Floor, ceiling, and side walls
    mid_y = oy + length * 0.5
    _add_box("Parallax_Vault_Floor", (ox, mid_y, oz - 0.1), (width + 1.0, length, 0.2), mat_floor)
    _add_box("Parallax_Vault_Ceiling", (ox, mid_y, oz + height + 0.1), (width + 1.0, length, 0.2), mat_wall)
    _add_box("Parallax_Vault_Wall_L", (ox - width * 0.5 - 0.15, mid_y, oz + height * 0.5), (0.3, length, height), mat_wall)
    _add_box("Parallax_Vault_Wall_R", (ox + width * 0.5 + 0.15, mid_y, oz + height * 0.5), (0.3, length, height), mat_wall)

    # Repeating pillars, overhead strips, and red alarm sconces
    count = int(length / pillar_spacing)
    for i in range(count):
        y = oy + i * pillar_spacing
        _add_box(f"Parallax_Vault_Pillar_L_{i}", (ox - width * 0.5 + 0.18, y, oz + height * 0.5), (0.36, 0.42, height), mat_pillar)
        _add_box(f"Parallax_Vault_Pillar_R_{i}", (ox + width * 0.5 - 0.18, y, oz + height * 0.5), (0.36, 0.42, height), mat_pillar)
        _add_box(f"Parallax_Vault_Beam_{i}", (ox, y, oz + height - 0.16), (width, 0.38, 0.32), mat_pillar)
        _add_box(f"Parallax_Vault_LightStrip_{i}", (ox, y + pillar_spacing * 0.5, oz + height - 0.05), (1.8, 0.14, 0.06), mat_strip)

        if i % 2 == 0:
            side = -1 if (i % 4 == 0) else 1
            bx = ox + side * (width * 0.5 - 0.08)
            _add_box(f"Parallax_Vault_Beacon_{i}", (bx, y + 0.4, oz + height * 0.72), (0.14, 0.22, 0.14), mat_red)
            light_data = bpy.data.lights.new(name=f"Parallax_Vault_RedPoint_{i}", type="POINT")
            light_data.color = (1.0, 0.12, 0.08)
            light_data.energy = 85.0
            light_data.shadow_soft_size = 0.25
            light_obj = bpy.data.objects.new(name=f"Parallax_Vault_RedPoint_{i}", object_data=light_data)
            light_obj.location = (ox + side * (width * 0.5 - 0.35), y + 0.4, oz + height * 0.72)
            _link_to_collection(light_obj, col)

    if direction[1] < 0:
        _flip_collection_y(col, origin)
    return col


def build_street_parallax_corridor(origin=(100.0, 0.0, 0.0), length=55.0, road_width=8.5,
                                   spacing=5.5, collection_name="Set_Street_Parallax",
                                   direction=(0.0, 1.0, 0.0)):
    """
    Builds a dark wet 3D city street with curbs, storefronts, glowing neon signs,
    and streetlamps along +Y. Completely hides the flat HDRI horizon cut-off.
    """
    col = _get_or_create_collection(collection_name)
    ox, oy, oz = origin

    mat_asphalt = _make_principled_mat("Parallax_Street_WetAsphalt", (0.032, 0.035, 0.042, 1.0), roughness=0.26)
    mat_curb = _make_principled_mat("Parallax_Street_Curb", (0.11, 0.115, 0.125, 1.0), roughness=0.80)
    mat_bldg = _make_principled_mat("Parallax_Street_Building", (0.04, 0.045, 0.06, 1.0), roughness=0.75)
    mat_pole = _make_principled_mat("Parallax_Street_Pole", (0.05, 0.055, 0.065, 1.0), roughness=0.35, metallic=0.85)
    mat_lamp = _make_principled_mat("Parallax_Street_LampGlow", (1.0, 0.92, 0.78, 1.0),
                                    emission_color=(1.0, 0.90, 0.75, 1.0), emission_strength=7.0)
    neon_mats = [
        _make_principled_mat("Parallax_Street_NeonCyan", (0.05, 0.9, 1.0, 1.0),
                             emission_color=(0.05, 0.9, 1.0, 1.0), emission_strength=6.5),
        _make_principled_mat("Parallax_Street_NeonMagenta", (1.0, 0.12, 0.55, 1.0),
                             emission_color=(1.0, 0.12, 0.55, 1.0), emission_strength=6.5),
        _make_principled_mat("Parallax_Street_NeonAmber", (1.0, 0.62, 0.08, 1.0),
                             emission_color=(1.0, 0.62, 0.08, 1.0), emission_strength=6.0),
    ]

    def _add_box(name, loc, scale, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = scale
        obj.data.materials.append(mat)
        _link_to_collection(obj, col)
        return obj

    mid_y = oy + length * 0.5
    _add_box("Parallax_Street_Road", (ox, mid_y, oz - 0.1), (road_width + 6.0, length, 0.2), mat_asphalt)
    _add_box("Parallax_Street_Curb_L", (ox - road_width * 0.5 - 1.2, mid_y, oz + 0.09), (2.4, length, 0.18), mat_curb)
    _add_box("Parallax_Street_Curb_R", (ox + road_width * 0.5 + 1.2, mid_y, oz + 0.09), (2.4, length, 0.18), mat_curb)

    # Repeating buildings, neon signs, and streetlamps on both sides
    count = int(length / spacing)
    for i in range(count):
        y = oy + i * spacing
        for side in (-1, 1):
            bx = ox + side * (road_width * 0.5 + 4.4)
            bh = 9.0 + ((i * 3 + (1 if side > 0 else 0)) % 4) * 2.5
            _add_box(f"Parallax_Street_Bldg_{side}_{i}", (bx, y, oz + bh * 0.5), (4.2, spacing - 0.35, bh), mat_bldg)

            # Vertical neon sign mounted on building facade
            sx = ox + side * (road_width * 0.5 + 2.15)
            n_mat = neon_mats[(i + (0 if side < 0 else 1)) % len(neon_mats)]
            _add_box(f"Parallax_Street_Neon_{side}_{i}", (sx, y + 0.6, oz + 3.4), (0.14, 0.75, 2.2), n_mat)

            # Streetlamp pole every 2nd block
            if i % 2 == 0:
                px = ox + side * (road_width * 0.5 + 0.35)
                _add_box(f"Parallax_Street_Pole_{side}_{i}", (px, y, oz + 2.4), (0.12, 0.12, 4.8), mat_pole)
                _add_box(f"Parallax_Street_LampHead_{side}_{i}", (px - side * 0.45, y, oz + 4.75), (0.95, 0.22, 0.12), mat_lamp)

    if direction[1] < 0:
        _flip_collection_y(col, origin)
    return col


def animate_forward_sprint(rig_obj, cam_obj, start_f, end_f, speed_mps=5.0,
                           axis="Y", fps=30.0, also_move=None, direction=None):
    """
    Translates the character rig, camera, and any companion objects (e.g. zombie)
    forward along +Y at real running speed (5.0 m/s) so the 3D set rushes past.
    Uses LINEAR interpolation so motion never eases to a stop mid-cut.
    """
    duration_sec = max(0.01, (end_f - start_f) / float(fps))
    distance = speed_mps * duration_sec
    if direction is not None:
        delta = Vector(direction).normalized() * distance
    else:
        delta = Vector((0.0, 0.0, 0.0))
        delta[{"X": 0, "Y": 1, "Z": 2}[axis.upper()]] = distance

    targets = [rig_obj, cam_obj] + (list(also_move) if also_move else [])
    for obj in targets:
        if obj is None:
            continue
        start_loc = obj.location.copy()
        end_loc = start_loc + delta

        obj.location = start_loc
        obj.keyframe_insert(data_path="location", frame=start_f)
        obj.location = end_loc
        obj.keyframe_insert(data_path="location", frame=end_f)

        # Force linear interpolation on location keyframes (legacy + layered actions)
        if obj.animation_data and obj.animation_data.action:
            action = obj.animation_data.action
            fcurves = list(getattr(action, "fcurves", None) or [])
            if not fcurves:
                for layer in getattr(action, "layers", []):
                    for strip in layer.strips:
                        for bag in getattr(strip, "channelbags", []):
                            fcurves.extend(bag.fcurves)
            for fc in fcurves:
                if fc.data_path == "location":
                    for kp in fc.keyframe_points:
                        if start_f <= kp.co.x <= end_f:
                            kp.interpolation = "LINEAR"


# ==============================================================================
# FIX 2: NON-BOXED LOWER-THIRD OUTLINED CAPTIONS (NO PILL BUBBLES OVER BODY)
# ==============================================================================

def add_lower_third_caption(cam_obj, text, start_f, end_f, distance=1.2,
                            y_offset=-0.27, font_size=0.068, collection_name="HUD_Captions"):
    """
    Creates crisp 1-2 word ALL-CAPS white captions with a thick black outline
    and ZERO background box, locked to the lower third (~20% from bottom).
    Emission is capped at 0.95 so Compositor FOG_GLOW (threshold >= 1.2) never blurs text.
    """
    col = _get_or_create_collection(collection_name)
    font = _find_bold_font()

    mat_white = _make_principled_mat("Caption_PureWhite", (1.0, 1.0, 1.0, 1.0),
                                     emission_color=(1.0, 1.0, 1.0, 1.0), emission_strength=0.95)
    mat_black = _make_principled_mat("Caption_BlackOutline", (0.0, 0.0, 0.0, 1.0),
                                     roughness=1.0, specular=0.0)

    clean_text = text.strip().upper()
    slug = "".join(c if c.isalnum() else "_" for c in clean_text)[:18]

    def _make_text_obj(name, mat, z_shift=0.0, offset_val=0.0):
        curve = bpy.data.curves.new(name=name, type="FONT")
        curve.body = clean_text
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = font_size
        curve.offset = offset_val
        if font:
            curve.font = font

        obj = bpy.data.objects.new(name=name, object_data=curve)
        obj.data.materials.append(mat)
        obj.visible_shadow = False
        _link_to_collection(obj, col)

        obj.parent = cam_obj
        obj.location = (0.0, y_offset, -distance + z_shift)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        _keyframe_visibility(obj, start_f, end_f)
        return obj

    # Foreground white text + slightly dilated black outline directly behind it
    fg = _make_text_obj(f"Cap_FG_{slug}_{start_f}", mat_white, z_shift=0.0, offset_val=0.0)
    bg = _make_text_obj(f"Cap_BG_{slug}_{start_f}", mat_black, z_shift=-0.004, offset_val=font_size * 0.045)
    return fg, bg


# ==============================================================================
# FIX 3: SHOT 1 (PHONE PROP + 45MM CHEST-UP) & SHOT 3 (CHASE SEPARATION)
# ==============================================================================

def attach_glowing_phone_to_hand(hero_rig, hand_bone_candidates=("mixamorig:RightHand", "RightHand", "hand.R"),
                                 collection_name="Props_Shot1"):
    """
    Creates a realistic 3D smartphone with a softly glowing cyan screen and a
    gentle 2.5W screen fill light, parented directly to the hero's hand bone.
    """
    col = _get_or_create_collection(collection_name)

    mat_body = _make_principled_mat("Phone_Body", (0.03, 0.035, 0.045, 1.0), roughness=0.25, metallic=0.8)
    mat_screen = _make_principled_mat("Phone_GlowScreen", (0.35, 0.72, 1.0, 1.0),
                                      emission_color=(0.35, 0.75, 1.0, 1.0), emission_strength=3.2)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    phone = bpy.context.active_object
    phone.name = "Hero_Smartphone"
    phone.scale = (0.075, 0.009, 0.155)
    phone.data.materials.append(mat_body)
    _link_to_collection(phone, col)

    # Glowing screen face
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    screen = bpy.context.active_object
    screen.name = "Hero_Smartphone_Screen"
    screen.scale = (0.068, 0.142, 1.0)
    screen.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    screen.location = (0.0, -0.0052, 0.0)
    screen.data.materials.append(mat_screen)
    screen.parent = phone
    _link_to_collection(screen, col)

    # Soft motivated cyan glow onto hero's face (2.5W so it never blows out skin)
    light_data = bpy.data.lights.new(name="Phone_FaceGlow", type="AREA")
    light_data.shape = "RECTANGLE"
    light_data.size = 0.08
    light_data.size_y = 0.15
    light_data.color = (0.45, 0.78, 1.0)
    light_data.energy = 2.5
    light_obj = bpy.data.objects.new(name="Phone_FaceGlow", object_data=light_data)
    light_obj.location = (0.0, -0.02, 0.0)
    light_obj.rotation_euler = (math.radians(-90.0), 0.0, 0.0)
    light_obj.parent = phone
    _link_to_collection(light_obj, col)

    # Parent to Mixamo hand bone if found
    if hero_rig and hero_rig.type == "ARMATURE":
        bone_name = next((b for b in hand_bone_candidates if b in hero_rig.data.bones), None)
        if bone_name:
            phone.parent = hero_rig
            phone.parent_type = "BONE"
            phone.parent_bone = bone_name
            phone.location = (0.02, 0.06, 0.02)
            phone.rotation_euler = (math.radians(75.0), math.radians(15.0), math.radians(-20.0))

    return phone


def stage_shot1_phone_and_camera(hero_rig, cam_obj, start_f=1, end_f=75, chest_height=1.42,
                                 origin=None, right=None, fwd=None, attach_phone=True):
    """
    Frames Shot 1 as a tight 45mm chest-up medium shot (eliminating empty
    headroom) with a subtle handheld push-in and attaches the glowing phone.
    """
    phone = attach_glowing_phone_to_hand(hero_rig) if attach_phone else None

    cam_obj.data.lens = 45.0
    cam_obj.data.dof.use_dof = False  # Keeps 3D lower-third captions tack-sharp

    tracked = any(c.type == "TRACK_TO" for c in cam_obj.constraints)
    if origin is not None and right is not None and fwd is not None:
        # Director staging: hero faces fwd (here -Y); camera sits in front of him.
        # Distances scaled x1.6 from the patch's 1.65->1.42 m: this pipeline's
        # 24 mm vertical sensor makes 45 mm far tighter than the patch assumed
        # (at 1.65 m the head/HUD crop out of frame, verified on a local still).
        start_loc = Vector(origin) + Vector(right) * 0.18 + Vector(fwd) * 2.65 + Vector((0, 0, chest_height + 0.05))
        end_loc = Vector(origin) + Vector(right) * 0.10 + Vector(fwd) * 2.40 + Vector((0, 0, chest_height + 0.03))
    else:
        hx, hy, hz = hero_rig.location
        start_loc = Vector((hx + 0.12, hy - 1.65, hz + chest_height + 0.05))
        end_loc = Vector((hx + 0.06, hy - 1.42, hz + chest_height + 0.03))

    # Subtle push-in in front of the hero
    cam_obj.location = start_loc
    if not tracked:
        cam_obj.rotation_euler = (math.radians(88.0), 0.0, math.radians(4.0))
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=start_f)
    cam_obj.keyframe_insert(data_path="location", frame=start_f)

    cam_obj.location = end_loc
    if not tracked:
        cam_obj.rotation_euler = (math.radians(89.0), 0.0, math.radians(2.0))
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=end_f)
    cam_obj.keyframe_insert(data_path="location", frame=end_f)

    return phone


def stage_shot3_chase_separation(hero_rig, zombie_rig, cam_obj, start_f=151, end_f=225,
                                 separation_m=2.3, speed_mps=5.2,
                                 origin=None, right=None, fwd=None, also_move=None,
                                 sprint_direction=None):
    """
    Fixes Shot 3 clipping by placing the zombie 2.3m behind and slightly offset
    from the hero, framing with a dynamic low-angle 28mm diagonal chase lens,
    and translating all three forward along +Y through the 3D street set.
    """
    cam_obj.data.lens = 28.0
    cam_obj.data.dof.use_dof = False
    if origin is not None and right is not None and fwd is not None:
        # Director staging: zombie separation_m behind the hero (-fwd) and 0.65m
        # to the opposite side from the camera; 28mm diagonal front-chase camera.
        zombie_rig.location = (Vector(origin) - Vector(right) * 0.65
                               - Vector(fwd) * separation_m)
        cam_obj.location = (Vector(origin) + Vector(right) * 1.15 + Vector(fwd) * 2.45
                            + Vector((0, 0, 1.15)))
    else:
        hx, hy, hz = hero_rig.location
        zombie_rig.location = (hx - 0.65, hy - separation_m, hz)
        cam_obj.location = (hx + 1.15, hy + 2.45, hz + 1.15)
        cam_obj.rotation_euler = (math.radians(86.0), 0.0, math.radians(155.0))

    # Move hero, zombie, and camera forward together so buildings & neon rush past
    animate_forward_sprint(hero_rig, cam_obj, start_f=start_f, end_f=end_f,
                           speed_mps=speed_mps, axis="Y",
                           also_move=[zombie_rig] + list(also_move or []),
                           direction=sprint_direction)


# ==============================================================================
# FIX 4: MIXAMO HAIR ALPHA & SKIN/CLOTH ROUGHNESS REPAIR
# ==============================================================================

def fix_mixamo_hair_and_roughness(root_obj=None, skin_roughness=0.55, cloth_roughness=0.85,
                                  hair_keywords=("hair", "lash", "brow", "eyelash"),
                                  skin_keywords=("skin", "body", "head", "face", "arm", "leg")):
    """
    Repairs imported Mixamo FBX materials:
      - Hair / Eyelashes: KEEPS Alpha linked and sets hashed/dithered blending
        so hair cards render cleanly without dark patchy blocks.
      - Skin & Cloth: DISCONNECTS accidental Alpha links (fixes cloth holes),
        caps Specular at 0.20, and sets realistic roughness (0.55 skin / 0.85 cloth)
        to eliminate orange plastic forearm/knee glare.
    If root_obj is None, scans all materials in bpy.data.materials.
    """
    if root_obj is not None:
        objs = [root_obj] + list(root_obj.children_recursive)
        mats = {slot.material for o in objs if o.type == "MESH" for slot in o.material_slots if slot.material}
    else:
        mats = set(bpy.data.materials)

    for mat in mats:
        if not mat or not mat.use_nodes:
            continue
        name_l = mat.name.lower()
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue

        is_hair = any(k in name_l for k in hair_keywords)
        is_skin = any(k in name_l for k in skin_keywords)

        if is_hair:
            # Keep Alpha connected for hair cards; use hashed/dithered transparency
            if hasattr(mat, "blend_method"):
                mat.blend_method = "HASHED"
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "DITHERED"
            bsdf.inputs["Roughness"].default_value = 0.62
        else:
            # Disconnect accidental FBX Alpha links on skin & cloth
            if "Alpha" in bsdf.inputs:
                for lk in list(bsdf.inputs["Alpha"].links):
                    nt.links.remove(lk)
                bsdf.inputs["Alpha"].default_value = 1.0
            if hasattr(mat, "blend_method"):
                mat.blend_method = "OPAQUE"

            # Kill plastic sheen on skin and cloth
            target_rough = skin_roughness if is_skin else cloth_roughness
            if not bsdf.inputs["Roughness"].is_linked:
                bsdf.inputs["Roughness"].default_value = max(bsdf.inputs["Roughness"].default_value, target_rough)
            for spec_key in ("Specular IOR Level", "Specular"):
                if spec_key in bsdf.inputs and not bsdf.inputs[spec_key].is_linked:
                    bsdf.inputs[spec_key].default_value = 0.20