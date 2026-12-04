"""Capítulo 4 — Regla de L'Hôpital: enunciado, intuición, ejemplos y otras formas."""

from manim import *

from animkit import BaseScene
from animkit import components as C
from animkit import theme as T

LH = r"\overset{\text{L'H}}{=}"
ZERO_ZERO = r"\left[\frac{0}{0}\right]"
INF_INF = r"\left[\frac{\infty}{\infty}\right]"
RIGHT_PANEL = RIGHT * 3.6


class LHopitalTeorema(BaseScene):
    def construct(self):
        self.chapter(4, "Regla de L'Hôpital", "Resolver límites indeterminados con derivadas")
        self.set_header("Enunciado")

        rule = C.math(
            r"\lim_{x \to a} \frac{f(x)}{g(x)}", "=", r"\lim_{x \to a} \frac{f'(x)}{g'(x)}", size=56
        )
        rule[2].set_color(T.PRIMARY)
        rule.move_to(UP * 1.6)
        self.play(Write(rule))
        self.play(Create(C.box(rule, T.PRIMARY, buff=0.3)))

        conditions = C.steps(
            [
                "Sustituir da 0/0 o ∞/∞ (forma indeterminada).",
                "f y g son derivables cerca de a, con g'(x) ≠ 0.",
                "El límite de f'/g' existe (o es ±∞).",
            ],
            size=28,
        )
        conditions.next_to(rule, DOWN, buff=0.8)
        for row in conditions:
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=T.FAST)
            self.pause(1.2)
        self.narrate(
            "¡Ojo! Se derivan numerador y denominador POR SEPARADO; no es la regla del cociente.",
            color=T.WARNING,
        )
        self.clear_all()

        # --- Intuición -----------------------------------------------------
        self.set_header("¿Por qué funciona?")
        axes = C.plane([-1, 1.2, 0.5], [-1.5, 2.5, 1], 6.2, 4.8, numbers=False)
        axes.to_edge(LEFT, buff=0.7).shift(DOWN * 0.3)
        fg = axes.plot(lambda x: np.exp(x) - 1, x_range=[-1, 1.2], color=T.PRIMARY)
        gg = axes.plot(lambda x: np.sin(2 * x), x_range=[-1, 1.2], color=T.SECONDARY)
        tf = axes.plot(lambda x: x, x_range=[-1, 1.2], color=T.PRIMARY, stroke_opacity=0.5)
        tg = axes.plot(lambda x: 2 * x, x_range=[-0.75, 1.2], color=T.SECONDARY, stroke_opacity=0.5)
        tf, tg = DashedVMobject(tf), DashedVMobject(tg)

        legend = VGroup(
            C.math(r"f(x) = e^x - 1", size=38, color=T.PRIMARY),
            C.math(r"g(x) = \sin 2x", size=38, color=T.SECONDARY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        legend.move_to(RIGHT_PANEL + UP * 2.1)

        self.play(Create(axes), FadeIn(legend))
        self.play(Create(fg), Create(gg), run_time=T.SLOW)
        self.narrate("Ambas valen 0 en a = 0, así que f/g da 0/0 en ese punto.")
        self.play(Create(tf), Create(tg))
        self.narrate("Cerca de a, cada curva se parece mucho a su recta tangente.")

        approx = VGroup(
            C.math(r"f(x) \approx f'(a)\,(x-a)", size=36),
            C.math(r"g(x) \approx g'(a)\,(x-a)", size=36),
            C.math(r"\frac{f(x)}{g(x)} \approx \frac{f'(a)}{g'(a)} = \frac{1}{2}", size=40),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        approx.next_to(legend, DOWN, buff=0.45).align_to(legend, LEFT)
        self.play(Write(approx[0]), Write(approx[1]))
        self.narrate("Al dividir, el factor (x − a) se cancela: solo quedan las pendientes.")
        self.play(Write(approx[2]))

        x = ValueTracker(1.0)
        vline = always_redraw(
            lambda: DashedLine(
                axes.c2p(x.get_value(), -1.5),
                axes.c2p(x.get_value(), 2.5),
                color=T.MUTED,
                stroke_width=2,
            )
        )
        dots = always_redraw(
            lambda: VGroup(
                Dot(axes.i2gp(x.get_value(), fg), color=T.PRIMARY),
                Dot(axes.i2gp(x.get_value(), gg), color=T.SECONDARY),
            )
        )
        ratio = C.readout(
            r"\frac{f(x)}{g(x)} =",
            lambda: (np.exp(x.get_value()) - 1) / np.sin(2 * x.get_value()),
            color=T.SUCCESS,
        )
        ratio.next_to(approx, DOWN, buff=0.45).align_to(approx, LEFT)
        self.add(vline, dots)
        self.play(FadeIn(ratio))
        self.play(x.animate.set_value(0.005), run_time=5, rate_func=rate_functions.ease_out_cubic)
        self.narrate("Numéricamente: el cociente se acerca a 0.5, justo f'(0)/g'(0) = 1/2.")
        self.clear_all()


class LHopitalEjemplos(BaseScene):
    def _example(self, header, lhs, steps, lhs_note, notes, messages):
        """Cadena con anotación de indeterminación y narración por paso."""
        self.set_header(header)
        chain = C.equation_chain(lhs, steps, size=46, buff=0.4)
        C.place(chain, center=LEFT * 0.8 + DOWN * 0.1)
        self.write_chain(chain, messages, lhs_note=lhs_note, notes=notes)
        self.play(Create(C.box(chain[-1][1:], T.SUCCESS, buff=0.15)))
        self.pause(1)
        self.clear_all(keep_header=True)

    def construct(self):
        self._example(
            "Ejemplo 1 — forma 0/0",
            r"\lim_{x \to 0} \frac{\sin x}{x}",
            [(LH, r"\lim_{x \to 0} \frac{\cos x}{1}"), "1"],
            ZERO_ZERO,
            {},
            [
                "Sustituir x = 0 da 0/0: podemos aplicar L'Hôpital.",
                (
                    "Derivamos arriba (sen x → cos x) y abajo (x → 1).",
                    "Derivamos arriba: seno de equis pasa a coseno de equis. Y abajo: equis pasa a uno.",
                ),
                "cos 0 = 1. Este límite es clave en todo el cálculo.",
            ],
        )
        self._example(
            "Ejemplo 2 — aplicar la regla dos veces",
            r"\lim_{x \to 0} \frac{e^x - 1 - x}{x^2}",
            [
                (LH, r"\lim_{x \to 0} \frac{e^x - 1}{2x}"),
                (LH, r"\lim_{x \to 0} \frac{e^x}{2}"),
                r"\frac{1}{2}",
            ],
            ZERO_ZERO,
            {0: ZERO_ZERO},
            [
                "Sustituir da 0/0.",
                "Tras derivar una vez, sigue siendo 0/0...",
                "...así que aplicamos L'Hôpital otra vez.",
                "Ahora sí: e⁰/2 = 1/2.",
            ],
        )
        self._example(
            "Ejemplo 3 — forma ∞/∞",
            r"\lim_{x \to \infty} \frac{\ln x}{x}",
            [(LH, r"\lim_{x \to \infty} \frac{1/x}{1}"), "0"],
            INF_INF,
            {},
            [
                "Cuando x → ∞, numerador y denominador crecen sin límite: ∞/∞.",
                (
                    "Derivamos: ln x → 1/x y x → 1.",
                    "Derivamos: logaritmo natural de equis pasa a uno entre equis, y equis pasa a uno.",
                ),
                "1/x → 0: x crece mucho más rápido que ln x.",
            ],
        )

        # --- Error común ---------------------------------------------------
        self.set_header("Error común: aplicarla sin indeterminación")
        right = C.equation_chain(r"\lim_{x \to 0} \frac{x + 1}{x + 2}", [r"\frac{1}{2}"], size=46)
        wrong = C.equation_chain(
            r"\lim_{x \to 0} \frac{x + 1}{x + 2}",
            [(LH, r"\lim_{x \to 0} \frac{1}{1}"), "1"],
            size=46,
        )
        wrong_line = VGroup(*wrong).arrange(RIGHT, buff=0.25)
        block = VGroup(right, wrong_line).arrange(DOWN, buff=0.9, aligned_edge=LEFT)
        C.place(block)
        ok = C.text("✓ correcto", 30, T.SUCCESS).next_to(right, RIGHT, buff=0.6)
        bad = C.text("✗ incorrecto", 30, T.ACCENT).next_to(wrong_line, RIGHT, buff=0.6)

        self.play(Write(right), FadeIn(ok))
        self.narrate("Sustituir da 1/2 directamente: no hay indeterminación, no hay que derivar.")
        self.play(Write(wrong_line), FadeIn(bad))
        self.play(Create(Cross(wrong_line, stroke_color=T.ACCENT, stroke_width=4)))
        self.narrate(
            "Si se aplica L'Hôpital aquí, el resultado es falso. Verifica siempre 0/0 o ∞/∞."
        )
        self.clear_all()


class LHopitalOtrasFormas(BaseScene):
    def construct(self):
        self.set_header("Forma 0 · ∞: reescribir como cociente")
        chain = C.equation_chain(
            r"\lim_{x \to 0^+} x \ln x",
            [
                r"\lim_{x \to 0^+} \frac{\ln x}{1/x}",
                (LH, r"\lim_{x \to 0^+} \frac{1/x}{-1/x^2}"),
                r"\lim_{x \to 0^+} (-x)",
                "0",
            ],
            size=42,
            buff=0.3,
        )
        C.place(chain, center=LEFT * 0.8 + DOWN * 0.1)
        messages = [
            "Sustituir da 0 · (−∞): indeterminado, pero no es un cociente.",
            (
                "Truco: x = 1/(1/x). Lo convertimos en un cociente ∞/∞.",
                "Truco: multiplicar por equis es lo mismo que dividir entre uno entre equis. Así lo convertimos en un cociente infinito entre infinito.",
            ),
            "Ahora aplicamos L'Hôpital.",
            "Simplificamos: (1/x) · (−x²) = −x.",
            "Resultado: 0.",
        ]
        self.write_chain(
            chain,
            messages,
            lhs_note=r"\left[0 \cdot (-\infty)\right]",
            notes={0: r"\left[\frac{-\infty}{\infty}\right]"},
        )
        self.play(Create(C.box(chain[-1][1:], T.SUCCESS, buff=0.15)))
        self.pause(1)
        self.clear_all(keep_header=True)

        self.set_header("Forma 1 elevado a ∞: tomar logaritmo")
        limit = C.math(r"L = \lim_{x \to \infty} \left(1 + \frac{1}{x}\right)^{x}", size=46)
        self.play(Write(limit))
        tag = C.note(limit, r"\left[1^{\infty}\right]")
        self.play(FadeIn(tag))
        self.narrate("Base → 1 y exponente → ∞. Para bajar el exponente, tomamos logaritmo.")
        self.play(VGroup(limit, tag).animate.scale(0.75).to_corner(UR, buff=0.5))

        chain = C.equation_chain(
            r"\ln L",
            [
                r"\lim_{x \to \infty} x \ln\!\left(1 + \frac{1}{x}\right)",
                r"\lim_{x \to \infty} \frac{\ln\!\left(1 + \frac{1}{x}\right)}{1/x}",
                (LH, r"\lim_{x \to \infty} \frac{1}{1 + \frac{1}{x}}"),
                "1",
            ],
            size=40,
            buff=0.28,
        )
        C.place(chain, center=LEFT * 1.0 + DOWN * 0.35, max_height=5.0)
        messages = [
            "En lugar de L, calculamos ln L.",
            "ln(aᵇ) = b · ln a: el exponente baja como factor.",
            "Reescribimos como cociente: ahora es 0/0.",
            "L'Hôpital: los factores −1/x² se cancelan.",
            "Entonces ln L = 1.",
        ]
        self.write_chain(chain, messages, notes={1: ZERO_ZERO})

        answer = C.math(r"L = e^{1} = e", size=52, color=T.SUCCESS)
        answer.next_to(chain, RIGHT, buff=1.0).align_to(chain[-1], DOWN)
        self.play(Write(answer))
        self.play(Create(C.box(answer, T.SUCCESS)))
        self.narrate("Deshacemos el logaritmo: L = e. ¡Así se define el número e!")
        self.clear_all(keep_header=True)

        self.set_header("Estrategia general")
        plan = C.steps(
            [
                "Sustituye: ¿es 0/0 o ∞/∞? → aplica L'Hôpital.",
                "¿Es 0 · ∞? → reescribe f·g como f / (1/g).",
                "¿Es ∞ − ∞? → combina en una sola fracción.",
                "¿Es 1 elevado a ∞, 0⁰ o ∞⁰? → toma ln y luego exponencia.",
                "Repite mientras siga indeterminado; simplifica entre pasos.",
            ],
            size=28,
        )
        C.place(plan)
        for row in plan:
            self.play(FadeIn(row, shift=RIGHT * 0.2), run_time=T.FAST)
            self.pause(1.4)
        self.pause(1.5)
        self.clear_all()
