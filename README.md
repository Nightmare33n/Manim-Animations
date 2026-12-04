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

Flags extra para manim: `-Extra '--fps','24'`.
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
