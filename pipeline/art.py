"""Load the character layers and stack them into frames."""
import io
import tomllib
from functools import cache
from pathlib import Path

import resvg_py
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHARACTER = ROOT / "character"

MOUTHS = ("A", "B", "C", "D", "E", "F", "G", "H", "X")
EYES = ("open", "closed")
# Each expression is a brow shape, and whether the eyelids are half closed.
EXPRESSIONS = {"neutral": False, "sceptical": True, "surprised": False}


def load_config():
    with open(ROOT / "config.toml", "rb") as f:
        return tomllib.load(f)


@cache
def layer(name):
    """Rasterize one SVG layer, once."""
    png = resvg_py.svg_to_bytes(svg_path=str(CHARACTER / f"{name}.svg"))
    return Image.open(io.BytesIO(bytes(png))).convert("RGBA")


def compose(background, mouth="X", eyes="open", expression="neutral", magnifier=True):
    """Return one RGBA frame at the size of the artwork."""
    shape = "wide" if expression == "surprised" and eyes == "open" else eyes
    names = ["base", f"brows_{expression}", f"eyes_{shape}"]
    if EXPRESSIONS[expression] and eyes == "open":
        names.append("eyelids")
    names.append(f"mouth_{mouth}")
    if magnifier:
        names.append("magnifier")
    frame = Image.new("RGBA", layer("base").size, background)
    for name in names:
        frame.alpha_composite(layer(name))
    return frame
