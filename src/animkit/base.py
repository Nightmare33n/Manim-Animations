"""Escena base con el tema del repo aplicado."""

from manim import FadeOut, Scene

from animkit import theme


class BaseScene(Scene):
    """Hereda de esta en vez de `Scene` para tener fondo/tema consistentes."""

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = theme.BG

    def pause(self, t: float = theme.PAUSE) -> None:
        self.wait(t)

    def clear_all(self, run_time: float = theme.FAST) -> None:
        """Desvanece todo lo que haya en pantalla."""
        if self.mobjects:
            self.play(*(FadeOut(m) for m in self.mobjects), run_time=run_time)
