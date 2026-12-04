"""Ejemplo con LaTeX (MathTex) y gráficas. Requiere LaTeX (MiKTeX) en el sistema."""

from manim import *

from animkit import BaseScene, components, theme


class Pythagoras(BaseScene):
    def construct(self):
        self.add(components.header("Teorema de Pitágoras"))

        eq = MathTex("a^2", "+", "b^2", "=", "c^2", font_size=72)
        eq[0].set_color(theme.PRIMARY)
        eq[2].set_color(theme.SECONDARY)
        eq[4].set_color(theme.ACCENT)
        self.play(Write(eq))
        self.pause()

        solved = MathTex("c", "=", r"\sqrt{a^2 + b^2}", font_size=72)
        solved[0].set_color(theme.ACCENT)
        self.play(TransformMatchingTex(eq, solved))
        self.pause(1)
        self.clear_all()


class SineWave(BaseScene):
    def construct(self):
        axes = Axes(
            x_range=[-PI, PI, PI / 2],
            y_range=[-1.5, 1.5, 0.5],
            x_length=10,
            y_length=4,
            axis_config={"color": theme.MUTED},
        )
        graph = axes.plot(np.sin, color=theme.PRIMARY)
        label = axes.get_graph_label(graph, r"\sin(x)", x_val=PI / 2, direction=UP)

        self.play(Create(axes), run_time=theme.NORMAL)
        self.play(Create(graph), FadeIn(label), run_time=theme.SLOW)

        dot = Dot(color=theme.ACCENT).move_to(axes.i2gp(-PI, graph))
        tracker = ValueTracker(-PI)
        dot.add_updater(lambda d: d.move_to(axes.i2gp(tracker.get_value(), graph)))
        self.add(dot)
        self.play(tracker.animate.set_value(PI), run_time=3, rate_func=linear)
        self.pause()
