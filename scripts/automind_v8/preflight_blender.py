#!/usr/bin/env python3
"""Render and verify a local AUTO MIND motion sample in a new output directory."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

WIDTH, HEIGHT, FPS, FRAMES = 216, 384, 12, 18
VIDEO = "blender-motion-REVIEW.mp4"
SCENE_ARGUMENT = "--preflight-scene"


def render_scene(directory):
    """Build original geometry and render actual object and camera motion."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 1
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = FRAMES
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = str(directory) + "/"

    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.background_type = "VIEWPORT"
    shading.background_color = (.024, .031, .047)
    shading.show_cavity = True
    shading.cavity_type = "WORLD"
    shading.show_object_outline = False

    def assign(object_, name, color):
        object_.name = name
        material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        material.diffuse_color = (*color, 1)
        object_.data.materials.append(material)

    def box(name, at, size, color, bevel=.03):
        bpy.ops.mesh.primitive_cube_add(size=1, location=at)
        object_ = bpy.context.object
        object_.dimensions = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        assign(object_, name, color)
        edge = object_.modifiers.new("Rounded edge", "BEVEL")
        edge.width = bevel
        edge.segments = 2
        object_.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        return object_

    def key_x(object_, values):
        for frame, x in values:
            object_.location.x = x
            object_.keyframe_insert("location", index=0, frame=frame)

    box("Floor", (0, 0, -.11), (11, 12, .2), (.09, .12, .17))
    box("Wall", (0, .66, 1.64), (5.6, .3, 3.28), (.10, .20, .22))
    box("Lift recess", (0, .47, 1.37), (1.90, .14, 2.64), (.022, .035, .050))
    box("Lintel", (0, .26, 2.70), (2.12, .46, .18), (.30, .44, .44))
    box("Threshold", (0, .05, .025), (2.08, .68, .055), (.48, .50, .47))
    for sign in (-1, 1):
        box("Outer jamb", (sign * 1.04, .26, 1.35), (.17, .46, 2.70), (.30, .44, .44))
        leaf = box("Sliding leaf", (sign * .48, .23, 1.33), (.94, .13, 2.52),
                   (.27, .49, .51))
        trim = box("Amber inset", (0, -.078, .38), (.055, .025, 1.56),
                   (.99, .52, .12), bevel=.013)
        trim.parent = leaf
        key_x(leaf, ((1, sign * .48), (4, sign * .48), (15, sign * 1.26),
                     (FRAMES, sign * 1.26)))

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.253, depth=.38,
                                       location=(0, .35, .56))
    cylinder = bpy.context.object
    cylinder.scale.y = .17
    assign(cylinder, "Sensor cylinder", (.92, .48, .13))
    bpy.ops.object.camera_add(location=(2.18, -6.2, 2.19))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4.2
    scene.camera = camera
    for frame, x in ((1, 2.18), (FRAMES, 1.15)):
        camera.location.x = x
        camera.rotation_euler = (Vector((0, .20, 1.38)) - camera.location).to_track_quat(
            "-Z", "Y",
        ).to_euler()
        camera.keyframe_insert("location", frame=frame)
        camera.keyframe_insert("rotation_euler", frame=frame)
    bpy.ops.render.render(animation=True)


def run(*command, env=None):
    return subprocess.run(command, env=env, check=True, text=True, capture_output=True)


def verify_video(in_file, ffmpeg, ffprobe):
    metadata = json.loads(run(
        ffprobe, "-v", "error", "-show_entries",
        "stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,pix_fmt:format=duration",
        "-of", "json", str(in_file),
    ).stdout)
    streams = metadata["streams"]
    expected = {"codec_name": "h264", "codec_type": "video", "width": WIDTH, "height": HEIGHT,
                "avg_frame_rate": f"{FPS}/1", "nb_frames": str(FRAMES), "pix_fmt": "yuv420p"}
    if streams != [expected] or float(metadata["format"]["duration"]) != FRAMES / FPS:
        raise ValueError(f"Unexpected encoded metadata: {metadata}")

    # FrameMD5 requires FFmpeg to decode every frame. -xerror makes errors fatal.
    checksums = run(ffmpeg, "-nostdin", "-v", "error", "-xerror", "-threads", "1",
                    "-i", str(in_file), "-threads", "1", "-f", "framemd5", "-").stdout
    hashes = [line.rsplit(",", 1)[-1].strip()
              for line in checksums.splitlines() if line and not line.startswith("#")]
    if len(hashes) != FRAMES or len(set(hashes)) != FRAMES:
        raise ValueError("Decoded frames are missing or visually identical")
    return {"stream": streams[0], "duration_seconds": FRAMES / FPS,
            "full_decode": "PASS", "distinct_decoded_frames": len(set(hashes)),
            "decoded_frame_md5": hashes}


def preflight(output):
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Output directory already exists: {output}")
    programs = {}
    for name in ("blender", "ffmpeg", "ffprobe"):
        path = shutil.which(name)
        if path is None:
            raise OSError(f"{name} is missing from PATH")
        programs[name] = path

    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="automind-preflight-") as workdir:
        temporary = Path(workdir)
        frames = temporary / "frames"
        frames.mkdir()
        environment = dict(os.environ, XDG_CACHE_HOME=str(temporary / "cache"),
                           MESA_SHADER_CACHE_DISABLE="true", LP_NUM_THREADS="1")
        run(programs["blender"], "-b", "-t", "1", "--python-exit-code", "1",
            "-P", str(Path(__file__).resolve()), "--", SCENE_ARGUMENT, str(frames),
            env=environment)
        source_images = sorted(frames.glob("*.png"))
        if len(source_images) != FRAMES:
            raise ValueError(f"Expected {FRAMES} source frames, found {len(source_images)}")
        video = temporary / VIDEO
        run(programs["ffmpeg"], "-nostdin", "-v", "error", "-xerror", "-n",
            "-threads", "1", "-filter_threads", "1", "-framerate", str(FPS),
            "-start_number", "1", "-i", str(frames / "%04d.png"), "-an",
            "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video))
        evidence = verify_video(video, programs["ffmpeg"], programs["ffprobe"])
        manifest = {
            "status": "REVIEW", "technical_qa": "PASS", "publication_authorized": False,
            "source": "Original Blender geometry, keyed doors and camera. No external media.",
            "engine": "BLENDER_WORKBENCH", "render_threads": 1,
            "video": VIDEO, "size_bytes": video.stat().st_size,
            "sha256": hashlib.sha256(video.read_bytes()).hexdigest(),
            "renderer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "elapsed_seconds": round(time.monotonic() - started, 3), **evidence,
        }
        output.mkdir(parents=True, exist_ok=False)
        with (output / VIDEO).open("xb") as destination, video.open("rb") as source:
            shutil.copyfileobj(source, destination)
        with (output / "preflight.json").open("x", encoding="utf-8") as file:
            json.dump(manifest, file, indent=2)
            file.write("\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="a new output directory")
    args = parser.parse_args()
    try:
        manifest = preflight(args.out)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"Technical preflight failed: {error}\n{error.stdout}{error.stderr}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Technical preflight failed: {error}\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1:][:1] == [SCENE_ARGUMENT]:
        render_scene(Path(sys.argv[-1]))
    else:
        main()
