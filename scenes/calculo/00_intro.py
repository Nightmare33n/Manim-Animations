"""Cálculo Diferencial — portada y contenido del tutorial."""

from manim import *

from animkit import BaseScene, utils
from animkit import components as C
from animkit import theme as T


def _f(x):
    return 0.9 * np.sin(0.8 * x) + 0.15 * np.sin(2.1 * x)


def _df(x, e=1e-4):
    return (_f(x + e) - _f(x - e)) / (2 * e)


class Intro(BaseScene):
    def construct(self):
        # Curva de fondo con una tangente que se desliza: la idea central del curso.
        curve = FunctionGraph(_f, x_range=[-7.5, 7.5], color=T.PRIMARY, stroke_opacity=0.35)
        curve.shift(DOWN * 1.6)
        t = ValueTracker(-6)

        def tangent():
            x0 = t.get_value()
            p = np.array([x0, _f(x0) - 1.6, 0])
            d = np.array([1, _df(x0), 0])
            d /= np.linalg.norm(d)
            return Line(p - 1.4 * d, p + 1.4 * d, color=T.SECONDARY, stroke_width=3)

        tan = always_redraw(tangent)
        dot = always_redraw(
            lambda: Dot([t.get_value(), _f(t.get_value()) - 1.6, 0], color=T.SECONDARY)
        )

        heading = C.title_card(
            "Cálculo Diferencial", "Límites · Derivadas · L'Hôpital · Optimización"
        ).shift(UP * 1.2)

        self.play(Create(curve), run_time=T.SLOW)
        self.add(tan, dot)
        self.play(
            Write(heading[0]),
            FadeIn(heading[1], shift=UP * 0.2),
            t.animate.set_value(6),
            run_time=5,
            rate_func=linear,
        )
        self.wait(0.5)
        self.clear_all()

        self.set_header("Contenido")
        agenda = C.steps(
            [
                "Límites: idea intuitiva y límites laterales",
                "Formas indeterminadas",
                "La derivada: de la secante a la tangente",
                "Reglas de derivación",
                "Regla de L'Hôpital",
                "Análisis de funciones: crecimiento y concavidad",
                "Optimización: procedimiento y ejemplos",
            ],
            size=28,
            buff=0.26,
        )
        C.place(agenda)
        self.play(utils.stagger_in(agenda, shift=RIGHT * 0.2))
        self.narrate(
            "Cada idea va de la intuición gráfica al procedimiento algebraico paso a paso."
        )
        self.clear_all()
