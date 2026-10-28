# Reproduction — anchor-site crib feasibility

Python 3.12 with OR-Tools 9.15, Node, and clang++17 are required. No package was installed for this study. Use the existing public `results/near_class_replication_20261025/generated/CORPUS_{en,fi}.json` files and the two exact Kalevala text paths in `WRONG_INPUTS.json`. Their identities are in `SOURCES.json`. Never supply an Eye packet or a private fixture.

All programs accept the repository-local `NOITA_ANCHOR_CRIB_OUTPUT` override. Use a **new ignored output directory**; the programs refuse receipt/output overwrites. The default directory contains preserved historical receipts. The inputs reproduce deterministically from seed `202610281703`; capped heuristic selected keys and times can vary with scheduling. This is not a new owner recovery gate.

From the repository root, initialize a fresh replay clock and local temporary directory:

```sh
export NOITA_ANCHOR_CRIB_OUTPUT=results/anchor_site_crib_feasibility_20261028/generated/replay_1
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export NODE_OPTIONS=--v8-pool-size=1
mkdir -p "$NOITA_ANCHOR_CRIB_OUTPUT/generated/tmp" "$NOITA_ANCHOR_CRIB_OUTPUT/generated/cache" "$NOITA_ANCHOR_CRIB_OUTPUT/generated/inputs" "$NOITA_ANCHOR_CRIB_OUTPUT/generated/answers" "$NOITA_ANCHOR_CRIB_OUTPUT/generated/outputs" "$NOITA_ANCHOR_CRIB_OUTPUT/generated/logs"
export TMPDIR="$PWD/$NOITA_ANCHOR_CRIB_OUTPUT/generated/tmp"
export TMP="$TMPDIR" TEMP="$TMPDIR" PIP_CACHE_DIR="$PWD/$NOITA_ANCHOR_CRIB_OUTPUT/generated/cache"
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import json,os,time
from pathlib import Path
from datetime import datetime,timezone
out=Path(os.environ['NOITA_ANCHOR_CRIB_OUTPUT'])
with (out/'SCOPE.json').open('x') as f:
    json.dump(dict(start_utc=datetime.now(timezone.utc).isoformat(),monotonic_origin=time.monotonic(),cap_awake_seconds=14400,synthetic_only=True,eye_access=False),f)
PY
clang++ -O3 -std=c++17 scripts/anchor_site_crib_solver_20261028.cpp -o "$NOITA_ANCHOR_CRIB_OUTPUT/generated/solver"
node scripts/anchor_site_crib_data_20261028.cjs development 2
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_exact_controls_20261028.py controls
```

The development recovery commands used originally were:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_run_20261028.py development 35 development_0_full development_1_full development_0_96 development_1_96
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_run_20261028.py development_short 60 development_0_64 development_1_64 development_0_32 development_1_32 development_0_opening development_1_opening
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_audit_20261028.py development_audit development
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_audit_20261028.py development_short_audit development_short
```

Before generating a new validation cohort, write a replay protocol using the same model, budget, source law and decision rule in `PARTIAL_PROTOCOL.json`, with current source/binary hashes and the new clock. The original source versions are separately hashed in `ENVIRONMENT_CORRECTION.json`; changes after freezing only disable Python bytecode caches and add the output-directory override. The native search and its compiled executable remain exactly frozen.

```sh
node scripts/anchor_site_crib_data_20261028.cjs fresh 8
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_run_20261028.py fresh_long 180 fresh_0_96 fresh_1_96 fresh_2_96 fresh_3_96 fresh_4_96 fresh_5_96 fresh_6_96 fresh_7_96 fresh_0_64 fresh_1_64 fresh_2_64 fresh_3_64 fresh_4_64 fresh_5_64 fresh_6_64 fresh_7_64
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_run_20261028.py fresh_short 180 fresh_0_32 fresh_1_32 fresh_2_32 fresh_3_32 fresh_4_32 fresh_5_32 fresh_6_32 fresh_7_32 fresh_0_opening fresh_1_opening fresh_2_opening fresh_3_opening fresh_4_opening fresh_5_opening fresh_6_opening fresh_7_opening
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_audit_20261028.py fresh_audit fresh_long fresh_short
node scripts/anchor_site_crib_identifiability_20261028.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_wrong_20261028.py
```

Freeze the wrong-crib settings in `WRONG_PROTOCOL.json` before fitting its input packets. Exact prefix checks use 30 seconds per packet, ordered first by level `opening`, `32`, `64`, `96`, then by case `0..7`. The exact original command is:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_exact_controls_20261028.py wrong_exact 30 wrong_0_opening wrong_1_opening wrong_2_opening wrong_3_opening wrong_4_opening wrong_5_opening wrong_6_opening wrong_7_opening wrong_0_32 wrong_1_32 wrong_2_32 wrong_3_32 wrong_4_32 wrong_5_32 wrong_6_32 wrong_7_32 wrong_0_64 wrong_1_64 wrong_2_64 wrong_3_64 wrong_4_64 wrong_5_64 wrong_6_64 wrong_7_64 wrong_0_96 wrong_1_96 wrong_2_96 wrong_3_96 wrong_4_96 wrong_5_96 wrong_6_96 wrong_7_96
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_run_20261028.py wrong_full 180 wrong_0_opening wrong_1_opening wrong_2_opening wrong_3_opening wrong_4_opening wrong_5_opening wrong_6_opening wrong_7_opening
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_full_exact_20261028.py
/Users/vycdev/eyeloop/venv/bin/python scripts/anchor_site_crib_summary_20261028.py
```

Run these controllers sequentially for at most four computational workers. The original run overlapped the single exact-prefix worker with four native workers (five total). Each controller checks the same monotonic four-hour cap before stages and records checkpoints. The Mac steady clock is used; no Windows clock, wake API, power setting, sleep log or game input is needed. Stop at the cap even if a benchmark remains unfinished. Do not treat replaying the same public seeded plants as fresh independent validation.
