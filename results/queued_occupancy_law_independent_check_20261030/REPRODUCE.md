# Reproduction and input boundary

Use `/Users/vycdev/eyeloop/venv/bin/python -B` (Python3.12, standard library
only). The interactive shell did not resolve `python`, so all retained
commands use this absolute interpreter. No installation or download is needed.
No multiprocessing, numerical library or background helper is used. The runner
and consumer pin six numerical-thread variables to1 before their imports.

All paths below are relative to this task directory. A fresh reproduction
must use a new owned directory and replace START with its actual UTC start;
the historical START constant must not be presented as a fresh runtime clock.
The original task deadline is 2026-10-30T12:51:16Z. UTC elapsed is charged
conservatively as awake time. The `generated/` tree is ignored and manifested.

In order, with no concurrent numerical workers:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B run635.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B run635.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B consumer635.py pilot generated/pilot_rebuild
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B run635.py forecast
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B run635.py full
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B consumer635.py full generated/full_rebuild
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B deliver635.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B run635.py finalize
```

The consumer refuses an existing output destination. It reads serialized
keys and integer success histograms, constructs literal reader-window
weights and rational transition matrices without importing the runner,
reconstructs occupancy summaries, and compares every serialized discrepancy.
It physically replays a fixed six positions per N (first, second, one-third,
half, penultimate, last), every reported boundary and mutation witness, and
every discrepant record if one exists. Its physical engine distributes cards
by rotation and destination swaps, and enumerates separate full words per lag.

Each path histogram entry counts successful literal words with a given number
of ones among the d prehistory and ell suffix letters. Fork letters are fixed
conditioning variables, excluded from the weights. Histograms are counted once
per prefix, with no multiplicity from unobserved future letters. Reweight a bin
k by u0^(d+ell-k)*u1^k/(u0+u1)^(d+ell). The full key list and records are
stored in `generated/full_keys.jsonl` and `generated/full_paths.jsonl`.
All maximal words are represented by this exhaustive prefix tree; no random
sampler or PRNG is used.

Exact scope is recorded before computation in PROOF.md. The retained pilot
uses N7 keys0,1,17,18,161,323, both forks and the entire delay/weight/lag panel.
The full panel includes those keys; this is not a blind selection study.
The pilot must establish implementation/reconstruction and mutation sensitivity;
scientific disagreement is a result, not a sign-dependent pilot gate. An initial
completed pass had an unused no-discrepancy assertion in its pilot. That workflow
error was removed; the entire same-domain pilot/full/consumer sequence was
repeated after correction. Only this repeated pass is the retained pipeline.
The first completed pass is preserved under `generated/excluded_pre_gate_fix/`,
without a blindness or fresh-data claim. Forecast requires the independent
integrity audit, not a scientific sign.

Owned paths are this entire task directory, the named report and
`notes/pending/step635_IDEAS_ROWS.md`. Read allowlist: AGENTS.md; the named
step621 report, THEORY.md, worker621.cjs, controls621.cjs, REPRODUCE.md,
reused611/machines599.cjs and constructions599.cjs; targeted IDEAS and
research-map novelty consultation; .gitignore; artifact-budget checker;
and this task's outputs. Repository Git metadata is used for delivery.
No step632 artifact, Eye data, private fixture, historical answer, source
corpus, game data, other process, login or external research post is used.

Two logging exceptions, each fixed once, are retained in REPAIR.json and
`generated/failed_harness1/`, `generated/failed_harness2/`. Their excluded
receipts are manifested. The numerical model and declared full panel were
unchanged. The additional pilot-gate correction and one complete same-domain
rerun are also documented. A scientific counterexample would remain a
counterexample; the first pass's zero discrepancies were never regraded.

Delivery from the repository root stages only these owned files, then runs:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/check_artifact_budget.py
git diff --cached --check
```

The task-local documentation checker validates local links and exact summary
counts. The shared research-map build and shared-ledger writes are expressly
reserved for lane1 and are not run here.
