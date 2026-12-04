from manim import *

from animkit import BaseScene, components, theme


class Opening(BaseScene):
    def construct(self):
        t = components.title_card("Opening", "Nueva escena")
        self.play(Write(t), run_time=theme.NORMAL)
        self.pause()
        self.clear_all()
