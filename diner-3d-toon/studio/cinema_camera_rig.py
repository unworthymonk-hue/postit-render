import math
import bpy


def create_cinema_camera(
    name,
    location=(0, -4, 1.5),
    target_loc=(0, 0, 1.2),
    lens=38.0,
    use_dof=True,
    fstop=2.8,
    focus_target=None,
    ortho=False,
    ortho_scale=5.0,
    collection=None,
):
    """Create a 3D cinema camera with TRACK_TO aim target and real optical DOF."""
    cam_data = bpy.data.cameras.new(name=name)
    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.lens = lens
        cam_data.clip_start = 0.05
        cam_data.clip_end = 250.0
        cam_data.dof.use_dof = use_dof
        cam_data.dof.aperture_fstop = fstop

    cam_obj = bpy.data.objects.new(name=name, object_data=cam_data)
    cam_obj.location = location
    col = collection if collection else bpy.context.scene.collection
    col.objects.link(cam_obj)

    aim = bpy.data.objects.new(f"{name}_Aim", None)
    aim.location = target_loc
    col.objects.link(aim)

    trk = cam_obj.constraints.new(type="TRACK_TO")
    trk.target = aim
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"

    if use_dof and not ortho:
        cam_data.dof.focus_object = focus_target if focus_target else aim

    return cam_obj, aim


def animate_camera_move(cam_obj, aim_obj, start_pos, end_pos, start_aim, end_aim, frame_start, frame_end):
    """Smooth Bezier camera dolly/pan/push-in between frame_start and frame_end."""
    cam_obj.location = start_pos
    cam_obj.keyframe_insert(data_path="location", frame=frame_start)
    cam_obj.location = end_pos
    cam_obj.keyframe_insert(data_path="location", frame=frame_end)

    aim_obj.location = start_aim
    aim_obj.keyframe_insert(data_path="location", frame=frame_start)
    aim_obj.location = end_aim
    aim_obj.keyframe_insert(data_path="location", frame=frame_end)


def add_damped_impact_shake(cam_obj, impact_frame, strength=0.055, duration=10):
    """Damped physical XYZ camera shake via delta_location on heavy impacts (e.g. table slam)."""
    cam_obj.delta_location = (0.0, 0.0, 0.0)
    cam_obj.keyframe_insert(data_path="delta_location", frame=impact_frame - 1)
    for dt in range(0, duration + 1):
        decay = math.exp(-dt * 0.42)
        dx = math.sin(dt * 3.1) * strength * decay
        dz = math.cos(dt * 3.9) * strength * 0.85 * decay
        cam_obj.delta_location = (dx, 0.0, dz)
        cam_obj.keyframe_insert(data_path="delta_location", frame=impact_frame + dt)
    cam_obj.delta_location = (0.0, 0.0, 0.0)
    cam_obj.keyframe_insert(data_path="delta_location", frame=impact_frame + duration + 1)


def bind_camera_to_frame(scene, cam_obj, frame):
    """Bind a camera to an exact timeline marker for multi-shot single-pass rendering."""
    marker = scene.timeline_markers.new(f"Cut_{cam_obj.name}_f{frame}", frame=frame)
    marker.camera = cam_obj
    return marker
