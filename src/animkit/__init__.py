"""animkit: piezas reutilizables para las escenas del repo.

Uso típico en una escena:

    from manim import *
    from animkit import BaseScene, theme, components
"""

from animkit import components, theme, utils
from animkit.base import BaseScene
from animkit.paths import ASSETS, ROOT, asset

__all__ = ["ASSETS", "ROOT", "BaseScene", "asset", "components", "theme", "utils"]
