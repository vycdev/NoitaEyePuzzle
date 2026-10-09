param([string]$ReplayDirectory = "results/selection_phase_v2/generated/replay")
$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$replayRoot = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $ReplayDirectory))
if (Test-Path -LiteralPath $replayRoot) { throw "Replay directory must not exist: $replayRoot" }
New-Item -ItemType Directory -Path $replayRoot | Out-Null
$allowlist = @(
    "scripts/selection_phase.py", "scripts/selection_phase.cpp", "scripts/selection_phase_report.py",
    "scripts/selection_phase_modular.py", "scripts/selection_phase_modular.cpp",
    "notes/SELECTION_PHASE.md", "notes/SELECTION_PHASE_CORRECTION.md",
    "data/derived/messages.json", "results/selection_phase_v1/RESULT.json"
)
foreach ($relative in $allowlist) {
    $destination = Join-Path $replayRoot $relative
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
    Copy-Item -LiteralPath (Join-Path $repoRoot $relative) -Destination $destination
}
Push-Location $replayRoot
try {
    python scripts/selection_phase.py freeze
    if ($LASTEXITCODE -ne 0) { throw "Original source freeze failed" }
    clang++ -O3 -std=c++17 scripts/selection_phase.cpp -o results/selection_phase_v1/generated/selection_phase.exe
    if ($LASTEXITCODE -ne 0) { throw "Original compile failed" }
    python scripts/selection_phase.py controls
    if ($LASTEXITCODE -ne 0) { throw "Original controls failed" }
    python scripts/selection_phase.py prepare
    if ($LASTEXITCODE -ne 0) { throw "Unchanged packet preparation failed" }
    python scripts/selection_phase_modular.py freeze
    if ($LASTEXITCODE -ne 0) { throw "Corrected freeze failed" }
    clang++ -O3 -std=c++17 scripts/selection_phase_modular.cpp -o results/selection_phase_v2/generated/selection_phase_modular.exe
    if ($LASTEXITCODE -ne 0) { throw "Corrected compile failed" }
    python scripts/selection_phase_modular.py controls
    if ($LASTEXITCODE -ne 0) { throw "Corrected controls failed" }
    python -c "import subprocess; from pathlib import Path; f=Path('results/selection_phase_v2/RUN.json').open('xb'); r=subprocess.run(['results/selection_phase_v2/generated/selection_phase_modular.exe','results/selection_phase_v1/generated/packet.txt','run'],stdout=f); f.close(); raise SystemExit(r.returncode)"
    if ($LASTEXITCODE -ne 0) { throw "Corrected null run failed" }
    python scripts/selection_phase_modular.py report
    if ($LASTEXITCODE -ne 0) { throw "Corrected report failed" }
} finally { Pop-Location }
Write-Output "Replay retained at $replayRoot; original diagnostic Monte Carlo need not be rerun."
