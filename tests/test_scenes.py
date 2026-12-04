"""Smoke tests: cada escena en scenes/ se construye sin errores (dry run, sin escribir video)
y cada playlist series.txt apunta a escenas que existen."""

import importlib.util
import inspect
import sys
from pathlib import Path

import pytest
from manim import Scene, tempconfig

from animkit.paths import ROOT, SCENES
from animkit.series import read_playlist


def _load(path: Path):
    rel = path.relative_to(SCENES).with_suffix("")
    mod_name = "scenes_test." + ".".join(rel.parts)
    if mod_name in sys.modules:
        return sys.modules[mod_name]
    # Igual que manim: la carpeta de la escena entra en sys.path.
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(mod_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)
    return module


def _scene_files():
    return [p for p in sorted(SCENES.rglob("*.py")) if not p.name.startswith("_")]


def _scene_params():
    for path in _scene_files():
        module = _load(path)
        rel = path.relative_to(SCENES).as_posix()
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if issubclass(obj, Scene) and obj.__module__ == module.__name__:
                yield pytest.param(obj, id=f"{rel}::{name}")


@pytest.fixture(scope="session")
def media_dir(tmp_path_factory):
    return tmp_path_factory.mktemp("media")


@pytest.mark.parametrize("scene_cls", list(_scene_params()))
def test_scene_builds(scene_cls, media_dir: Path):
    cfg = {
        "dry_run": True,
        "quality": "low_quality",
        "media_dir": str(media_dir),
        "tex_dir": str(ROOT / "media" / "Tex"),  # reutiliza la caché de LaTeX del repo
        "disable_caching": True,
        "progress_bar": "none",
        "verbosity": "ERROR",
    }
    with tempconfig(cfg):
        scene_cls().render()


@pytest.mark.parametrize(
    "playlist", sorted(SCENES.rglob("series.txt")), ids=lambda p: p.parent.name
)
def test_series_playlist(playlist: Path):
    entries = read_playlist(playlist.parent)
    assert entries, "playlist vacía"
    for file, scene in entries:
        module = _load(file)
        assert hasattr(module, scene), f"{file.name} no define {scene}"


def test_root_is_repo():
    assert (ROOT / "manim.cfg").exists()
