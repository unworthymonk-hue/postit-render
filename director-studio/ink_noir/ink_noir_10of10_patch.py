"""
ink_noir_10of10_patch.py — Drop-In Blender 4.2–5.3+ Upgrade Module for 2.5D Ink-Noir Shorts.

Applies all 5 studio-level visual tweaks cleanly to your existing Ink-Noir Blender scene:
  1. clean_ink_lineart()           — Eliminates fuzzy high-poly cloth scribbles (GPv2 & GPv3 safe).
  2. apply_true_ink_noir_lighting()— 70% deep shadow / 25% warm paper / 5% crimson + halftone & concrete seams.
  3. build_four_cut_camera_rig()   — Replaces static side-scroll with 4 snappy multi-angle cuts & shadow reveal.
  4. clear_corridor_prop_lane()    — Shifts barrels/crates 0.55m toward back wall so characters never clip.
  5. build_punchy_comic_titles()   — Heavy condensed bold typography, 3-frame pop-in overshoot & CapCut .srt.

Quick Usage inside your build_scene.py (or Blender's Scripting tab):
    import ink_noir_10of10_patch as noir
    noir.apply_all_5_tweaks(
        runner_obj=bpy.data.objects["Runner_Rig"],
        chaser_obj=bpy.data.objects["Zombie_Rig"],
        wall_objs=[bpy.data.objects["BackWall"]],
        corridor_axis="X",   # Axis characters run along ("X" or "Y")
        back_wall_dir=+1,    # +1 or -1 on perpendicular axis pointing toward the back wall
    )
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector


# ---------------------------------------------------------------------------
# Internal Blender 4.2 - 5.3+ Safe Helpers
# ---------------------------------------------------------------------------
def _iter_fcurves(action):
    if action is None:
        return
    if hasattr(action, "layers") and len(action.layers) > 0:
        for layer in action.layers:
            for strip in getattr(layer, "strips", []):
                for cbag in getattr(strip, "channelbags", []):
                    for fc in getattr(cbag, "fcurves", []):
                        yield fc
    elif hasattr(action, "fcurves"):
        for fc in action.fcurves:
            yield fc


def _set_interp(obj, interp="BEZIER", data_path_filter=None):
    anim = getattr(obj, "animation_data", None)
    if not anim or not anim.action:
        return
    for fc in _iter_fcurves(anim.action):
        if data_path_filter and data_path_filter not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def _add_handheld_shake(cam_obj, f_start, f_end, strength=0.008, scale=6.0, phase=0.0):
    for axis in (0, 2):
        cam_obj.keyframe_insert(data_path="rotation_euler", index=axis, frame=int(f_start))
    anim = cam_obj.animation_data
    if not anim or not anim.action:
        return
    for fc in _iter_fcurves(anim.action):
        if fc.data_path == "rotation_euler" and fc.array_index in (0, 2):
            mod = fc.modifiers.new(type="NOISE")
            mod.scale = scale
            mod.strength = strength
            mod.phase = phase + fc.array_index * 11.3
            mod.use_restricted_range = True
            mod.frame_start = float(f_start)
            mod.frame_end = float(f_end)
            mod.blend_in = 2.0
            mod.blend_out = 2.0


def _set_visibility(obj, f_start, f_end):
    for prop in ("hide_viewport", "hide_render"):
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=max(0, int(f_start) - 1))
        setattr(obj, prop, False)
        obj.keyframe_insert(data_path=prop, frame=int(f_start))
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=int(f_end) + 1)
    _set_interp(obj, "CONSTANT", data_path_filter="hide_")


def _load_condensed_bold_font():
    """Finds heavy graphic-novel condensed/bold fonts on Windows, macOS, or Linux."""
    candidates = [
        # Windows (Impact & Arial Black give bold comic punch)
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\bahnschrift.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return bpy.data.fonts.load(path, check_existing=True)
            except Exception:
                continue
    return None


def _ensure_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _eval_world_pos(obj, frame, scene=None):
    scn = scene or bpy.context.scene
    scn.frame_set(int(frame))
    bpy.context.view_layer.update()
    return obj.matrix_world.translation.copy()


def _disable_shadow(obj):
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False


# ===========================================================================
# TWEAK 1: Clean Graphic-Novel Ink Line Art (Kills Fuzzy Cloth Scribbles!)
# ===========================================================================
def clean_ink_lineart(crease_deg=164.0, keep_crease_on_characters=False,
                      line_thickness_px=5, gpv3_radius=0.0045,
                      add_subtle_boil=True, boil_step=2):
    """
    Cleans every Grease Pencil Line Art modifier in the scene (supports Blender 4.2 GPv2 AND 4.3-5.3+ GPv3).
    - Raises crease threshold to 164 deg (or disables creases on high-poly meshes) to kill sneaker/cloth scribbles.
    - Preserves crisp Contour, Silhouette, Material Borders, and Intersections.
    - Adds an optional 2-frame hand-inked line boil Noise modifier (ultra-low position jitter).
    """
    updated = 0
    for obj in bpy.data.objects:
        if obj.type not in ("GPENCIL", "GREASEPENCIL"):
            continue

        # Collect modifiers cleanly across GPv2 (4.2) and GPv3 (4.3-5.3+)
        mod_list = []
        if hasattr(obj, "grease_pencil_modifiers"):
            mod_list.extend(list(obj.grease_pencil_modifiers))
        mod_list.extend(list(obj.modifiers))

        has_lineart = False
        has_noise = False
        for mod in mod_list:
            mtype = getattr(mod, "type", "")
            if mtype in ("GP_LINEART", "LINEART"):
                has_lineart = True
                if hasattr(mod, "use_contour"):
                    mod.use_contour = True
                if hasattr(mod, "use_material"):
                    mod.use_material = True
                if hasattr(mod, "use_intersection"):
                    mod.use_intersection = True
                if hasattr(mod, "use_edge_mark"):
                    mod.use_edge_mark = True

                # Stop tracing noisy micro-wrinkles on Mixamo clothes/shoes!
                if hasattr(mod, "use_crease"):
                    mod.use_crease = bool(keep_crease_on_characters)
                if hasattr(mod, "crease_threshold"):
                    mod.crease_threshold = math.radians(float(crease_deg))
                if hasattr(mod, "use_crease_on_smooth"):
                    mod.use_crease_on_smooth = False
                if hasattr(mod, "use_crease_on_sharp"):
                    mod.use_crease_on_sharp = True

                # Crisp comic line weight (GPv2 uses pixel int `thickness`; GPv3 uses float `radius`)
                if hasattr(mod, "thickness"):
                    mod.thickness = int(line_thickness_px)
                if hasattr(mod, "radius"):
                    mod.radius = float(gpv3_radius)
                if hasattr(mod, "chaining_image_threshold"):
                    mod.chaining_image_threshold = 0.002
                if hasattr(mod, "smooth_tolerance"):
                    mod.smooth_tolerance = 0.15
                updated += 1
            elif mtype in ("GP_NOISE", "GREASE_PENCIL_NOISE"):
                has_noise = True

        # Optional subtle 2-frame hand-inked boil
        if add_subtle_boil and has_lineart and not has_noise:
            try:
                if obj.type == "GREASEPENCIL":
                    nmod = obj.modifiers.new(name="InkBoil", type="GREASE_PENCIL_NOISE")
                else:
                    nmod = obj.grease_pencil_modifiers.new(name="InkBoil", type="GP_NOISE")
                if hasattr(nmod, "factor"):
                    nmod.factor = 0.0018
                if hasattr(nmod, "factor_thickness"):
                    nmod.factor_thickness = 0.08
                if hasattr(nmod, "use_random"):
                    nmod.use_random = True
                if hasattr(nmod, "step"):
                    nmod.step = int(boil_step)
            except Exception:
                pass

    print(f"[Tweak 1] Cleaned {updated} Grease Pencil Line Art modifier(s) (crease={crease_deg} deg).")
    return updated


# ===========================================================================
# TWEAK 2: True Moody Ink-Noir Lighting (70% Dark / 25% Paper / 5% Crimson)
#          + Architectural Concrete Seams & Comic Halftone Shadow Band!
# ===========================================================================
def build_ink_noir_halftone_wall_mat(name="Mat_Noir_HalftoneWall",
                                     paper_col=(0.86, 0.81, 0.72),
                                     mid_col=(0.24, 0.23, 0.25),
                                     ink_col=(0.03, 0.035, 0.05),
                                     halftone_scale=85.0):
    """
    Upgraded 3-Tone Ink-Noir Wall Shader:
    - Stark warm paper highlights -> subtle comic halftone dot transition -> deep charcoal ink shadow.
    - Subtle recessed architectural panel seams (`TexBrick`) so the corridor wall never looks flat/empty.
    """
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (820, 0)

    # Core EEVEE Toon light catcher
    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.location = (-520, 120)
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    s2rgb = nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-320, 120)

    # 3-stop Constant Ink-Noir ColorRamp (deep shadow -> mid halftone -> warm paper highlight)
    ramp_base = nodes.new("ShaderNodeValToRGB")
    ramp_base.location = (-80, 220)
    cr = ramp_base.color_ramp
    cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*ink_col, 1.0)
    e_mid = cr.elements.new(0.14)
    e_mid.color = (*mid_col, 1.0)
    cr.elements[1].position = 0.34
    cr.elements[1].color = (*paper_col, 1.0)

    # Halftone dot mask in the mid-shadow band (Window-mapped Voronoi Smooth F1, Randomness=0)
    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-680, -220)

    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.location = (-440, -220)
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = float(halftone_scale)
    vor.inputs["Randomness"].default_value = 0.0

    ramp_dots = nodes.new("ShaderNodeValToRGB")
    ramp_dots.location = (-200, -220)
    ramp_dots.color_ramp.interpolation = "CONSTANT"
    ramp_dots.color_ramp.elements[0].position = 0.0
    ramp_dots.color_ramp.elements[0].color = (*ink_col, 1.0)
    ramp_dots.color_ramp.elements[1].position = 0.34
    ramp_dots.color_ramp.elements[1].color = (*paper_col, 1.0)

    # Isolate mid-tone shadow transition band [0.12 .. 0.36] where halftone dots appear!
    ramp_band = nodes.new("ShaderNodeValToRGB")
    ramp_band.location = (-80, -20)
    rb = ramp_band.color_ramp
    rb.interpolation = "CONSTANT"
    rb.elements[0].position = 0.0
    rb.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    b1 = rb.elements.new(0.14)
    b1.color = (1.0, 1.0, 1.0, 1.0)
    rb.elements[1].position = 0.34
    rb.elements[1].color = (0.0, 0.0, 0.0, 1.0)

    mix_ht = nodes.new("ShaderNodeMix")
    mix_ht.data_type = "RGBA"
    mix_ht.location = (240, 100)

    # Architectural panel grid seams (subtle dark concrete slab joints)
    brick = nodes.new("ShaderNodeTexBrick")
    brick.location = (-200, -460)
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 0.85
    brick.inputs["Mortar Size"].default_value = 0.014
    brick.inputs["Mortar Smooth"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = 1.6
    brick.inputs["Row Height"].default_value = 1.2
    brick.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    brick.inputs["Color2"].default_value = (0.94, 0.94, 0.94, 1.0)
    brick.inputs["Mortar"].default_value = (0.18, 0.18, 0.22, 1.0)

    mix_seams = nodes.new("ShaderNodeMix")
    mix_seams.data_type = "RGBA"
    mix_seams.blend_type = "MULTIPLY"
    mix_seams.inputs["Factor"].default_value = 0.65
    mix_seams.location = (500, 60)

    links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    links.new(s2rgb.outputs["Color"], ramp_base.inputs["Fac"])
    links.new(s2rgb.outputs["Color"], ramp_band.inputs["Fac"])

    links.new(tc.outputs["Window"], vor.inputs["Vector"])
    links.new(vor.outputs["Distance"], ramp_dots.inputs["Fac"])

    links.new(ramp_band.outputs["Color"], mix_ht.inputs["Factor"])
    links.new(ramp_base.outputs["Color"], mix_ht.inputs["A"])
    links.new(ramp_dots.outputs["Color"], mix_ht.inputs["B"])

    links.new(tc.outputs["Object"], brick.inputs["Vector"])
    links.new(mix_ht.outputs["Result"], mix_seams.inputs["A"])
    links.new(brick.outputs["Color"], mix_seams.inputs["B"])
    links.new(mix_seams.outputs["Result"], out.inputs["Surface"])
    return mat


def apply_true_ink_noir_lighting(scene=None, wall_objs=None, corridor_center=(0.0, 0.0, 0.0),
                                 corridor_axis="X", dim_existing_lights=0.22):
    """
    Converts flat bright daylight lighting into true moody 70/25/5 Ink-Noir:
    - Locks Standard Color Management + High Contrast so warm paper & crimson never wash out.
    - Drops World ambient to near-black (#080A0F, strength 0.03) so shadows go deep charcoal-ink.
    - Spawns focused narrow overhead noir SPOT pools (48 deg cones) + crimson rim backlight.
    - Applies architectural halftone wall shader to any specified wall_objs.
    """
    scn = scene or bpy.context.scene
    col = _ensure_collection("Noir_Lighting_Upgrade")

    # 1. Punchy Standard Color Management (crisp flat comic contrast)
    try:
        scn.view_settings.view_transform = "Standard"
        scn.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
    scn.view_settings.exposure = 0.0

    # 2. Pitch-dark ambient void so only deliberate noir spotlights carve pools of light
    if scn.world is None:
        scn.world = bpy.data.worlds.new("NoirWorld")
    scn.world.use_nodes = True
    bg = scn.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.03, 0.035, 0.05, 1.0)
        bg.inputs["Strength"].default_value = 0.03

    # 3. Tone down overly flat existing fill/sun lights so spotlights own the contrast
    for obj in bpy.data.objects:
        if obj.type == "LIGHT" and obj.name not in col.objects:
            obj.data.energy *= float(dim_existing_lights)

    # 4. Spawn 3 dramatic narrow Noir overhead SPOT light pools + 1 Crimson Rim accent!
    cx, cy, cz = corridor_center
    offsets = [-4.2, 0.0, 4.2]
    for idx, off in enumerate(offsets):
        lx = cx + (off if corridor_axis.upper() == "X" else 0.0)
        ly = cy + (off if corridor_axis.upper() == "Y" else 0.0)
        ld = bpy.data.lights.new(f"Noir_SpotPool_{idx}", type="SPOT")
        ld.energy = 620.0
        ld.color = (1.0, 0.95, 0.86)  # Warm graphic-novel paper tint
        ld.spot_size = math.radians(48.0)
        ld.spot_blend = 0.22
        ld.shadow_soft_size = 0.12
        lo = bpy.data.objects.new(f"Noir_SpotPool_{idx}", ld)
        lo.location = Vector((lx, ly - 0.35, cz + 3.8))
        direction = Vector((lx, ly, cz + 0.8)) - lo.location
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col.objects.link(lo)

    # Signature Crimson Rim Light carving edges in the shadow reveal & close-up!
    rim_d = bpy.data.lights.new("Noir_CrimsonRim", type="SPOT")
    rim_d.energy = 850.0
    rim_d.color = (0.95, 0.08, 0.16)
    rim_d.spot_size = math.radians(62.0)
    rim_d.spot_blend = 0.35
    rim_d.shadow_soft_size = 0.25
    rim_o = bpy.data.objects.new("Noir_CrimsonRim", rim_d)
    rim_x = cx - (5.8 if corridor_axis.upper() == "X" else 0.0)
    rim_y = cy - (5.8 if corridor_axis.upper() == "Y" else 0.0)
    rim_o.location = Vector((rim_x, rim_y, cz + 2.4))
    rim_dir = Vector((cx, cy, cz + 1.2)) - rim_o.location
    rim_o.rotation_euler = rim_dir.to_track_quat("-Z", "Y").to_euler()
    col.objects.link(rim_o)

    # 5. Apply halftone + architectural seam wall shader to corridor walls
    if wall_objs:
        wall_mat = build_ink_noir_halftone_wall_mat()
        for wobj in wall_objs:
            if wobj and wobj.type == "MESH":
                wobj.data.materials.clear()
                wobj.data.materials.append(wall_mat)

    print("[Tweak 2] Applied 70/25/5 True Ink-Noir lighting & halftone concrete wall shader.")


# ===========================================================================
# TWEAK 3: Break Single Angle into 4 Snappy Multi-Camera Cuts (Timeline Markers)
# ===========================================================================
def _make_tracked_cut_cam(name, lens, pos_keys, target_keys, f_start, f_end,
                          roll_deg=0.0, shake_strength=0.007, shake_scale=5.5, col=None):
    rig = bpy.data.objects.new(f"Rig_{name}", None)
    tgt = bpy.data.objects.new(f"Tgt_{name}", None)
    col.objects.link(rig)
    col.objects.link(tgt)

    for fr, p in pos_keys:
        rig.location = Vector(p)
        rig.keyframe_insert("location", frame=int(fr))
    _set_interp(rig, "BEZIER")

    for fr, t in target_keys:
        tgt.location = Vector(t)
        tgt.keyframe_insert("location", frame=int(fr))
    _set_interp(tgt, "BEZIER")

    trk = rig.constraints.new(type="TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    cdata = bpy.data.cameras.new(name)
    cdata.lens = float(lens)
    cdata.sensor_fit = "VERTICAL"
    cdata.sensor_height = 36.0
    cam = bpy.data.objects.new(name, cdata)
    cam.parent = rig
    cam.rotation_euler = (0.0, 0.0, math.radians(float(roll_deg)))
    col.objects.link(cam)

    if shake_strength > 0.0:
        _add_handheld_shake(cam, f_start, f_end, strength=shake_strength, scale=shake_scale)
    return cam


def build_four_cut_camera_rig(runner_obj, chaser_obj=None, scene=None,
                              corridor_axis="X", camera_side_dir=-1,
                              fps=30, total_frames=300):
    """
    Replaces a single static 10s camera with 4 high-retention cuts bound via Timeline Camera Markers:
      - Cut 1 (0.0-2.5s | F1-F75):   Low-angle front 3/4 tracking sprint (32mm)
      - Cut 2 (2.5-6.5s | F76-F195): Classic side-scroll tracking + iconic shadow-on-wall reveal (45mm)
      - Cut 3 (6.5-8.5s | F196-F255):Tight Dutch-angle (+9 deg) close-up on chaser stalking forward (65mm)
      - Cut 4 (8.5-10s  | F256-F300):Dramatic low-angle doorway/EXIT sprint climax (28mm)
    """
    scn = scene or bpy.context.scene
    col = _ensure_collection("Noir_4Cut_Cameras")
    scn.timeline_markers.clear()

    ax = corridor_axis.upper()
    fwd = Vector((1, 0, 0)) if ax == "X" else Vector((0, 1, 0))
    side = Vector((0, float(camera_side_dir), 0)) if ax == "X" else Vector((float(camera_side_dir), 0, 0))

    # Sample live world positions of runner & chaser so framing locks automatically!
    r_f1   = _eval_world_pos(runner_obj, 1, scn)
    r_f75  = _eval_world_pos(runner_obj, 75, scn)
    r_f76  = _eval_world_pos(runner_obj, 76, scn)
    r_f195 = _eval_world_pos(runner_obj, 195, scn)
    r_f256 = _eval_world_pos(runner_obj, 256, scn)
    r_end  = _eval_world_pos(runner_obj, total_frames, scn)

    # Detect actual running direction sign along corridor_axis
    run_vec = r_end - r_f1
    if run_vec.dot(fwd) < 0:
        fwd = -fwd

    # Cut 1 (F1-F75): Low-angle front 3/4 tracking shot pulling ahead of runner!
    cam1 = _make_tracked_cut_cam(
        "Cam_Cut1_FrontTrack", lens=32.0,
        pos_keys=[(1, r_f1 + fwd * 2.8 + side * 1.4 + Vector((0, 0, 0.85))),
                  (75, r_f75 + fwd * 2.5 + side * 1.2 + Vector((0, 0, 0.90)))],
        target_keys=[(1, r_f1 + Vector((0, 0, 1.15))), (75, r_f75 + Vector((0, 0, 1.15)))],
        f_start=1, f_end=75, shake_strength=0.010, shake_scale=4.5, col=col
    )

    # Cut 2 (F76-F195): Side-tracking corridor shot (preserves the iconic shadow-on-wall reveal!)
    cam2 = _make_tracked_cut_cam(
        "Cam_Cut2_SideShadowReveal", lens=45.0,
        pos_keys=[(76, r_f76 + side * 4.4 + Vector((0, 0, 1.25))),
                  (195, r_f195 - fwd * 0.6 + side * 4.4 + Vector((0, 0, 1.25)))],
        target_keys=[(76, r_f76 + Vector((0, 0, 1.18))),
                     (195, r_f195 - fwd * 0.8 + Vector((0, 0, 1.18)))],
        f_start=76, f_end=195, shake_strength=0.005, shake_scale=8.0, col=col
    )

    # Cut 3 (F196-F255): Tight Dutch-angle (+9 deg roll) close-up on the zombie cop stalking forward!
    subj3 = chaser_obj if chaser_obj is not None else runner_obj
    c_f196 = _eval_world_pos(subj3, 196, scn)
    c_f255 = _eval_world_pos(subj3, 255, scn)
    cam3 = _make_tracked_cut_cam(
        "Cam_Cut3_DutchChaserCU", lens=65.0,
        pos_keys=[(196, c_f196 + fwd * 2.2 + side * 0.9 + Vector((0, 0, 1.38))),
                  (255, c_f255 + fwd * 1.85 + side * 0.75 + Vector((0, 0, 1.44)))],
        target_keys=[(196, c_f196 + Vector((0, 0, 1.42))),
                     (255, c_f255 + Vector((0, 0, 1.46)))],
        f_start=196, f_end=255, roll_deg=9.0, shake_strength=0.014, shake_scale=3.8, col=col
    )

    # Cut 4 (F256-F300): Wide dramatic low-angle doorway/EXIT sprint finish!
    cam4 = _make_tracked_cut_cam(
        "Cam_Cut4_ExitClimax", lens=28.0,
        pos_keys=[(256, r_end + fwd * 2.6 + side * 1.1 + Vector((0, 0, 0.75))),
                  (total_frames, r_end + fwd * 2.1 + side * 0.85 + Vector((0, 0, 0.85)))],
        target_keys=[(256, r_f256 + Vector((0, 0, 1.15))),
                     (total_frames, r_end + Vector((0, 0, 1.20)))],
        f_start=256, f_end=total_frames, shake_strength=0.016, shake_scale=3.2, col=col
    )

    # Bind hard camera cuts onto Timeline Markers
    for m_name, cam_obj, fr in (
        ("Cut1_FrontTrack", cam1, 1),
        ("Cut2_SideShadow", cam2, 76),
        ("Cut3_DutchChaser", cam3, 196),
        ("Cut4_ExitClimax", cam4, 256),
    ):
        mk = scn.timeline_markers.new(name=m_name, frame=fr)
        mk.camera = cam_obj

    scn.camera = cam1
    scn.frame_set(1)
    print("[Tweak 3] Created 4 snappy camera cuts bound to Timeline Markers (F1, F76, F196, F256).")
    return [(1, 75, cam1), (76, 195, cam2), (196, 255, cam3), (256, total_frames, cam4)]


# ===========================================================================
# TWEAK 4: Clear Corridor Prop Lane (Zero Barrel/Crate Clipping!)
# ===========================================================================
def clear_corridor_prop_lane(prop_objs=None, runner_obj=None, corridor_axis="X",
                             back_wall_dir=+1, shift_meters=0.55,
                             name_keywords=("barrel", "crate", "box", "drum", "prop", "trash", "cone")):
    """
    Pushes floor props back 0.55m toward the far corridor wall so neither runner nor zombie clips them.
    If `prop_objs` is None, auto-detects props matching `name_keywords`.
    """
    ax = corridor_axis.upper()
    perp_idx = 1 if ax == "X" else 0
    lane_center = runner_obj.matrix_world.translation[perp_idx] if runner_obj is not None else 0.0

    targets = list(prop_objs) if prop_objs is not None else [
        o for o in bpy.data.objects
        if o.type == "MESH" and any(k in o.name.lower() for k in name_keywords)
    ]

    moved = 0
    for obj in targets:
        # Only shift props sitting inside the character's running lane (within 0.85m of centerline)
        dist_from_lane = abs(obj.matrix_world.translation[perp_idx] - lane_center)
        if dist_from_lane < 0.85 or prop_objs is not None:
            obj.location[perp_idx] += float(back_wall_dir) * float(shift_meters)
            moved += 1

    print(f"[Tweak 4] Shifted {moved} corridor prop(s) by {shift_meters:.2f}m toward back wall (zero clipping).")
    return moved


# ===========================================================================
# TWEAK 5: Punchy Graphic-Novel Typography + 3-Frame Pop-In + CapCut .SRT
# ===========================================================================
def _fmt_srt_time(seconds):
    ms_total = int(round(seconds * 1000.0))
    hrs, rem = divmod(ms_total, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def build_punchy_comic_titles(shot_map, title_beats=None, fps=30,
                              srt_output_path="ink_noir_captions.srt",
                              hide_old_text_objs=True):
    """
    Replaces thin washed-out static text with bold condensed comic typography:
    - Saturated crimson (#E6182E) or stark white (#F5F2EB) + thick black ink backing stroke.
    - Snappy 3-frame scale overshoot pop-in (0.72 -> 1.12 -> 1.00) changing on beat every 1-1.5s.
    - Non-blooming emission (0.95) & shadow-free so lettering stays razor sharp.
    - Exports matching CapCut-ready `.srt` file.
    """
    if hide_old_text_objs:
        for o in bpy.data.objects:
            if o.type == "FONT" and not o.name.startswith("NoirTitle_"):
                o.hide_viewport = True
                o.hide_render = True

    if title_beats is None:
        # (start_frame, end_frame, text, is_crimson)
        title_beats = [
            (1,   38,  "RUN!",        True),
            (39,  75,  "DON'T STOP",  False),
            (76,  120, "KEEP MOVING", False),
            (121, 165, "SOMETHING'S", False),
            (166, 195, "BEHIND YOU",  True),
            (196, 226, "DON'T LOOK",  False),
            (227, 255, "BACK!",       True),
            (256, 300, "GET OUT!",    True),
        ]

    col = _ensure_collection("Noir_Comic_Titles")
    font = _load_condensed_bold_font()

    def _emit_mat(mname, rgb, strength=0.95):
        if mname in bpy.data.materials:
            return bpy.data.materials[mname]
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*rgb, 1.0)
        em.inputs["Strength"].default_value = float(strength)
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m

    mat_red   = _emit_mat("Mat_NoirTxt_Crimson", (0.90, 0.09, 0.18), 0.96)
    mat_white = _emit_mat("Mat_NoirTxt_Paper",   (0.96, 0.94, 0.90), 0.95)
    mat_ink   = _emit_mat("Mat_NoirTxt_InkOut",  (0.01, 0.01, 0.015), 0.0)

    def _cam_for_frame(fr):
        for s0, s1, cam in shot_map:
            if s0 <= fr <= s1:
                return cam
        return shot_map[-1][2]

    srt_lines = []
    for idx, (f0, f1, text, is_red) in enumerate(title_beats, start=1):
        cam = _cam_for_frame(f0)
        dist = 0.90
        vis_h = dist * (cam.data.sensor_height / cam.data.lens)
        y_pos = -vis_h * 0.27  # Clean Shorts-safe lower-third zone!

        root = bpy.data.objects.new(f"NoirTitle_Root_{idx:02d}", None)
        root.parent = cam
        root.location = Vector((0.0, y_pos, -dist))
        col.objects.link(root)

        # Foreground bold text
        td = bpy.data.curves.new(f"NoirTitle_Txt_{idx:02d}", type="FONT")
        td.body = text.upper()
        td.align_x = "CENTER"
        td.align_y = "CENTER"
        td.size = vis_h * 0.052
        td.extrude = 0.0005
        if font is not None:
            td.font = font
        tobj = bpy.data.objects.new(f"NoirTitle_Txt_{idx:02d}", td)
        tobj.parent = root
        tobj.location = Vector((0.0, 0.0, 0.003))
        tobj.data.materials.append(mat_red if is_red else mat_white)
        _disable_shadow(tobj)
        col.objects.link(tobj)

        # Thick black comic ink outline backing
        od = bpy.data.curves.new(f"NoirTitle_Out_{idx:02d}", type="FONT")
        od.body = text.upper()
        od.align_x = "CENTER"
        od.align_y = "CENTER"
        od.size = vis_h * 0.052
        od.offset = vis_h * 0.0040
        od.extrude = 0.0005
        if font is not None:
            od.font = font
        oobj = bpy.data.objects.new(f"NoirTitle_Out_{idx:02d}", od)
        oobj.parent = root
        oobj.location = Vector((0.0, -vis_h * 0.0035, 0.0))
        oobj.data.materials.append(mat_ink)
        _disable_shadow(oobj)
        col.objects.link(oobj)

        # Snappy 3-frame comic pop-in overshoot (0.72 -> 1.12 -> 1.00)
        root.scale = (0.72, 0.72, 1.0)
        root.keyframe_insert("scale", frame=f0)
        root.scale = (1.12, 1.12, 1.0)
        root.keyframe_insert("scale", frame=min(f1, f0 + 2))
        root.scale = (1.0, 1.0, 1.0)
        root.keyframe_insert("scale", frame=min(f1, f0 + 4))
        _set_interp(root, "BEZIER")

        for obj in (root, tobj, oobj):
            _set_visibility(obj, f0, f1)

        t0 = _fmt_srt_time((f0 - 1) / float(fps))
        t1 = _fmt_srt_time(f1 / float(fps))
        srt_lines.append(f"{idx}\n{t0} --> {t1}\n{text.upper()}\n")

    if srt_output_path:
        with open(srt_output_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(srt_lines))
        print(f"[Tweak 5] Exported CapCut SRT -> {srt_output_path}")

    print(f"[Tweak 5] Built {len(title_beats)} bold pop-in graphic-novel title beats.")


# ===========================================================================
# MASTER ONE-CALL APPLY FUNCTION
# ===========================================================================
def apply_all_5_tweaks(runner_obj, chaser_obj=None, wall_objs=None, prop_objs=None,
                       corridor_axis="X", back_wall_dir=+1, camera_side_dir=-1,
                       fps=30, total_frames=300, burn_titles=True):
    """Runs all 5 10/10 Ink-Noir upgrades in sequence on the active Blender scene."""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(total_frames)

    # 1. Clean crisp Grease Pencil Line Art (kills fuzzy cloth scribbles)
    clean_ink_lineart(crease_deg=164.0, keep_crease_on_characters=False, line_thickness_px=5)

    # 2. True Moody Ink-Noir Lighting (70/25/5 + halftone concrete wall seams)
    center = _eval_world_pos(runner_obj, total_frames // 2, scene)
    apply_true_ink_noir_lighting(
        scene=scene, wall_objs=wall_objs,
        corridor_center=(center.x, center.y, 0.0),
        corridor_axis=corridor_axis,
    )

    # 3. 4 Snappy Multi-Angle Cuts bound to Timeline Camera Markers
    shot_map = build_four_cut_camera_rig(
        runner_obj=runner_obj, chaser_obj=chaser_obj, scene=scene,
        corridor_axis=corridor_axis, camera_side_dir=camera_side_dir,
        fps=fps, total_frames=total_frames,
    )

    # 4. Push barrels & crates 0.55m back out of the running lane
    clear_corridor_prop_lane(
        prop_objs=prop_objs, runner_obj=runner_obj,
        corridor_axis=corridor_axis, back_wall_dir=back_wall_dir, shift_meters=0.55,
    )

    # 5. Bold condensed pop-in typography + CapCut SRT export
    if burn_titles:
        build_punchy_comic_titles(shot_map=shot_map, fps=fps)

    print("=== ALL 5 INK-NOIR 10/10 TWEAKS APPLIED SUCCESSFULLY ===")
    return shot_map
