"""Helpers genéricos."""

from collections.abc import Iterable

from manim import FadeIn, LaggedStart, Mobject

from animkit import theme


def stagger_in(mobs: Iterable[Mobject], lag: float = 0.15, shift=None) -> LaggedStart:
    """Aparece cada mobject con un pequeño retraso entre ellos."""
    kwargs = {"shift": shift} if shift is not None else {}
    return LaggedStart(*(FadeIn(m, **kwargs) for m in mobs), lag_ratio=lag, run_time=theme.SLOW)
