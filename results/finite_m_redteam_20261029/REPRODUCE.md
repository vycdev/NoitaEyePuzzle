# Reproduce step98

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane2`. Python3.12 with NumPy/SciPy and Node are sufficient; no installation/download is needed. All primary logic is fresh Python; only the optional post-seal diagnostic imports the pre-step82 implementations (steps75/76 and dependencies). No step82–97 script is imported or copied.

The committed PROTOCOL.json is authoritative; SHA256 is in PROTOCOL.sha256. MAIN_COMMITMENT.json pins the primary implementation before Stage4. DIAGNOSTIC_PROTOCOL.json freezes the subsequent component crossover and pins the original main outputs. The existing CLOCK.jsonl remains the original run's clock: reproductions should use a new authorized task directory/start rather than extending an expired run or rewriting the original freeze. The commands below describe the original sequence; they overwrite only step98-owned outputs and therefore should run in a separate reproduction checkout if preservation is required.

```sh
cd /Users/vycdev/code/NoitaEyePuzzle-lane2
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/results/finite_m_redteam_20261029/generated/"
export XDG_CACHE_HOME="$PWD/results/finite_m_redteam_20261029/generated/cache"
python scripts/finite_m_redteam_20261029.py scorer
python scripts/finite_m_redteam_20261029.py validate
python scripts/finite_m_redteam_20261029.py pilot
python scripts/finite_m_redteam_20261029.py main
python scripts/finite_m_redteam_20261029_verify.py physical
python scripts/finite_m_redteam_20261029_verify.py diagnostic
python scripts/finite_m_redteam_20261029_report.py
python scripts/finite_m_redteam_20261029.py manifest
```

The scorer command accesses `data/derived/messages.json` for the explicitly authorized deterministic b/S2/drop recount only. It excludes c0 exactly once and saves only the authorized measurements/per-pair arithmetic, never the Eye packet. Do not run it for unrelated research or without equivalent authorization. Its three preparatory schema/range inspections from the original interactive run are not needed for reproduction.

Saved synthetic inputs are exactly:

- `results/finite_m_card_s2_20261029/generated/main_packets.jsonl`
- `results/finite_m_card_s2_20261029/generated/main_scores.jsonl`
- `results/finite_m_refine_20261029/generated/main_packets.jsonl`
- `results/finite_m_refine_20261029/generated/main_scores.jsonl`
- Their committed GENERATED_MANIFEST.json files authenticate every historical byte read.

If all old packets are missing, the original Stage1 requirement permits the Eye-only recount, but the saved-packet oracle cannot be credited again. The committed SAVED_BASELINES.json already contains the1280 per-packet b/S2 reference values needed for the main comparison; preserve it before any scorer rerun without old packets, since that command rebuilds the baseline from available saved files. The original run had all1280 packets available.

The nine exact public-book paths, lengths and hashes are in PROTOCOL.json. Read them under `/Users/vycdev/code/NoitaEyePuzzle/`, never write to that clone. BOOKS.json pins original bytes and normalized code arrays; NORMALIZATION_CHECK.json additionally confirms that all nine normalized text strings match the historical normalizer. No other ignored historical input is needed.

All seeds use SHA256 of JSON `[98000000, stage, trial, stream]` and Python's `random.Random` integer seeding. Stream names and draw rules are in code and protocol. Validation base98000000:8 trials each m8/m12/m20/full. Pilot base98010000:64 each m8/m20/full. Main base98100000:256 each m8/m12/m16/m20. Diagnostic base98200000:64 per m, two sources×two keys. Increasing IDs select n/2EN and n/2FI with book=trial%9; source draws pair across laws, never replace a draw.

Primary output contains supplied planted plaintext/key packets in ignored generated/, plus compact scalar/summary receipts. The optional diagnosis exports256 old-source/old-key controls and scores1024 crossover combinations, with the same fresh scorer/encoder. It does not change the primary cohort or frozen reading. The diagnostic worker guards against Eye/scratch reads and all writes outside this task directory; DIAGNOSTIC_OLD_IO.json lists imported module hashes and reads. All imported historical modules predate step82.

`physical` validates32 physical shuffle/swap transcripts, independently recomputes every primary scalar/return on all1024 main packets with NumPy, and exactly replays two original packets. `report` rechecks normalization, language/book/key allocation, and frozen protocol/primary code hashes. `manifest` records exact size/SHA256 for every task-generated file. Compact provenance reflects actual original seeds/times; reproductions may have different metadata and clocks even when scientific packet arrays match.

No structure/closure, C6, action-shape/two-regime, Eye fitting, unknown-key recovery or recovery-gate step occurs. No shared ledger/map files are written; only notes/pending/step98_IDEAS_ROWS.md is generated for lane1.
