"""Smoke test: cada escena en scenes/ se construye sin errores (dry run, sin escribir video)."""

import importlib.util
import inspect
from pathlib import Path

import pytest
from manim import Scene, tempconfig

from animkit.paths import ROOT, SCENES


def _scene_classes():
    for path in sorted(SCENES.rglob("*.py")):
        if path.name.startswith("_"):
            continue
        rel = path.relative_to(SCENES).with_suffix("")
        mod_name = "scenes_test." + ".".join(rel.parts)
        spec = importlib.util.spec_from_file_location(mod_name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if issubclass(obj, Scene) and obj.__module__ == mod_name:
                yield pytest.param(obj, id=f"{rel.as_posix()}::{name}")


@pytest.mark.parametrize("scene_cls", list(_scene_classes()))
def test_scene_builds(scene_cls, tmp_path: Path):
    cfg = {
        "dry_run": True,
        "quality": "low_quality",
        "media_dir": str(tmp_path),
        "disable_caching": True,
        "progress_bar": "none",
        "verbosity": "ERROR",
    }
    with tempconfig(cfg):
        scene_cls().render()


def test_root_is_repo():
    assert (ROOT / "manim.cfg").exists()
