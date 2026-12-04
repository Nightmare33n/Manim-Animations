"""Ejemplo básico: título, formas y tarjetas con el tema del repo."""

from manim import *

from animkit import BaseScene, components, theme, utils


class Hello(BaseScene):
    def construct(self):
        intro = components.title_card("Hola, Manim", "entorno aislado listo")
        self.play(FadeIn(intro, shift=UP * 0.3), run_time=theme.NORMAL)
        self.pause()
        self.play(FadeOut(intro))

        shapes = VGroup(
            Circle(color=theme.PRIMARY, fill_opacity=0.5),
            Square(color=theme.SECONDARY, fill_opacity=0.5),
            Triangle(color=theme.ACCENT, fill_opacity=0.5),
        ).arrange(RIGHT, buff=1)
        self.play(utils.stagger_in(shapes, shift=UP * 0.3))
        self.play(shapes.animate.scale(0.6).to_edge(UP, buff=1.2))

        cards = (
            VGroup(
                components.card(components.body("Escenas"), theme.PRIMARY),
                components.card(components.body("animkit"), theme.SECONDARY),
                components.card(components.body("assets"), theme.ACCENT),
            )
            .arrange(RIGHT, buff=0.5)
            .shift(DOWN)
        )
        self.play(utils.stagger_in(cards))
        self.pause(1)
        self.clear_all()
