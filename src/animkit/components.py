"""Mobjects reutilizables construidos con el tema del repo."""

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Axes,
    Circle,
    DecimalNumber,
    MathTex,
    RoundedRectangle,
    SurroundingRectangle,
    Text,
    VGroup,
    config,
)

from animkit import theme

# --- Texto -------------------------------------------------------------------


def text(content: str, size: int = theme.BODY_SIZE, color=theme.FG, **kwargs) -> Text:
    return Text(content, font=theme.FONT, font_size=size, color=color, **kwargs)


def title(content: str, color=theme.FG) -> Text:
    return text(content, theme.TITLE_SIZE, color, weight="BOLD")


def subtitle(content: str, color=theme.MUTED) -> Text:
    return text(content, theme.SUBTITLE_SIZE, color)


def body(content: str, color=theme.FG) -> Text:
    return text(content, theme.BODY_SIZE, color)


def small(content: str, color=theme.MUTED) -> Text:
    return text(content, theme.SMALL_SIZE, color)


def fit_width(mob, max_width: float | None = None):
    """Reduce el mobject si es más ancho que `max_width` (por defecto, el cuadro - margen)."""
    max_width = max_width or config.frame_width - 1.0
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    return mob


def caption(content: str, color=theme.FG) -> Text:
    """Subtítulo/narración anclado abajo."""
    mob = text(content, theme.CAPTION_SIZE, color, line_spacing=0.9)
    return fit_width(mob).to_edge(DOWN, buff=0.35)


def header(content: str) -> Text:
    """Título de sección anclado arriba a la izquierda."""
    return text(content, theme.SUBTITLE_SIZE, theme.FG, weight="BOLD").to_corner(
        UP + LEFT, buff=0.45
    )


# --- Matemáticas -------------------------------------------------------------


def math(*parts: str, size: int = theme.MATH_SIZE, color=theme.FG, **kwargs) -> MathTex:
    """MathTex con el color del tema. Divide en `parts` para colorear/transformar por trozos."""
    return MathTex(*parts, font_size=size, color=color, **kwargs)


def box(mob, color=theme.PRIMARY, buff: float = 0.25) -> SurroundingRectangle:
    """Recuadro redondeado alrededor de un mobject (resaltar resultados)."""
    return SurroundingRectangle(mob, color=color, buff=buff, corner_radius=0.12, stroke_width=3)


def equation_chain(lhs: str, steps, size: int = theme.MATH_SIZE, buff: float = 0.35, rel="="):
    """Cadena de igualdades alineadas en el signo de relación.

    steps: lista de pasos; cada paso es `expr` o `(relación, expr)`, y `expr` puede ser
    un str o una lista de str (trozos coloreables).
    Línea 0 -> submobjects [lhs, rel, *expr]; resto -> [rel, *expr].
    """
    lines = VGroup()
    for i, step in enumerate(steps):
        r, expr = step if isinstance(step, tuple) else (rel, step)
        expr = [expr] if isinstance(expr, str) else list(expr)
        parts = ([lhs] if i == 0 else []) + [r, *expr]
        lines.add(math(*parts, size=size))
    lines.arrange(DOWN, aligned_edge=LEFT, buff=buff)
    anchor_x = lines[0][1].get_center()[0]
    for line in lines[1:]:
        line.shift(RIGHT * (anchor_x - line[0].get_center()[0]))
    return lines


def note(target, tex: str, color=theme.ACCENT, size: int = 40, buff: float = 0.4) -> MathTex:
    """Anotación matemática a la derecha de `target` (p. ej. [0/0])."""
    return math(tex, size=size, color=color).next_to(target, RIGHT, buff=buff)


def readout(
    label: str, getter, decimals: int = 3, color=theme.SECONDARY, size: int = 40, color_fn=None
) -> VGroup:
    """`label` + número que se actualiza solo con `getter()` (p. ej. un ValueTracker)."""
    num = DecimalNumber(getter(), num_decimal_places=decimals, font_size=size, color=color)

    def update(m):
        value = getter()
        m.set_value(value)
        if color_fn is not None:
            m.set_color(color_fn(value))

    num.add_updater(update)
    return VGroup(math(label, size=size), num).arrange(RIGHT, buff=0.2)


# --- Layout ------------------------------------------------------------------

# Zona útil entre el encabezado (arriba) y el subtítulo (abajo).
CONTENT_CENTER = DOWN * 0.1
CONTENT_HEIGHT = 5.6
CONTENT_WIDTH = 13.0


def place(
    mob, center=CONTENT_CENTER, max_width: float = CONTENT_WIDTH, max_height: float = CONTENT_HEIGHT
):
    """Encoge `mob` si no cabe en la zona de contenido y lo centra en `center`."""
    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)
    if mob.height > max_height:
        mob.scale_to_fit_height(max_height)
    return mob.move_to(center)


def plane(x_range, y_range, x_length: float, y_length: float, numbers: bool = True, **kwargs):
    """Axes con el estilo del tema."""
    axis_config = {
        "color": theme.MUTED,
        "include_numbers": numbers,
        "font_size": 22,
        "decimal_number_config": {"color": theme.MUTED, "num_decimal_places": 0},
    }
    axis_config.update(kwargs.pop("axis_config", {}))
    return Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=x_length,
        y_length=y_length,
        tips=False,
        axis_config=axis_config,
        **kwargs,
    )


def open_dot(point, color=theme.PRIMARY, radius: float = 0.08) -> Circle:
    """Punto hueco (valor excluido)."""
    return Circle(radius, color=color, fill_color=theme.BG, fill_opacity=1, stroke_width=3).move_to(
        point
    )


# --- Bloques compuestos ------------------------------------------------------


def title_card(heading: str, sub: str | None = None) -> VGroup:
    """Título + subtítulo opcional, centrados."""
    group = VGroup(title(heading))
    if sub:
        group.add(subtitle(sub))
    return group.arrange(DOWN, buff=0.35)


def card(content, color=theme.PRIMARY, pad: float = 0.4) -> VGroup:
    """Envuelve un mobject en una tarjeta redondeada."""
    panel = RoundedRectangle(
        corner_radius=0.2,
        width=content.width + 2 * pad,
        height=content.height + 2 * pad,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.12,
    ).move_to(content)
    return VGroup(panel, content)


def badge(label: str, color=theme.PRIMARY, radius: float = 0.24) -> VGroup:
    """Círculo con un número/letra dentro (para pasos numerados)."""
    dot = Circle(radius=radius, color=color, fill_color=color, fill_opacity=1, stroke_width=0)
    num = text(label, int(radius * 80), theme.BG, weight="BOLD").move_to(dot)
    return VGroup(dot, num)


def steps(items: list[str], color=theme.PRIMARY, size: int = theme.BODY_SIZE, buff=0.32) -> VGroup:
    """Lista numerada alineada a la izquierda. Cada fila = VGroup(badge, texto)."""
    rows = VGroup(
        *(
            VGroup(badge(str(i), color), text(item, size)).arrange(RIGHT, buff=0.3)
            for i, item in enumerate(items, start=1)
        )
    )
    return rows.arrange(DOWN, aligned_edge=LEFT, buff=buff)


def bullets(items: list[str], color=theme.PRIMARY, size: int = theme.BODY_SIZE) -> VGroup:
    """Lista con viñetas."""
    rows = VGroup(
        *(
            VGroup(Circle(0.06, color=color, fill_opacity=1), text(item, size)).arrange(
                RIGHT, buff=0.25
            )
            for item in items
        )
    )
    return rows.arrange(DOWN, aligned_edge=LEFT, buff=0.28)


def chapter_card(number: int | str, heading: str, sub: str | None = None) -> VGroup:
    """Portada de capítulo: número grande + título + subtítulo."""
    num = text(
        f"{int(number):02d}" if str(number).isdigit() else str(number),
        96,
        theme.PRIMARY,
        weight="BOLD",
    )
    group = VGroup(num, title(heading))
    if sub:
        group.add(subtitle(sub))
    return group.arrange(DOWN, buff=0.3)
