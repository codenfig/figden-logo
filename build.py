"""Build the FIGDEN Blender project and optionally render both sequences."""
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parent
FPS = 30
WIDTH, HEIGHT = 1920, 1080


def image_strip(editor, name, filename, channel, frames, blend="ALPHA_OVER"):
    strip = editor.sequences.new_image(
        name, str(ROOT / "assets" / filename), channel, 1
    )
    strip.frame_final_duration = frames
    strip.blend_type = blend
    return strip


def animate(target, prop, keys):
    for frame, value in keys:
        setattr(target, prop, value)
        target.keyframe_insert(data_path=prop, frame=frame)


def scale(strip, keys):
    for axis in ("scale_x", "scale_y"):
        animate(strip.transform, axis, keys)


def build(name, opening):
    scene = bpy.data.scenes.new(name)
    frames = 120 if opening else 150
    scene.frame_end = frames
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = f"//video/FIGDEN-{name.lower()}.mp4"
    scene.view_settings.view_transform = "Standard"
    editor = scene.sequence_editor_create()

    # The full-bleed background stays behind the moving foreground layers.
    background = image_strip(editor, "Red / blue stage", "stage.jpg", 1, frames)
    scale(background, [(1, 1.08), (frames, 1.22 if opening else 1.12)])
    animate(background.transform, "offset_x", [(1, -24), (frames, 42)])

    sparks = image_strip(editor, "Drifting sparks", "sparks.png", 2, frames, "ADD")
    animate(sparks.transform, "offset_x", [(1, -65), (frames, 60)])
    animate(sparks.transform, "offset_y", [(1, -34), (frames, 45)])
    animate(sparks, "blend_alpha", [(1, 0.28), (42, 0.72), (frames, 0.3)])

    red = image_strip(editor, "FIG / red enamel", "logo-red.png", 3, frames)
    blue = image_strip(editor, "DEN / blue enamel", "logo-blue.png", 4, frames)
    light = image_strip(editor, "Passing light", "light.png", 5, frames, "ADD")
    pulse = image_strip(editor, "Impact flash", "light.png", 6, frames, "ADD")
    blackout = image_strip(editor, "Transition to black", "black.png", 7, frames)
    pulse.transform.scale_x = 1.65

    for half, side in ((red, -1), (blue, 1)):
        if opening:
            horizontal = [(1, 940), (12, 545), (25, 130), (34, 0), (120, 0)]
            vertical = [(1, -185), (12, -116), (29, -22), (34, 0), (120, 0)]
            angle = [(1, .27), (16, .19), (34, 0), (120, 0)]
            zoom = [(1, 1.21), (25, 1.12), (34, 1.04), (48, 1.0), (120, 1.065)]
        else:
            horizontal = [(1, 0), (103, 0), (112, -13), (119, 48), (132, 410), (149, 1060)]
            vertical = [(1, 0), (112, 0), (125, -68), (149, -229)]
            angle = [(1, 0), (112, 0), (126, .17), (149, .31)]
            zoom = [(1, 1.13), (25, 1.0), (103, 1.03), (112, 1.085), (149, 1.22)]
        animate(half.transform, "offset_x", [(frame, value * side) for frame, value in horizontal])
        animate(half.transform, "offset_y", [(frame, value * side) for frame, value in vertical])
        animate(half.transform, "rotation", [(frame, -value * side) for frame, value in angle])
        scale(half, zoom)

    if opening:
        animate(light.transform, "offset_x", [(35, -930), (68, 930)])
        animate(light, "blend_alpha", [(35, 0), (50, .65), (68, 0)])
        animate(pulse, "blend_alpha", [(1, 0), (31, 0), (34, .95), (43, 0)])
        fade = [(1, 1), (12, 0), (103, 0), (120, 1)]
        markers = [(1, "Split reveal"), (34, "Logo lock"), (48, "Hero hold"), (103, "Cut to black")]
    else:
        animate(light.transform, "offset_x", [(24, -930), (58, 930)])
        animate(light, "blend_alpha", [(24, 0), (41, .52), (58, 0)])
        animate(pulse, "blend_alpha", [(1, 0), (109, 0), (116, .9), (126, 0)])
        fade = [(1, 1), (16, 0), (129, 0), (150, 1)]
        markers = [(1, "Settle in"), (25, "Hero hold"), (112, "Split exit"), (129, "Fade out")]

    animate(blackout, "blend_alpha", fade)
    for frame, label in markers:
        scene.timeline_markers.new(label, frame=frame)
    scene.frame_set(48)
    return scene


original = bpy.context.scene
intro = build("Intro", True)
outro = build("Outro", False)
bpy.context.window.scene = intro
bpy.data.scenes.remove(original)
workspace = bpy.context.window.workspace
workspace.name = "FIGDEN Edit"
main_area = max(bpy.context.screen.areas, key=lambda area: area.width * area.height)
main_area.type = "SEQUENCE_EDITOR"
main_area.spaces.active.view_type = "SEQUENCER_PREVIEW"
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "FIGDEN.blend"), relative_remap=True)

if "--render" in sys.argv:
    for scene in (intro, outro):
        bpy.context.window.scene = scene
        bpy.ops.render.render(animation=True)
