"""Capítulo 3 — Reglas de derivación: básicas, producto, cociente y cadena."""

from manim import *

from animkit import BaseScene, utils
from animkit import components as C
from animkit import theme as T


def _rule(lhs: str, rhs: str, size: int = 40) -> MathTex:
    tex = C.math(lhs, "=", rhs, size=size)
    tex[2].set_color(T.PRIMARY)
    return tex


class ReglasBasicas(BaseScene):
    def construct(self):
        self.chapter(3, "Reglas de derivación", "Derivar sin usar la definición cada vez")
        self.set_header("Reglas básicas")

        rules = VGroup(
            _rule(r"\frac{d}{dx}\, c", "0"),
            _rule(r"\frac{d}{dx}\, x^n", r"n\,x^{n-1}"),
            _rule(r"\frac{d}{dx}\, e^x", "e^x"),
            _rule(r"\frac{d}{dx}\, \ln x", r"\frac{1}{x}"),
            _rule(r"\frac{d}{dx}\, \sin x", r"\cos x"),
            _rule(r"\frac{d}{dx}\, \cos x", r"-\sin x"),
            _rule(r"\frac{d}{dx}\, [\,c\,f\,]", r"c\,f'"),
            _rule(r"\frac{d}{dx}\, [\,f \pm g\,]", r"f' \pm g'"),
        )
        rules.arrange_in_grid(
            rows=4, cols=2, col_alignments="ll", flow_order="dr", buff=(1.6, 0.45)
        )
        C.place(rules)

        self.play(utils.stagger_in(rules, lag=0.2, shift=RIGHT * 0.2))
        self.narrate(
            "Todas se demuestran con la definición, pero en la práctica se usan directamente."
        )
        self.play(Indicate(rules[1], color=T.SECONDARY))
        self.narrate("La regla de la potencia es la más usada: baja el exponente y réstale uno.")
        self.clear_all(keep_header=True)

        self.set_header("Ejemplo: polinomio")
        chain = C.equation_chain(
            r"\frac{d}{dx}\left(3x^4 - 5x^2 + 7\right)",
            [r"3 \cdot 4x^3 - 5 \cdot 2x + 0", r"12x^3 - 10x"],
        )
        C.place(chain)
        self.play(Write(chain[0]))
        self.narrate("Derivamos término a término: potencia y constante multiplicativa.")
        self.play(Write(chain[1]))
        self.narrate("La constante 7 tiene derivada 0.")
        self.play(Create(C.box(chain[1][1:], T.SUCCESS, buff=0.15)))
        self.pause(1)
        self.clear_all()


class ProductoCociente(BaseScene):
    def construct(self):
        self.set_header("Regla del producto")
        rule = C.math(r"(f\,g)'", "=", r"f'\,g", "+", r"f\,g'", size=54)
        rule[2].set_color(T.PRIMARY)
        rule[4].set_color(T.SECONDARY)
        rule_box = VGroup(rule, C.box(rule, T.PRIMARY, buff=0.3)).move_to(UP * 2)
        self.play(Write(rule), Create(rule_box[1]))
        self.narrate(
            "Derivada del primero por el segundo, más el primero por la derivada del segundo."
        )

        legend = C.math(r"f = x^2, \quad g = \sin x", size=36, color=T.MUTED)
        chain = C.equation_chain(
            r"\frac{d}{dx}\left(x^2 \sin x\right)",
            [[r"(2x)\sin x", "+", r"x^2(\cos x)"], r"2x\sin x + x^2\cos x"],
            size=44,
        )
        chain[0][2].set_color(T.PRIMARY)
        chain[0][4].set_color(T.SECONDARY)
        block = VGroup(legend, chain).arrange(DOWN, buff=0.45)
        C.place(block, center=DOWN * 0.9, max_height=3.4)
        self.play(FadeIn(legend))
        for line in chain:
            self.play(Write(line))
            self.pause()
        self.play(Create(C.box(chain[-1][1:], T.SUCCESS, buff=0.15)))
        self.pause(1)
        self.clear_all(keep_header=True)

        self.set_header("Regla del cociente")
        rule = C.math(r"\left(\frac{f}{g}\right)'", "=", r"\frac{f'\,g - f\,g'}{g^2}", size=54)
        rule_box = VGroup(rule, C.box(rule, T.PRIMARY, buff=0.3)).move_to(UP * 1.8)
        self.play(Write(rule), Create(rule_box[1]))
        self.narrate("Ojo con el orden: en el numerador va primero f'g y luego se resta f g'.")

        chain = C.equation_chain(
            r"\frac{d}{dx}\left(\frac{x}{x^2 + 1}\right)",
            [r"\frac{(1)(x^2+1) - x\,(2x)}{(x^2+1)^2}", r"\frac{1 - x^2}{(x^2+1)^2}"],
            size=40,
        )
        C.place(chain, center=DOWN * 1.1, max_height=3.4)
        self.play(Write(chain[0]))
        self.narrate("Aquí f = x (f' = 1) y g = x² + 1 (g' = 2x).")
        self.play(Write(chain[1]))
        self.narrate("Simplificamos el numerador: x² + 1 − 2x² = 1 − x².")
        self.play(Create(C.box(chain[1][1:], T.SUCCESS, buff=0.15)))
        self.pause(1)
        self.clear_all()


class ReglaCadena(BaseScene):
    def construct(self):
        self.set_header("Regla de la cadena")

        def machine(label: str, color) -> VGroup:
            panel = RoundedRectangle(
                corner_radius=0.15,
                width=1.3,
                height=1.0,
                color=color,
                fill_color=color,
                fill_opacity=0.15,
            )
            return VGroup(panel, C.math(label, size=44, color=color).move_to(panel))

        x_in = C.math("x", size=44)
        g_box = machine("g", T.SECONDARY)
        u = C.math("u = g(x)", size=40)
        f_box = machine("f", T.PRIMARY)
        y_out = C.math("y = f(u)", size=40)
        row = VGroup(x_in, g_box, u, f_box, y_out).arrange(RIGHT, buff=0.9).move_to(UP * 1.7)
        arrows = VGroup(
            *(
                Arrow(a.get_right(), b.get_left(), buff=0.15, color=T.MUTED)
                for a, b in zip(row[:-1], row[1:], strict=True)
            )
        )
        self.play(LaggedStart(*(FadeIn(m) for m in row), lag_ratio=0.2), Create(arrows))
        self.narrate(
            "Una función compuesta es una cadena: x entra en g, y el resultado entra en f."
        )

        leibniz = C.math(
            r"\frac{dy}{dx}", "=", r"\frac{dy}{du}", r"\cdot", r"\frac{du}{dx}", size=54
        )
        leibniz[2].set_color(T.PRIMARY)
        leibniz[4].set_color(T.SECONDARY)
        lagrange = C.math(r"\big(f(g(x))\big)'", "=", r"f'(g(x))", r"\cdot", r"g'(x)", size=48)
        lagrange[2].set_color(T.PRIMARY)
        lagrange[4].set_color(T.SECONDARY)
        VGroup(leibniz, lagrange).arrange(DOWN, buff=0.5).move_to(DOWN * 0.9)
        self.play(Write(leibniz))
        self.narrate("Las razones de cambio se multiplican a lo largo de la cadena.")
        self.play(Write(lagrange))
        self.play(Create(C.box(lagrange, T.PRIMARY, buff=0.25)))
        self.narrate(
            "Derivada de la de afuera (evaluada en la de adentro) por la derivada de la de adentro."
        )
        self.clear_all(keep_header=True)

        self.set_header("Regla de la cadena: ejemplos")
        legend = VGroup(
            C.small("derivada de afuera", T.PRIMARY),
            C.small("derivada de adentro", T.SECONDARY),
        ).arrange(RIGHT, buff=0.8)

        ex1 = C.equation_chain(
            r"\frac{d}{dx}\,\sin\!\left(x^2\right)",
            [[r"\cos\!\left(x^2\right)", r"\cdot", "2x"], r"2x\cos\!\left(x^2\right)"],
            size=44,
        )
        ex1[0][2].set_color(T.PRIMARY)
        ex1[0][4].set_color(T.SECONDARY)
        ex2 = C.equation_chain(
            r"\frac{d}{dx}\,(3x + 1)^5",
            [[r"5(3x + 1)^4", r"\cdot", "3"], r"15(3x + 1)^4"],
            size=44,
        )
        ex2[0][2].set_color(T.PRIMARY)
        ex2[0][4].set_color(T.SECONDARY)
        block = VGroup(legend, ex1, ex2).arrange(DOWN, buff=0.6)
        C.place(block)

        self.play(FadeIn(legend))
        self.play(Write(ex1[0]))
        self.narrate(
            "Afuera: seno → coseno, sin tocar lo de adentro. Adentro: x² → 2x.",
            say="Afuera: el seno pasa a coseno, sin tocar lo de adentro. Adentro: equis al cuadrado pasa a dos equis.",
        )
        self.play(Write(ex1[1]))
        self.play(Write(ex2[0]))
        self.narrate(
            "Afuera: potencia 5 → 5( )⁴. Adentro: 3x + 1 → 3.",
            say="Afuera: el cinco baja y el paréntesis queda a la cuarta. Adentro: tres equis más uno pasa a tres.",
        )
        self.play(Write(ex2[1]))
        self.play(
            Create(C.box(ex1[1][1:], T.SUCCESS, buff=0.12)),
            Create(C.box(ex2[1][1:], T.SUCCESS, buff=0.12)),
        )
        self.pause(1.5)
        self.clear_all()
