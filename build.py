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

    logo = image_strip(editor, "Matte enamel FIGDEN", "logo.png", 3, frames)
    light = image_strip(editor, "Passing light", "light.png", 4, frames, "ADD")
    blackout = image_strip(editor, "Transition to black", "black.png", 5, frames)

    if opening:
        scale(logo, [(1, 0.78), (32, 1.045), (48, 1), (108, 1.045), (120, 1.08)])
        animate(logo.transform, "offset_y", [(1, -98), (32, 10), (48, 0), (108, 7)])
        animate(logo, "blend_alpha", [(1, 0), (12, 0.2), (30, 1), (120, 1)])
        animate(light.transform, "offset_x", [(21, -930), (52, 930)])
        animate(light, "blend_alpha", [(21, 0), (34, 0.62), (52, 0)])
        fade = [(1, 1), (17, 0), (100, 0), (120, 1)]
        markers = [(1, "Reveal"), (48, "Hero hold"), (100, "Cut to black")]
    else:
        scale(logo, [(1, 1.16), (37, 1.0), (105, 1.035), (135, 0.78), (150, 0.72)])
        animate(logo.transform, "offset_y", [(1, 47), (37, 0), (105, 0), (150, -46)])
        animate(logo, "blend_alpha", [(1, 0.5), (20, 1), (111, 1), (147, 0)])
        animate(light.transform, "offset_x", [(98, 940), (139, -940)])
        animate(light, "blend_alpha", [(98, 0), (116, 0.55), (139, 0)])
        fade = [(1, 1), (19, 0), (116, 0), (150, 1)]
        markers = [(1, "Settle in"), (37, "Hero hold"), (116, "Fade out")]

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
