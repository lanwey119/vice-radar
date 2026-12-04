"""Physical motion for the six-second AUTO MIND latch shot."""
from math import radians
from types import MappingProxyType

from mathutils import Vector


CUES = MappingProxyType({
    "bolt_rattle": (15, 19, 23),
    "bolt_slide": (25, 42),
    "latch_release": 42,
    "door_open_start": 52,
    "hinge_peak": 66,
    "door_settle": (84, 90),
})


def configure(c):
    """Key a practical unlatch, hesitation and opening with one real camera move."""
    scene, cam, door, bolt = c.scene, c.cam, c.door, c.bolt
    scene.render.fps = 16
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 96
    scene.camera = cam

    # Small alternating movements are perceptible separately from the release.
    closed = bolt.location.copy()
    for frame, x_offset in (
        (1, 0), (14, 0), (16, -.0035), (18, .001),
        (20, -.005), (22, .001), (24, -.002), (25, -.002),
        (29, -.010), (36, -.058), (41, -.073), (42, -.080), (96, -.080),
    ):
        bolt.location.x = closed.x + x_offset
        bolt.keyframe_insert(data_path="location", index=0, frame=frame, group="Bolt")

    # Bolt is already fully clear before the hinge moves. A slight overshoot and
    # settle are physical inertia, not a cut; the gap stays visible to the end.
    door.rotation_mode = "XYZ"
    closed_angle = door.rotation_euler.z
    for frame, delta in (
        (1, 0), (51, 0), (52, -.08), (56, -.8), (62, -3.1),
        (70, -7.5), (78, -10.6), (84, -11.2), (89, -10.85), (96, -10.85),
    ):
        door.rotation_euler.z = closed_angle + radians(delta)
        door.keyframe_insert(data_path="rotation_euler", index=2, frame=frame, group="Hinge")

    cam.rotation_mode = "XYZ"
    cam.data.type = "PERSP"
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24
    cam.data.lens = 42  # constant focal length; the camera physically moves
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 6.3
    # One short, slow dolly with slight lateral parallax. Bias the aim toward
    # the jamb as the door opens, so the latch doesn't eat the slit of light.
    for frame, position, aim, focus in (
        (1,  (.580, -1.300, 1.253), (.337, -.010, 1.192), (.270, -.090, 1.190)),
        (20, (.593, -1.266, 1.246), (.338, -.020, 1.191), (.269, -.090, 1.190)),
        (42, (.608, -1.233, 1.239), (.344, -.039, 1.191), (.235, -.090, 1.190)),
        (52, (.616, -1.218, 1.237), (.348, -.046, 1.191), (.235, -.090, 1.190)),
        (70, (.634, -1.198, 1.233), (.362, -.065, 1.192), (.298, -.147, 1.191)),
        (89, (.650, -1.184, 1.230), (.369, -.073, 1.192), (.333, -.167, 1.191)),
        (96, (.653, -1.182, 1.230), (.369, -.073, 1.192), (.333, -.167, 1.191)),
    ):
        cam.location = Vector(position)
        cam.rotation_euler = (Vector(aim) - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (Vector(focus) - cam.location).length
        cam.keyframe_insert(data_path="location", frame=frame, group="Camera dolly")
        cam.keyframe_insert(data_path="rotation_euler", frame=frame, group="Camera dolly")
        cam.data.keyframe_insert(data_path="dof.focus_distance", frame=frame, group="Focus")

    # Blender may use legacy or layered actions; don't depend on either API.
    # Default curves ease the small oscillations smoothly; keys define holds.
    scene.frame_set(1)
