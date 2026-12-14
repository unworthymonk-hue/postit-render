"""Ink-Noir Diorama animated preview: real Mixamo mocap, every frame rendered.

Gemini guide style: Eevee, Standard/Medium High Contrast, void #0B0D12,
floating cutaway diorama, sun key + crimson rim, 2-tone cel constant ramp,
GP Line Art + noise boil, 12fps stepped characters in 30fps camera.
10s / 300f / 540x960. Beat1 hero sprint, beat2 zombie chase/reveal.
Args after --: --frames START END --out DIR --library DIR --director DIR
"""
import argparse, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

t0 = time.time()
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--frames", nargs=2, type=int, default=[1, 300])
p.add_argument("--out", default="out")
p.add_argument("--library", required=True)
p.add_argument("--director", required=True)
a = p.parse_args(argv)
sys.path.insert(0, a.director)
import characters, mocap_nla, compat_bpy  # noqa: E402

LIB = Path(a.library)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 300
sc.render.fps = 30

def srgb(h):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((c+0.055)/1.055)**2.4 if c > 0.04045 else c/12.92 for c in v)

INK, PAPER = srgb("#12161F"), srgb("#EAE3D5")
dio = bpy.data.collections.new("Diorama"); sc.collection.children.link(dio)

# --- cel shader (guide Phase 3: Diffuse -> ShaderToRGB -> constant ramp + hatch)
def cel(nt, base, hatch=True):
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*INK, 1)
    ramp.color_ramp.elements[1].position = 0.38
    ramp.color_ramp.elements[1].color = (*PAPER, 1)
    ramp.color_ramp.elements.new(0.85).color = (1, 1, 1, 1)
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    mix.inputs[1].default_value = (*base, 1)
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    final = mix
    if hatch:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'
        wv.inputs["Scale"].default_value = 45
        hr = nt.nodes.new("ShaderNodeValToRGB")
        hr.color_ramp.interpolation = 'CONSTANT'
        hr.color_ramp.elements[0].color = (0.68, 0.68, 0.68, 1)
        hr.color_ramp.elements[1].position = 0.5
        hr.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(tc.outputs["Window"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Color"], hr.inputs[0])
        hatched = nt.nodes.new("ShaderNodeMixRGB"); hatched.blend_type = 'MULTIPLY'
        hatched.inputs[0].default_value = 1.0
        nt.links.new(mix.outputs[0], hatched.inputs[1])
        nt.links.new(hr.outputs[0], hatched.inputs[2])
        mask = nt.nodes.new("ShaderNodeValToRGB")
        mask.color_ramp.interpolation = 'CONSTANT'
        mask.color_ramp.elements[0].color = (0, 0, 0, 1)
        mask.color_ramp.elements[1].position = 0.38
        mask.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(s2r.outputs[0], mask.inputs[0])
        sel = nt.nodes.new("ShaderNodeMixRGB")
        nt.links.new(mask.outputs[0], sel.inputs[0])
        nt.links.new(hatched.outputs[0], sel.inputs[1])
        nt.links.new(mix.outputs[0], sel.inputs[2])
        final = sel
    emit = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(final.outputs[0], emit.inputs[0])
    nt.links.new(emit.outputs[0], out.inputs[0])

def flatmat(name, color, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    if emit:
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = emit
        nt.links.new(e.outputs[0], out.inputs[0])
    else:
        cel(m.node_tree, color)
    return m

paper = flatmat("paper", (1.02, 0.98, 0.90))
paper_dim = flatmat("paper_dim", (0.82, 0.78, 0.68))
char = flatmat("charcoal", (0.16, 0.18, 0.23))
inkm = flatmat("ink", (0.05, 0.06, 0.08))
crimson = flatmat("crimson", (1.7, 0.10, 0.14), emit=1.6)
crimson_flat = flatmat("crimson_flat", (1.7, 0.10, 0.14))

def box(name, loc, dims, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bev", 'BEVEL'); mod.width = bevel; mod.segments = 2
    o.data.materials.append(mat)
    return o

# --- floating cutaway diorama: long slab sprint track + back wall + end wall
box("slab", (0, 0, -0.20), (11.0, 3.4, 0.40), char, bevel=0.03)
box("floortop", (0, 0, 0.005), (11.0, 3.4, 0.03), paper_dim)
backwall = box("backwall", (0, 1.61, 1.35), (11.0, 0.18, 2.7), paper)
endwall = box("endwall", (5.41, 0, 1.35), (0.18, 3.4, 2.7), paper_dim)
box("wallcap_back", (0, 1.61, 2.74), (11.1, 0.30, 0.08), char)
box("wallcap_end", (5.41, 0, 2.74), (0.30, 3.5, 0.08), char)
for i, x in enumerate(range(-5, 6, 2)):  # wall panel seams + crimson signs
    box(f"seam{i}", (x, 1.51, 1.35), (0.05, 0.04, 2.7), char)
box("door", (4.55, 1.50, 0.85), (0.9, 0.07, 1.7), inkm)
box("doorsign", (4.55, 1.45, 1.95), (0.75, 0.05, 0.22), crimson)
box("stripe", (0, -0.55, 0.025), (11.0, 0.10, 0.012), crimson_flat)
crate1 = box("crate1", (-4.6, 1.05, 0.26), (0.52, 0.52, 0.52), char, bevel=0.02)
crate2 = box("crate2", (-4.55, 1.02, 0.74), (0.42, 0.42, 0.42), paper_dim, bevel=0.02)
crate3 = box("crate3", (2.8, 1.15, 0.26), (0.52, 0.52, 0.52), char, bevel=0.02)
bpy.ops.mesh.primitive_cylinder_add(location=(0.6, 1.2, 0.34), radius=0.24, depth=0.68)
bpy.context.object.name = "barrel"
barrel = bpy.context.object
bpy.context.object.data.materials.append(crimson_flat)

# --- characters + mocap
hero = characters.load_character(LIB/"characters/hero_remy.fbx", "hero", 1.78, Vector((-4.2, -0.1, 0)))
zomb = characters.load_character(LIB/"characters/zombie_monster.fbx", "zombie", 1.85, Vector((-6.6, 0.35, 0)))
run = mocap_nla.import_clip(LIB/"animations/Fast Run.fbx", "run")
zrun = mocap_nla.import_clip(LIB/"animations/Zombie Running.fbx", "zrun")
cache = mocap_nla.ActionCache()
for char_d, clip in ((hero, run), (zomb, zrun)):
    act = cache.get(clip, char_d["role"], char_d["rest_len"])
    # 12fps stepped feel: stepped interpolation modifier on every fcurve (guide Phase 5)
    for fc in compat_bpy.fcurves_of(act):
        mod = fc.modifiers.new('STEPPED')
        mod.frame_step = 2.5
        mod.frame_offset = 0.0
    mocap_nla.bind_segment(char_d["arm"], act, 1, 300, f"{char_d['role']}_run")

# cel-ify character materials, palette-locked per role
HERO_PAL = [(1.15, 0.92, 0.72), (0.30, 0.32, 0.38), (0.16, 0.17, 0.20), (0.05, 0.05, 0.07)]
ZOMB_PAL = [(0.55, 0.62, 0.55), (0.14, 0.15, 0.17), (1.2, 0.12, 0.16), (0.05, 0.06, 0.06)]
for char_d, pal in ((hero, HERO_PAL), (zomb, ZOMB_PAL)):
    seen = {}
    for mesh in char_d["meshes"]:
        for slot in mesh.material_slots:
            m = slot.material
            if m and m.name not in seen:
                seen[m.name] = pal[len(seen) % len(pal)]
                m.use_nodes = True
                cel(m.node_tree, seen[m.name])
    print(char_d["role"], "materials:", list(seen))

# root motion: sprint +X (heading -Y -> rotate +90deg Z). Hero 8.4m/10s, zombie
# starts off-slab behind, closes to 1.6m by reveal.
def key_root(char_d, keys):
    from mathutils import Quaternion
    root = char_d["root"]
    base_q = root.rotation_euler.to_quaternion()
    root.rotation_mode = 'QUATERNION'
    root.rotation_quaternion = Quaternion((0, 0, 1), math.radians(90)) @ base_q
    print(char_d["role"], "root", root.name, "base_euler", tuple(root.rotation_euler))
    for frame, x, y in keys:
        root.location = (x, y, 0)
        root.keyframe_insert("location", frame=frame)
        root.keyframe_insert("rotation_quaternion", frame=frame)
key_root(hero, [(1, -4.2, -0.1), (150, 0.2, -0.1), (300, 4.0, -0.1)])
key_root(zomb, [(1, -6.8, 0.35), (150, -2.6, 0.35), (255, 1.7, 0.30), (300, 2.45, 0.25)])

# everything into Diorama collection for Line Art
for ob in list(bpy.data.objects):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    dio.objects.link(ob)

# --- 2-light rig: sun key sharp + crimson rim (rim tracks action)
sun = bpy.data.lights.new("key", 'SUN'); sun.energy = 3.2
sun.angle = math.radians(1.0); sun.color = (1.0, 0.96, 0.90)
so = bpy.data.objects.new("key", sun); sc.collection.objects.link(so)
so.location = (-2.0, -6.0, 6.5)
so.rotation_euler = (Vector((0, 0, 0.8)) - so.location).to_track_quat('-Z', 'Y').to_euler()
rim = bpy.data.lights.new("rim", 'AREA'); rim.energy = 1400
rim.color = (1.0, 0.05, 0.10); rim.size = 1.8
ro = bpy.data.objects.new("rim", rim); sc.collection.objects.link(ro)
for frame, x in [(1, -3.4), (150, 1.0), (300, 5.0)]:
    ro.location = (x, 2.6, 2.6)
    ro.rotation_euler = (Vector((x - 0.8, 0, 1.1)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
    ro.keyframe_insert("location", frame=frame)
    ro.keyframe_insert("rotation_euler", frame=frame)

# --- camera: smooth 30fps tracking, beat2 push-in; TrackTo aim empty
aim = bpy.data.objects.new("aim", None); sc.collection.objects.link(aim)
for frame, x, z in [(1, -4.2, 1.0), (150, 0.2, 1.0), (300, 3.2, 1.05)]:
    aim.location = (x, 0, z); aim.keyframe_insert("location", frame=frame)
cam = bpy.data.cameras.new("cam"); cam.lens = 40
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co)
con = co.constraints.new('TRACK_TO'); con.target = aim
con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
for frame, x, y, z in [(1, -5.6, -4.6, 1.9), (150, -0.9, -4.4, 1.85),
                       (225, 2.2, -4.5, 1.85), (300, 3.9, -4.3, 1.8)]:
    co.location = (x, y, z); co.keyframe_insert("location", frame=frame)
sc.camera = co

# --- 1-word captions, camera-parented lower third
def caption(text, f_on, f_off):
    cu = bpy.data.curves.new(text, 'FONT'); cu.body = text
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 0.16
    cu.extrude = 0.004
    o = bpy.data.objects.new(text, cu); sc.collection.objects.link(o)
    o.data.materials.append(flatmat(f"cap_{text}", (1.7, 0.10, 0.14), emit=1.2))
    o.parent = co
    o.location = (0, -0.52, -1.55)
    o.rotation_euler = (0, 0, 0)
    for frame, hide in [(1, True), (f_on, False), (f_off, True)]:
        o.hide_render = hide
        o.keyframe_insert("hide_render", frame=frame)
    return o
caption("RUN!", 10, 150)
caption("BEHIND!", 165, 295)

# world void
world = bpy.data.worlds.new("void"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (*srgb("#0B0D12"), 1); bg.inputs[1].default_value = 0.05

# GP Line Art + noise boil
gp_ok = False
try:
    vl = bpy.context.view_layer
    def find_lc(lc, name):
        if lc.collection.name == name:
            return lc
        for ch in lc.children:
            r = find_lc(ch, name)
            if r:
                return r
    vl.active_layer_collection = find_lc(vl.layer_collection, "Diorama")
    bpy.ops.object.grease_pencil_add(type='LINEART_COLLECTION', location=(0, 0, 0))
    gp = bpy.context.object
    for mod in gp.modifiers:
        if 'LINEART' in mod.type:
            mod.source_type = 'COLLECTION'; mod.source_collection = dio
            mod.use_contour = True; mod.use_crease = True
            mod.crease_threshold = math.radians(145)
            mod.use_intersection = True
            for prop in ('radius', 'thickness'):
                if hasattr(mod, prop):
                    try:
                        setattr(mod, prop, 0.013)
                    except Exception as ex:
                        print(prop, "set err", ex)
    for m in gp.data.materials:
        if m and m.grease_pencil:
            m.grease_pencil.color = (0.01, 0.01, 0.02, 1)
    try:
        nm = gp.modifiers.new("Boil", 'GREASE_PENCIL_NOISE')
        for prop, val in (("noise_scale", 0.002), ("step", 2)):
            if hasattr(nm, prop):
                try:
                    setattr(nm, prop, val)
                except Exception as ex:
                    print("noise", prop, ex)
        print("noise props:", [p for p in dir(nm) if 'noise' in p or 'step' in p])
    except Exception as ex:
        print("Noise modifier err:", ex)
    gp_ok = True
except Exception:
    import traceback; traceback.print_exc(); print("GP LINE ART FAILED")

# --- Ink-Noir 10/10 patch (user-supplied ink_noir_10of10_patch.py, 5 tweaks).
# Adapted to this scene: runner/chaser = keyframed roots (run +X, back wall +Y,
# camera side -Y); walls = backwall/endwall; props already hug the back wall
# (y 1.02-1.20, wall inner face y=1.52) so tweak 4 shifts crates 0.20m only --
# the patch's 0.55m would bury them/barrel inside the wall. Each tweak is
# isolated: a failure skips that tweak and is reported, never silently.
_patch_applied, _patch_skipped = [], []
try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ink_noir_10of10_patch as noir
except Exception:
    import traceback; traceback.print_exc()
    noir = None
    _patch_skipped.append("import")
if noir is not None:
    def _tweak(name, fn):
        try:
            fn(); _patch_applied.append(name); print(f"[patch] {name} OK")
        except Exception:
            import traceback; traceback.print_exc()
            _patch_skipped.append(name); print(f"[patch] {name} SKIPPED")
    _shot_map = {}
    def _lineart():
        noir.clean_ink_lineart(crease_deg=164.0,
                               keep_crease_on_characters=False, line_thickness_px=5)
        # adaptation: self-intersection lines are the remaining cloth scribbles
        # on these high-poly Mixamo meshes (smoke f225); contour/material stay.
        for ob in bpy.data.objects:
            for mod in ob.modifiers:
                if 'LINEART' in mod.type and hasattr(mod, "use_intersection"):
                    mod.use_intersection = False
    _tweak("1-clean-lineart", _lineart)
    # adaptation: dim 0.32 not 0.22 -- at 0.22 characters crush to pure ink
    # silhouettes (smoke1 f40/f120); at 0.5 the wall blows to flat paper and
    # the noir dark is lost (smoke2). 0.32 keeps wall mid-tone, figures read.
    _tweak("2-true-noir-lighting", lambda: noir.apply_true_ink_noir_lighting(
        scene=sc, wall_objs=[backwall, endwall],
        corridor_center=(0.2, -0.1, 0.0), corridor_axis="X",
        dim_existing_lights=0.32))
    def _cameras():
        _shot_map["map"] = noir.build_four_cut_camera_rig(
            runner_obj=hero["root"], chaser_obj=zomb["root"], scene=sc,
            corridor_axis="X", camera_side_dir=-1, fps=30, total_frames=300)
        # adaptations (smoke-verified): patch keys only cut endpoints, but the
        # roots ease on bezier keys at f150/f255, so tracking drifts (hero at
        # frame edge f120); Cut 3 lens65 is too tight (head cropped f225);
        # Cut 4 cam lands at x6.6, behind this diorama's end wall x5.41
        # (blank wall f280). Re-key rigs/targets on sampled root positions.
        def retrack(rig_name, tgt_name, root, frames, cam_off, tgt_off,
                    cam_abs=None):
            rig = bpy.data.objects[rig_name]; tgt = bpy.data.objects[tgt_name]
            for fr in frames:
                sc.frame_set(fr); bpy.context.view_layer.update()
                rp = root.matrix_world.translation.copy()
                rig.location = cam_abs[fr] if cam_abs else rp + Vector(cam_off)
                rig.keyframe_insert("location", frame=fr)
                tgt.location = rp + Vector(tgt_off)
                tgt.keyframe_insert("location", frame=fr)
            noir._set_interp(rig, "LINEAR"); noir._set_interp(tgt, "LINEAR")
        retrack("Rig_Cam_Cut1_FrontTrack", "Tgt_Cam_Cut1_FrontTrack",
                hero["root"], [1, 40, 75], (2.8, -1.4, 0.85), (0, 0, 1.15))
        retrack("Rig_Cam_Cut2_SideShadowReveal", "Tgt_Cam_Cut2_SideShadowReveal",
                hero["root"], [76, 110, 150, 195], (-0.3, -4.4, 1.25),
                (-0.3, 0, 1.18))
        retrack("Rig_Cam_Cut3_DutchChaserCU", "Tgt_Cam_Cut3_DutchChaserCU",
                zomb["root"], [196, 225, 255], (3.4, -1.4, 1.45), (0.2, 0, 1.35))
        retrack("Rig_Cam_Cut4_ExitClimax", "Tgt_Cam_Cut4_ExitClimax",
                hero["root"], [256, 300], None, (0, 0, 1.15),
                cam_abs={256: Vector((5.05, -2.3, 0.8)),
                         300: Vector((5.15, -2.0, 0.9))})
        sc.frame_set(1)
    _tweak("3-four-cut-camera", _cameras)
    _tweak("4-prop-lane-clear", lambda: noir.clear_corridor_prop_lane(
        prop_objs=[crate1, crate2, crate3], runner_obj=hero["root"],
        corridor_axis="X", back_wall_dir=+1, shift_meters=0.20))
    def _titles():
        if "map" not in _shot_map:
            raise RuntimeError("no shot_map (tweak 3 failed)")
        Path(a.out).mkdir(parents=True, exist_ok=True)
        noir.build_punchy_comic_titles(
            shot_map=_shot_map["map"], fps=30,
            srt_output_path=str(Path(a.out) / "ink_noir_captions.srt"))
        # adaptation: old captions carry keyframed hide_render, which overrides
        # the patch's plain hide (RUN! reappeared f120) -- remove them outright.
        for ob in list(bpy.data.objects):
            if ob.type == "FONT" and not ob.name.startswith("NoirTitle_"):
                bpy.data.objects.remove(ob, do_unlink=True)
    _tweak("5-punchy-titles", _titles)
print(f"[patch] applied={_patch_applied} skipped={_patch_skipped}")

sc.render.engine = compat_bpy.eevee_engine_id()
sc.eevee.taa_render_samples = 16
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
try:
    sc.view_settings.look = 'Medium High Contrast'
except Exception as ex:
    print("look err", ex)
sc.view_settings.exposure = 0.0; sc.view_settings.gamma = 1.0
if not gp_ok:
    sc.render.use_freestyle = True
    ls = bpy.context.view_layer.freestyle_settings.linesets.new("Ink")
    ls.linestyle = bpy.data.linestyles.new("InkStyle")
    ls.linestyle.color = (0.01, 0.01, 0.02); ls.linestyle.thickness = 2.4
    print("FREESTYLE FALLBACK")

out = Path(a.out); (out / "frames").mkdir(parents=True, exist_ok=True)
sc.frame_start, sc.frame_end = a.frames
sc.render.filepath = str(out / "frames" / "f_")
print(f"[ink-noir] rendering frames {a.frames} gp_ok={gp_ok}")
bpy.ops.render.render(animation=True)
print(f"[ink-noir] done in {round(time.time()-t0,1)}s")
