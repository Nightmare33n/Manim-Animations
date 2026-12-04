"""Convierte texto en pantalla (con notación matemática) en texto hablable en español.

    to_speech("f'(x) = 2x cuando h → 0")
    -> "efe prima de equis igual a 2 equis cuando hache tiende a 0"

Cubre la notación usada en los subtítulos. Para frases difíciles, `narrate(..., say=...)`
permite dar el texto hablado explícito.
"""

from __future__ import annotations

import re

# Nombre hablado de letras usadas como funciones/variables.
LETTER = {"f": "efe", "g": "ge", "h": "hache", "s": "ese", "v": "ve", "V": "ve", "A": "a",
          "y": "ye", "x": "equis", "L": "ele", "P": "pe", "Q": "cu"}  # fmt: skip

_RULES: list[tuple[str, object]] = [
    # --- palabras con pronunciación especial ---------------------------------
    (r"L'Hôpital", "Lopital"),
    (r"\b1\.ª", "primera"),
    (r"\b2\.ª", "segunda"),
    (r"\bln\b", "logaritmo natural de"),
    (r"\bsen\b", "seno de"),
    (r"\bcos\b", "coseno de"),
    # --- unidades ----------------------------------------------------------------
    (r"(\d)\s*cm³", r"\1 centímetros cúbicos"),
    (r"(\d)\s*m²", r"\1 metros cuadrados"),
    (r"(\d)\s*cm\b", r"\1 centímetros"),
    (r"(\d)\s*m\b", r"\1 metros"),
    # --- fracciones y formas indeterminadas -------------------------------------
    (r"\b1/2\b", "un medio"),
    (r"0/0", "cero entre cero"),
    (r"∞/∞", "infinito entre infinito"),
    # --- primas: f'' -> efe segunda, f' -> efe prima -------------------------------
    (r"\b([fgVAy])''", lambda m: f"{LETTER[m.group(1)]} segunda "),
    (r"\b([fgVAy])'", lambda m: f"{LETTER[m.group(1)]} prima "),
    # --- aplicación de funciones: f(x) -> efe de x (consume los paréntesis) -------
    (r"\b([fgsvVA])\(([^()]*)\)", lambda m: f"{LETTER[m.group(1)]} de {m.group(2)}"),
    (r"(prima|segunda) \(([^()]*)\)", r"\1 de \2"),
    (r"\(([^()]+)\)²", r"\1, todo al cuadrado"),
    # --- exponentes y límites laterales ---------------------------------------------
    (r"²", " al cuadrado"),
    (r"³", " al cubo"),
    (r"⁴", " a la cuarta"),
    (r"⁰", " a la cero"),
    (r"ᵇ", " a la b"),
    (r"⁻", " por la izquierda"),
    (r"⁺", " por la derecha"),
    # --- flechas: "h → 0" se lee "tiende a"; si no, es una pausa --------------------
    (r"\s*→\s*(?=[−-]?(\d|∞|infinito))", " tiende a "),
    (r"\s*→\s*", ", "),
    (r"⇒", ", entonces"),
    # --- concavidad y decimales -------------------------------------------------------
    (r"(es|son)\s*∩", r"\1 cóncava hacia abajo"),
    (r"(es|son)\s*∪", r"\1 cóncava hacia arriba"),
    (r"[∩∪]", ""),
    (r"(\d)\.(\d)", r"\1 punto \2"),
    # --- operadores -----------------------------------------------------------------
    (r"∞", "infinito"),
    (r"≠", " distinto de "),
    (r"≈", " aproximadamente "),
    (r"±", " más menos "),
    (r"\s*=\s*", " igual a "),
    (r"\s*<\s*", " menor que "),
    (r"\s*>\s*", " mayor que "),
    (r"\s*[·×]\s*", " por "),
    (r"\s*\+\s*", " más "),
    (r"(^|[\s(])[−-](?=\s*[\dxa-z(])", r"\1menos "),
    (r"\s+[−-]\s+", " menos "),
    (r"(?<=\s)[−-](?=[\s,;.]|$)", "menos"),
    (r"/", " entre "),
    # --- letras sueltas que el TTS lee mal ------------------------------------------
    (r"(?<![\wÀ-ÿ])x(?![\wÀ-ÿ])", "equis"),
    (r"(\d)x\b", r"\1 equis"),
    (r"(?<![\wÀ-ÿ'])([fghV])(?![\wÀ-ÿ'])", lambda m: LETTER[m.group(1)]),
    # --- paréntesis restantes = pausas; limpieza --------------------------------------
    (r"\s*[()]\s*", ", "),
    (r"(,\s*)+", ", "),
    (r"^,\s*|,\s*(?=[.:;!?]|$)", ""),
    (r"\s+([,.;:])", r"\1"),
    (r"\s{2,}", " "),
]

_COMPILED = [(re.compile(p), r) for p, r in _RULES]


def to_speech(text: str) -> str:
    """Texto de subtítulo -> texto para TTS."""
    out = text
    for pattern, repl in _COMPILED:
        out = pattern.sub(repl, out)
    return out.strip()
