"""Plantilla usada por `./tasks.ps1 new <carpeta/nombre>`. __SCENE__ se sustituye."""

from manim import *

from animkit import BaseScene, components, theme


class __SCENE__(BaseScene):
    def construct(self):
        t = components.title_card("__SCENE__", "Nueva escena")
        self.play(Write(t), run_time=theme.NORMAL)
        self.pause()
        self.clear_all()
