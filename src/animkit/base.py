"""Escena base con el tema del repo aplicado y utilidades de narración."""

from manim import DOWN, LEFT, UP, FadeIn, FadeOut, FadeTransform, Write
from manim_voiceover import VoiceoverScene

from animkit import components, speech, theme, voice


def reading_time(content: str) -> float:
    """Segundos razonables para leer un texto en pantalla."""
    return max(theme.READ_MIN, len(content) * theme.READ_SPEED)


class BaseScene(VoiceoverScene):
    """Hereda de esta en vez de `Scene`.

    Añade:
      - fondo del tema
      - `narrate(texto)`: subtítulo inferior que se reemplaza solo; con voz
        (ANIMKIT_VOICE=gtts) también lo dice y espera a que termine el audio
      - `set_header(texto)`: título de sección arriba a la izquierda
      - `chapter(n, título, sub)`: portada de capítulo
      - `clear_all()`: limpia la pantalla (y el estado de subtítulo/encabezado)
    """

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = theme.BG
        self._caption = None
        self._header = None
        service = voice.make_service()
        self.has_voice = service is not None
        if service is not None:
            self.set_speech_service(service, create_subcaption=False)

    # --- tiempos ----------------------------------------------------------
    def pause(self, t: float = theme.PAUSE) -> None:
        self.wait(t)

    # --- narración --------------------------------------------------------
    def narrate(
        self,
        content: str | tuple[str, str],
        wait: float | None = None,
        color=theme.FG,
        say: str | None = None,
    ) -> None:
        """Muestra un subtítulo abajo (reemplaza el anterior) y lo narra si hay voz.

        content: texto del subtítulo, o tupla (subtítulo, texto hablado).
        wait=None: espera el tiempo de lectura (sin voz) o a que termine el audio (con voz).
        wait=X: espera X segundos; con voz, el audio sigue sonando sobre lo que venga después
                (la siguiente narración espera a que acabe, nunca se solapan).
        say: texto hablado explícito, si la conversión automática no suena bien.
        """
        if isinstance(content, tuple):
            content, say = content
        self.wait_for_voiceover()  # nunca dos frases a la vez
        new = components.caption(content, color)
        anims = [FadeIn(new, shift=UP * 0.15)]
        if self._caption is not None:
            anims.insert(0, FadeOut(self._caption, shift=UP * 0.15))
        if self.has_voice:
            self.add_voiceover_text(say or speech.to_speech(content))
        self.play(*anims, run_time=theme.FAST)
        self._caption = new
        if wait is not None:
            self.wait(wait)
        elif self.has_voice:
            self.wait_for_voiceover()
            self.wait(theme.VOICE_GAP)
        else:
            self.wait(reading_time(content))

    def clear_caption(self) -> None:
        if self._caption is not None:
            self.play(FadeOut(self._caption), run_time=theme.FAST)
            self._caption = None

    def set_header(self, content: str) -> None:
        new = components.header(content)
        if self._header is None:
            self.play(FadeIn(new, shift=DOWN * 0.2), run_time=theme.FAST)
        else:
            self.play(FadeTransform(self._header, new), run_time=theme.FAST)
        self._header = new

    def write_chain(
        self,
        chain,
        messages: list[str],
        lhs_note: str | None = None,
        notes: dict[int, str] | None = None,
    ) -> None:
        """Escribe una `components.equation_chain` paso a paso con narración.

        messages[0] acompaña al lado izquierdo solo; messages[i + 1] a la línea i.
        lhs_note: anotación temporal junto al lado izquierdo (p. ej. [0/0]).
        notes[i]: anotación fija a la derecha de la línea i.
        """
        notes = notes or {}
        if len(messages) != len(chain) + 1:
            raise ValueError(
                f"write_chain: {len(chain)} líneas requieren {len(chain) + 1} mensajes, "
                f"hay {len(messages)}"
            )
        lhs = chain[0][0]
        self.play(Write(lhs))
        tag = None
        if lhs_note:
            tag = components.note(lhs, lhs_note)
            self.play(FadeIn(tag, shift=LEFT * 0.2), run_time=theme.FAST)
        self.narrate(messages[0])
        for i, line in enumerate(chain):
            if i == 0:
                anims = [Write(line[1:])]
                if tag is not None:
                    anims.insert(0, FadeOut(tag))
                self.play(*anims)
            else:
                self.play(Write(line))
            if i in notes:
                self.play(FadeIn(components.note(line, notes[i]), shift=LEFT * 0.2))
            self.narrate(messages[i + 1])

    # --- estructura -------------------------------------------------------
    def chapter(self, number: int | str, heading: str, sub: str | None = None) -> None:
        card = components.chapter_card(number, heading, sub)
        self.play(FadeIn(card, shift=UP * 0.3), run_time=theme.NORMAL)
        self.wait(1.5)
        self.play(FadeOut(card, shift=UP * 0.3), run_time=theme.FAST)

    def dismiss(self, *mobs, run_time: float = theme.FAST, shift=None) -> None:
        """FadeOut de mobjects concretos (congelando sus updaters primero)."""
        for m in mobs:
            m.clear_updaters()
        kwargs = {"shift": shift} if shift is not None else {}
        self.play(*(FadeOut(m, **kwargs) for m in mobs), run_time=run_time)

    def clear_all(self, run_time: float = theme.FAST, keep_header: bool = False) -> None:
        """Desvanece todo lo que haya en pantalla."""
        self.wait_for_voiceover()  # no cortar una frase a medias
        keep = {self._header} if keep_header and self._header is not None else set()
        mobs = [m for m in self.mobjects if m not in keep]
        for m in mobs:  # congela always_redraw / lectores antes de desvanecer
            m.clear_updaters()
        if mobs:
            self.play(*(FadeOut(m) for m in mobs), run_time=run_time)
        self._caption = None
        if not keep_header:
            self._header = None
