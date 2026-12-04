"""Renderiza una serie de escenas (en paralelo) y las une en un único video.

Una serie es una carpeta de `scenes/` con un `series.txt`:

    # comentario
    00_intro.py        Intro
    01_limites.py      LimiteIntuicion

Uso:
    python -m animkit.series scenes/calculo -q h          # paralelo (jobs automáticos)
    python -m animkit.series scenes/calculo -q h -j 1     # secuencial
    python -m animkit.series scenes/calculo --list

Cada escena es un proceso de manim independiente (Cairo usa un solo núcleo), así que
renderizar varias a la vez aprovecha toda la CPU. La salida de cada una va a
media/logs/series/<serie>/<Escena>.log. Si una escena falla en paralelo (p. ej. por
una carrera en la caché de LaTeX compartida), se reintenta sola, en secuencia, al final.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from animkit import voice
from animkit.paths import ROOT

QUALITY_DIRS = {"l": "480p15", "m": "720p30", "h": "1080p60", "p": "1440p60", "k": "2160p60"}
PLAYLIST = "series.txt"


def default_jobs() -> int:
    """La mitad de los hilos lógicos: deja margen de RAM y de CPU para el sistema."""
    return max(1, (os.cpu_count() or 2) // 2)


def read_playlist(folder: Path) -> list[tuple[Path, str]]:
    playlist = folder / PLAYLIST
    if not playlist.exists():
        raise FileNotFoundError(f"No existe {playlist}")
    entries = []
    for n, raw in enumerate(playlist.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 2:
            raise ValueError(f"{playlist}:{n}: se esperaba 'archivo.py Escena', hay {raw!r}")
        file, scene = folder / parts[0], parts[1]
        if not file.exists():
            raise FileNotFoundError(f"{playlist}:{n}: no existe {file}")
        entries.append((file, scene))
    return entries


def video_path(file: Path, scene: str, quality: str) -> Path:
    return ROOT / "media" / "videos" / file.stem / QUALITY_DIRS[quality] / f"{scene}.mp4"


def render(
    file: Path, scene: str, quality: str, log: Path | None = None, extra: list[str] | None = None
) -> Path:
    """Renderiza una escena. Con `log`, la salida de manim va a ese archivo.

    `extra`: flags adicionales para `manim render` (p. ej. --disable_caching).
    """
    cmd = [
        sys.executable,
        "-m",
        "manim",
        "render",
        f"-q{quality}",
        *(extra or []),
        str(file),
        scene,
    ]
    if log is None:
        subprocess.run(cmd, cwd=ROOT, check=True)
    else:
        log.parent.mkdir(parents=True, exist_ok=True)
        cmd[4:4] = ["--progress_bar", "none"]
        with log.open("w", encoding="utf-8") as fh:
            subprocess.run(cmd, cwd=ROOT, check=True, stdout=fh, stderr=subprocess.STDOUT)
    out = video_path(file, scene, quality)
    if not out.exists():
        raise FileNotFoundError(f"Manim no generó {out}")
    return out


def known_duration(file: Path, scene: str) -> float:
    """Duración (s) de un render previo de la escena en cualquier calidad; 0 si no hay."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return 0.0
    for q in QUALITY_DIRS:
        out = video_path(file, scene, q)
        if out.exists():
            res = subprocess.run(
                [ffprobe, "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", str(out)],
                capture_output=True, text=True,
            )  # fmt: skip
            try:
                return float(res.stdout.strip())
            except ValueError:
                continue
    return 0.0


def _tail(path: Path, n: int = 15) -> str:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join("    " + line for line in lines[-n:])


def render_all(
    entries: list[tuple[Path, str]],
    quality: str,
    jobs: int,
    log_dir: Path,
    extra: list[str] | None = None,
) -> list[Path]:
    """Renderiza todas las escenas y devuelve los videos en el orden de la playlist."""
    total = len(entries)
    results: dict[int, Path] = {}
    failed: list[int] = []

    if jobs <= 1:
        for i, (file, scene) in enumerate(entries):
            print(f"[{i + 1}/{total}] {file.name} :: {scene}", flush=True)
            results[i] = render(file, scene, quality, extra=extra)
        return [results[i] for i in range(total)]

    # Las escenas más largas primero: así ninguna larga arranca al final y alarga el total.
    order = sorted(range(total), key=lambda i: known_duration(*entries[i]), reverse=True)
    print(f"Renderizando {total} escenas con {jobs} procesos en paralelo...", flush=True)
    start = time.perf_counter()
    done = 0
    busy = 0.0  # suma de los tiempos individuales de cada escena

    def timed(file: Path, scene: str) -> tuple[Path, float]:
        t0 = time.perf_counter()
        out = render(file, scene, quality, log_dir / f"{scene}.log", extra)
        return out, time.perf_counter() - t0

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for i in order:
            file, scene = entries[i]
            futures[pool.submit(timed, file, scene)] = i
        for fut in as_completed(futures):
            i = futures[fut]
            file, scene = entries[i]
            done += 1
            elapsed = time.perf_counter() - start
            try:
                results[i], took = fut.result()
                busy += took
                print(
                    f"  [{done}/{total}] OK     {scene:<28} {took:6.1f}s  (total {elapsed:5.0f}s)",
                    flush=True,
                )
            except (subprocess.CalledProcessError, FileNotFoundError):
                failed.append(i)
                print(f"  [{done}/{total}] FALLÓ  {scene:<28} -> se reintentará", flush=True)

    for i in sorted(failed):
        file, scene = entries[i]
        log = log_dir / f"{scene}.log"
        print(f"Reintentando en secuencia: {scene}", flush=True)
        try:
            results[i] = render(file, scene, quality, log, extra)
        except (subprocess.CalledProcessError, FileNotFoundError) as exc:
            print(f"Error en {scene}. Últimas líneas de {log}:\n{_tail(log)}", file=sys.stderr)
            raise SystemExit(1) from exc

    wall = time.perf_counter() - start
    print(
        f"Render terminado en {wall:.0f}s (suma de escenas {busy:.0f}s, "
        f"aceleración ~{busy / wall:.1f}x)",
        flush=True,
    )
    return [results[i] for i in range(total)]


def prepare_voice(entries: list[tuple[Path, str]], log_dir: Path) -> None:
    """Genera (y cachea) todos los audios con una pasada en seco secuencial.

    La caché de manim-voiceover es un único cache.json que se lee, modifica y reescribe:
    con varios procesos a la vez se corrompería. Tras esta pasada, el render en paralelo
    solo encuentra audios ya cacheados y no escribe en él.
    """
    print(f"Voz '{voice.selected()}': generando audios ({len(entries)} escenas)...", flush=True)
    start = time.perf_counter()
    for i, (file, scene) in enumerate(entries, start=1):
        log = log_dir / f"{scene}.voz.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "-m", "manim", "render", "--dry_run", "-ql",
               "--progress_bar", "none", str(file), scene]  # fmt: skip
        with log.open("w", encoding="utf-8") as fh:
            res = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT)
        if res.returncode != 0:
            print(f"Error generando la voz de {scene}. Últimas líneas de {log}:\n{_tail(log)}",
                  file=sys.stderr)  # fmt: skip
            raise SystemExit(1)
        print(f"  [{i}/{len(entries)}] voz lista  {scene}", flush=True)
    print(f"Audios listos en {time.perf_counter() - start:.0f}s", flush=True)


def _audio_info(video: Path) -> tuple[int, int] | None:
    """(sample_rate, canales) de la pista de audio, o None si no tiene."""
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=sample_rate,channels", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True,
    )  # fmt: skip
    parts = res.stdout.strip().split(",")
    return (int(parts[0]), int(parts[1])) if len(parts) == 2 and parts[0] else None


def concat(videos: list[Path], output: Path) -> None:
    """Une los videos sin recodificar. Si unos tienen audio y otros no, añade silencio
    a los que no tienen (el concat de ffmpeg exige las mismas pistas en todos)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Hace falta ffmpeg en el PATH para unir los videos.")
    output.parent.mkdir(parents=True, exist_ok=True)

    infos = [_audio_info(v) for v in videos]
    reference = next((i for i in infos if i is not None), None)
    temps: list[Path] = []
    parts = list(videos)
    if reference is not None:
        rate, channels = reference
        for k, (video, info) in enumerate(zip(videos, infos, strict=True)):
            if info is None:
                silent = output.with_name(f"{output.stem}.silent{k}.mp4")
                layout = "stereo" if channels == 2 else "mono"
                subprocess.run(
                    [ffmpeg, "-y", "-loglevel", "error", "-i", str(video),
                     "-f", "lavfi", "-i", f"anullsrc=r={rate}:cl={layout}",
                     "-c:v", "copy", "-c:a", "aac", "-shortest", str(silent)],
                    check=True,
                )  # fmt: skip
                temps.append(silent)
                parts[k] = silent

    listing = output.with_suffix(".txt")
    listing.write_text("".join(f"file '{v.as_posix()}'\n" for v in parts), encoding="utf-8")
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
           "-i", str(listing), "-c", "copy", str(output)]  # fmt: skip
    try:
        subprocess.run(cmd, check=True)
    finally:
        listing.unlink(missing_ok=True)
        for t in temps:
            t.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("folder", type=Path, help="carpeta de la serie (con series.txt)")
    ap.add_argument("-q", "--quality", choices=QUALITY_DIRS, default="l")
    ap.add_argument(
        "-j", "--jobs", type=int, default=0,
        help=f"procesos en paralelo (0 = automático: {default_jobs()}; 1 = secuencial)",
    )  # fmt: skip
    ap.add_argument("--list", action="store_true", help="solo muestra la playlist")
    ap.add_argument("--no-concat", action="store_true", help="renderiza sin unir")
    args, extra = ap.parse_known_args(argv)  # lo desconocido va a manim

    folder = args.folder if args.folder.is_absolute() else ROOT / args.folder
    entries = read_playlist(folder)

    if args.list:
        for i, (file, scene) in enumerate(entries, start=1):
            print(f"{i:2d}. {file.name:<24} {scene}")
        return 0

    jobs = min(args.jobs if args.jobs > 0 else default_jobs(), len(entries))
    log_dir = ROOT / "media" / "logs" / "series" / folder.name
    voice_name = voice.selected()
    if voice_name != "none":
        prepare_voice(entries, log_dir)
    videos = render_all(entries, args.quality, jobs, log_dir, extra)

    if not args.no_concat:
        suffix = "" if voice_name == "none" else f"_{voice_name}"
        output = ROOT / "renders" / f"{folder.name}_{QUALITY_DIRS[args.quality]}{suffix}.mp4"
        concat(videos, output)
        print(f"Serie completa -> {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
