"""Paleta, tipografía y tiempos compartidos. Cambiar aquí = cambiar en todo el repo."""

from manim import ManimColor

# --- Colores -----------------------------------------------------------------
BG = ManimColor("#0F1117")
FG = ManimColor("#E6E6E6")
MUTED = ManimColor("#8A8F98")

PRIMARY = ManimColor("#4C9AFF")
SECONDARY = ManimColor("#FFB547")
ACCENT = ManimColor("#FF5C8A")
SUCCESS = ManimColor("#3DDC97")

PALETTE = [PRIMARY, SECONDARY, ACCENT, SUCCESS]

# --- Tipografía --------------------------------------------------------------
FONT = "Segoe UI"  # Font para Text(); debe estar instalada en el sistema
FONT_MONO = "Consolas"

TITLE_SIZE = 56
SUBTITLE_SIZE = 36
BODY_SIZE = 28

# --- Tiempos (segundos) ------------------------------------------------------
FAST = 0.4
NORMAL = 0.8
SLOW = 1.5
PAUSE = 0.6
