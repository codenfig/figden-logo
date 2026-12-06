"""Prepare production plates from the selected FIGDEN artwork."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

parser = argparse.ArgumentParser()
parser.add_argument("artwork", type=Path)
args = parser.parse_args()
out = Path(__file__).resolve().parent / "assets"
out.mkdir(exist_ok=True)
width, height = 1920, 1080

# Remove the near-black background while retaining the colored bevels.
rgb = np.asarray(Image.open(args.artwork).convert("RGB"))
maximum = rgb.max(axis=2).astype(float)
minimum = rgb.min(axis=2).astype(float)
alpha = np.clip((maximum - minimum - 3) * 255 / 24, 0, 255).astype("uint8")
alpha[maximum < 11] = 0
logo = Image.fromarray(np.dstack((rgb, alpha)))
logo = logo.crop(logo.getbbox())
logo.thumbnail((1050, 730), Image.Resampling.LANCZOS)
plate = Image.new("RGBA", (width, height))
plate.paste(logo, ((width - logo.width) // 2, (height - logo.height) // 2))
plate.save(out / "logo.png", optimize=True)

y, x = np.mgrid[-1:1:complex(height), -1:1:complex(width)]
left = np.exp(-((x + .69 + .30 * y) / .28) ** 2 - ((y + .18) / .67) ** 2)
right = np.exp(-((x - .70 + .25 * y) / .27) ** 2 - ((y - .18) / .69) ** 2)
horizon = np.exp(-(y / .45) ** 2 - (x / 1.1) ** 2)
stage = np.stack((2 + 39 * left + 2 * right + 3 * horizon,
                  2 + 4 * left + 12 * right + 3 * horizon,
                  4 + 13 * left + 50 * right + 6 * horizon), axis=2)
back = Image.fromarray(stage.astype("uint8"))
rays = Image.new("RGBA", back.size)
draw = ImageDraw.Draw(rays)
for i in range(8):
    offset = i * 31
    draw.line((-90 + offset, 1080, 610 + offset, 0), (166, 22, 48, 70 - i * 6), 1)
    draw.line((1275 + offset, 1080, 1920 + offset, 0), (24, 113, 225, 64 - i * 6), 1)
back = Image.alpha_composite(back.convert("RGBA"), rays)
back.convert("RGB").save(out / "stage.jpg", quality=92)

rng = np.random.default_rng(41)
sparks = Image.new("RGB", back.size)
dots = ImageDraw.Draw(sparks)
for i in range(85):
    px, py = rng.integers([55, 50], [1865, 1030])
    if 470 < px < 1450 and 165 < py < 965:
        continue
    size = int(rng.integers(1, 4))
    strength = int(rng.integers(25, 125))
    tone = (strength, 8, 20) if px < 960 else (11, strength // 2, strength)
    dots.line((px, py, px + 3 * size, py - size), tone, size)
sparks.filter(ImageFilter.GaussianBlur(.45)).save(out / "sparks.png", optimize=True)

beam = np.exp(-((x + .32 * y) / .038) ** 2) * np.exp(-(y / .62) ** 2)
tone = np.stack((56 * beam, 66 * beam, 89 * beam), axis=2)
Image.fromarray(tone.astype("uint8")).save(out / "light.png", optimize=True)
Image.new("RGB", (width, height)).save(out / "black.png", optimize=True)
