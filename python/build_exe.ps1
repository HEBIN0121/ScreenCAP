$ErrorActionPreference = "Stop"

if (-not (Test-Path .venv)) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv | cat
}
. .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt | cat

# Ensure DLL is present near Python sources for collection
$dllSrc = Resolve-Path ..\native\build\Release\screensnapper.dll -ErrorAction SilentlyContinue
if ($null -eq $dllSrc) {
    Write-Error "screensnapper.dll not found. Build native DLL first (native/build.ps1)."
}

$distDir = Join-Path (Get-Location) "dist"
if (-not (Test-Path $distDir)) { New-Item -ItemType Directory -Path $distDir | Out-Null }

# Locate ffmpeg
$ffmpeg = Resolve-Path ..\third_party\ffmpeg\bin\ffmpeg.exe -ErrorAction SilentlyContinue
if ($null -eq $ffmpeg) {
    Write-Warning "ffmpeg.exe not found under third_party. Run scripts/fetch_ffmpeg.ps1 or ensure ffmpeg in PATH."
}

pyinstaller --noconfirm --clean `
  --name ScreenRecorder `
  --onefile `
  --add-binary "$dllSrc;screensnapper" `
  $(if ($ffmpeg) { "--add-binary `"$ffmpeg;ffmpeg/bin`"" }) `
  --hidden-import screensnapper.capture `
  --hidden-import screensnapper.recorder `
  --hidden-import screensnapper.ui `
  main.py | cat

Write-Host "EXE built at python\\dist\\ScreenRecorder.exe"


