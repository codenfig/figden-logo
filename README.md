# FIGDEN logo animation

Two silent, ready-to-edit 1920 × 1080 H.264 videos at 30 fps. Both use the selected red-and-blue matte enamel logo and have fades to black for cutting into a video.

| Export | Duration | Motion |
| --- | --- | --- |
| [FIGDEN-intro.mp4](video/FIGDEN-intro.mp4) | 4 seconds | Red FIG and blue DEN enter from opposite sides, lock together on a flash, then hold under a light sweep. |
| [FIGDEN-outro.mp4](video/FIGDEN-outro.mp4) | 5 seconds | The full logo holds, then breaks into two halves that sweep off opposite edges. |

## Edit or render

Open `FIGDEN.blend` in Blender 4.3 and keep the `assets` folder beside it. Use the scene selector to choose **Intro** or **Outro** and open the Video Sequencer to edit the strips and keyframes. Timeline markers identify the main beats. The exports are silent so you can use your own music underneath.

To rebuild the project and render both videos from the included assets, run this from the repository root:

```sh
blender -b -t 6 --python build.py -- --render
```

To regenerate the plates from a source logo, run `python make-assets.py /path/to/logo.png` with Pillow and NumPy installed, followed by `python split-logo.py` to refresh the red and blue layers.
