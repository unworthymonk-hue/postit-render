"""EP01 Phone Call Test preview THROUGH locked Ink-Noir v2 engine (permanent style).

LAYOUT PLAN (thought through before building):
- Floating kitchen cutaway diorama in void #0B0D12: slab 5.8x3.8, back wall
  (y=+1.75, halftone noir shader), left wall (x=-2.8) for cutaway depth,
  open front/right so camera sees in. Wall caps charcoal = diorama edge.
- Table centre-frame (0, 0.05), top z=0.74. MOTHER seated behind table
  (0, 0.95) facing camera (-Y) = across from POV hero. Chair seat z=0.45
  matches Sitting Idle hips. Her head ~z1.25 = middle-60% band.
- Mug foreground on table (-0.38,-0.28) steaming; camera pushes past it.
- Hero crimson hoodie cuffs bottom edge of table (POV hands), crimson only
  as signature/cue.
- Counter along back wall right (x 1.2..2.6) with framed family photo
  (1.75,1.62,1.18) — camera swings to it beat 02, crimson static frame.
- Door in back wall left (-1.9) closed, crimson sign strip above = hallway
  side reserved for beats 05-06. Overhead spot pool over table.
- Beats: 01 f1-150 push-in, IMPOSTER crimson pupils+wall shadow flare;
  02 f151-300 blink wipes, swing to photo, CRAWLS crimson.
- Engine locked v2: real Mixamo + mocap stepped 12fps, GP Line Art clean
  (crease164, no intersection), spot-pool lighting dim 0.32, 2-tone cel,
  punchy titles, 30fps camera. Mother slot = Remy (only clean model in
  library; no female model yet) + Sitting Idle.
Args after --: --frames S E --out DIR --library DIR --director DIR
"""
import argparse, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector
t0=time.time()
argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
p=argparse.ArgumentParser(); p.add_argument("--frames",nargs=2,type=int,default=[1,300])
p.add_argument("--out",default="out"); p.add_argument("--library",required=True)
p.add_argument("--director",required=True); a=p.parse_args(argv)
sys.path.insert(0,a.director); import characters,mocap_nla,compat_bpy
LIB=Path(a.library)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.frame_start,sc.frame_end=1,300; sc.render.fps=30
def srgb(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((c+0.055)/1.055)**2.4 if c>0.04045 else c/12.92 for c in v)
INK,PAPER=srgb("#12161F"),srgb("#EAE3D5")
dio=bpy.data.collections.new("Diorama"); sc.collection.children.link(dio)
# --- locked v2 cel shader (verbatim from ink-noir-anim/build.py)
def cel(nt,base,hatch=True):
    nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputMaterial")
    diff=nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r=nt.nodes.new("ShaderNodeShaderToRGB")
    ramp=nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation='CONSTANT'
    ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(*INK,1)
    ramp.color_ramp.elements[1].position=0.38; ramp.color_ramp.elements[1].color=(*PAPER,1)
    ramp.color_ramp.elements.new(0.85).color=(1,1,1,1)
    mix=nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.0; mix.inputs[1].default_value=(*base,1)
    nt.links.new(diff.outputs[0],s2r.inputs[0]); nt.links.new(s2r.outputs[0],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],mix.inputs[2]); final=mix
    if hatch:
        tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value=(0,0,math.radians(45))
        wv=nt.nodes.new("ShaderNodeTexWave"); wv.wave_type='BANDS'; wv.inputs["Scale"].default_value=45
        hr=nt.nodes.new("ShaderNodeValToRGB"); hr.color_ramp.interpolation='CONSTANT'
        hr.color_ramp.elements[0].color=(0.68,0.68,0.68,1)
        hr.color_ramp.elements[1].position=0.5; hr.color_ramp.elements[1].color=(1,1,1,1)
        nt.links.new(tc.outputs["Window"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],wv.inputs["Vector"])
        nt.links.new(wv.outputs["Color"],hr.inputs[0])
        hatched=nt.nodes.new("ShaderNodeMixRGB"); hatched.blend_type='MULTIPLY'; hatched.inputs[0].default_value=1.0
        nt.links.new(mix.outputs[0],hatched.inputs[1]); nt.links.new(hr.outputs[0],hatched.inputs[2])
        mask=nt.nodes.new("ShaderNodeValToRGB"); mask.color_ramp.interpolation='CONSTANT'
        mask.color_ramp.elements[0].color=(0,0,0,1); mask.color_ramp.elements[1].position=0.38
        mask.color_ramp.elements[1].color=(1,1,1,1); nt.links.new(s2r.outputs[0],mask.inputs[0])
        sel=nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(mask.outputs[0],sel.inputs[0])
        nt.links.new(hatched.outputs[0],sel.inputs[1]); nt.links.new(mix.outputs[0],sel.inputs[2]); final=sel
    emit=nt.nodes.new("ShaderNodeEmission"); nt.links.new(final.outputs[0],emit.inputs[0])
    nt.links.new(emit.outputs[0],out.inputs[0])
def flatmat(name,color,emit=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    if emit:
        nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputMaterial")
        e=nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(*color,1); e.inputs[1].default_value=emit
        nt.links.new(e.outputs[0],out.inputs[0])
    else: cel(m.node_tree,color)
    return m
paper=flatmat("paper",(1.02,0.98,0.90)); paper_dim=flatmat("paper_dim",(0.82,0.78,0.68))
char=flatmat("charcoal",(0.16,0.18,0.23)); inkm=flatmat("ink",(0.05,0.06,0.08))
crimson=flatmat("crimson",(1.7,0.10,0.14),emit=1.6); crimson_flat=flatmat("crimson_flat",(1.7,0.10,0.14))
def box(name,loc,dims,mat,bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name
    o.dimensions=dims; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=o.modifiers.new("bev",'BEVEL'); mod.width=bevel; mod.segments=2
    o.data.materials.append(mat); return o
# --- kitchen diorama set
box("slab",(0,0,-0.20),(5.8,3.8,0.40),char,bevel=0.03)
box("floortop",(0,0,0.005),(5.8,3.8,0.03),paper_dim)
backwall=box("backwall",(0,1.84,1.35),(5.8,0.18,2.7),paper)
leftwall=box("leftwall",(-2.81,0,1.35),(0.18,3.8,2.7),paper_dim)
box("wallcap_back",(0,1.84,2.74),(5.9,0.30,0.08),char)
box("wallcap_left",(-2.81,0,2.74),(0.30,3.9,0.08),char)
for i,x in enumerate((-2.4,-1.2,0,1.2,2.4)): box(f"seam{i}",(x,1.74,1.35),(0.05,0.04,2.7),char)
box("door",(-1.9,1.72,0.85),(0.9,0.07,1.7),inkm)
box("doorsign",(-1.9,1.68,1.95),(0.75,0.05,0.22),crimson)
box("window",(0.9,1.73,1.75),(1.1,0.06,0.9),char)
box("counter",(1.9,1.45,0.45),(1.7,0.55,0.9),char,bevel=0.02)
box("countertop",(1.9,1.45,0.93),(1.8,0.62,0.06),paper)
box("cabinet",(2.35,1.62,2.05),(1.0,0.35,0.8),char)
# framed family photo on counter
box("photo_frame",(1.75,1.58,1.22),(0.52,0.05,0.42),inkm)
box("photo_face",(1.75,1.55,1.22),(0.44,0.03,0.34),paper)
box("photo_head",(1.75,1.53,1.26),(0.16,0.02,0.20),char)
static=[]
for i,(loc,dims) in enumerate([((1.75,1.52,1.45),(0.58,0.02,0.04)),((1.75,1.52,0.99),(0.58,0.02,0.04)),
                               ((1.46,1.52,1.22),(0.04,0.02,0.50)),((2.04,1.52,1.22),(0.04,0.02,0.50))]):
    static.append(box(f"static{i}",loc,dims,crimson))
# table + chairs
box("tabletop",(0,0.05,0.74),(1.7,0.95,0.07),paper_dim,bevel=0.02)
for i,(x,y) in enumerate(((-0.75,-0.35),(0.75,-0.35),(-0.75,0.45),(0.75,0.45))):
    box(f"tableleg{i}",(x,y,0.36),(0.08,0.08,0.72),char)
box("chair_seat",(0,0.98,0.45),(0.55,0.5,0.06),char)
box("chair_back",(0,1.22,0.85),(0.55,0.06,0.85),char)
for i,(x,y) in enumerate(((-0.22,0.78),(0.22,0.78),(-0.22,1.18),(0.22,1.18))):
    box(f"chairleg{i}",(x,y,0.22),(0.06,0.06,0.44),inkm)
# mug + steam (stepped wisps)
bpy.ops.mesh.primitive_cylinder_add(location=(-0.38,-0.28,0.83),radius=0.07,depth=0.11)
mug=bpy.context.object; mug.name="mug"; mug.data.materials.append(crimson_flat)
steam=[]
for i in range(3):
    s=box(f"steam{i}",(-0.38+0.03*(i-1),-0.28,1.0+0.14*i),(0.035,0.035,0.16),flatmat(f"steammat{i}",(0.9,0.88,0.82),emit=0.55))
    steam.append(s)
    for f in range(1,301,30):
        s.location.x=-0.38+0.03*(i-1)+(0.02 if (f//30+i)%2 else -0.02)
        s.keyframe_insert("location",frame=f)
# hero crimson cuffs (POV) bottom of table
box("cuff_l",(-0.30,-0.42,0.80),(0.22,0.16,0.10),crimson_flat,bevel=0.03)
box("cuff_r",(0.30,-0.42,0.80),(0.22,0.16,0.10),crimson_flat,bevel=0.03)
# crimson wall shadow flare behind mother
flare=box("shadow_flare",(0,1.70,1.78),(0.78,0.04,0.07),crimson)
box("flare_l",(-0.39,1.70,1.25),(0.07,0.04,1.1),crimson)
box("flare_r",(0.39,1.70,1.25),(0.07,0.04,1.1),crimson)
# --- mother: real Mixamo + Sitting Idle mocap, stepped 12fps
mother=characters.load_character(LIB/"characters/hero_remy.fbx","mother",1.68,Vector((0,0.95,0)))
clip=mocap_nla.import_clip(LIB/"animations/Sitting Idle.fbx","sit")
act=mocap_nla.ActionCache().get(clip,"mother",mother["rest_len"])
for fc in compat_bpy.fcurves_of(act):
    mod=fc.modifiers.new('STEPPED'); mod.frame_step=2.5; mod.frame_offset=0.0
mocap_nla.bind_segment(mother["arm"],act,1,300,"mother_sit")
PAL=[(1.15,0.92,0.72),(0.42,0.36,0.34),(0.20,0.21,0.25),(0.05,0.05,0.07)]
seen={}
for mesh in mother["meshes"]:
    for slot in mesh.material_slots:
        m=slot.material
        if m and m.name not in seen:
            seen[m.name]=PAL[len(seen)%len(PAL)]; m.use_nodes=True; cel(m.node_tree,seen[m.name])
print("mother materials:",list(seen))
# crimson pupils (approx head pos, flare on IMPOSTER)
pupils=[]
for i,dx in enumerate((-0.045,0.045)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=(dx,0.80,1.30),radius=0.016)
    pu=bpy.context.object; pu.name=f"pupil{i}"; pu.data.materials.append(crimson); pupils.append(pu)
for ob in pupils+[flare,bpy.data.objects["flare_l"],bpy.data.objects["flare_r"]]:
    for f,hide in [(1,True),(124,True),(125,False),(195,False),(196,True)]:
        ob.hide_render=hide; ob.keyframe_insert("hide_render",frame=f)
for ob in static:
    for f,hide in [(1,True),(234,True),(235,False),(300,False)]:
        ob.hide_render=hide; ob.keyframe_insert("hide_render",frame=f)
for ob in list(bpy.data.objects):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    dio.objects.link(ob)
# --- base lights (patch dims to 0.32, adds spot pools + crimson rim)
sun=bpy.data.lights.new("key",'SUN'); sun.energy=3.2; sun.angle=math.radians(1.0); sun.color=(1.0,0.96,0.90)
so=bpy.data.objects.new("key",sun); sc.collection.objects.link(so)
so.location=(-2.0,-6.0,6.5)
so.rotation_euler=(Vector((0,0.5,0.8))-so.location).to_track_quat('-Z','Y').to_euler()
rim=bpy.data.lights.new("rim",'AREA'); rim.energy=900; rim.color=(1.0,0.05,0.10); rim.size=1.8
ro=bpy.data.objects.new("rim",rim); sc.collection.objects.link(ro); ro.location=(0,2.8,2.4)
ro.rotation_euler=(Vector((0,0.8,1.1))-ro.location).to_track_quat('-Z','Y').to_euler()
# --- camera 30fps: push past mug, blink, swing to photo, return
aim=bpy.data.objects.new("aim",None); sc.collection.objects.link(aim)
for f,loc in [(1,(0,0.85,1.15)),(150,(0,0.85,1.18)),(205,(0.6,1.1,1.15)),
              (245,(1.75,1.55,1.20)),(275,(1.2,1.2,1.15)),(300,(0,0.85,1.18))]:
    aim.location=loc; aim.keyframe_insert("location",frame=f)
cam=bpy.data.cameras.new("cam"); cam.lens=40
co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co)
con=co.constraints.new('TRACK_TO'); con.target=aim; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
for f,loc in [(1,(-0.95,-4.3,1.8)),(150,(0.05,-3.15,1.55)),(205,(0.45,-2.5,1.38)),
              (245,(1.35,-1.15,1.35)),(300,(0.05,-3.15,1.55))]:
    co.location=loc; co.keyframe_insert("location",frame=f)
sc.camera=co
# blink wipes: black lids parented to camera
for i,sign in enumerate((1,-1)):
    lid=box(f"lid{i}",(0,0,0),(2.2,0.02,1.4),inkm)
    lid.parent=co; lid.location=(0,sign*0.62,-0.55); lid.rotation_euler=(0,0,0)
    for f,y in [(1,sign*0.62),(152,sign*0.62),(158,sign*0.10),(164,sign*0.62),
                (178,sign*0.62),(184,sign*0.10),(190,sign*0.62),(300,sign*0.62)]:
        lid.location.y=y; lid.keyframe_insert("location",frame=f)
world=bpy.data.worlds.new("void"); sc.world=world; world.use_nodes=True
bg=world.node_tree.nodes["Background"]
bg.inputs[0].default_value=(*srgb("#0B0D12"),1); bg.inputs[1].default_value=0.05
# GP Line Art (locked v2)
gp_ok=False
try:
    vl=bpy.context.view_layer
    def find_lc(lc,name):
        if lc.collection.name==name: return lc
        for ch in lc.children:
            r=find_lc(ch,name)
            if r: return r
    vl.active_layer_collection=find_lc(vl.layer_collection,"Diorama")
    bpy.ops.object.grease_pencil_add(type='LINEART_COLLECTION',location=(0,0,0))
    gp=bpy.context.object
    for mod in gp.modifiers:
        if 'LINEART' in mod.type:
            mod.source_type='COLLECTION'; mod.source_collection=dio
            mod.use_contour=True; mod.use_crease=True
            mod.crease_threshold=math.radians(145); mod.use_intersection=True
            for prop in ('radius','thickness'):
                if hasattr(mod,prop):
                    try: setattr(mod,prop,0.013)
                    except Exception as ex: print(prop,ex)
    for m in gp.data.materials:
        if m and m.grease_pencil: m.grease_pencil.color=(0.01,0.01,0.02,1)
    try:
        nm=gp.modifiers.new("Boil",'GREASE_PENCIL_NOISE')
        for prop,val in (("noise_scale",0.002),("step",2)):
            if hasattr(nm,prop):
                try: setattr(nm,prop,val)
                except Exception as ex: print("noise",prop,ex)
    except Exception as ex: print("Noise err:",ex)
    gp_ok=True
except Exception:
    import traceback; traceback.print_exc(); print("GP LINE ART FAILED")
# --- locked v2 patch tweaks 1,2,5 (3 four-cut/4 prop-lane are corridor-specific;
# camera grammar here = push/swing/blink per script, props already placed)
applied,skipped=[],[]
try:
    sys.path.insert(0,str(Path(__file__).resolve().parent)); import ink_noir_10of10_patch as noir
except Exception:
    import traceback; traceback.print_exc(); noir=None; skipped.append("import")
if noir:
    def tweak(name,fn):
        try: fn(); applied.append(name); print(f"[patch] {name} OK")
        except Exception:
            import traceback; traceback.print_exc(); skipped.append(name); print(f"[patch] {name} SKIPPED")
    def lineart():
        noir.clean_ink_lineart(crease_deg=164.0,keep_crease_on_characters=False,line_thickness_px=5)
        for ob in bpy.data.objects:
            for mod in ob.modifiers:
                if 'LINEART' in mod.type and hasattr(mod,"use_intersection"): mod.use_intersection=False
    tweak("1-clean-lineart",lineart)
    def lighting():
        noir.apply_true_ink_noir_lighting(scene=sc,wall_objs=[backwall,leftwall],
            corridor_center=(0,0.3,0.0),corridor_axis="X",dim_existing_lights=0.32)
        # kitchen is 5.8m wide, corridor spots at +-4.2m fall outside set: keep centre pool
        sp=bpy.data.objects.get("Noir_SpotPool_1")
        if sp:
            sp.location=(0,0.55,3.8); sp.data.energy=300; sp.data.spot_size=math.radians(34)
            sp.rotation_euler=(Vector((0,0.9,0.9))-sp.location).to_track_quat('-Z','Y').to_euler()
        for nm in ("Noir_SpotPool_0","Noir_SpotPool_2"):
            if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm],do_unlink=True)
    tweak("2-true-noir-lighting",lighting)
    def titles():
        Path(a.out).mkdir(parents=True,exist_ok=True)
        beats=[(8,34,"MOTHER",False),(35,62,"SAME FACE",False),(63,92,"SAME VOICE",False),
               (93,124,"YET",False),(125,158,"IMPOSTER",True),(159,190,"BLINK",False),
               (191,234,"TEST HER",False),(235,268,"SHE ANSWERS",False),(269,300,"CRAWLS",True)]
        noir.build_punchy_comic_titles(shot_map=[(1,300,co)],title_beats=beats,fps=30,
            srt_output_path=str(Path(a.out)/"ink_noir_captions.srt"))
    tweak("5-punchy-titles",titles)
print(f"[patch] applied={applied} skipped={skipped}")
sc.render.engine=compat_bpy.eevee_engine_id(); sc.eevee.taa_render_samples=16
sc.render.resolution_x=540; sc.render.resolution_y=960; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
try: sc.view_settings.look='Medium High Contrast'
except Exception as ex: print("look err",ex)
sc.view_settings.exposure=0.0; sc.view_settings.gamma=1.0
if not gp_ok:
    sc.render.use_freestyle=True
    ls=bpy.context.view_layer.freestyle_settings.linesets.new("Ink")
    ls.linestyle=bpy.data.linestyles.new("InkStyle")
    ls.linestyle.color=(0.01,0.01,0.02); ls.linestyle.thickness=2.4; print("FREESTYLE FALLBACK")
out=Path(a.out); (out/"frames").mkdir(parents=True,exist_ok=True)
sc.frame_start,sc.frame_end=a.frames
sc.render.filepath=str(out/"frames"/"f_")
print(f"[ep01-v2] rendering {a.frames} gp_ok={gp_ok}")
bpy.ops.render.render(animation=True)
print(f"[ep01-v2] done in {round(time.time()-t0,1)}s")
