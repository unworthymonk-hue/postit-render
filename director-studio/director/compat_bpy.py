"""Blender 4.5 LTS (farm) and 5.x compatibility helpers. Every API that moved between
versions goes through here, so the scene code stays version-neutral."""
import bpy


def eevee_engine_id() -> str:
    items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        if name in items:
            return name
    raise RuntimeError(f"No EEVEE engine in this Blender build (engines: {list(items)})")


def compositor_tree(scene):
    """Compositor node tree: scene.node_tree on 4.x, an explicit node group on 5.x."""
    if hasattr(scene, "compositing_node_group"):
        if scene.compositing_node_group is None:
            scene.compositing_node_group = bpy.data.node_groups.new("ShortsCompositor", "CompositorNodeTree")
        return scene.compositing_node_group
    scene.use_nodes = True
    return scene.node_tree


def fcurves_of(action):
    """F-Curves for legacy actions and for layered (5.x) actions."""
    legacy = getattr(action, "fcurves", None)
    if legacy is not None and len(legacy) > 0:
        return list(legacy)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out.extend(bag.fcurves)
    return out


def prune_fcurves(action, keep) -> int:
    """Remove F-Curves that fail keep(fcurve). Returns how many were removed."""
    removed = 0
    legacy = getattr(action, "fcurves", None)
    if legacy is not None and len(legacy) > 0:
        for fc in list(legacy):
            if not keep(fc):
                legacy.remove(fc)
                removed += 1
        return removed
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                for fc in list(bag.fcurves):
                    if not keep(fc):
                        bag.fcurves.remove(fc)
                        removed += 1
    return removed


def bind_slot(target_strip_or_obj, action):
    """Blender 5.x slotted actions: bind the action's first slot. No-op on 4.5."""
    slots = getattr(action, "slots", None)
    if slots and hasattr(target_strip_or_obj, "action_slot"):
        target_strip_or_obj.action_slot = slots[0]


def set_strip_end(strip, end_frame: float) -> None:
    """Move a strip's end frame. frame_end_ui exists on 5.x; frame_end on 4.5."""
    if hasattr(strip, "frame_end_ui"):
        strip.frame_end_ui = end_frame
    else:
        strip.frame_end = end_frame


def set_fps(scene, fps: int) -> None:
    scene.render.fps = fps
    scene.render.fps_base = 1.0


def set_light_cutoff(light, metres: float) -> None:
    if hasattr(light, "use_custom_distance"):
        light.use_custom_distance = True
    if hasattr(light, "cutoff_distance"):
        light.cutoff_distance = metres


def set_glare(node, threshold: float, size: int) -> None:
    """Glare threshold is a property on 4.5 and an input socket on some 5.x builds."""
    node.glare_type = "FOG_GLOW"
    node.size = size
    if "Threshold" in node.inputs:
        node.inputs["Threshold"].default_value = threshold
    else:
        node.threshold = threshold


def ensure_fake_user(datablock) -> None:
    datablock.use_fake_user = True


def purge_orphans() -> None:
    try:
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    except TypeError:
        bpy.data.orphans_purge()
