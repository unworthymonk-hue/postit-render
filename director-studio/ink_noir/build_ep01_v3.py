"""EP01 v3: assets + audit fixes, locked Ink-Noir v2 style (permanent, no drift).
LAYOUT PLAN v3 (before code): floating kitchen diorama void; back wall L->R:
fridge, stove+extractor hood, window behind mother, counters+sink, upper
cabinet, dishrack, lamp, photo on counter right. Mother seated centre behind
table facing POV, face key 45deg front-left, scar+crimson iris. Table fg mug,
crimson cuffs, plates. Door left wall reserved hallway. 5 hard cuts:
1 wide kitchen 35mm f1-75, 2 face CU 65mm snap-zoom IMPOSTER f76-126,
3 blink wipe colder 28mm f127-165, 4 photo insert->OTS talking f166-240,
5 hand/mug insert CRAWLS crimson table static f241-300. Lower-third bold
captions, saturated #FF2438, Standard transform. Assets KayKit/Kenney CC0
cel-override (texture luminance -> ink/paper). Mother=Remy Mixamo Sitting
Idle stepped 12fps (no female model in library yet).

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
p.add_argument("--director",required=True); p.add_argument("--assets",default=str(Path(__file__).resolve().parent/"assets")); a=p.parse_args(argv)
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
CR=srgb("#FF2438"); crimson=flatmat("crimson",CR,emit=1.0); crimson_flat=flatmat("crimson_flat",CR)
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
#box("window",(0.9,1.73,1.75),(1.1,0.06,0.9),char)
#box("counter",(1.9,1.45,0.45),(1.7,0.55,0.9),char,bevel=0.02)
#box("countertop",(1.9,1.45,0.93),(1.8,0.62,0.06),paper)
#box("cabinet",(2.35,1.62,2.05),(1.0,0.35,0.8),char)
# framed family photo on counter
box("photo_frame",(1.75,1.58,1.22),(0.52,0.05,0.42),inkm)
# code-drawn ink mother-child photo artwork texture
img=bpy.data.images.new("photo_art",256,256)
px=[]
for yy in range(256):
    for xx in range(256):
        u,v=xx/255,yy/255; col=(0.92,0.88,0.78,1)
        def circ(cx,cy,r): return (u-cx)**2+(v-cy)**2<r*r
        if circ(0.38,0.68,0.16) or circ(0.66,0.52,0.11): col=(0.85,0.72,0.58,1)  # faces
        if circ(0.38,0.76,0.17) and v>0.70: col=(0.08,0.08,0.10,1)  # mother hair
        if circ(0.66,0.58,0.12) and v>0.55: col=(0.08,0.08,0.10,1)
        if 0.18<u<0.58 and v<0.52: col=(0.16,0.17,0.22,1)  # mother body
        if 0.54<u<0.80 and v<0.40: col=(0.45,0.42,0.40,1)  # child body
        if circ(0.33,0.68,0.018) or circ(0.43,0.68,0.018) or circ(0.62,0.52,0.014) or circ(0.70,0.52,0.014): col=(0.05,0.05,0.06,1)
        px.extend(col)
img.pixels=px; img.update()
pm=bpy.data.materials.new("photo_art_mat"); pm.use_nodes=True
nt=pm.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputMaterial")
e=nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value=0.85
tx=nt.nodes.new("ShaderNodeTexImage"); tx.image=img
nt.links.new(tx.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
box("photo_face",(1.75,1.55,1.22),(0.44,0.03,0.34),pm)
static=[]
for i,(loc,dims) in enumerate([((1.75,1.52,1.45),(0.58,0.02,0.04)),((1.75,1.52,0.99),(0.58,0.02,0.04)),
                               ((1.46,1.52,1.22),(0.04,0.02,0.50)),((2.04,1.52,1.22),(0.04,0.02,0.50))]):
    static.append(box(f"static{i}",loc,dims,crimson))
# table + chairs
box("tabletop",(0,0.05,0.74),(1.7,0.95,0.07),paper_dim,bevel=0.02)
for i,(x,y) in enumerate(((-0.75,-0.35),(0.75,-0.35),(-0.75,0.45),(0.75,0.45))):
    box(f"tableleg{i}",(x,y,0.36),(0.08,0.08,0.72),char)
#box("chair_seat",(0,0.98,0.45),(0.55,0.5,0.06),char)
#box("chair_back",(0,1.22,0.85),(0.55,0.06,0.85),char)
#for i,(x,y) in enumerate(((-0.22,0.78),(0.22,0.78),(-0.22,1.18),(0.22,1.18))):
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
bpy.ops.mesh.primitive_uv_sphere_add(location=(0.38,1.71,1.22),radius=0.5)
flare=bpy.context.object; flare.name="shadow_flare"; flare.scale=(0.42,0.05,0.68)
flare.data.materials.append(flatmat("crimson_shadow",tuple(c*0.55 for c in CR),emit=0.35))

# --- CC0 asset kitchen (KayKit/Kenney) with ink-noir cel override
def cel_tex(nt,image):
    nt.nodes.clear(); out=nt.nodes.new("ShaderNodeOutputMaterial")
    diff=nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r=nt.nodes.new("ShaderNodeShaderToRGB")
    ramp=nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation='CONSTANT'
    ramp.color_ramp.elements[0].color=(*INK,1); ramp.color_ramp.elements[1].position=0.38
    ramp.color_ramp.elements[1].color=(*PAPER,1); ramp.color_ramp.elements.new(0.85).color=(1,1,1,1)
    nt.links.new(diff.outputs[0],s2r.inputs[0]); nt.links.new(s2r.outputs[0],ramp.inputs[0])
    tx=nt.nodes.new("ShaderNodeTexImage"); tx.image=image
    bw=nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(tx.outputs[0],bw.inputs[0])
    pr=nt.nodes.new("ShaderNodeValToRGB"); pr.color_ramp.interpolation='CONSTANT'
    pr.color_ramp.elements[0].color=(0.52,0.54,0.60,1); pr.color_ramp.elements[0].position=0.0
    pr.color_ramp.elements[1].position=0.28; pr.color_ramp.elements[1].color=(0.72,0.69,0.62,1)
    pr.color_ramp.elements.new(0.55).color=(1.05,1.0,0.92,1)
    nt.links.new(bw.outputs[0],pr.inputs[0])
    mix=nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1.0
    nt.links.new(pr.outputs[0],mix.inputs[1]); nt.links.new(ramp.outputs[0],mix.inputs[2])
    emit=nt.nodes.new("ShaderNodeEmission"); nt.links.new(mix.outputs[0],emit.inputs[0])
    nt.links.new(emit.outputs[0],out.inputs[0])
def import_asset(fname,pos,target_w=None,target_h=None,rot_z=0.0,base_z=0.0):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(Path(a.assets)/fname))
    new=[o for o in bpy.data.objects if o not in before]
    root=bpy.data.objects.new("asset_"+Path(fname).stem,None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent=root
    def bbox():
        bpy.context.view_layer.update(); pts=[]
        for o in new:
            if o.type=='MESH': pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
        return (Vector((min(q.x for q in pts),min(q.y for q in pts),min(q.z for q in pts))),
                Vector((max(q.x for q in pts),max(q.y for q in pts),max(q.z for q in pts))))
    lo,hi=bbox(); size=hi-lo
    sc_ = (target_w/size.x) if target_w else (target_h/size.z)
    root.scale=(sc_,sc_,sc_); root.rotation_euler=(0,0,math.radians(rot_z))
    lo,hi=bbox(); ctr=(lo+hi)/2
    root.location.x += pos[0]-ctr.x; root.location.y += pos[1]-ctr.y; root.location.z += base_z-lo.z
    for o in new:
        if o.type!='MESH': continue
        for slot in o.material_slots:
            m=slot.material
            if not m: continue
            img=None; base=(0.6,0.58,0.52)
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='TEX_IMAGE' and n.image: img=n.image
                    if n.type=='BSDF_PRINCIPLED': base=tuple(n.inputs["Base Color"].default_value)[:3]
            m.use_nodes=True
            if img: cel_tex(m.node_tree,img)
            else:
                lum=0.3*base[0]+0.59*base[1]+0.11*base[2]
                t=max(0.0,min(1.0,lum*1.25))
                cel(m.node_tree,tuple(0.42+0.63*t for _ in range(3)))
    print(f"[asset] {fname} size={tuple(round(v,2) for v in size)} scale={round(sc_,2)}")
    return root
import_asset("kitchenFridgeLarge.glb",(-2.30,1.30),target_h=1.95)
import_asset("stove_multi_decorated.gltf",(-1.05,1.42),target_w=0.92)
import_asset("extractorhood.gltf",(-1.05,1.55),target_w=1.0,base_z=1.72)
import_asset("pot_A.gltf",(-1.20,1.42),target_w=0.34,base_z=0.92)
import_asset("kitchencounter_straight_A_backsplash.gltf",(1.15,1.45),target_w=1.25)
import_asset("kitchencounter_sink_backsplash.gltf",(2.35,1.45),target_w=1.15)
import_asset("cabinet_medium_decorated.gltf",(2.05,1.58),target_w=0.95,base_z=1.80)
import_asset("dishrack_plates.gltf",(0.80,1.52),target_w=0.36,base_z=0.92)
import_asset("lamp_table.gltf",(2.62,1.50),target_h=0.5,base_z=0.92)
import_asset("shelf_B_small_decorated.gltf",(-2.62,0.35),target_w=0.95,rot_z=90,base_z=1.35)
import_asset("lamp_standing.gltf",(-2.45,-0.75),target_h=1.65)
import_asset("plate.gltf",(-0.45,0.18),target_w=0.30,base_z=0.78)
import_asset("plate.gltf",(0.48,0.22),target_w=0.30,base_z=0.78)
import_asset("bowl.gltf",(0.05,-0.05),target_w=0.26,base_z=0.78)
import_asset("cuttingboard.gltf",(1.45,1.38),target_w=0.42,base_z=0.92)
import_asset("plantSmall1.glb",(-2.55,1.45),target_h=0.45,base_z=0.0)
box("window_frame",(0.92,1.73,1.98),(0.88,0.06,0.72),char)
box("window_glass",(0.92,1.71,1.98),(0.76,0.04,0.60),flatmat("glass",(0.75,0.78,0.80),emit=0.35))
for i in range(5): box(f"blind{i}",(0.92,1.68,2.22-0.12*i),(0.76,0.03,0.055),paper_dim)
box("chair_seat",(0,0.98,0.45),(0.55,0.5,0.06),char)
box("chair_back",(0,1.24,0.88),(0.55,0.06,0.9),char)
bpy.ops.mesh.primitive_cone_add(location=(0,0.15,2.42),radius1=0.34,radius2=0.08,depth=0.28)
hl=bpy.context.object; hl.name="hanging_lamp"; hl.data.materials.append(char)
box("lamp_cord",(0,0.15,2.72),(0.025,0.025,0.35),inkm)
box("lamp_bulb",(0,0.15,2.27),(0.09,0.09,0.09),flatmat("bulb",(1.0,0.95,0.85),emit=1.2))
# crimson static strips crawling on table (CRAWLS insert)
tstatic=[]
for i,(loc,dims) in enumerate([((-0.15,-0.30,0.785),(0.55,0.025,0.012)),((0.12,-0.18,0.785),(0.42,0.025,0.012)),
                               ((-0.30,-0.08,0.785),(0.36,0.025,0.012)),((0.28,-0.38,0.785),(0.30,0.025,0.012))]):
    tstatic.append(box(f"tstatic{i}",loc,dims,crimson))
for ob in tstatic:
    for f,hide in [(1,True),(254,True),(255,False),(300,False)]:
        ob.hide_render=hide; ob.keyframe_insert("hide_render",frame=f)

# --- mother: real Mixamo + Sitting Idle mocap, stepped 12fps
mother=characters.load_character(LIB/"characters/hero_remy.fbx","mother",1.68,Vector((0,0.95,0)))
clip=mocap_nla.import_clip(LIB/"animations/Sitting Idle.fbx","sit")
act=mocap_nla.ActionCache().get(clip,"mother",mother["rest_len"])
for fc in compat_bpy.fcurves_of(act):
    mod=fc.modifiers.new('STEPPED'); mod.frame_step=2.5; mod.frame_offset=0.0
mocap_nla.bind_segment(mother["arm"],act,1,300,"mother_sit")
PAL=[(1.35,1.12,0.90),(0.42,0.36,0.34),(0.20,0.21,0.25),(0.05,0.05,0.07)]
seen={}
for mesh in mother["meshes"]:
    for slot in mesh.material_slots:
        m=slot.material
        if m and m.name not in seen:
            seen[m.name]=PAL[len(seen)%len(PAL)]; m.use_nodes=True; cel(m.node_tree,seen[m.name])
print("mother materials:",list(seen))
# eyebrow scar (ink dash above right brow)
scar=box("scar",(0.055,0.795,1.285),(0.05,0.012,0.012),inkm); scar.rotation_euler=(0,0,0.5)
# crimson pupils (approx head pos, flare on IMPOSTER)
pupils=[]
for i,dx in enumerate((-0.045,0.045)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=(dx,0.80,1.215),radius=0.022)
    pu=bpy.context.object; pu.name=f"pupil{i}"; pu.data.materials.append(crimson); pupils.append(pu)
for ob in pupils+[flare]:
    for f,hide in [(1,True),(89,True),(90,False),(150,False),(151,True)]:
        ob.hide_render=hide; ob.keyframe_insert("hide_render",frame=f)
for ob in static:
    for f,hide in [(1,True),(179,True),(180,False),(240,False),(241,True)]:
        ob.hide_render=hide; ob.keyframe_insert("hide_render",frame=f)
for ob in list(bpy.data.objects):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    dio.objects.link(ob)
# hair/eyelash excluded from GP line art (scribble over face)
for mesh in mother["meshes"]:
    names=[slot.material.name for slot in mesh.material_slots if slot.material]
    if any("Hair" in n or "Eyelash" in n for n in names):
        dio.objects.unlink(mesh); sc.collection.objects.link(mesh); print("lineart exclude",mesh.name,names)
# --- base lights (patch dims to 0.32, adds spot pools + crimson rim)
sun=bpy.data.lights.new("key",'SUN'); sun.energy=3.2; sun.angle=math.radians(1.0); sun.color=(1.0,0.96,0.90)
so=bpy.data.objects.new("key",sun); sc.collection.objects.link(so)
so.location=(-2.0,-6.0,6.5)
so.rotation_euler=(Vector((0,0.5,0.8))-so.location).to_track_quat('-Z','Y').to_euler()
rim=bpy.data.lights.new("rim",'AREA'); rim.energy=900; rim.color=(1.0,0.05,0.10); rim.size=1.8
ro=bpy.data.objects.new("rim",rim); sc.collection.objects.link(ro); ro.location=(0,2.8,2.4)
ro.rotation_euler=(Vector((0,0.8,1.1))-ro.location).to_track_quat('-Z','Y').to_euler()
# --- camera: 5 hard cuts (audit), smooth within shot, CONSTANT at cuts
aim=bpy.data.objects.new("aim",None); sc.collection.objects.link(aim)
AIM=[(1,(0,0.55,0.98)),(75,(0,0.60,1.00)),(76,(0,0.85,1.27)),(126,(0,0.85,1.27)),
     (127,(0,0.70,1.10)),(165,(0,0.70,1.10)),(166,(1.75,1.55,1.20)),(204,(1.75,1.55,1.20)),
     (205,(0.35,0.90,1.18)),(240,(0.20,0.90,1.18)),(241,(-0.22,-0.32,0.84)),(300,(-0.22,-0.32,0.84))]
for f,loc in AIM: aim.location=loc; aim.keyframe_insert("location",frame=f)
cam=bpy.data.cameras.new("cam"); cam.lens=35
co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co)
con=co.constraints.new('TRACK_TO'); con.target=aim; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
CAM=[(1,(-1.25,-4.05,1.82)),(75,(-1.05,-3.70,1.75)),(76,(0.52,-1.50,1.44)),(126,(0.46,-1.38,1.42)),
     (127,(-1.95,-4.3,2.30)),(165,(-1.85,-4.15,2.25)),(166,(1.70,-0.55,1.34)),(204,(1.66,-0.48,1.32)),
     (205,(-1.05,-2.35,1.52)),(240,(-0.95,-2.25,1.50)),(241,(-0.78,-1.30,1.18)),(300,(-0.70,-1.22,1.14))]
for f,loc in CAM: co.location=loc; co.keyframe_insert("location",frame=f)
for f,lens in [(1,35),(75,35),(76,65),(89,65),(90,73),(126,73),(127,28),(165,28),
               (166,50),(240,50),(241,50),(300,50)]:
    cam.lens=lens; cam.keyframe_insert("lens",frame=f)
for ob in (co,aim):
    for fc in compat_bpy.fcurves_of(ob.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in (75,126,165,204,240): kp.interpolation='CONSTANT'
for fc in compat_bpy.fcurves_of(cam.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) in (75,89,126,165,240): kp.interpolation='CONSTANT'
sc.camera=co
# blink wipes: black lids parented to camera
for i,sign in enumerate((1,-1)):
    lid=box(f"lid{i}",(0,0,0),(2.2,0.02,1.4),inkm)
    lid.parent=co; lid.location=(0,sign*0.62,-0.55); lid.rotation_euler=(0,0,0)
    for f,y in [(1,sign*0.62),(130,sign*0.62),(136,sign*0.08),(142,sign*0.62),(300,sign*0.62)]:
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
        beats=[(6,30,"MOTHER",False),(31,55,"SAME FACE",False),(56,75,"SAME VOICE",False),
               (76,89,"YET",False),(90,126,"IMPOSTER",True),(127,150,"BLINK",False),
               (151,175,"TEST HER",False),(176,210,"SHE ANSWERS",False),
               (211,254,"STILL",False),(255,300,"CRAWLS",True)]
        noir.build_punchy_comic_titles(shot_map=[(1,300,co)],title_beats=beats,fps=30,
            srt_output_path=str(Path(a.out)/"ink_noir_captions.srt"))
    tweak("5-punchy-titles",titles)
# audit typography: bigger lower-third, saturated crimson #FF2438
for ob in bpy.data.objects:
    if ob.name.startswith("NoirTitle_Root"):
        ob.location.y*=1.12
        for fc in compat_bpy.fcurves_of(ob.animation_data.action):
            for kp in fc.keyframe_points: kp.co.y*=1.55; kp.handle_left.y*=1.55; kp.handle_right.y*=1.55
m=bpy.data.materials.get("Mat_NoirTxt_Crimson")
if m:
    for n in m.node_tree.nodes:
        if n.type=='EMISSION': n.inputs[0].default_value=(*CR,1); n.inputs[1].default_value=1.0
# face key light 45deg front-left (after patch dim so it survives)
fk=bpy.data.lights.new("face_key",'SPOT'); fk.energy=360; fk.spot_size=math.radians(26)
fk.spot_blend=0.35; fk.color=(1.0,0.94,0.86)
fko=bpy.data.objects.new("face_key",fk); sc.collection.objects.link(fko)
fko.location=(-1.35,-1.9,2.15)
fko.rotation_euler=(Vector((0,0.85,1.27))-fko.location).to_track_quat('-Z','Y').to_euler()
fill=bpy.data.lights.new("set_fill",'SPOT'); fill.energy=210; fill.spot_size=math.radians(62)
fill.spot_blend=0.6; fill.color=(0.92,0.94,1.0)
flo=bpy.data.objects.new("set_fill",fill); sc.collection.objects.link(flo)
flo.location=(-0.6,-5.2,3.4)
flo.rotation_euler=(Vector((0.2,1.2,1.0))-flo.location).to_track_quat('-Z','Y').to_euler()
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
print(f"[ep01-v3] rendering {a.frames} gp_ok={gp_ok}")
bpy.ops.render.render(animation=True)
print(f"[ep01-v3] done in {round(time.time()-t0,1)}s")
