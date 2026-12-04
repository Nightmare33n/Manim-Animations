"""Mobjects reutilizables construidos con el tema del repo."""

from manim import (
    DOWN,
    UP,
    RoundedRectangle,
    Text,
    VGroup,
)

from animkit import theme


def title(text: str, color=theme.FG) -> Text:
    return Text(text, font=theme.FONT, font_size=theme.TITLE_SIZE, color=color, weight="BOLD")


def subtitle(text: str, color=theme.MUTED) -> Text:
    return Text(text, font=theme.FONT, font_size=theme.SUBTITLE_SIZE, color=color)


def body(text: str, color=theme.FG) -> Text:
    return Text(text, font=theme.FONT, font_size=theme.BODY_SIZE, color=color)


def title_card(heading: str, sub: str | None = None) -> VGroup:
    """Título + subtítulo opcional, centrados."""
    group = VGroup(title(heading))
    if sub:
        group.add(subtitle(sub))
    return group.arrange(DOWN, buff=0.35)


def card(content, color=theme.PRIMARY, pad: float = 0.4) -> VGroup:
    """Envuelve un mobject en una tarjeta redondeada."""
    box = RoundedRectangle(
        corner_radius=0.2,
        width=content.width + 2 * pad,
        height=content.height + 2 * pad,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.12,
    ).move_to(content)
    return VGroup(box, content)


def header(text: str) -> Text:
    """Título pequeño anclado arriba."""
    return subtitle(text, color=theme.FG).to_edge(UP)
