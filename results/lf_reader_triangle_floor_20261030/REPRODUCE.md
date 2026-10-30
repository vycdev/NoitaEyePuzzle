# Step380 reproduction

Use the owner's Python3.12 venv, Node, numpy and one serial worker. No install,
download, Eye input, private fixture, or new synthetic source selection is needed.
Set numerical pools to1; the scripts set all six numerical/Node pool variables
to1 and use Node --single-threaded --v8-pool-size=1. Temporary/cache/bulk writes
stay under this directory's ignored generated/ tree. Nice+10 was denied by the
sandbox; that is recorded, without a system-setting change.

The safe full replay writes a **new, nonexistent tag directory** and compares
every regenerated science stream, summary, toy receipt and report:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/lf_reader_triangle_floor_20261030/replay_380.py unique_new_replay_tag
```

The clock guard deliberately retains this run's four-hour deadline. For a later
authorized reproduction, copy this task directory inside the repository and
set only common_380.py's START to that run's UTC start before running; keep the
scientific protocol, seeds and frozen original files untouched. The worker ROOT
must still resolve to the repository. Paths in archived receipts are historical.

Required historical saved originals are exactly:

- /Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/generated/main_packets.jsonl
- /Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/generated/main_scores.jsonl

INPUTS/PACKET_REPLAY authenticate them against370's committed GENERATED_MANIFEST.
If these ignored files are absent, the same source/key/packet/score streams can
still be rebuilt, but the historical byte comparison cannot be claimed. Do not
replace that comparison with an unrecorded assumption. Corpus reads use the
explicitly allowed /Users/vycdev/code/NoitaEyePuzzle data root and the nine BOOK_PINS
in370. All370 dependency files are exact-closure pinned; lane3 code paths map to
byte-checked lane2 tracked copies. No other clone is written.

Original order:

1. START/PROTOCOL (including tags and zero-conflict stop handling) before saved
   packet content. anatomy_380.py regenerates unchanged370 main seeds, LF4/K0
   and each own null, compares selected packet record bytes and all score fields,
   independently decodes/re-encrypts originals and records exact triangle anatomy.
2. THEORY/THEORY_FREEZE before toy_380.cjs (all short common words0–6 under24
   stated toy keys), then detector_audit_380.cjs. GEOMETRIC_TOY_FREEZE before
   geometric_toys_380.cjs (all shifted aligned subintervals through length3).
3. summarize_380.py validates the stop branch, null support provenance and
  10,000 whole-paired-group stratified bootstrap resamples (seed380030000),
   writes VERDICT and renders the note. Stage1's explicit tag gate prevents
   derived-reader/pilot/main stages;380100000/380200000 are unused.
4. replay_380.py clean_replay; closeout_380.py; stage only this task's files and
   its one note/pending handoff; check_artifact_budget.py; commit/push.

Don't rerun anatomy_380.py over its existing wx packet destination. The replay
interface is the intended non-destructive regeneration command. Its copied toy
scripts adapt only ROOT's absolute path, so fresh toy outputs stay in the new
directory. It validates the original frozen code pins after regeneration.

PAIRED.csv contains every numerical floor value per group/arm. Generated
triangle_audits.jsonl has the best triangle's three complete passage maps,
spans, guard distances/events, selected exclusions, history alignment and source
fork offsets for every original. conflicts.jsonl is correctly empty. Scores,
packet bytes, per-group anatomy and report all regenerate. GENERATED_MANIFEST
gives bulk sizes/SHA256 without committing plaintext or packet dumps.
