# ==============================================================
# File: test_personas.py
# Version: v1.0.0 | Date: 2026-11-26
# Change: Initial (0.7.0, Anna's portrait held once for every app).
# Purpose: Pin the registry's persona entry and the web sizes made
#          from the master. The installed-package proof is in
#          test_installed_package.py.
# ==============================================================
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image

from eosx_visual_assets.personas import FACE_SIZE, PERSONAS, PORTRAIT_SIZE, build_portraits, portrait_file

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "eosx_visual_assets"


def test_anna_is_in_the_registry_with_her_label() -> None:
    anna = PERSONAS["anna"]
    assert anna["name"] == "Anna"
    assert anna["label"] == "Digital guide"
    for kind in ("master", "portrait", "face"):
        assert anna[kind].startswith("assets/personas/anna/")


def test_the_shipped_pictures_are_there_at_their_sizes() -> None:
    with Image.open(portrait_file("anna", "portrait")) as im:
        assert im.size == PORTRAIT_SIZE and im.format == "JPEG"
    with Image.open(portrait_file("anna", "face")) as im:
        assert im.size == FACE_SIZE and im.format == "JPEG"
    with Image.open(portrait_file("anna", "master")) as im:
        assert im.size[0] >= PORTRAIT_SIZE[0] and im.size[1] >= PORTRAIT_SIZE[1]


def test_build_portraits_makes_both_sizes_from_the_master(tmp_path: Path) -> None:
    """Run on a copy, so the shipped files are not touched."""
    anna = PERSONAS["anna"]
    copy = tmp_path / anna["master"]
    copy.parent.mkdir(parents=True)
    shutil.copy(PACKAGE / anna["master"], copy)
    written = build_portraits(tmp_path)
    assert sorted(p.name for p in written) == ["anna_face.jpg", "anna_portrait.jpg"]
    with Image.open(tmp_path / anna["portrait"]) as im:
        assert im.size == PORTRAIT_SIZE
    with Image.open(tmp_path / anna["face"]) as im:
        assert im.size == FACE_SIZE


def test_the_shipped_sizes_are_the_build_output(tmp_path: Path) -> None:
    """A web size edited by hand would differ from what the build makes from the master."""
    anna = PERSONAS["anna"]
    copy = tmp_path / anna["master"]
    copy.parent.mkdir(parents=True)
    shutil.copy(PACKAGE / anna["master"], copy)
    build_portraits(tmp_path)
    for kind in ("portrait", "face"):
        assert (tmp_path / anna[kind]).read_bytes() == (PACKAGE / anna[kind]).read_bytes(), kind
