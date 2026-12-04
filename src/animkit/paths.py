"""Rutas absolutas del repo, independientes del directorio de trabajo."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
SCENES = ROOT / "scenes"


def asset(*parts: str) -> str:
    """Ruta a un asset como str (Manim acepta str). Falla pronto si no existe.

    >>> asset("images", "logo.png")
    """
    path = ASSETS.joinpath(*parts)
    if not path.exists():
        raise FileNotFoundError(f"Asset no encontrado: {path}")
    return str(path)
