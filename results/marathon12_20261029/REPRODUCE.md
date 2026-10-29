# Step124 reproduction

Use the delivery commit, Python3.12 in `/Users/vycdev/eyeloop/venv`, SciPy and Node on the owner-declared never-sleep Mac. No additional package or download is required. The nine exact public-source books must exist at the lane1 paths in `protocol.json`; they are read-only and SHA-checked by the unchanged loader. The one lane1 C6 source module is also pinned. No Eye files are needed or permitted.

Original stage commands, run serially from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/freeze.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/run.py screen
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/run.py confirm
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/run.py validate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/audit_saved.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/deliver.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/finalize.py
```

Do not rerun those original commands over historical receipts. The original clock deliberately expires and packet/score files use exclusive creation. Use a new ignored directory and fresh reproduction clock instead:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon12_20261029/reproduce.py replay124
```

Choose a different unused simple name for another replay. `reproduce.py` invokes the original worker bytes with a separate output directory, preserving all original artifacts. It reruns the pilot, respects its STOP rule, screens/confirms only if passed, independently validates, and compares the complete PILOT/SCREEN/CONFIRM objects to the original. It does not rerun delivery or write notes/pending. It was syntax-checked but not executed as an additional full repeat during the research run; the original run verified18 exact same-seed complete packets and44 independent saved-packet check invocations.

All fresh trials are in namespace124,000,000. Pilot begins124010000:32 per POS/TC/M16. Screen begins124100000:64 per W1/W3/B4/T1/O1/O3/TC/M16. Confirmation begins124200000:256 per O3/O1/TC/M16. The `balanced()` allocator interleaves half EN (`trial%9<3`) and half FI and includes all9books. SHA256 compact JSON `[124000000,tags...]`, first32bits little-endian, seeds the existing Mulberry32 for extra keys. The unchanged m16 factory uses fresh124 trial numbers. POS andTC share the same keyed124TC draw exactly; all cells share each base-source draw. No draw is replaced by a score.

Parameters, toy calculation, legal action rejection, complete decoding and all thresholds are in `protocol.json` and frozen worker/controller bytes. Every scientific dependency/source/card pin is verified before stages. `IMPORT_PIN_ADDENDUM.json` discloses one later-pinned unused legacy LAWS metadata import, not a retroactive protocol rewrite. The active inputs on the tested paths are otherwise prefrozen. It does not change a model, seed, score or reading.

One Python controller awaits one `nice -n10` single-thread Node worker, all numerical/UV pools1; no detached helper. Bulk packets, plaintext/key records, jobs, caches and logs are ignored under this task's generated directory and pinned by GENERATED_MANIFEST. Same-seed replays are not fresh cases, blind recovery or recovery-gate credit. Final frozen reading is WEAK because both confirmed models under-return despite good card-v2 structure and late median E8.
