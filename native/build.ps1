$ErrorActionPreference = "Stop"

Write-Host "[Build] Configuring CMake..."
if (-not (Test-Path build)) { New-Item -ItemType Directory -Path build | Out-Null }
cd build

$vsGen = $true
try {
    cmake -G "Visual Studio 17 2022" -A x64 ..
} catch {
    Write-Warning "Visual Studio 2022 generator not available. Trying default generator..."
    $vsGen = $false
    cmake -DCMAKE_BUILD_TYPE=Release ..
}

if ($vsGen) {
    cmake --build . --config Release
} else {
    cmake --build .
}

Write-Host "[Build] Done. DLL at native\\build\\Release\\screensnapper.dll"



