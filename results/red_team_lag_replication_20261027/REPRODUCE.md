# Independent replication commands

Windows, existing Python 3.12 standard library, clang++17-compatible compiler,
Git. No dependency download or installation. Only the two new scripts implement
the experiment; no historical experiment code is imported or executed.

This recorded run starts 2026-10-27 20:20:00 UTC and has a 10,800-second measured
awake cap. Do not restart that clock as if it were the same campaign. A new
authorized replay needs its own output folder/clock and must preserve the
recorded receipts. The original initial clock sample and conservative pre-sample
charge are retained in CLOCK.jsonl.

Set process-local temporary/cache paths before Python or compilation:

```powershell
$env:TEMP = Join-Path $PWD 'results/red_team_lag_replication_20261027/generated/tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $PWD 'results/red_team_lag_replication_20261027/generated/pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

Read-only ignored inputs use these exact main-checkout paths:

```text
C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle/results/near_class_replication_20261025/generated/CORPUS_en.json
C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle/results/near_class_replication_20261025/generated/CORPUS_fi.json
C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle/results/near_class_replication_20261025/generated/CONTROL_ORACLES.json
C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle/results/near_class_hybrid_20261025/generated/CONTROL_ORACLES.json
```

SCOPE.json pins their bytes. `data/derived/messages.json` supplies the already
published Eye values; `.values[1:]` removes c0. The only historical statistics
comparison file is `results/near_class_cycle_view_20261026/EYE_SPECTRUM.csv`.
Definition notes/protocols are enumerated in SCOPE.json. No recovery-evaluator
answer, private fixture or broad ignored-directory search is required.

Stage order and seeds are implemented in the new controller:

```powershell
python -B scripts/red_team_lag_replication_20261027.py setup
python -B scripts/red_team_lag_replication_20261027.py build
python -B scripts/red_team_lag_replication_20261027.py eye
python -B scripts/red_team_lag_replication_20261027.py power
python -B scripts/red_team_lag_replication_20261027.py source_audit
python -B scripts/red_team_lag_replication_20261027.py precision
python -B scripts/red_team_lag_replication_20261027.py null_controls
python -B scripts/red_team_lag_replication_20261027.py rejection_check
python -B scripts/red_team_lag_replication_20261027.py summary
python -B scripts/red_team_lag_replication_20261027.py verify
```

The source-audit stage preserves the initial unrelated-word-start continuation
cohort, reconstructs the supplied controls' natural-base source, declares its
fresh protocol, and generates the separate natural-base cohort. Neither cohort
is silently regraded. Some original Finnish human-readable fields require a
reversible CP1252/UTF8 display repair for this provenance audit; numeric arrays
are used for encryption throughout.

The initial native source was later extended with the independent exit-order
rejection sampler and additional finite controls; existing Wilson, counting and
screen formulas were unchanged. IMPLEMENTATION_PINS.json records the earlier
working pins; final pins and exact default-mode replay appear in VERIFICATION.json.
The final controller also adds summary/closeout stages without changing seeds.

The master seed is 20261027202000. Initial plant offsets are 100000 for the
83-cycle, 10000 for Finnish, plus case index0..79; indices64..79 use independent
continuations. The natural-base cohort adds5000000 and uses indices0..63.
Native per-packet seeds are stored in each compact case receipt. Each screen
uses mt19937_64, a uniform bounded integer distribution and standard shuffle;
bitwise RNG reproduction uses the same C++ standard-library implementation.
Opening cutoffs, source law, alpha and null sample sizes are explicit in
PROTOCOL.json and SOURCE_AUDIT.json. Fresh ranks need not equal historical ranks.

Summary compacts POWER.json while retaining its full native-detail form as
ignored generated/POWER_FULL.json. Every packet, newly supplied key/plaintext,
binary and full native result stays under this run's ignored generated/ folder.
GENERATED_MANIFEST.json records exact file sizes and SHA-256 hashes.

Closeout checks only owned outputs, preserved input pins and unchanged shared
files; no research-map build writes shared artifacts. Required staged check:

```powershell
python -B scripts/check_artifact_budget.py
git diff --cached --check
git commit -m "Independently replicate near-class lag and adjacency results"
git push -u origin side/replag
```
