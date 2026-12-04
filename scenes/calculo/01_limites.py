"""Capítulo 1 — Límites: intuición, límites laterales y formas indeterminadas."""

from manim import *

from animkit import BaseScene, utils
from animkit import components as C
from animkit import theme as T

RIGHT_PANEL = RIGHT * 3.7


class LimiteIntuicion(BaseScene):
    def construct(self):
        self.chapter(1, "Límites", "¿A qué valor se acerca f(x)?")
        self.set_header("Idea intuitiva")

        axes = C.plane([-1, 4, 1], [-1, 5, 1], 6.4, 4.8).to_edge(LEFT, buff=0.7).shift(DOWN * 0.3)
        graph = axes.plot(lambda x: x + 1, x_range=[-1, 3.9], color=T.PRIMARY)
        hole = C.open_dot(axes.c2p(1, 2))
        formula = C.math(r"f(x) = \frac{x^2 - 1}{x - 1}").move_to(RIGHT_PANEL + UP * 1.8)

        self.play(Create(axes), Write(formula))
        self.play(Create(graph), run_time=T.SLOW)
        self.play(FadeIn(hole, scale=0.5))

        undefined = C.math(r"f(1) = \frac{0}{0}", r"\;?", size=42)
        undefined[1].set_color(T.ACCENT)
        undefined.next_to(formula, DOWN, buff=0.5)
        self.play(Write(undefined))
        self.narrate("En x = 1 la fórmula da 0/0: la función no está definida ahí.")

        x = ValueTracker(0.0)
        dot = always_redraw(
            lambda: Dot(axes.c2p(x.get_value(), x.get_value() + 1), color=T.SECONDARY)
        )
        guides = always_redraw(
            lambda: VGroup(
                DashedLine(
                    axes.c2p(x.get_value(), 0),
                    axes.c2p(x.get_value(), x.get_value() + 1),
                    color=T.SECONDARY,
                    stroke_width=2,
                ),
                DashedLine(
                    axes.c2p(0, x.get_value() + 1),
                    axes.c2p(x.get_value(), x.get_value() + 1),
                    color=T.SUCCESS,
                    stroke_width=2,
                ),
            )
        )
        readouts = VGroup(
            C.readout("x =", x.get_value, color=T.SECONDARY),
            C.readout("f(x) =", lambda: x.get_value() + 1, color=T.SUCCESS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        readouts.next_to(undefined, DOWN, buff=0.6)

        self.add(guides, dot)
        self.play(FadeIn(readouts))
        self.narrate("Acerquémonos a x = 1 por la izquierda...", wait=0.2)
        self.play(x.animate.set_value(0.999), run_time=4, rate_func=rate_functions.ease_out_cubic)
        self.pause()
        self.narrate("...y ahora por la derecha.", wait=0.2)
        self.play(x.animate.set_value(3), run_time=1)
        self.play(x.animate.set_value(1.001), run_time=4, rate_func=rate_functions.ease_out_cubic)
        self.narrate("Por ambos lados f(x) se acerca a 2. Ese valor es el límite.")

        result = C.math(r"\lim_{x \to 1} \frac{x^2 - 1}{x - 1} = 2").move_to(
            RIGHT_PANEL + DOWN * 0.3
        )
        self.dismiss(readouts, undefined)
        self.play(Write(result))
        self.play(Create(C.box(result, T.SUCCESS)))
        self.narrate("El límite describe hacia dónde se dirige f(x), no cuánto vale en el punto.")
        self.clear_all()


class LimitesLaterales(BaseScene):
    def construct(self):
        self.set_header("Límites laterales")

        axes = C.plane([0, 4, 1], [0, 4, 1], 6.0, 4.8).to_edge(LEFT, buff=0.9).shift(DOWN * 0.3)
        left = axes.plot(lambda x: x / 2 + 1, x_range=[0, 2], color=T.PRIMARY)
        right = axes.plot(lambda x: x - 1, x_range=[2, 4], color=T.SECONDARY)
        hollow = C.open_dot(axes.c2p(2, 2), T.PRIMARY)
        solid = Dot(axes.c2p(2, 1), color=T.SECONDARY)
        formula = C.math(
            r"f(x) = \begin{cases} \frac{x}{2} + 1 & x < 2 \\ x - 1 & x \ge 2 \end{cases}", size=40
        ).move_to(RIGHT_PANEL + UP * 1.7)

        self.play(Create(axes), Write(formula))
        self.play(Create(left), Create(right), FadeIn(hollow), FadeIn(solid))
        self.narrate("Esta función 'salta' en x = 2. Veamos qué pasa a cada lado.")

        xl, xr = ValueTracker(0.3), ValueTracker(3.7)
        dl = always_redraw(
            lambda: Dot(axes.c2p(xl.get_value(), xl.get_value() / 2 + 1), color=T.PRIMARY)
        )
        dr = always_redraw(
            lambda: Dot(axes.c2p(xr.get_value(), xr.get_value() - 1), color=T.SECONDARY)
        )
        self.add(dl, dr)

        lim_left = C.math(r"\lim_{x \to 2^-} f(x) = 2", size=40, color=T.PRIMARY)
        lim_right = C.math(r"\lim_{x \to 2^+} f(x) = 1", size=40, color=T.SECONDARY)
        lims = VGroup(lim_left, lim_right).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        lims.move_to(RIGHT_PANEL + DOWN * 0.3)

        self.play(xl.animate.set_value(1.99), run_time=3)
        self.play(Write(lim_left))
        self.narrate(
            "Por la izquierda (2⁻) los valores se acercan a 2.",
            say="Por la izquierda, los valores se acercan a 2.",
        )
        self.play(xr.animate.set_value(2.01), run_time=3)
        self.play(Write(lim_right))
        self.narrate(
            "Por la derecha (2⁺) se acercan a 1.",
            say="Por la derecha, se acercan a 1.",
        )

        verdict = C.math(r"2 \neq 1 \;\Rightarrow\; \lim_{x \to 2} f(x)", size=40)
        no = C.text("no existe", 30, T.ACCENT)
        conclusion = VGroup(verdict, no).arrange(RIGHT, buff=0.25).next_to(lims, DOWN, buff=0.6)
        self.play(Write(verdict), FadeIn(no))
        self.play(Create(C.box(conclusion, T.ACCENT)))
        self.narrate("El límite existe solo si los dos límites laterales existen y coinciden.")
        self.clear_all()


class FormasIndeterminadas(BaseScene):
    def construct(self):
        self.set_header("Formas indeterminadas")
        forms = [
            r"\frac{0}{0}",
            r"\frac{\infty}{\infty}",
            r"0 \cdot \infty",
            r"\infty - \infty",
            r"1^{\infty}",
            r"0^{0}",
            r"\infty^{0}",
        ]
        cards = VGroup()
        for f in forms:
            panel = RoundedRectangle(
                corner_radius=0.2,
                width=2.4,
                height=1.7,
                stroke_color=T.ACCENT,
                fill_color=T.ACCENT,
                fill_opacity=0.1,
            )
            cards.add(VGroup(panel, C.math(f, size=56).move_to(panel)))
        cards.arrange_in_grid(rows=2, cols=4, buff=0.4)
        C.place(cards)

        self.play(utils.stagger_in(cards, shift=UP * 0.2))
        self.narrate("Al sustituir directamente, a veces obtenemos expresiones sin valor definido.")
        self.narrate("No significan que el límite no exista: indican que hay que trabajar más.")

        self.play(
            *(FadeOut(c) for c in cards[1:]),
            cards[0].animate.scale(0.7).to_corner(UR, buff=0.6),
        )

        chain = C.equation_chain(
            r"\lim_{x \to 1} \frac{x^2 - 1}{x - 1}",
            [
                r"\lim_{x \to 1} \frac{(x - 1)(x + 1)}{x - 1}",
                r"\lim_{x \to 1} (x + 1)",
                "2",
            ],
        )
        C.place(chain)
        self.write_chain(
            chain,
            [
                "Sustitución directa: 0/0. Hay que transformar la expresión.",
                "Factorizamos el numerador.",
                "Simplificamos: x ≠ 1 mientras nos acercamos.",
                "Ahora sí podemos sustituir x = 1.",
            ],
            lhs_note=r"\left[\frac{0}{0}\right]",
        )
        self.play(Create(C.box(chain[-1][1:], T.SUCCESS, buff=0.15)))
        self.narrate("Cuando el álgebra no alcanza, usaremos la regla de L'Hôpital (capítulo 4).")
        self.clear_all()
