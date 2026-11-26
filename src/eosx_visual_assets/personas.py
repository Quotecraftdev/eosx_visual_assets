# ==============================================================
# File: personas.py
# Version: v1.0.0 | Date: 2026-11-26
# Change: Initial. Anna's portrait held once, for every app (Chris,
#         26-11-2026: "add one copy to the brand guide for
#         consistwency"; WO_ANNA_IN_APP).
#
# PURPOSE
# --------------------------------------------------------------
# The group's digital presenters, as pictures an app can show. The
# registry (tokens/brand_tokens.json, "personas") names each one,
# her label and her files; this module makes the web sizes from the
# approved master and finds them inside the installed package.
#
# LOCATION
# --------------------------------------------------------------
# src/eosx_visual_assets/personas.py
#
# INPUTS
# --------------------------------------------------------------
# The master still under assets/personas/<slug>/ (the approved
# picture, copied in once and never edited).
#
# OUTPUTS
# --------------------------------------------------------------
# build_portraits() writes, beside the master:
#   <slug>_portrait.jpg - 480 x 720, a 2:3 head-and-shoulders crop,
#                         for the framed picture (Home, the wiki);
#   <slug>_face.jpg     - 192 x 192, a square head-and-shoulders
#                         crop, for the small frame beside the
#                         Ask box on every page.
# portrait_file(slug, kind) -> a Traversable inside the package.
#
# KEY LOGIC
# --------------------------------------------------------------
# 1. Both crops are centred across the width and start near the
#    top, so the head and the shoulders stay in; then resized with
#    Lanczos and saved as JPEG at quality 88 (a photograph).
# 2. Generated only: python -m eosx_visual_assets.build runs it;
#    a hand-made size would be a second copy that drifts.
#
# DEPENDENCIES
# --------------------------------------------------------------
# Pillow (already a dependency), importlib.resources, tokens.
#
# GOTCHAS
# --------------------------------------------------------------
# - The master is 1122 x 1402. A new master of another shape still
#   works: the crops are worked out from its size.
# - These are pictures of a synthetic presenter; she is always
#   shown with her label ("Digital guide"), as her videos are.
#
# VERSION HISTORY
# --------------------------------------------------------------
# v1.0.0 (2026-11-26) - Initial.
# ==============================================================
from __future__ import annotations

from importlib.resources import files
from importlib.resources.abc import Traversable
from pathlib import Path

from eosx_visual_assets.tokens import TOKENS

PERSONAS: dict = {k: v for k, v in TOKENS.get("personas", {}).items() if isinstance(v, dict)}

PORTRAIT_SIZE = (480, 720)   # 2:3
FACE_SIZE = (192, 192)       # square
QUALITY = 88


# --------------------------------------------------------------
# SECTION 1 - WHERE THE FILES ARE
# --------------------------------------------------------------

def portrait_file(slug: str, kind: str = "portrait") -> Traversable:
    """
    One of a persona's pictures inside the installed package.

    Input:  slug - "anna"; kind - "master", "portrait" or "face"
    Output: a Traversable (use importlib.resources.as_file for a path)
    """
    rel = PERSONAS[slug][kind]
    return files("eosx_visual_assets").joinpath(rel)


# --------------------------------------------------------------
# SECTION 2 - MAKING THE WEB SIZES
# --------------------------------------------------------------

def _crop(width: int, height: int, aspect: float, top: float) -> tuple[int, int, int, int]:
    """
    The largest box of this aspect (width / height) inside the picture,
    centred across, starting `top` of the way down the spare height.

    Input:  the picture's size; aspect; top - 0 (top) to 1 (bottom)
    Output: (left, upper, right, lower) for Image.crop
    """
    if width / height > aspect:
        h = height
        w = round(h * aspect)
    else:
        w = width
        h = round(w / aspect)
    left = (width - w) // 2
    upper = round((height - h) * top)
    return left, upper, left + w, upper + h


def build_portraits(package_dir: Path | None = None) -> list[Path]:
    """
    Write each persona's web sizes beside its master.

    Input:  package_dir - the package folder (default: this module's)
    Output: the files written
    """
    from PIL import Image  # Pillow: a declared dependency

    root = package_dir or Path(__file__).resolve().parent
    written: list[Path] = []
    for slug, p in PERSONAS.items():
        master = root / p["master"]
        with Image.open(master) as im:
            im = im.convert("RGB")
            w, h = im.size
            for kind, size, aspect, top in (("portrait", PORTRAIT_SIZE, 2 / 3, 0.0),
                                            ("face", FACE_SIZE, 1.0, 0.0)):
                if kind == "face":
                    # Head and shoulders: a square a little narrower than the picture.
                    side = round(min(w, h) * 0.9)
                    left = (w - side) // 2
                    box = (left, round(h * 0.03), left + side, round(h * 0.03) + side)
                else:
                    box = _crop(w, h, aspect, top)
                out = root / p[kind]
                im.crop(box).resize(size, Image.LANCZOS).save(out, "JPEG", quality=QUALITY, optimize=True)
                written.append(out)
    return written


def main() -> None:
    for f in build_portraits():
        print(f"  {f.name}")


if __name__ == "__main__":
    main()
