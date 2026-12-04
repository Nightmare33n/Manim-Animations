"""Capítulo 2 — La derivada: de la recta secante a la tangente, y definición formal."""

from manim import *

from animkit import BaseScene, utils
from animkit import components as C
from animkit import theme as T

RIGHT_PANEL = RIGHT * 3.7


def f(x):
    return x**2 / 2


class RectaSecante(BaseScene):
    def construct(self):
        self.chapter(2, "La derivada", "De la pendiente media a la instantánea")
        self.set_header("De la secante a la tangente")

        axes = C.plane([0, 3.5, 1], [0, 6, 1], 6.2, 4.8).to_edge(LEFT, buff=0.7).shift(DOWN * 0.3)
        graph = axes.plot(f, x_range=[0, 3.4], color=T.PRIMARY)
        formula = C.math(r"f(x) = \frac{x^2}{2}", size=44, color=T.PRIMARY)
        formula.move_to(RIGHT_PANEL + UP * 2.0)

        self.play(Create(axes), Write(formula))
        self.play(Create(graph), run_time=T.SLOW)

        h = ValueTracker(2.0)
        secant = always_redraw(
            lambda: axes.get_secant_slope_group(
                x=1,
                graph=graph,
                dx=h.get_value(),
                dx_line_color=T.SECONDARY,
                dy_line_color=T.ACCENT,
                secant_line_color=T.SUCCESS,
                secant_line_length=5.5,
            )
        )
        p = Dot(axes.i2gp(1, graph), color=T.FG)
        p_label = C.math("P", size=34).next_to(p, UL, buff=0.1)
        q = always_redraw(lambda: Dot(axes.i2gp(1 + h.get_value(), graph), color=T.SUCCESS))
        q_label = always_redraw(
            lambda: C.math("Q", size=34, color=T.SUCCESS).next_to(q, UL, buff=0.1)
        )

        self.play(FadeIn(p), Write(p_label))
        self.play(Create(secant), FadeIn(q), FadeIn(q_label))
        self.narrate(
            "La recta secante pasa por P = (1, f(1)) y por Q, un punto h unidades más adelante.",
            say="La recta secante pasa por el punto pe, en equis igual a uno, y por cu, un punto hache unidades más adelante.",
        )

        dy = C.math(r"\Delta y", "=", r"f(1+h) - f(1)", size=38)
        dy[0].set_color(T.ACCENT)
        slope = C.math(r"m_{\text{sec}}", "=", r"\Delta y", "/", "h", size=38)
        slope[0].set_color(T.SUCCESS)
        slope[2].set_color(T.ACCENT)
        slope[4].set_color(T.SECONDARY)
        defs = VGroup(dy, slope).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        defs.next_to(formula, DOWN, buff=0.5)

        readouts = VGroup(
            C.readout("h =", h.get_value, color=T.SECONDARY),
            C.readout(r"m_{\text{sec}} =", lambda: 1 + h.get_value() / 2, color=T.SUCCESS),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        readouts.next_to(defs, DOWN, buff=0.5).align_to(defs, LEFT)

        self.play(Write(defs))
        self.play(FadeIn(readouts))
        self.narrate(
            "Su pendiente es una tasa de cambio promedio: cuánto sube y por cada unidad que avanza x."
        )

        self.narrate("Ahora acerquemos Q a P haciendo h cada vez más pequeño...", wait=0.2)
        self.play(h.animate.set_value(0.01), run_time=6, rate_func=rate_functions.ease_in_out_sine)
        self.dismiss(q_label)  # Q ya coincide con P
        self.narrate("Cuando h → 0, la secante se convierte en la recta tangente en P.")

        # Hacemos sitio: fuera las definiciones, los lectores suben.
        self.play(
            FadeOut(defs),
            readouts.animate.next_to(formula, DOWN, buff=0.5).align_to(defs, LEFT),
        )
        result = C.math(r"f'(1) = \lim_{h \to 0} \frac{f(1+h) - f(1)}{h} = 1", size=38)
        C.fit_width(result, 5.8)
        result.next_to(readouts, DOWN, buff=0.7).set_x(RIGHT_PANEL[0])
        self.play(Write(result))
        self.play(Create(C.box(result, T.SUCCESS)))
        self.narrate("Esa pendiente límite es la derivada: la tasa de cambio instantánea.")
        self.clear_all()


class DefinicionDerivada(BaseScene):
    def construct(self):
        self.set_header("Definición formal")

        definition = C.math(r"f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}", size=60)
        frame = C.box(definition, T.PRIMARY, buff=0.35)
        self.play(Write(definition))
        self.play(Create(frame))
        self.narrate(
            "Repetimos la idea en un punto x cualquiera: obtenemos una nueva función, f'(x)."
        )
        self.play(VGroup(definition, frame).animate.scale(0.6).to_corner(UR, buff=0.5))

        self.set_header("Ejemplo: derivada de f(x) = x²")
        chain = C.equation_chain(
            "f'(x)",
            [
                r"\lim_{h \to 0} \frac{(x+h)^2 - x^2}{h}",
                r"\lim_{h \to 0} \frac{x^2 + 2xh + h^2 - x^2}{h}",
                r"\lim_{h \to 0} \frac{2xh + h^2}{h}",
                r"\lim_{h \to 0} \,(2x + h)",
                "2x",
            ],
            size=40,
            buff=0.28,
        )
        C.place(chain, center=DOWN * 0.35, max_height=5.3)
        messages = [
            "Sustituimos f en la definición.",
            "Desarrollamos el binomio (x + h)².",
            "Los x² se cancelan.",
            "Sacamos h factor común y simplificamos (h ≠ 0).",
            "Ahora h → 0 sin problema.",
        ]
        for line, msg in zip(chain, messages, strict=True):
            self.play(Write(line))
            self.narrate(msg)
        self.play(Create(C.box(chain[-1][1:], T.SUCCESS, buff=0.15)))
        self.narrate(
            "La pendiente de y = x² en cualquier punto x es 2x. En x = 3, por ejemplo, vale 6."
        )
        self.clear_all()

        self.set_header("Notación e interpretación")
        notations = VGroup(
            *(
                C.card(C.math(t, size=52), T.PRIMARY, pad=0.35)
                for t in [r"f'(x)", r"\frac{dy}{dx}", r"\frac{d}{dx} f(x)", r"y'"]
            )
        ).arrange(RIGHT, buff=0.5)
        C.place(notations, center=UP * 1.2)
        self.play(utils.stagger_in(notations, shift=UP * 0.2))
        self.narrate("Todas estas notaciones significan lo mismo: la derivada de f respecto a x.")

        meaning = VGroup(
            VGroup(C.body("Posición"), C.math(r"s(t)", size=44)).arrange(RIGHT, buff=0.3),
            C.math(r"\Downarrow \; \frac{d}{dt}", size=40, color=T.SECONDARY),
            VGroup(C.body("Velocidad"), C.math(r"v(t) = s'(t)", size=44)).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, buff=0.3)
        meaning.next_to(notations, DOWN, buff=0.7)
        self.play(FadeIn(meaning, shift=UP * 0.2))
        self.narrate(
            "Interpretación: la derivada mide qué tan rápido cambia una cantidad respecto a otra."
        )
        self.clear_all()
