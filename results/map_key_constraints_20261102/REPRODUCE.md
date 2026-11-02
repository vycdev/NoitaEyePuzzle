# Reproduce step910

Use the repository root, Python3.12 in `/Users/vycdev/eyeloop/venv/bin/python`,
numpy and python-sat (already installed), clang++17 target, one worker and all
numerical library pools1. No package installation or network fetch is required.

Do not overwrite this run. For replay copy the compact task code into a new
owned `results/<replay-name>/` directory at the same depth, create its
`generated/{tmp,cache}`, and set `STEP910_START_UTC` to the fresh declared UTC
start in ISO format. The default original start is2026-11-02T14:29:07+00:00.
No raw Eye helper exists in this task. Do not run the old adapter CLI or its
uncalled historical setup; use only these runners. All temp/cache writes are
redirected to the current task's generated directory. The declared12600-second
awake and3600 numerical-machine-second limits include all failed prechecks,
compiles and recounts, plus300 administrative seconds. Clock guards check
max(accumulated worker wall,CPU)+300. CPU.json retains failures and successes.
In a differently named replay directory delivery writes REPORT.md/PENDING.md
inside that directory, preserving the original report and pending handoff.

Original commands (replace the task directory for replay):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/run910.py positive
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/run910.py derive
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/run910.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/run910.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/recount910.py
/Users/vycdev/eyeloop/venv/bin/python -B results/map_key_constraints_20261102/deliver910.py
```

The original controls round0 failed only its fault-motif assertion before any
full-size controls were generated. The committed source is repaired round1;
replay does not deliberately reintroduce that harness mistake. The initial
stage1 assertion confused95 REAL classes with111 map-only classes; committed
derive now distinguishes both. No counter predicate was tuned to pilot data.

Trials are910000000+offset+(A-27)*1000+i, offsets0 positive,10100000 fresh
round1 controls,200000 pilot. K key trial adds10000. The retained905 key seed
hash namespace is905; source sampling is the unchanged885 namespace and759
public-book order-three Gibbs sampler, with trial+attempt*1000000 and at most
100 attempts to meet unchanged source framing. These are not unedited prose.
Toy random plants use SHA256(canonical[910,"toys",1]) first16 hex digits as an
integer. Null template/chart seeds similarly use[910,"null_template",i] and
[910,"null_charts",i]. All null pairs share the full outside-map template;
the identical null is paired across machine/alphabet cells. No readability
sampling, key score or counter-result rejection is used.

Read-only regenerated-input dependencies are exactly PINS.json: the905 and908
counter code, threaded_ancestry machine/decoder/source adapters,
marathon52/source_native878.cpp, sanitized PASSAGE_POSITIONS.json, public books
at `/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json`,
and REAL_0..127 plans in
`/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans/`.
All REAL plan files have the same pinned bytes. Never write either other clone.
No907 or909 data is needed. If the public books/plans are missing in a later
replay, regenerate from their committed public recipes in the replay's own
generated area and explicitly update paths/pins; never substitute private data.

counter905_910.py/count905_910.cpp and counter908_910.py/count908_910.cpp are
byte-identical copies of validated905/908 primitives. adapter910.py is the
prefix of908's905 adapter before its stage/ledger routines; its old CLI is
absent. The runner relocates native modules into this task directory. U6 uses
an exact existence test on one empty projected tuple, not sampled label-bank
SAT calls. U3 gives certified integer intervals, not an exact point count.
The independent baseline recount copies908's separate positive subset-DP
implementation; chart/cut recount logic is newly separate from production.

After all scientific commands, stage only this directory (excluding ignored
generated), notes/MAP_KEY_CONSTRAINTS_20261102.md and the step910 pending file;
run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py`,
commit and push origin main. Rebase/retry a concurrent push rejection. Do not
build the map or edit the shared IDEAS/README/AGENTS/research-map files.
