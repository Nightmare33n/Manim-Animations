# Manim Animations

Entorno aislado para crear animaciones con [Manim Community](https://docs.manim.community/).
Todo (Python, paquetes, salida de render, caché de LaTeX) vive dentro de este repo.

## Requisitos del sistema

| Herramienta | Para qué | ¿Obligatorio? |
|---|---|---|
| Python 3.13 (`py -3.13`) | crear `.venv` | Sí |
| MiKTeX / TeX Live | `Tex`, `MathTex` | Solo si usas LaTeX |
| ffmpeg | — | No (manim usa PyAV) |

## Inicio rápido

```powershell
./tasks.ps1 setup                                   # crea .venv e instala todo
./tasks.ps1 doctor                                  # verifica el entorno
./tasks.ps1 preview scenes/examples/hello.py Hello  # render rápido y abre el video
```

> Si PowerShell bloquea el script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
> o ejecútalo como `pwsh -ExecutionPolicy Bypass -File tasks.ps1 <tarea>`.

No hace falta activar el venv: `tasks.ps1` llama a `.venv/Scripts/python.exe` directamente.
Si quieres usar `manim` a mano: `.venv/Scripts/Activate.ps1`.

## Estructura

```
├── src/animkit/       Librería compartida (importable desde cualquier escena)
│   ├── theme.py       Colores, fuentes y tiempos — fuente única de estilo
│   ├── base.py        BaseScene: escena con el tema aplicado
│   ├── components.py  Títulos, tarjetas, etc. reutilizables
│   ├── utils.py       Helpers de animación
│   └── paths.py       ROOT, ASSETS, asset("images", "x.png")
├── scenes/            Escenas, agrupadas por proyecto/vídeo
│   ├── _template.py   Plantilla para `tasks.ps1 new`
│   └── examples/
├── assets/            images/ svg/ fonts/ audio/
├── tests/             Smoke test: todas las escenas se construyen
├── media/             Salida de render (ignorado por git)
├── manim.cfg          Config de Manim del repo
├── pyproject.toml     Dependencias (rangos)
└── requirements.lock  Versiones exactas (reproducible)
```

**Convención:** una carpeta por vídeo/proyecto en `scenes/`, un archivo por sección,
varias clases `Scene` por archivo si están relacionadas. Lo que se repita entre
proyectos se sube a `animkit`.

## Tareas

| Comando | Qué hace |
|---|---|
| `./tasks.ps1 setup` | Crea `.venv` e instala desde `requirements.lock` |
| `./tasks.ps1 list` | Lista archivos y escenas |
| `./tasks.ps1 new intro/opening` | Crea `scenes/intro/opening.py` con clase `Opening` |
| `./tasks.ps1 preview <archivo> [Escena]` | Render + abre el resultado |
| `./tasks.ps1 render <archivo> [Escena] -Quality h` | Render final (`l m h p k`) |
| `./tasks.ps1 render <archivo> Escena -Gif` / `-Png` / `-Transparent` | Otros formatos |
| `./tasks.ps1 all [carpeta]` | Renderiza todas las escenas |
| `./tasks.ps1 test` | Smoke test de todas las escenas (dry run) |
| `./tasks.ps1 lint` / `format` | Ruff |
| `./tasks.ps1 freeze` | Regenera `requirements.lock` tras cambiar dependencias |
| `./tasks.ps1 clean` | Borra `media/` y cachés |
| `./tasks.ps1 doctor` | Diagnóstico del entorno |

| `./tasks.ps1 series scenes/calculo -Quality h` | Renderiza una serie **en paralelo** y la une en `renders/` |
| `./tasks.ps1 series scenes/calculo -Jobs 4` | Limita los procesos simultáneos (`-Jobs 1` = secuencial) |

Flags extra para manim: `-Extra '--fps','24'`.

## Series (videos de varios capítulos)

Una carpeta de `scenes/` con un `series.txt` es una serie: lista `archivo.py Escena`
en orden de reproducción. `tasks.ps1 series` renderiza cada escena y las une con
ffmpeg en `renders/<serie>_<resolución>.mp4`. Los tests comprueban que la playlist
apunte a escenas existentes.

**Velocidad:** el renderer de Manim (Cairo) usa un solo núcleo por escena, así que
`series` lanza varias escenas a la vez (por defecto, la mitad de los hilos de la CPU).
Cada escena escribe su log en `media/logs/series/<serie>/<Escena>.log`. Si alguna falla
por una carrera en la caché compartida de LaTeX, se reintenta sola en secuencia al final.
Cada proceso usa ~300–500 MB de RAM: baja `-Jobs` si el equipo va justo de memoria.

### Tutorial de Cálculo Diferencial (`scenes/calculo/`)

| # | Archivo | Escenas |
|---|---|---|
| 0 | `00_intro.py` | Intro |
| 1 | `01_limites.py` | LimiteIntuicion · LimitesLaterales · FormasIndeterminadas |
| 2 | `02_derivada.py` | RectaSecante · DefinicionDerivada |
| 3 | `03_reglas.py` | ReglasBasicas · ProductoCociente · ReglaCadena |
| 4 | `04_lhopital.py` | LHopitalTeorema · LHopitalEjemplos · LHopitalOtrasFormas |
| 5 | `05_analisis.py` | CrecimientoYCriticos · Concavidad |
| 6 | `06_optimizacion.py` | ProcedimientoOptimizacion · CajaSinTapa · CercaRectangular |
| 7 | `07_resumen.py` | Resumen |

## Voz en off (TTS)

`narrate()` puede además **decir** el subtítulo y esperar a que termine el audio, así que
los tiempos se ajustan solos a la voz. Se activa con `-Voice`:

```powershell
./tasks.ps1 preview scenes/calculo/00_intro.py Intro -Voice gtts
./tasks.ps1 series scenes/calculo -Quality h -Voice gtts   # -> renders/calculo_1080p60_gtts.mp4
```

- `gtts`: Google Translate TTS, español de México. Gratis; necesita internet; suena robótico.
- Sin `-Voice` (o `-Voice none`): sin voz, como siempre. Los tests nunca usan voz.
- Los audios se cachean en `media/voiceovers/`: solo se regeneran las frases que cambian.
- `animkit/speech.py` convierte la notación en palabras (`f'(x)` → "efe prima de equis",
  `h → 0` → "hache tiende a 0", `(x + h)²` → "…, todo al cuadrado"). Si una frase no suena
  bien, pasa el texto hablado explícito: `self.narrate("x² → 2x", say="equis al cuadrado pasa a dos equis")`
  o, en listas de mensajes, una tupla `("texto en pantalla", "texto hablado")`.
- Con voz, `series` hace primero una pasada en seco secuencial que genera todos los audios
  (la caché de manim-voiceover no admite escrituras concurrentes) y luego renderiza en paralelo.
- Aviso inofensivo al arrancar: "SoX could not be found". SoX solo sirve para cambiar la
  velocidad del audio, que aquí no se usa.

Para cambiar de voz (Azure, ElevenLabs, local…) basta con añadir un servicio en
`animkit/voice.py`; las escenas no cambian.

## Herramientas didácticas de `animkit`

En cualquier `BaseScene`:

- `self.chapter(n, título, sub)` — portada de capítulo
- `self.set_header(texto)` — título de sección (se transforma al cambiar)
- `self.narrate(texto)` — subtítulo inferior; espera el tiempo de lectura
- `self.write_chain(cadena, mensajes, lhs_note=..., notes=...)` — desarrollo paso a paso
- `self.dismiss(*mobs)` / `self.clear_all(keep_header=True)`

En `components` (`C`): `math`, `equation_chain` (igualdades alineadas en `=`),
`note` (anotaciones tipo `[0/0]`), `readout` (número en vivo ligado a un `ValueTracker`),
`plane` (ejes con estilo), `steps`, `bullets`, `card`, `box`, `place` (encaja en la zona útil).
Sin nombre de escena se renderizan todas las del archivo.

## Añadir dependencias

1. Añade el paquete en `pyproject.toml`.
2. `.venv/Scripts/python -m pip install -e ".[dev]"`
3. `./tasks.ps1 freeze` y commitea `requirements.lock`.

## Ejemplo de escena

```python
from manim import *
from animkit import BaseScene, components, theme

class Demo(BaseScene):
    def construct(self):
        self.play(Write(components.title_card("Hola", "subtítulo")))
        self.pause()
```
