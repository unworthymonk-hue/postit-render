"""
CLASSIFIED PSYCHOLOGICAL CASE FILES - EP 01 "THE PHONE CALL TEST" (Capgras)
INK-NOIR 2.5D DIORAMA - PREVIEW BUILD: first 10 s = frames 1-300 @ 30 fps
Blender 4.5.2, Eevee, headless. One self-contained file, no downloads.

RUN (headless, farm chunk example):
    blender -b -P ep01_phone_call_test_preview.py -s 1 -e 300 -a
Optional env vars: INKNOIR_RES=master (1080x1920, default 540x960),
  INKNOIR_INK=auto|gp|hull, INKNOIR_OUT=<dir for sfx_cues.json>,
  INKNOIR_FRAMES=<frame output prefix>

NEEDS: character=mother (older woman, cardigan, scar above eyebrow),
       clip=sitting idle/listening, clip=sitting talking,
       clip=standing phone call (hallway silhouette, beat 05),
       clip=walk-in through door (beat 06)
       -> NOT yet wired: Mixamo import/retarget. This preview uses a procedural
          stand-in puppet in the SECOND slot (stepped 12 fps). HERO is POV (camera).

WHAT THIS FILE BUILDS
 1. Void #0B0E14 world, Standard view transform (exact palette hexes)
 2. Kitchen cutaway diorama: floor slab, back + left wall, table, chair, counter
 3. Hero prop beat 01: steaming mug (stepped steam wisps)
 4. Hero prop beat 02: framed family photo on counter + crimson ink static
 5. SECOND = mother stand-in puppet (cardigan, scar above eyebrow, breathing,
    head drift, blinks) stepped to 12 fps; pupils + wall shadow flare crimson on IMPOSTER
 6. HERO crimson item: hoodie cuffs on the table (small, bottom of frame)
 7. POV camera: smooth 30 fps push-in past the mug, then swing to the photo
 8. POV blink wipes: black ink eyelid planes parented to the camera
 9. Single-word centre captions (#EDE7DB, black outline, crimson only on power words)
10. Ink lines (Grease Pencil Line Art, falls back to inverted-hull outlines)
11. 2-tone cel materials; sfx_cues.json (full episode, approximate frames)

DECISIONS / SUBSTITUTIONS
 - Cel shade steps use tints of the locked colours (VOID_LIFT, PAPER_SHADE) so forms read.
   Crimson is never used for shading, only for story cues + the HERO cuffs.
 - Eyelids are flat black ink meshes, not Grease Pencil strokes (more farm-safe).
 - TIMING: beats follow the script's time column exactly. NOTE the VO does not fit the
   column in beats 01-03 (beat 01 has 30 words in 5 s = ~360 wpm; the whole VO runs
   ~177 wpm). Captions therefore flash ~6 words/s in beat 01. Retime the table or
   say "retime to VO" and I will rebase every beat on natural pacing.
 - Beats 03-06 are NOT built in this preview file (full build only on "full").

BEAT PLAN (beat / frames / character+clip / set / camera / caption / crimson cue)
 01 Hook        1-150    mother: sitting idle   | kitchen    | 30fps push-in past mug      | per word | IMPOSTER: pupils + wall shadow
 02 Re-Hook 1   151-390  mother: sitting idle   | kitchen +   | blink wipes, swing to photo | per word | CRAWLS: crimson static on photo
                (preview stops at 300)            photo
 03 Re-Hook 2   391-660  (not built)            | skull X-ray | closest readable: silhouette + glowing pathway lines | SNAPPED
 04 Scale-Drop  661-900  (not built)            | cube in void| wide pull-back, crimson bulb | REPLACEMENT
 05 Twist       901-1290 (not built)            | split hall/ | landline, soundwave ripples   | CAPGRAS, LOOPHOLE
                                                  kitchen
 06 Stinger     1291-1470 (not built)           | door        | whip-pan, eyes snap crimson   | STRANGER
"""
import bpy, bmesh, math, random, os, re, json
from mathutils import Vector

# ----------------------------------------------------------------- CONFIG
MODE = os.environ.get("INKNOIR_MODE", "test")
if MODE != "test":
    print("[NOTE] Full episode not delivered in this file yet - building the 10 s preview.")
SEED = 1
FPS = 30
CHAR_STEP = FPS / 12.0                       # characters stepped at 12 fps
PREVIEW_S = 10
RES = (1080, 1920) if os.environ.get("INKNOIR_RES", "preview") == "master" else (540, 960)
OUT_DIR = os.environ.get("INKNOIR_OUT", os.path.join(os.getcwd(), "ep01_out"))
FRAME_OUT = os.environ.get("INKNOIR_FRAMES", "/tmp/ep01_frames/f_")
INK_MODE = os.environ.get("INKNOIR_INK", "auto").lower()
HERO_CRIMSON_ITEM = True

VOID, PAPER, CRIM, INKB = "#0B0E14", "#EDE7DB", "#FF2438", "#05070B"
VOID_LIFT, VOID_MID, PAPER_SHADE = "#1A2030", "#2B3244", "#8F8A80"
WALL_L, WALL_D = "#232A3A", "#12161F"

random.seed(SEED)


def F(t):
    return int(round(t * FPS)) + 1


def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


def safe(label, fn, *a, **k):
    try:
        return fn(*a, **k)
    except Exception as e:
        print("[SKIPPED] %s: %s: %s" % (label, type(e).__name__, e))
        return None


# ----------------------------------------------------------------- SCENE
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.fps = FPS
scn.render.fps_base = 1.0
scn.frame_start = 1
scn.frame_end = F(PREVIEW_S) - 1
scn.render.resolution_x, scn.render.resolution_y = RES
scn.render.resolution_percentage = 100

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scn.render.engine = eng
        break
    except TypeError:
        continue
safe("eevee samples", lambda: setattr(scn.eevee, "taa_render_samples", 32))
safe("no motion blur", lambda: setattr(scn.render, "use_motion_blur", False))
scn.render.film_transparent = False
scn.render.dither_intensity = 0.0
scn.view_settings.view_transform = "Standard"
scn.view_settings.look = "None"
scn.display_settings.display_device = "sRGB"
scn.render.image_settings.file_format = "PNG"
scn.render.filepath = FRAME_OUT

world = bpy.data.worlds.new("VOID")
scn.world = world
world.use_nodes = True
bgn = world.node_tree.nodes["Background"]
bgn.inputs[0].default_value = hexc(VOID)
bgn.inputs[1].default_value = 1.0


def mkcoll(n):
    c = bpy.data.collections.new(n)
    scn.collection.children.link(c)
    return c


INK = mkcoll("INK_CAST")
FX = mkcoll("FX_NOINK")

# ----------------------------------------------------------------- MATERIALS
def cel(name, light, dark, thr=0.30):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    em = nt.nodes.new("ShaderNodeEmission")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0
    e[0].color = hexc(dark)
    e[1].position = thr
    e[1].color = hexc(light)
    L = nt.links.new
    L(dif.outputs["BSDF"], s2r.inputs["Shader"])
    L(s2r.outputs["Color"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], em.inputs["Color"])
    L(em.outputs["Emission"], out.inputs["Surface"])
    return m


def emit(name, col, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexc(col)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m, em


MAT = {
    "floor": cel("floor", VOID_MID, VOID_LIFT),
    "wall": cel("wall", WALL_L, WALL_D),
    "paper": cel("paper", PAPER, PAPER_SHADE),
    "cardigan": cel("cardigan", VOID_MID, VOID),
    "hair": cel("hair", "#4A5166", VOID),
    "frame": cel("frame", "#4A5166", VOID),
    "ink": emit("inkblack", INKB)[0],
    "crim": emit("crimson", CRIM)[0],
    "scar": emit("scar", PAPER_SHADE)[0],
    "steam": emit("steam", PAPER, 0.8)[0],
    "coffee": emit("coffee", VOID_LIFT)[0],
    "photo_bg": emit("photo_bg", VOID_MID)[0],
    "photo_face": emit("photo_face", PAPER)[0],
    "photo_shade": emit("photo_shade", PAPER_SHADE)[0],
    "photo_hair": emit("photo_hair", VOID)[0],
    "cap_paper": emit("cap_paper", PAPER)[0],
    "cap_crim": emit("cap_crim", CRIM)[0],
}
PUPIL_M, PUPIL_N = emit("pupil", VOID)
SHADOW_M, SHADOW_N = emit("wall_shadow", WALL_D)

# ----------------------------------------------------------------- HELPERS
def mk(name, bm, loc=(0, 0, 0), mat=None, ink=True, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (INK if ink else FX).objects.link(ob)
    ob.location = loc
    if mat:
        me.materials.append(mat)
    return ob


def box(name, size, loc, mat, ink=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return mk(name, bm, loc, mat, ink)


def cyl(name, r, h, loc, mat, ink=True, seg=20, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                          radius2=(r if r2 is None else r2), depth=h)
    return mk(name, bm, loc, mat, ink, smooth=True)


def sph(name, r, loc, mat, scale=(1, 1, 1), ink=True, seg=24, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    return mk(name, bm, loc, mat, ink, smooth=True)


def disc(name, sx, sz, loc, mat):
    """Flat ellipse facing -Y (toward the viewer), never inked."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1, radius2=1, depth=0.004)
    bmesh.ops.scale(bm, vec=Vector((sx, sz, 1.0)), verts=bm.verts)
    ob = mk(name, bm, loc, mat, ink=False)
    ob.rotation_euler = (math.radians(90), 0, 0)
    return ob


def limb(name, p0, p1, r, mat):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = cyl(name, r, d.length, (p0 + p1) / 2, mat, seg=16)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return ob


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    FX.objects.link(e)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.05
    e.location = loc
    if parent:
        par(e, parent)
    return e


def par(ob, p):
    bpy.context.view_layer.update()
    ob.parent = p
    ob.matrix_parent_inverse = p.matrix_world.inverted()


def fcurves_of(action):
    try:
        return list(action.fcurves)
    except Exception:
        pass
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def step12(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in fcurves_of(ad.action):
        if fc.data_path == "hide_render":
            continue
        md = fc.modifiers.new("STEPPED")
        md.frame_step = CHAR_STEP


def set_interp(idb, mode):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in fcurves_of(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = mode


def vis(ob, f_on, f_off):
    if f_on > 1:
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f_on)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=f_off)


# ----------------------------------------------------------------- CAMERA (HERO POV, smooth 30 fps)
def build_camera():
    cd = bpy.data.cameras.new("CAM")
    cd.lens = 28
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 24
    cd.clip_start = 0.03
    cd.clip_end = 80
    cam = bpy.data.objects.new("CAM_HERO_POV", cd)
    FX.objects.link(cam)
    scn.camera = cam
    look = empty("CAM_LOOK", (0, 1.0, 1.22))
    c = cam.constraints.new("TRACK_TO")
    c.target = look
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    keys = [
        (0.0, (0.85, -3.00, 1.42), (0.0, 1.0, 1.22)),
        (5.0, (0.12, -1.00, 1.30), (0.0, 1.0, 1.28)),
        (7.2, (0.10, -0.95, 1.30), (0.0, 1.0, 1.28)),
        (8.2, (-1.45, 0.45, 1.25), (-2.2, 2.05, 1.25)),
        (13.0, (-1.90, 1.10, 1.22), (-2.2, 2.05, 1.26)),
    ]
    for t, cp, lp in keys:
        cam.location = cp
        cam.keyframe_insert("location", frame=F(t))
        look.location = lp
        look.keyframe_insert("location", frame=F(t))
    return cam


# ----------------------------------------------------------------- CAPTIONS
VO = [
    (1, 0.0, 5.0, "You sit across the kitchen table from your mother. Same face. Same voice. "
                  "Same scar above her eyebrow. Yet every instinct in your body screams she is an identical imposter."),
    (2, 5.0, 13.0, "You try to blink it away. Doesn't work. You test her with childhood memories. "
                   "She answers every single one. Still, your skin crawls."),
]
CRIMSON_WORDS = {"IMPOSTER", "CRAWLS", "SNAPPED", "REPLACEMENT", "CAPGRAS", "LOOPHOLE", "STRANGER"}
D_CAP = 0.6


def load_font():
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            try:
                return bpy.data.fonts.load(p)
            except Exception:
                pass
    return None


def build_captions(cam):
    font = load_font()
    if font is None:
        print("[SKIPPED] bold font not found, using Blender default font")
    times = {}
    for beat, t0, t1, text in VO:
        words = re.findall(r"[A-Za-z']+", text)
        wts = [len(w) + 2 for w in words]
        tot = float(sum(wts))
        t = t0
        for w, wt in zip(words, wts):
            dur = (t1 - t0) * wt / tot
            ws, we = t, t + dur
            t = we
            if ws >= PREVIEW_S:
                continue
            W = w.upper()
            crim = W in CRIMSON_WORDS
            if crim:
                times[W] = (ws, we)
            f_on = F(ws)
            f_off = max(F(we), f_on + 2)
            size = min(0.085, 0.42 / (0.62 * len(W)))
            for outline in (True, False):
                cu = bpy.data.curves.new("cap_" + W, "FONT")
                cu.body = W
                cu.align_x = "CENTER"
                cu.align_y = "CENTER"
                cu.size = size
                if font:
                    cu.font = font
                    cu.font_bold = font
                if outline:
                    cu.bevel_depth = size * 0.05
                    cu.bevel_resolution = 1
                ob = bpy.data.objects.new("cap_%s_%d" % (W, f_on), cu)
                FX.objects.link(ob)
                ob.parent = cam
                ob.location = (0, 0, -(D_CAP + (0.006 if outline else 0.0)))
                cu.materials.append(MAT["ink"] if outline else (MAT["cap_crim"] if crim else MAT["cap_paper"]))
                vis(ob, f_on, f_off)
    return times


# ----------------------------------------------------------------- SET
def build_set():
    box("floor", (6.4, 5.0, 0.2), (0, 0, -0.1), MAT["floor"])
    box("wall_back", (6.4, 0.2, 3.0), (0, 2.6, 1.5), MAT["wall"])
    box("wall_left", (0.2, 5.0, 3.0), (-3.2, 0, 1.5), MAT["wall"])
    # table
    box("table_top", (2.0, 1.1, 0.07), (0, 0.1, 0.74), MAT["paper"])
    for sx in (-0.92, 0.92):
        for y in (-0.40, 0.60):
            box("table_leg", (0.07, 0.07, 0.70), (sx, y, 0.35), MAT["paper"])
    # mother's chair
    box("chair_seat", (0.52, 0.52, 0.06), (0, 1.0, 0.46), MAT["frame"])
    box("chair_back", (0.52, 0.06, 0.62), (0, 1.27, 0.80), MAT["frame"])
    for sx in (-0.22, 0.22):
        for y in (0.78, 1.22):
            box("chair_leg", (0.05, 0.05, 0.43), (sx, y, 0.215), MAT["frame"])
    # counter on back wall (left)
    box("counter", (1.7, 0.6, 0.9), (-2.2, 2.2, 0.45), MAT["paper"])
    box("counter_top", (1.8, 0.66, 0.05), (-2.2, 2.2, 0.925), MAT["frame"])
    # hero prop 01: mug
    cyl("mug", 0.05, 0.10, (0.40, -0.15, 0.825), MAT["paper"])
    cyl("mug_coffee", 0.043, 0.004, (0.40, -0.15, 0.874), MAT["coffee"], ink=False)
    box("mug_handle", (0.045, 0.012, 0.06), (0.465, -0.15, 0.83), MAT["paper"])
    # HERO crimson item (hoodie cuffs on the table, near the bottom of frame)
    if HERO_CRIMSON_ITEM:
        box("hero_cuff_L", (0.09, 0.30, 0.07), (-0.05, -0.38, 0.81), MAT["crim"], ink=False)
        box("hero_cuff_R", (0.09, 0.30, 0.07), (0.20, -0.40, 0.81), MAT["crim"], ink=False)
    # light
    sun = bpy.data.lights.new("KEY", "SUN")
    sun.energy = 6.0
    sun.angle = math.radians(1.0)
    so = bpy.data.objects.new("KEY", sun)
    FX.objects.link(so)
    so.rotation_euler = (math.radians(78), 0, math.radians(-30))


def build_steam():
    for i in range(3):
        ph = i * 12
        ob = box("steam_%d" % i, (0.012, 0.012, 0.09),
                 (0.40 + (i - 1) * 0.018, -0.15, 0.95), MAT["steam"], ink=False)
        for f, z, sz, dx in ((1 + ph, 0.94, 1.0, 0.0), (37 + ph, 1.14, 0.25, 0.012 * (i - 1))):
            ob.location = (0.40 + (i - 1) * 0.018 + dx, -0.15, z)
            ob.scale = (1, 1, sz)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        for fc in fcurves_of(ob.animation_data.action):
            fc.modifiers.new("CYCLES")
        step12(ob)


# ----------------------------------------------------------------- MOTHER (SECOND slot, stand-in puppet)
def build_mother(t_imp):
    rng = random.Random(SEED + 7)
    parts = []

    def P(ob):
        parts.append(ob)
        ob.visible_shadow = False
        return ob

    root = empty("SECOND_mother_ROOT", (0, 1.0, 0))
    head = empty("SECOND_HEAD_PIVOT", (0, 1.0, 1.18), root)
    eyes = empty("SECOND_EYES_PIVOT", (0, 0.905, 1.315), head)
    # body
    torso = P(cyl("m_torso", 0.17, 0.50, (0, 1.0, 0.80), MAT["cardigan"], r2=0.15))
    par(torso, root)
    for sx in (-1, 1):
        sh = P(sph("m_shoulder", 0.06, (sx * 0.18, 1.0, 1.0), MAT["cardigan"]))
        par(sh, root)
        ua = P(limb("m_uarm", (sx * 0.20, 1.0, 1.0), (sx * 0.27, 0.88, 0.80), 0.045, MAT["cardigan"]))
        par(ua, root)
        fa = P(limb("m_farm", (sx * 0.27, 0.88, 0.80), (sx * 0.15, 0.30, 0.83), 0.04, MAT["cardigan"]))
        par(fa, root)
        hd = P(sph("m_hand", 0.045, (sx * 0.15, 0.27, 0.83), MAT["paper"]))
        par(hd, root)
        th = P(limb("m_thigh", (sx * 0.09, 1.0, 0.52), (sx * 0.10, 0.60, 0.52), 0.07, MAT["cardigan"]))
        par(th, root)
    neck = P(cyl("m_neck", 0.035, 0.10, (0, 1.0, 1.12), MAT["paper"]))
    par(neck, root)
    # head
    skull = P(sph("m_head", 0.10, (0, 1.0, 1.30), MAT["paper"], scale=(1.0, 0.95, 1.2)))
    hair = P(sph("m_hair", 0.105, (0, 1.018, 1.318), MAT["hair"], scale=(1.0, 1.0, 1.2)))
    bun = P(sph("m_bun", 0.055, (0, 1.09, 1.43), MAT["hair"]))
    nose = P(sph("m_nose", 0.012, (0, 0.902, 1.275), MAT["paper"], ink=False))
    for o in (skull, hair, bun, nose):
        par(o, head)
    # face details (not inked, already ink-coloured)
    for sx in (-1, 1):
        wh = P(sph("m_eye", 0.024, (sx * 0.04, 0.912, 1.315), MAT["paper"], scale=(1, 0.6, 1), ink=False))
        pu = P(sph("m_pupil", 0.014, (sx * 0.04, 0.899, 1.315), PUPIL_M, scale=(1, 0.5, 1), ink=False))
        par(wh, eyes)
        par(pu, eyes)
        br = P(box("m_brow", (0.06, 0.012, 0.012), (sx * 0.04, 0.905, 1.352), MAT["ink"], ink=False))
        par(br, head)
    scar = P(box("m_scar", (0.007, 0.004, 0.045), (0.05, 0.903, 1.378), MAT["scar"], ink=False))
    scar.rotation_euler = (0, math.radians(20), 0)
    mouth = P(box("m_mouth", (0.036, 0.008, 0.007), (0, 0.906, 1.245), MAT["ink"], ink=False))
    par(scar, head)
    par(mouth, head)

    # wall shadow decal (never inked); flares crimson with the pupils
    sd1 = disc("wall_shadow_head", 0.10, 0.12, (0.87, 2.49, 0.90), SHADOW_M)
    sd2 = disc("wall_shadow_body", 0.22, 0.34, (0.87, 2.49, 0.45), SHADOW_M)

    # --- 12 fps character animation (keys smooth, STEPPED modifier quantises to 12 fps)
    for t in (0, 1.2, 2.5, 3.6, 4.3, 5.0, 6.0, 7.2, 8.4, 9.6, 10.5):
        head.rotation_euler = (math.radians(rng.uniform(-1.5, 1.5)), 0, math.radians(rng.uniform(-2.5, 2.5)))
        head.keyframe_insert("rotation_euler", frame=F(t))
    head.rotation_euler = (math.radians(2.0), 0, math.radians(-4.0))
    head.keyframe_insert("rotation_euler", frame=F(t_imp) + 18)
    for k in range(0, 360, 45):
        torso.scale = (1, 1, 1.0 if (k // 45) % 2 == 0 else 1.025)
        torso.keyframe_insert("scale", frame=1 + k)
    for t in (2.6, 8.9):
        for dt, s in ((-0.04, 1.0), (0.0, 0.08), (0.14, 1.0)):
            eyes.scale = (1, 1, s)
            eyes.keyframe_insert("scale", frame=F(t + dt))
    for o in (head, torso, eyes):
        step12(o)

    # --- crimson flare on IMPOSTER: pupils + wall shadow
    f0 = F(t_imp)
    for node, dark in ((PUPIL_N, VOID), (SHADOW_N, WALL_D)):
        sock = node.inputs["Color"]
        for f, col in ((f0 - 3, dark), (f0 + 3, CRIM), (F(6.0), CRIM), (F(6.8), dark)):
            sock.default_value = hexc(col)
            sock.keyframe_insert("default_value", frame=f)
    step12(PUPIL_M.node_tree)
    step12(SHADOW_M.node_tree)
    return parts


# ----------------------------------------------------------------- PHOTO (beat 02 hero prop) + STATIC
def build_photo():
    rng = random.Random(SEED + 21)
    P = (-2.2, 2.05, 1.26)
    box("photo_frame", (0.56, 0.05, 0.68), P, MAT["frame"])
    box("photo_card", (0.48, 0.01, 0.60), (P[0], P[1] - 0.025, P[2]), MAT["photo_bg"], ink=False)
    y = P[1] - 0.034
    disc("ph_shoulders", 0.14, 0.085, (P[0], y, P[2] - 0.08), MAT["photo_shade"])
    disc("ph_hair", 0.068, 0.078, (P[0], y - 0.002, P[2] + 0.075), MAT["photo_hair"])
    disc("ph_face", 0.06, 0.07, (P[0], y - 0.004, P[2] + 0.07), MAT["photo_face"])
    for sx in (-1, 1):
        disc("ph_eye", 0.009, 0.007, (P[0] + sx * 0.024, y - 0.008, P[2] + 0.08), MAT["photo_hair"])
    # crimson ink static around her silhouette, buzzing on the 12 fps grid
    cx, cz, ry = P[0], P[2] - 0.02, P[1] - 0.045
    rx_, rz_ = 0.20, 0.26
    N = 20
    bars = []
    for i in range(N):
        b = box("static_%d" % i, (0.05, 0.004, 0.006), (cx, ry, cz), MAT["crim"], ink=False)
        bars.append((i, b))
    t_start = 7.9
    f_start = F(t_start)
    k = 0
    while True:
        f = f_start + int(round(k * CHAR_STEP))
        if f > scn.frame_end + 3:
            break
        for i, b in bars:
            a = 2 * math.pi * i / N + rng.uniform(-0.12, 0.12)
            rr = 1.0 + rng.uniform(-0.12, 0.18)
            b.location = (cx + rx_ * rr * math.cos(a), ry, cz + rz_ * rr * math.sin(a))
            b.rotation_euler = (0, rng.uniform(0, math.pi), 0)
            b.scale = (rng.uniform(0.4, 1.8), 1, rng.uniform(0.8, 1.6))
            b.hide_render = rng.random() < 0.25
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
            b.keyframe_insert("scale", frame=f)
            b.keyframe_insert("hide_render", frame=f)
        k += 1
    for i, b in bars:
        if f_start > 1:
            b.hide_render = True
            b.keyframe_insert("hide_render", frame=1)
        set_interp(b, "CONSTANT")


# ----------------------------------------------------------------- EYELIDS (POV blink wipes)
def build_lids(cam):
    lid_top = box("LID_TOP", (0.3, 0.004, 0.2), (0, 0.3, -0.12), MAT["ink"], ink=False)
    lid_bot = box("LID_BOT", (0.3, 0.004, 0.2), (0, -0.3, -0.12), MAT["ink"], ink=False)
    lid_top.parent = cam
    lid_bot.parent = cam
    for t_close, t_open in ((5.2, 5.4), (6.2, 6.4)):
        fc, fo = F(t_close), F(t_open)
        for f, yo in ((fc - 1, 0.3), (fc + 3, 0.098), (fo, 0.098), (fo + 5, 0.3)):
            lid_top.location = (0, yo, -0.12)
            lid_bot.location = (0, -yo, -0.12)
            lid_top.keyframe_insert("location", frame=f)
            lid_bot.keyframe_insert("location", frame=f)
    set_interp(lid_top, "LINEAR")
    set_interp(lid_bot, "LINEAR")


# ----------------------------------------------------------------- INK LINES
def ink_gp():
    gpd = bpy.data.grease_pencils.new("INK_LINES")
    gp = bpy.data.objects.new("INK_LINES", gpd)
    FX.objects.link(gp)
    layer = gpd.layers.new("Lines")
    mat = bpy.data.materials.new("INK_GP")
    bpy.data.materials.create_gpencil_data(mat)
    mat.grease_pencil.color = hexc(INKB)
    gpd.materials.append(mat)
    mod = gp.modifiers.new("LineArt", "GREASE_PENCIL_LINEART")
    mod.source_type = "COLLECTION"
    mod.source_collection = INK
    mod.target_layer = layer.name
    mod.target_material = mat
    mod.thickness = 5
    mod.use_contour = True
    mod.use_crease = True
    mod.crease_threshold = math.radians(140)
    return gp


def ink_hull():
    inkm = emit("ink_hull", INKB)[0]
    inkm.use_backface_culling = True
    for ob in list(INK.objects):
        if ob.type != "MESH":
            continue
        ob.data.materials.append(inkm)
        idx = len(ob.data.materials) - 1
        t = max(0.002, min(0.011, 0.3 * min(ob.dimensions)))
        m = ob.modifiers.new("INK", "SOLIDIFY")
        m.thickness = t
        m.offset = 1.0
        m.use_flip_normals = True
        m.material_offset = idx
        m.material_offset_rim = idx


def build_ink():
    if INK_MODE in ("auto", "gp"):
        gp = None
        try:
            gp = ink_gp()
            print("[INK] Grease Pencil Line Art on collection INK_CAST")
            return
        except Exception as e:
            print("[SKIPPED] Grease Pencil Line Art: %s: %s" % (type(e).__name__, e))
            if gp is not None:
                try:
                    bpy.data.objects.remove(gp)
                except Exception:
                    pass
            if INK_MODE == "gp":
                return
    ink_hull()
    print("[INK] inverted-hull outlines")


# ----------------------------------------------------------------- SFX CUES
SFX = [
    ("01", 0.0, "low sub-bass drone"), ("01", 2.0, "faint porcelain clink"), ("01", 3.0, "rising tension string"),
    ("02", 5.2, "sharp eyelid shutter thud"), ("02", 5.0, "muted muffled heartbeat pulse"),
    ("02", 6.2, "sharp eyelid shutter thud"),
    ("03", 13.5, "clinical sonar ping"), ("03", 20.5, "high-frequency electrical snap"),
    ("04", 22.0, "music cuts dead"), ("04", 22.0, "0.5s dead silence"), ("04", 22.5, "cold room-tone hum"),
    ("04", 23.0, "single low piano note"),
    ("05", 33.0, "vintage landline ring"), ("05", 35.0, "click of receiver"), ("05", 40.0, "warm analog hum"),
    ("06", 43.5, "door latch click"), ("06", 45.0, "abrupt crimson sting"), ("06", 48.9, "hard cut to black"),
]


def write_sfx():
    os.makedirs(OUT_DIR, exist_ok=True)
    cues = [{"beat": b, "frame": F(t), "time_s": t, "cue": c, "in_preview": F(t) <= scn.frame_end,
             "approx": True} for b, t, c in SFX]
    with open(os.path.join(OUT_DIR, "sfx_cues.json"), "w") as fh:
        json.dump({"episode": EP if False else "EP01_PHONE_CALL_TEST", "fps": FPS, "cues": cues}, fh, indent=2)
    print("[OK] sfx_cues.json written to", OUT_DIR)


# ----------------------------------------------------------------- BUILD
print("NEEDS: character=mother (older woman, cardigan, scar above eyebrow), clip=sitting idle, "
      "clip=sitting talking, clip=standing phone call, clip=walk-in through door")
cam = build_camera()
cap_times = safe("captions", build_captions, cam) or {}
t_imp = cap_times.get("IMPOSTER", (4.7, 5.0))[0]
safe("set", build_set)
safe("steam", build_steam)
safe("mother", build_mother, t_imp)
safe("photo + static", build_photo)
safe("eyelids", build_lids, cam)
safe("ink lines", build_ink)
safe("sfx_cues.json", write_sfx)
bpy.context.view_layer.update()
print("[DONE] EP01 preview: frames %d-%d @ %d fps, %dx%d" %
      (scn.frame_start, scn.frame_end, FPS, RES[0], RES[1]))
