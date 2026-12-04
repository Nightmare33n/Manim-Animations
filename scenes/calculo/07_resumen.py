"""Capítulo 7 — Resumen visual de todo el tutorial."""

from manim import *

from animkit import BaseScene, utils
from animkit import components as C
from animkit import theme as T

CARD_W, CARD_H = 4.1, 2.35


def summary_card(heading: str, formulas: list[str], color) -> VGroup:
    panel = RoundedRectangle(
        corner_radius=0.2,
        width=CARD_W,
        height=CARD_H,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.1,
    )
    title = C.text(heading, 28, color, weight="BOLD")
    body = VGroup(*(C.math(f, size=34) for f in formulas)).arrange(DOWN, buff=0.2)
    content = VGroup(title, body).arrange(DOWN, buff=0.3)
    C.fit_width(content, CARD_W - 0.4)
    if content.height > CARD_H - 0.3:
        content.scale_to_fit_height(CARD_H - 0.3)
    return VGroup(panel, content.move_to(panel))


class Resumen(BaseScene):
    def construct(self):
        self.chapter(7, "Resumen", "Todo en una pantalla")
        self.set_header("Resumen")

        cards = VGroup(
            summary_card(
                "Límite", [r"\lim_{x \to a} f(x) = L", r"\text{laterales iguales}"], T.PRIMARY
            ),
            summary_card(
                "Derivada", [r"f'(x) =", r"\lim_{h \to 0} \frac{f(x+h) - f(x)}{h}"], T.SECONDARY
            ),
            summary_card(
                "Reglas", [r"(fg)' = f'g + fg'", r"\big(f(g(x))\big)' = f'(g(x))\,g'(x)"], T.ACCENT
            ),
            summary_card(
                "L'Hôpital",
                [
                    r"\left[\frac{0}{0}\right], \left[\frac{\infty}{\infty}\right]",
                    r"\lim \frac{f}{g} = \lim \frac{f'}{g'}",
                ],
                T.SUCCESS,
            ),
            summary_card(
                "Análisis",
                [
                    r"f' > 0 \;\nearrow \qquad f' < 0 \;\searrow",
                    r"f'' > 0 \;\cup \qquad f'' < 0 \;\cap",
                ],
                T.WARNING,
            ),
            summary_card("Optimización", [r"f'(x) = 0", r"f''(x) < 0 \Rightarrow \max"], T.PRIMARY),
        ).arrange_in_grid(rows=2, cols=3, buff=0.3)
        C.place(cards)

        self.play(utils.stagger_in(cards, lag=0.25, shift=UP * 0.2))
        self.narrate("Límites → derivada → reglas → L'Hôpital → análisis → optimización.")
        self.narrate("Cada herramienta se apoya en la anterior. ¡Ahora toca practicar!", wait=2)
        self.clear_all()

        end = C.title_card("¡A practicar!", "Cálculo Diferencial")
        self.play(FadeIn(end, shift=UP * 0.3))
        self.wait(2)
        self.play(FadeOut(end))
