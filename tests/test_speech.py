"""El normalizador convierte notación matemática en español hablable."""

import pytest

from animkit.speech import to_speech


@pytest.mark.parametrize(
    ("text", "spoken"),
    [
        ("En x = 1 la fórmula da 0/0.", "En equis igual a 1 la fórmula da cero entre cero."),
        ("Por ambos lados f(x) se acerca a 2.", "Por ambos lados efe de equis se acerca a 2."),
        ("Cuando h → 0, la secante", "Cuando hache tiende a 0, la secante"),
        (
            "Desarrollamos el binomio (x + h)².",
            "Desarrollamos el binomio equis más hache, todo al cuadrado.",
        ),
        ("f'(x) = 3x² − 3", "efe prima de equis igual a 3 equis al cuadrado menos 3"),
        ("f'' < 0", "efe segunda menor que 0"),
        ("si f' pasa de + a −, máximo", "si efe prima pasa de más a menos, máximo"),
        ("la curva es ∩, así que", "la curva es cóncava hacia abajo, así que"),
        ("la regla de L'Hôpital (capítulo 4).", "la regla de Lopital, capítulo 4."),
        ("se acerca a 0.5", "se acerca a 0 punto 5"),
        ("128 cm³", "128 centímetros cúbicos"),
        ("1250 m²", "1250 metros cuadrados"),
        ("Sustituimos f en la definición.", "Sustituimos efe en la definición."),
        ("V = 0", "ve igual a 0"),
    ],
)
def test_to_speech(text: str, spoken: str):
    assert to_speech(text) == spoken
