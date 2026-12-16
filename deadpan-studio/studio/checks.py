"""Layout checks that need no rendering: faces in frame, clear of captions, and not blocked."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SUBJECTS = {"hero_close": ("hero",), "hero_medium": ("hero",), "monster_close": ("monster",),
            "monster_low": ("monster",), "ots_hero": ("monster",), "two": ("hero", "monster"),
            "wide": ("hero", "monster"), "high": ("hero",)}


def run(ctx):
    scene, problems = ctx["scene"], []
    for i, (shot, (cam, first, last)) in enumerate(zip(ctx["shots"], ctx["cams"]), 1):
        tag = f"shot {i} ({shot['camera']}, {shot['start']:.1f}-{shot['end']:.1f}s)"
        for frame in (first + (last - first) // 4, first + 3 * (last - first) // 4):
            scene.frame_set(frame)
            dg = bpy.context.evaluated_depsgraph_get()
            eye = cam.matrix_world.translation.copy()
            for who in SUBJECTS[shot["camera"]]:
                for point in ctx[who].face_points(dg):
                    co = world_to_camera_view(scene, cam, point)
                    if co.z <= 0 or not (0.01 < co.x < 0.99 and co.y < 0.98):
                        problems.append(f"{tag}: the {who}'s face leaves the frame")
                    elif co.y < 0.30:
                        problems.append(f"{tag}: the {who}'s face sits low enough to be covered by captions")
                    ray = point - eye
                    dist = ray.length
                    ray.normalize()
                    hit, _, _, _, ob, _ = scene.ray_cast(dg, eye + ray * 0.75, ray, distance=max(0.0, dist - 0.78))
                    if hit and ob.get("owner") not in (who, "fx"):
                        problems.append(f"{tag}: the {who}'s face is hidden behind '{ob.name}'")
            if shot["camera"] in ("monster_close", "monster_low"):
                span = _screen_span("hero", scene, cam, dg)
                if span and span[1] > 0.0 and span[0] < 1.0:
                    problems.append(f"{tag}: Wren is half in frame (nudge the camera or use another preset)")
            paddle = ctx["hero"].paddle_parts[1]
            if "hero" in SUBJECTS[shot["camera"]] and not paddle.hide_render:
                ev = paddle.evaluated_get(dg)
                xs = [world_to_camera_view(scene, cam, ev.matrix_world @ Vector(c)).x for c in ev.bound_box]
                if min(xs) < 0.02 or max(xs) > 0.98:
                    problems.append(f"{tag}: the paddle is cut off by the frame edge (use hero_medium or two)")
    scene.frame_set(1)
    return sorted(set(problems))


def _screen_span(owner, scene, cam, dg):
    """Left and right screen edge (0-1) of everything visible that belongs to one character."""
    xs = []
    for ob in bpy.data.objects:
        if ob.get("owner") == owner and ob.type == "MESH" and not ob.hide_viewport:
            ev = ob.evaluated_get(dg)
            for c in ev.bound_box:
                co = world_to_camera_view(scene, cam, ev.matrix_world @ Vector(c))
                if co.z > 0:
                    xs.append(co.x)
    return (min(xs), max(xs)) if xs else None


def outline_report(ctx, name="head"):
    """Fraction of outline faces that point inward and body faces that point outward."""
    scene = ctx["scene"]
    dg = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects[name]
    me = ob.evaluated_get(dg).to_mesh()
    centre = sum((p.center for p in me.polygons if p.material_index == 0), Vector()) / max(
        1, sum(1 for p in me.polygons if p.material_index == 0))
    stats = {0: [0, 0], 1: [0, 0]}
    for p in me.polygons:
        outward = p.normal.dot(p.center - centre) > 0
        stats[p.material_index][0] += outward
        stats[p.material_index][1] += 1
    ob.evaluated_get(dg).to_mesh_clear()
    return {"body_faces_outward": stats[0][0] / max(1, stats[0][1]),
            "outline_faces_inward": 1 - stats[1][0] / max(1, stats[1][1])}


def floating_parts(owner):
    """Names of visible parts that touch nothing else of the same character."""
    dg = bpy.context.evaluated_depsgraph_get()
    boxes = []
    for ob in bpy.data.objects:
        if ob.get("owner") != owner or ob.type not in {"MESH", "FONT"} or ob.hide_viewport:
            continue
        ev = ob.evaluated_get(dg)
        pts = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
        boxes.append((ob.name, [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]))
    parent = list(range(len(boxes)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a in range(len(boxes)):
        for b in range(a + 1, len(boxes)):
            if all(boxes[a][1][k] <= boxes[b][2][k] + 0.025 and boxes[b][1][k] <= boxes[a][2][k] + 0.025
                   for k in range(3)):
                parent[find(a)] = find(b)
    groups = {}
    for i in range(len(boxes)):
        groups.setdefault(find(i), []).append(boxes[i][0])
    biggest = max(groups.values(), key=len) if groups else []
    return [n for g in groups.values() if g is not biggest for n in g]
