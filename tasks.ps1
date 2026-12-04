<#
.SYNOPSIS
  Tareas del repo de animaciones Manim. Todo corre dentro de .venv (nada global).

.EXAMPLE
  ./tasks.ps1 setup
  ./tasks.ps1 list
  ./tasks.ps1 render scenes/examples/hello.py Hello -Quality h
  ./tasks.ps1 preview scenes/examples/formulas.py Pythagoras
  ./tasks.ps1 new intro/opening
  ./tasks.ps1 series scenes/calculo -Quality h            # paralelo, jobs automáticos
  ./tasks.ps1 series scenes/calculo -Quality h -Jobs 4    # limitar procesos
  ./tasks.ps1 series scenes/calculo -Quality h -Voice gtts  # con voz en off
  ./tasks.ps1 preview scenes/calculo/00_intro.py Intro -Voice gtts
  ./tasks.ps1 test
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('setup', 'render', 'preview', 'all', 'series', 'list', 'new', 'test', 'lint', 'format', 'freeze', 'doctor', 'clean', 'help')]
    [string]$Task = 'help',

    [Parameter(Position = 1)] [string]$Target,
    [Parameter(Position = 2)] [string]$Scene,

    # l=480p15  m=720p30  h=1080p60  p=1440p60  k=2160p60
    [ValidateSet('l', 'm', 'h', 'p', 'k')] [string]$Quality = 'l',
    [switch]$Gif,          # exportar como GIF
    [switch]$Png,          # solo último frame como PNG
    [switch]$Transparent,  # fondo transparente (.mov)
    [int]$Jobs = 0,        # series: procesos en paralelo (0 = auto, 1 = secuencial)
    [ValidateSet('none', 'gtts')] [string]$Voice = 'none',  # voz en off (TTS)
    [string[]]$Extra = @() # flags extra para `manim render`
)

$ErrorActionPreference = 'Stop'
$Root = $PSScriptRoot
$Venv = Join-Path $Root '.venv'
$Py = Join-Path $Venv 'Scripts/python.exe'
$Lock = Join-Path $Root 'requirements.lock'
$PythonVersion = '3.13'

Set-Location $Root  # manim.cfg se lee desde el cwd
$env:ANIMKIT_VOICE = $Voice  # lo leen BaseScene y series (solo afecta a este proceso)

function Assert-Venv {
    if (-not (Test-Path $Py)) { throw "No existe .venv. Ejecuta primero: ./tasks.ps1 setup" }
}

function Invoke-Py {
    & $Py @args
    if ($LASTEXITCODE -ne 0) { throw "Falló: python $($args -join ' ')" }
}

function Get-RenderArgs([bool]$Preview) {
    if (-not $Target) { throw 'Falta el archivo. Ej: ./tasks.ps1 render scenes/examples/hello.py Hello' }
    $a = @('-m', 'manim', 'render', "-q$Quality")
    if ($Preview) { $a += '-p' }
    if ($Gif) { $a += @('--format', 'gif') }
    if ($Png) { $a += '-s' }
    if ($Transparent) { $a += '-t' }
    $a += $Extra
    $a += $Target
    if ($Scene) { $a += $Scene } else { $a += '-a' }  # sin escena -> todas las del archivo
    return $a
}

switch ($Task) {
    'setup' {
        if (-not (Test-Path $Py)) {
            Write-Host "Creando .venv con Python $PythonVersion..." -ForegroundColor Cyan
            & py "-$PythonVersion" -m venv $Venv
            if ($LASTEXITCODE -ne 0) { throw "No se pudo crear .venv (¿Python $PythonVersion instalado? 'py -0p')" }
        }
        Invoke-Py -m pip install --quiet --upgrade pip
        if (Test-Path $Lock) {
            Write-Host 'Instalando versiones fijadas (requirements.lock)...' -ForegroundColor Cyan
            Invoke-Py -m pip install --quiet -r $Lock
            Invoke-Py -m pip install --quiet --no-deps -e .
        } else {
            Invoke-Py -m pip install --quiet -e '.[dev]'
        }
        Write-Host 'Listo. Prueba: ./tasks.ps1 doctor' -ForegroundColor Green
    }

    'render' { Assert-Venv; $a = Get-RenderArgs $false; Invoke-Py @a }
    'preview' { Assert-Venv; $a = Get-RenderArgs $true; Invoke-Py @a }

    'all' {
        # Renderiza todas las escenas del repo (o de una carpeta: ./tasks.ps1 all scenes/intro)
        Assert-Venv
        $dir = if ($Target) { $Target } else { 'scenes' }
        Get-ChildItem $dir -Recurse -Filter *.py | Where-Object { -not $_.Name.StartsWith('_') } | ForEach-Object {
            Write-Host "-> $($_.FullName)" -ForegroundColor Cyan
            Invoke-Py -m manim render "-q$Quality" @Extra $_.FullName -a
        }
    }

    'series' {
        # Renderiza la playlist <carpeta>/series.txt en orden y la une en renders/
        Assert-Venv
        if (-not $Target) { throw 'Uso: ./tasks.ps1 series scenes/<carpeta> [-Quality h]' }
        Invoke-Py -m animkit.series $Target -q $Quality -j $Jobs @Extra
    }

    'list' {
        Get-ChildItem (Join-Path $Root 'scenes') -Recurse -Filter *.py |
            Where-Object { -not $_.Name.StartsWith('_') } | ForEach-Object {
                $rel = (Resolve-Path -Relative $_.FullName) -replace '\\', '/'
                $classes = Select-String -Path $_.FullName -Pattern '^class\s+(\w+)\s*\(' |
                    ForEach-Object { $_.Matches[0].Groups[1].Value }
                Write-Host $rel -ForegroundColor Cyan
                $classes | ForEach-Object { Write-Host "    $_" }
            }
    }

    'new' {
        if (-not $Target) { throw 'Uso: ./tasks.ps1 new <carpeta/archivo> [NombreClase]' }
        $rel = $Target -replace '\.py$', ''
        $file = Join-Path $Root "scenes/$rel.py"
        if (Test-Path $file) { throw "Ya existe: $file" }
        $name = if ($Scene) { $Scene } else {
            ((Split-Path $rel -Leaf) -split '[_\-\s]+' | ForEach-Object { $_.Substring(0, 1).ToUpper() + $_.Substring(1) }) -join ''
        }
        New-Item -ItemType Directory -Force (Split-Path $file) | Out-Null
        (Get-Content (Join-Path $Root 'scenes/_template.py') -Raw) `
            -replace '(?s)^""".*?"""\s*', '' `
            -replace '__SCENE__', $name | Set-Content -NoNewline -Encoding utf8 $file
        Write-Host "Creado scenes/$rel.py (clase $name)" -ForegroundColor Green
        Write-Host "Preview: ./tasks.ps1 preview scenes/$rel.py $name"
    }

    'test' { Assert-Venv; Invoke-Py -m pytest @Extra }
    'lint' { Assert-Venv; Invoke-Py -m ruff check src scenes tests; Invoke-Py -m ruff format --check src scenes tests }
    'format' { Assert-Venv; Invoke-Py -m ruff check --fix src scenes tests; Invoke-Py -m ruff format src scenes tests }

    'freeze' {
        Assert-Venv
        $lines = & $Py -m pip freeze --exclude-editable 2>$null
        $header = "# Generado por ./tasks.ps1 freeze — versiones exactas del entorno. No editar a mano."
        @($header) + $lines | Set-Content -Encoding utf8 $Lock
        Write-Host "requirements.lock actualizado ($($lines.Count) paquetes)" -ForegroundColor Green
    }

    'doctor' {
        Assert-Venv
        Write-Host "Python : $(& $Py --version)"
        Write-Host "Manim  : $(& $Py -c 'import manim; print(manim.__version__)')"
        Write-Host "Venv   : $(& $Py -c 'import sys; print(sys.prefix)')"
        foreach ($tool in 'latex', 'dvisvgm', 'ffmpeg') {
            $cmd = Get-Command $tool -ErrorAction SilentlyContinue
            $status = if ($cmd) { "OK  ($($cmd.Source))" } else { 'NO ENCONTRADO' }
            Write-Host ('{0,-7}: {1}' -f $tool, $status)
        }
        Write-Host '(latex/dvisvgm solo hacen falta para Tex/MathTex; ffmpeg es opcional, manim usa PyAV)' -ForegroundColor DarkGray
    }

    'clean' {
        foreach ($p in 'media', '.pytest_cache', '.ruff_cache') {
            $full = Join-Path $Root $p
            if (Test-Path $full) { Remove-Item -Recurse -Force $full; Write-Host "Borrado $p" }
        }
        Get-ChildItem $Root -Recurse -Directory -Filter __pycache__ |
            Where-Object { $_.FullName -notlike "$Venv*" } | Remove-Item -Recurse -Force
    }

    'help' { Get-Help $PSCommandPath -Detailed }
}
