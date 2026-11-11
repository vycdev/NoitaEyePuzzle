# PDSHAPE1308 reproduction

One scientific worker and one numerical thread. Python is `/Users/vycdev/eyeloop/venv/bin/python`; NumPy, SciPy and clang++ are used. No installation or download was needed in the original run. All new bulk, temporary and cache files are confined to `generated/ps1308/`.

The exact commands executed, in order, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308.py stage0
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308.py references
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308_verify.py
/Users/vycdev/eyeloop/venv/bin/python scripts/ps1308_close.py
```

`ps1308_common.py` charges every UTC second since the conservative original start, 2026-11-11T07:09:20Z, against 9,000 seconds. Original clocks and scientific receipts must be preserved. For a later archival replay in a separate checkout, reset only the in-memory clock before importing the runner; do not change the frozen sampler, source models, statistic, seeds or decision rule:

```sh
PYTHONPATH=scripts /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import datetime as dt
import ps1308_common as clock_module
clock_module.START = dt.datetime.now(dt.timezone.utc)
import ps1308 as run
run.stage0()
run.freeze()
run.references()
run.pilot()
import ps1308_verify as audit
audit.run()
PY
```

The two independent numerical audit and closeout scripts were added after the scientific freeze; they neither generate scientific plants nor change the frozen settings. Their final pins are in `FINAL_CODE_PINS.json`. The closeout script is intended for the first delivery: it inserts fact 56 and must not be rerun over an existing fact 56. It preserves full sample-audit receipts under ignored `raw_receipts/`, replacing long field lists with compact checks in committed receipts.

Inputs are exact allowlisted public ciphertext, the existing 1274 TIES cells, selected 1279 S3 geometry and predecessor source/code metadata. `INPUT_PINS.json` and `STAGE0.json` record exact checks. The original run required the read-only 1306 generated public corpora, geometry and explicitly named seeded samples/binaries; all were present. For restoring that predecessor's public inputs in an archival checkout, follow its committed `results/pdties_1306_20261111/REPRODUCE.md` and source URL/hash metadata. Do not substitute another book. No private fixture, historical unknown-plaintext answer or 1298 reserved work is an input.

The runner builds an owned native copy, leaving predecessor code and generated storage untouched. Seeds are `1308000000000 + phase*10000000000 + language*1000000000 + model*100000000 + packet_index`; key seeds additionally add `(law_index+1)*1000000000000`. Phases are training10, calibration20, pilot30 and reserved main40. Language is EN0/FI1; law order is C0nd/L1249/W4/W8/W16; model indices and the complete 354-arm ordering are frozen in `PROTOCOL.json`. Corpus book alternates by packet-index parity. Source/key streams across stages are disjoint; cross-arm pairing is allowed and Holm does not require independent arms.

Each `.bin` contains little-endian uint16 arrays `[packet,16_marginals,agreement_or_true]`; each `.joint` contains `[packet,4_distance_bins,4_run_bins]` uint16 cell counts. Run length is measured before excluding any same-selected-class observations; 17 is the Eye count, not a fixed per-plant mask size. `.npz` files hold fitted metrics and pilot raw/Holm values; `PILOT_CROSS.csv` gives all rejection counts out of ten. `BULK_MANIFEST.json` commits generated file sizes/hashes. Wall-clock/log metadata changes on replay; seeded arrays, sample scientific payloads, counts and pilot decisions reproduce.

If the required source-power check fails, main and new Eye joint scoring remain unrun. Their unavailable p-values must never be substituted with zero. A field/resume skeleton, changed-source precision and random class-merger controls are authorized only after verdict A, which this run does not issue. The owner recovery gate is unchanged and unused.
