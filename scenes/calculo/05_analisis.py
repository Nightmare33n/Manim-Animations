"""Capítulo 5 — Análisis de funciones: crecimiento, puntos críticos y concavidad."""

from manim import *

from animkit import BaseScene
from animkit import components as C
from animkit import theme as T

RIGHT_PANEL = RIGHT * 3.5


def f(x):
    return x**3 - 3 * x


def df(x):
    return 3 * x**2 - 3


def slope_color(m: float):
    if m > 0.05:
        return T.SUCCESS
    if m < -0.05:
        return T.ACCENT
    return T.SECONDARY


def _axes():
    return C.plane([-2.5, 2.5, 1], [-3, 3, 1], 6.8, 5.0).to_edge(LEFT, buff=0.6).shift(DOWN * 0.3)


class CrecimientoYCriticos(BaseScene):
    def construct(self):
        self.chapter(5, "Análisis de funciones", "Lo que la derivada dice de la gráfica")
        self.set_header("Crecimiento y puntos críticos")

        axes = _axes()
        graph = axes.plot(f, x_range=[-2.1, 2.1], color=T.PRIMARY)
        formulas = VGroup(
            C.math(r"f(x) = x^3 - 3x", size=42, color=T.PRIMARY),
            C.math(r"f'(x) = 3x^2 - 3", size=42),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        formulas.move_to(RIGHT_PANEL + UP * 2.0)

        self.play(Create(axes), Write(formulas[0]))
        self.play(Create(graph), run_time=T.SLOW)
        self.play(Write(formulas[1]))

        x = ValueTracker(-2.0)

        def tangent():
            x0 = x.get_value()
            p = axes.c2p(x0, f(x0))
            d = axes.c2p(x0 + 1, f(x0) + df(x0)) - axes.c2p(x0, f(x0))
            d = d / np.linalg.norm(d)
            return Line(p - 1.3 * d, p + 1.3 * d, color=slope_color(df(x0)), stroke_width=4)

        tan = always_redraw(tangent)
        dot = always_redraw(lambda: Dot(axes.c2p(x.get_value(), f(x.get_value())), color=T.FG))
        reading = (
            C.readout("f'(x) =", lambda: df(x.get_value()), decimals=2, color_fn=slope_color)
            .next_to(formulas, DOWN, buff=0.5)
            .align_to(formulas, LEFT)
        )
        legend = VGroup(
            C.text("f' > 0  →  f crece", 24, T.SUCCESS),
            C.text("f' < 0  →  f decrece", 24, T.ACCENT),
            C.text("f' = 0  →  tangente horizontal", 24, T.SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        legend.next_to(reading, DOWN, buff=0.5).align_to(formulas, LEFT)

        self.add(tan, dot)
        self.play(FadeIn(reading), FadeIn(legend))
        self.narrate(
            "La derivada es la pendiente de la tangente: su signo indica si f sube o baja.",
            wait=0.5,
        )
        self.play(x.animate.set_value(2.0), run_time=9, rate_func=linear)
        self.dismiss(tan, dot, reading)

        self.narrate("Los puntos críticos son donde f'(x) = 0 (o no existe).")
        solve = C.math(r"3x^2 - 3 = 0 \;\Rightarrow\; x = \pm 1", size=40)
        solve.next_to(formulas, DOWN, buff=0.5).align_to(formulas, LEFT)
        self.play(FadeOut(legend), Write(solve))

        pmax = Dot(axes.c2p(-1, 2), color=T.SECONDARY, radius=0.1)
        pmin = Dot(axes.c2p(1, -2), color=T.SECONDARY, radius=0.1)
        lmax = C.text("máx. local (−1, 2)", 24, T.SECONDARY).next_to(pmax, UP, buff=0.2)
        lmin = C.text("mín. local (1, −2)", 24, T.SECONDARY).next_to(pmin, DOWN, buff=0.2)
        self.play(FadeIn(pmax, scale=0.5), FadeIn(pmin, scale=0.5), Write(lmax), Write(lmin))

        # Tabla de signos de f'
        line = NumberLine(x_range=[-3, 3, 1], length=4.4, color=T.MUTED, include_ticks=False)
        line.next_to(solve, DOWN, buff=1.1).align_to(formulas, LEFT)
        ticks = VGroup(
            *(Line(UP * 0.12, DOWN * 0.12, color=T.FG).move_to(line.n2p(v)) for v in (-1, 1))
        )
        tick_labels = VGroup(
            C.math("-1", size=30).next_to(line.n2p(-1), DOWN, buff=0.2),
            C.math("1", size=30).next_to(line.n2p(1), DOWN, buff=0.2),
        )
        signs = VGroup(
            C.text("+  ↗", 28, T.SUCCESS).next_to(line.n2p(-2), UP, buff=0.2),
            C.text("−  ↘", 28, T.ACCENT).next_to(line.n2p(0), UP, buff=0.2),
            C.text("+  ↗", 28, T.SUCCESS).next_to(line.n2p(2), UP, buff=0.2),
        )
        f_label = C.math("f'", size=32).next_to(line, LEFT, buff=0.3)
        self.play(Create(line), FadeIn(ticks), FadeIn(tick_labels), FadeIn(f_label))
        self.play(LaggedStart(*(FadeIn(s, shift=UP * 0.15) for s in signs), lag_ratio=0.3))
        self.narrate(
            "Criterio de la 1.ª derivada: si f' pasa de + a −, máximo local; de − a +, mínimo."
        )
        self.clear_all()


class Concavidad(BaseScene):
    def construct(self):
        self.set_header("Concavidad y segunda derivada")

        axes = _axes()
        down = axes.plot(f, x_range=[-2.1, 0], color=T.SECONDARY)
        up = axes.plot(f, x_range=[0, 2.1], color=T.PRIMARY)
        formulas = VGroup(
            C.math(r"f(x) = x^3 - 3x", size=40),
            C.math(r"f'(x) = 3x^2 - 3", size=40),
            C.math(r"f''(x) = 6x", size=40, color=T.WARNING),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        formulas.move_to(RIGHT_PANEL + UP * 1.9)

        self.play(Create(axes), Write(formulas[:2]))
        self.play(Create(down), Create(up), run_time=T.SLOW)
        self.play(Write(formulas[2]))
        self.narrate("La segunda derivada mide cómo cambia la pendiente: la curvatura.")

        concavity = VGroup(
            C.text("f'' < 0: cóncava hacia abajo ∩", 24, T.SECONDARY),
            C.text("f'' > 0: cóncava hacia arriba ∪", 24, T.PRIMARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        concavity.next_to(formulas, DOWN, buff=0.4).align_to(formulas, LEFT)
        for row in concavity:
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=T.FAST)
            self.pause(0.8)

        infl = Dot(axes.c2p(0, 0), color=T.WARNING, radius=0.1)
        infl_label = C.text("punto de inflexión", 22, T.WARNING).next_to(infl, UR, buff=0.15)
        self.play(FadeIn(infl, scale=0.5), Write(infl_label))
        self.narrate("Donde f'' cambia de signo (aquí en x = 0) la concavidad se invierte.")

        test = VGroup(
            VGroup(C.math(r"f''(-1) = -6 < 0", size=34), C.text("⇒ máximo", 24, T.SECONDARY)),
            VGroup(C.math(r"f''(1) = 6 > 0", size=34), C.text("⇒ mínimo", 24, T.PRIMARY)),
        )
        for row in test:
            row.arrange(RIGHT, buff=0.3)
        test.arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        test.next_to(concavity, DOWN, buff=0.85).align_to(formulas, LEFT)

        title = C.text("Criterio de la 2.ª derivada", 26, T.MUTED).next_to(test, UP, buff=0.25)
        title.align_to(test, LEFT)
        self.play(FadeIn(title))
        for row in test:
            self.play(Write(row))
            self.pause(0.8)
        self.narrate(
            "En un punto crítico: f'' < 0 → máximo (∩); f'' > 0 → mínimo (∪); f'' = 0 → no concluye.",
            say="En un punto crítico: si efe segunda es negativa, hay un máximo; si es positiva, un mínimo; y si es cero, el criterio no concluye.",
        )
        self.clear_all()
