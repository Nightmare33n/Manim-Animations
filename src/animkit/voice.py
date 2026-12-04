"""Voz en off (TTS) opcional, elegida con la variable de entorno ANIMKIT_VOICE.

    ANIMKIT_VOICE=none   (por defecto) sin voz: los subtítulos usan tiempo de lectura
    ANIMKIT_VOICE=gtts   Google Translate TTS, español de México (gratis, requiere internet)

Desde tasks.ps1: `./tasks.ps1 series scenes/calculo -Voice gtts`.
Los audios se guardan en media/voiceovers/ y solo se regeneran si cambia el texto.

Nota: al arrancar, manim carga manim-voiceover como plugin, y este importa `sox`, que avisa
"SoX could not be found". Es inofensivo: SoX solo se usa para cambiar la velocidad del audio,
y aquí no se cambia.
"""

from __future__ import annotations

import os

VOICE_ENV = "ANIMKIT_VOICE"
VOICES = ("none", "gtts")


def selected() -> str:
    name = os.environ.get(VOICE_ENV, "none").strip().lower() or "none"
    if name not in VOICES:
        raise ValueError(f"{VOICE_ENV}={name!r} no válido; opciones: {', '.join(VOICES)}")
    return name


def make_service():
    """Devuelve el SpeechService configurado, o None si no hay voz."""
    name = selected()
    if name == "none":
        return None
    if name == "gtts":
        return _gtts_service()
    raise AssertionError(name)


def _gtts_service():
    from manim_voiceover.helper import remove_bookmarks
    from manim_voiceover.services.gtts import GTTSService

    class ReadOnlyCacheGTTS(GTTSService):
        """GTTSService que no reescribe cache.json cuando el audio ya está cacheado.

        manim-voiceover añade una entrada a cache.json en *cada* llamada, aunque sea un
        acierto de caché: el archivo crece con duplicados y, con varios procesos en paralelo,
        se corrompe. Aquí un acierto se devuelve sin escribir nada.
        """

        def _wrap_generate_from_text(self, text, **kwargs):
            if not kwargs:
                input_data = {
                    "input_text": remove_bookmarks(" ".join(text.split())),
                    "service": "gtts",
                }
                cached = self.get_cached_result(input_data, self.cache_dir)
                if cached is not None and "final_audio" in cached:
                    return cached
            return super()._wrap_generate_from_text(text, **kwargs)

    return ReadOnlyCacheGTTS(lang="es", tld="com.mx")
