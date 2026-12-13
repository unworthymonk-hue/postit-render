"""Colour and material look: AgX Punchy view, HDRI camera/light split, and material fixes.

Runs after the world chain and every material exist.

The HDRI split is applied to every Background node in the world, not only the first.
The world's Mix Shader chain switches skies per shot, and a split of only one
Background would break that switch. Each split is marked, so a second run does nothing.
"""
import bpy

import config

SPLIT_MARK = "light_split"


def apply_view(scene, look: str, exposure: float, gamma: float) -> str:
    """AgX Punchy, with fallbacks for builds that lack a look name. Returns the look used."""
    vs = scene.view_settings
    chosen = None
    for transform, name in (("AgX", look), ("AgX", "AgX - High Contrast"), ("Filmic", "High Contrast")):
        try:
            vs.view_transform = transform
            vs.look = name
            chosen = f"{transform} / {name}"
            break
        except (TypeError, ValueError):
            continue
    vs.exposure = exposure
    vs.gamma = gamma
    return chosen or "unchanged (no matching look)"


def split_world_lighting(scene, cam_strength: float, light_strength: float) -> int:
    """Give each world Background a camera-visible strength and a lighting-only twin.

    Light Path decides which one a ray sees, so the backdrop stays bright while the
    ambient light from the sky stays low.
    """
    if not scene.world or not scene.world.use_nodes:
        return 0
    nt = scene.world.node_tree
    nodes, links = nt.nodes, nt.links
    split = 0
    for bg in [n for n in nodes if n.type == "BACKGROUND"]:
        if bg.get(SPLIT_MARK):
            continue
        consumers = [l for l in links if l.from_node == bg]
        if not consumers:
            continue
        colour_src = bg.inputs["Color"].links[0].from_socket if bg.inputs["Color"].is_linked else None
        colour_default = tuple(bg.inputs["Color"].default_value)

        bg.inputs["Strength"].default_value = cam_strength
        light_bg = nodes.new("ShaderNodeBackground")
        light_bg.name = "LightSplit_Light"
        light_bg.inputs["Strength"].default_value = light_strength
        if colour_src is not None:
            links.new(colour_src, light_bg.inputs["Color"])
        else:
            light_bg.inputs["Color"].default_value = colour_default

        light_path = nodes.new("ShaderNodeLightPath")
        light_path.name = "LightSplit_LightPath"
        mix = nodes.new("ShaderNodeMixShader")
        mix.name = "LightSplit_Mix"
        links.new(light_path.outputs["Is Camera Ray"], mix.inputs["Fac"])
        links.new(light_bg.outputs["Background"], mix.inputs[1])   # Fac 0: indirect light
        links.new(bg.outputs["Background"], mix.inputs[2])         # Fac 1: camera ray

        for link in consumers:
            target = link.to_socket
            links.remove(link)
            links.new(mix.outputs["Shader"], target)
        bg[SPLIT_MARK] = True
        split += 1
    return split


def world_chain_intact(scene) -> bool:
    """True when the world output still reaches an animated Mix Shader (per-shot sky switch)."""
    if not scene.world or not scene.world.use_nodes:
        return False
    nt = scene.world.node_tree
    out = next((n for n in nt.nodes if n.type == "OUTPUT_WORLD"), None)
    if out is None or not out.inputs["Surface"].is_linked:
        return False
    source = out.inputs["Surface"].links[0].from_node
    animated = nt.animation_data is not None and nt.animation_data.action is not None
    return source.type == "MIX_SHADER" and animated


SKIP_WORDS = ("hud", "caption", "plate", "sign", "xray", "smoke", "glass", "atmo", "phone", "parallax")  # parallax: 4-fix corridor mats keep wet-floor roughness
SKIN_WORDS = ("skin", "body", "face", "head", "arm", "hand", "leg", "torso")
EYE_WORDS = ("eye", "cornea", "iris", "lens")
METAL_WORDS = ("metal", "steel", "armor", "zip", "gun", "chrome")
ALPHA_KEEP_WORDS = ("hair", "lash", "brow")


def fix_materials(saturation: float, value: float, cloth_roughness: float, skin_roughness: float,
                  specular_max: float, sss_weight: float, sss_scale: float) -> int:
    """Clean up every Principled material in the scene.

    Stray alpha links are removed, except on hair, lashes and brows. Cloth roughness is
    raised, skin gets a warm subsurface, and eyes and metal keep their own finish.
    Specular is capped, never raised. Textured colour gets a saturation and value boost.
    Name rules are a heuristic; SKIP_WORDS leaves the pipeline's own overlay materials alone.
    """
    fixed = 0
    for mat in bpy.data.materials:
        if not mat.use_nodes or mat.node_tree is None:
            continue
        name = mat.name.lower()
        if any(w in name for w in SKIP_WORDS):
            continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            continue
        is_eye = any(w in name for w in EYE_WORDS)
        is_metal = any(w in name for w in METAL_WORDS)
        is_skin = not is_metal and any(w in name for w in SKIN_WORDS)
        touched = False

        if "Alpha" in bsdf.inputs and not any(w in name for w in ALPHA_KEEP_WORDS):
            for link in list(bsdf.inputs["Alpha"].links):
                nt.links.remove(link)
                touched = True
            if bsdf.inputs["Alpha"].default_value != 1.0:
                bsdf.inputs["Alpha"].default_value = 1.0
                touched = True
            if hasattr(mat, "blend_method") and mat.blend_method != "OPAQUE":
                mat.blend_method = "OPAQUE"
                touched = True

        if not is_eye and not is_metal:
            rough = bsdf.inputs["Roughness"]
            if not rough.is_linked:
                target = skin_roughness if is_skin else cloth_roughness
                if rough.default_value < target:
                    rough.default_value = target
                    touched = True
            spec = bsdf.inputs["Specular IOR Level"]
            if not spec.is_linked and spec.default_value > specular_max:
                spec.default_value = specular_max
                touched = True

        if is_skin:
            sss = bsdf.inputs["Subsurface Weight"]
            if not sss.is_linked and sss.default_value != sss_weight:
                sss.default_value = sss_weight
                touched = True
            scale = bsdf.inputs["Subsurface Scale"]
            if not scale.is_linked and scale.default_value != sss_scale:
                scale.default_value = sss_scale
                touched = True

        colour = bsdf.inputs["Base Color"]
        if colour.is_linked and colour.links[0].from_socket.node.type != "HUE_SAT":
            src = colour.links[0].from_socket
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Saturation"].default_value = saturation
            hsv.inputs["Value"].default_value = value
            nt.links.new(src, hsv.inputs["Color"])
            nt.links.new(hsv.outputs["Color"], colour)
            touched = True

        fixed += touched
    return fixed


def apply(scene, look: dict = config.LOOK) -> dict:
    view = apply_view(scene, look["look"], look["exposure"], look["gamma"])
    splits = split_world_lighting(scene, look["hdri_camera_strength"], look["hdri_light_strength"])
    chain_ok = world_chain_intact(scene)
    materials = fix_materials(look["saturation"], look["value"], look["cloth_roughness"],
                              look["skin_roughness"], look["specular_max"], look["sss_weight"],
                              look["sss_scale"])
    return {"view": view, "world_splits": splits, "world_chain_intact": chain_ok,
            "materials_fixed": materials}
