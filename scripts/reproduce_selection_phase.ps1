param([string]$ReplayDirectory = "results/selection_phase_v1/generated/replay")
$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$replayRoot = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $ReplayDirectory))
if (Test-Path -LiteralPath $replayRoot) { throw "Replay directory must not already exist: $replayRoot" }
New-Item -ItemType Directory -Path $replayRoot | Out-Null
$allowlist = @(
    "scripts/selection_phase.py", "scripts/selection_phase.cpp",
    "scripts/selection_phase_report.py", "notes/SELECTION_PHASE.md",
    "data/derived/messages.json"
)
foreach ($relative in $allowlist) {
    $destination = Join-Path $replayRoot $relative
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
    Copy-Item -LiteralPath (Join-Path $repoRoot $relative) -Destination $destination
}
Push-Location $replayRoot
try {
    python scripts/selection_phase.py freeze
    if ($LASTEXITCODE -ne 0) { throw "Freeze failed" }
    clang++ -O3 -std=c++17 scripts/selection_phase.cpp -o results/selection_phase_v1/generated/selection_phase.exe
    if ($LASTEXITCODE -ne 0) { throw "Compile failed" }
    python scripts/selection_phase.py controls
    if ($LASTEXITCODE -ne 0) { throw "Controls failed" }
    python scripts/selection_phase.py prepare
    if ($LASTEXITCODE -ne 0) { throw "Preparation failed" }
    python -c "import subprocess; from pathlib import Path; f=Path('results/selection_phase_v1/RUN.json').open('xb'); r=subprocess.run(['results/selection_phase_v1/generated/selection_phase.exe','results/selection_phase_v1/generated/packet.txt','run'],stdout=f); f.close(); raise SystemExit(r.returncode)"
    if ($LASTEXITCODE -ne 0) { throw "Null run failed" }
    python scripts/selection_phase_report.py
    if ($LASTEXITCODE -ne 0) { throw "Report failed" }
} finally { Pop-Location }
Write-Output "Replay retained at $replayRoot. Compare counts with the committed RESULT.json."
