"""Separate the original red and blue artwork while preserving its alpha."""
from pathlib import Path

import numpy as np
from PIL import Image

assets = Path(__file__).resolve().parent / "assets"
with Image.open(assets / "logo.png") as source:
    pixels = np.array(source.convert("RGBA"))
red = pixels[..., 0] >= pixels[..., 2]
for name, selection in (("red", red), ("blue", ~red)):
    layer = np.where(selection[..., None], pixels, 0)
    Image.fromarray(layer).save(assets / f"logo-{name}.png", optimize=True)
