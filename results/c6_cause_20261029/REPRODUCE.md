# Reproduce step96 C6 cause and finite-m check

Use a separate checkout of the delivered commit and preserve the protocol SHA `24716b014c1a4f0371e6211672a89740f8c291154c166a73236dc2e9db228d6e` and every historical pin. Python3.12 with NumPy/SciPy and Node are sufficient; no install/download occurred. `run.py freeze` is the original pre-plant freeze and is not rerun over delivered receipts. For replay in another checkout, explicitly document root relocation and retain the same code/source/recipe hashes; do not overwrite delivered packets or receipts. Timing constants identify the original run, not portable future wall times.

Inputs are exact allowlisted paths in PROTOCOL. The historical main/pilot step93 files are in lane1, and step92 main_packets.jsonl is read from `/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029/generated/` read-only; hash and size must match the committed manifests. The9 public source books must match pins. No Eye array/map or private/historical plaintext answer is needed or permitted. Missing old packets must follow the frozen fallback recipe; this run required no fallback.

Starting with empty task-owned generated storage, retain only the protocol/hash and fresh clock anchor, then run sequentially from repository root (original Mac commands):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py references
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py validate
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/deliver.py checks
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/deliver.py report
/Users/vycdev/eyeloop/venv/bin/python -B results/c6_cause_20261029/run.py manifest
```

Oracle mismatch stops everything. Main runs only when PILOT.pass_gate is true; otherwise report `too weak to tell` and skip main. Node packet files use exclusive-create and never replace previous packets. Generator/codec/source code and the step93 C6 implementation remain unedited. The pilot256 packets, main m8 768 and main m16 256 are fresh and disjoint; saved m16 A0 is historical256. `balanced()` independently selects half EN and half FI for each cell, interleaving them, over all9books. A1 uses nine seeds per trial. A3 records accepted uniform reset decks and structural-only rejection counts. A2 uses distinct same-book offsets and independent12% substitutions after the required fork character.

Twenty independent checks and16 byte replays use seed2026102996. Median, endpoint ranks, published constants, add-one ranks, pilot Holm3 gate, fixed full64 positive control, m8 Holm3 collapse reading and descriptive m16 Holm2 reading are frozen. A1 S2 may be missing under the unchanged nonempty-prefix eligibility rule; it is never imputed. No closure/detector fit or additional Eye computation is called. `worker.cjs` has a read guard and writes exact IO receipts; PROVENANCE lists those names and hashes.

One Python controller plus one awaited `node --single-threaded --v8-pool-size=1`; numeric/UV pools1. TMPDIR, cache and bulk all live under this task's generated subtree. No writes to another clone, no step94/95 cohorts. The manifest commits exact SHA/size values for bulk jobs/packets/logs; runtime logs/timings may vary. Preserve frozen settings and every output field for byte replay.

`deliver.py ledger` is a lane1 delivery operation, not a research replay command: it folds only present pending fragments, deletes them after embedding, and updates the existing fingerprint-catalogue map node. Do not rerun it into a historical ledger. Required delivery checks:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
```

For a later-date replay, run the stages through this clock-only launcher in the separate checkout, so the historical constant in frozen run.py does not charge elapsed days. Preserve original compact receipts elsewhere in that checkout for comparison, start with empty task-owned generated storage, and create tmp/cache/logs there. The launcher changes only the in-memory timing origin and that replay copy's clock receipt; all research code and protocol pins stay byte-identical:

```python
import sys, time, datetime as dt
sys.path.insert(0, 'results/c6_cause_20261029')
import run as R
R.START = dt.datetime.now(dt.timezone.utc)
for name in ('tmp', 'cache', 'logs'):
    (R.GEN / name).mkdir(parents=True, exist_ok=True)
R.save('CLOCK_BASE.json', dict(start_utc=R.START.isoformat(), initial_seconds=0,
                             monotonic_ns=time.monotonic_ns(), rule='fresh replay clock'))
(R.OUT / 'CLOCK.jsonl').write_text('')
R.oracles()
R.references()
R.pilot()
if R.read('PILOT.json')['pass_gate']:
    R.main()
R.validate()
R.manifest()
```

The artifact check must follow staging; stage only compact owned receipts/scripts/report/ledger/map and pending deletions, never ignored generated data. Fetch origin/main at start and again before delivery; push origin main, pulling with rebase on rejection. Keep all git work charged to the same cap.
