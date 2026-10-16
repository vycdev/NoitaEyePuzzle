Status: completed source/capability check; Eye relevance UNCLEAR, no SIGNAL.

#92 native coordinate/world-seed generator, October16,2026

The earlier70/73/74 CRC-folded Park--Miller constructions did not implement
Noita's coordinate/world-seed initializer. This check supplies a limited port
of [vitaminmoo/noita-tools at5fc3513](https://github.com/vitaminmoo/noita-tools/tree/5fc3513393dea45efabf33e57b1a61d03e6a02b8/crates/noita-rng).
That is community reverse-engineering code, not Noita developer-authored source.
The pinned release commit is dated2026-09-05 07:53:05Z, committed07:53:20Z.
MIT attribution is retained in the port. Five downloaded UTF8 source files
match the API's Git blob SHA1 values; SHA256 and sizes are in MANIFEST.json.
The downloaded Rust code/build scripts were not executed or installed.

`python scripts/noita_native_rng.py --validate` passes27 provider-vector groups:
40 coordinate-initialized draws,9 raw fixed-point draws,8 distinct seed states
and6 raw-state steps. Published targets are in the upstream game_accuracy.rs
first195 lines. Their live-game/GPU/telescope provenance is the provider's
testimony. We did not independently connect to a game, identify matching
October code, or validate their provenance. The420 local tail-fusion checks
are algebra/edge tests, not further engine vectors or exhaustive seed-map proof.

Scope: unsigned32-bit effective worldseed; integer x/y within +/-1000000;
ordinary inclusive integer ranges -100000<=lo<=hi<=100000. A singleton range
consumes one step. Fractional/out-of-range coordinates, inverted/wrapping
ranges, float/distribution calls and raw-worldseed/NG conversion are unsupported.
The map table and binary64 arithmetic are source-derived; there is no general
equivalence proof in this result. Four unsupported cases are explicitly rejected.

The first validation failed locally atg=0xffffffff: a32-entry upstream table
had been truncated to17 in the port. Restoring the trailing zero entries fixes
that boundary case. generated/EXECUTED_INITIAL_INDEXERROR.py is a reconstruction
of the first executed bytes from this sole recorded edit, not a pre-run sealed
copy; generated/EXECUTED_PORT.py preserves the final executed source. Neither
attempt accesses Eye inputs. No fitted-key or blind-test credit is claimed.

**No new Eye experiment, plaintext, key or family exclusion.** Native-RNG
substitutions for70/73/74 were rejected as the same action mechanisms with
different seed expansion. No source selects a keyword-to-worldseed/coordinate
rule or action-bank construction. Their completed results remain unchanged.
This source may be used if an independently motivated rule supplies those
missing inputs; it does not justify another word/seed/frame menu.

Reproduce with Python3.12 standard library. Restore the5 ignored upstream
files from the pinned revision first; this PowerShell recipe uses only the
committed exact index, then validation verifies their Git blob hashes:

```powershell
$rngIndex = Get-Content -LiteralPath results/native_rng_source_20261016/UPSTREAM_INDEX.json -Raw | ConvertFrom-Json
foreach ($rngFile in $rngIndex.files) {
    $rngTarget = Join-Path (Get-Location) $rngFile.path
    New-Item -ItemType Directory -Path (Split-Path -Parent $rngTarget) -Force | Out-Null
    $rngUrl = 'https://raw.githubusercontent.com/vitaminmoo/noita-tools/' + $rngIndex.revision + '/' + $rngFile.upstream_path
    Invoke-WebRequest -Uri $rngUrl -OutFile $rngTarget
}
python scripts/noita_native_rng.py --validate
```

Run validation in a fresh checkout/result copy to preserve the dated receipt.
No Steam credentials, private fixture, bulk raw/results search, run_all,
external posting, research-map node or Tier2 review was used.
