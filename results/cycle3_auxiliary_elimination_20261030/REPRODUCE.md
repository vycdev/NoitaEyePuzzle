# Step 469 reproduction

Python 3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, PySAT 1.9.dev17,
CaDiCaL195; no installs. Set numerical pools to one (the script sets these
before imports). Run one stage at a time, with one scientific child at a time.
All paths below are relative to the repository root.

The complete original stages (fresh run only, in a clean task-owned directory;
these commands perform new searches and cannot reproduce recorded wall times):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_auxiliary_elimination_20261030/experiment.py prepare
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_auxiliary_elimination_20261030/experiment.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_auxiliary_elimination_20261030/experiment.py main
```

The pilot PASS receipt is required before main. The source is hard-pinned to
this run's start/deadline and does not silently extend it. For a later fresh run,
copy to a separately authorized namespace and update its clock; that is a new
experiment, not a reconstruction of these measurements.

With the manifested original ignored raw outputs present, verify the frozen
source, regenerate packets and CNFs, re-audit all auxiliary/physical witnesses,
rebuild paired counts and numerical prose in a destination that does not exist:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/cycle3_auxiliary_elimination_20261030/final_verify.py results/cycle3_auxiliary_elimination_20261030/generated/another_empty_rebuild
```

This command performs zero SAT searches. It additionally parses every generated
DIMACS file, checks a closed variable/clause saving formula, independently reduces
statuses/times/exact keys and checks the note's numerical block. It rejects a
rehashed altered report. Its destination must be inside this task's generated/.
Do not silently regenerate missing solver outputs by running searches. If ignored
bulk is absent, deterministic packet/encoding regeneration remains possible from
the frozen source and seeds, but recorded witness/timing validation needs those
manifested outputs. Compact receipts do not pretend otherwise.

`baseline_274.py` is byte-identical to the permitted 274 scientific script,
SHA-256 8ee8944ec4d97b2810adc6c0ff583595b5ec52edaf11a71ee86599c58e4d6d8e.
It is imported only from owned storage; its historical module-level clocks and
drivers are never called. `experiment.py` applies the explicitly frozen textual
scientific transformation and common instrumentation to its `_solve` function.
`physical_audit.py` does not import the encoder/generator. The main report and
paired table are derived from the sealed raw outputs, not copied historical keys.

Bulk packets, evaluator answers, CNFs, witnesses, logs, route mutants and empty
reconstructions are ignored and listed by SHA-256/size in GENERATED_MANIFEST.json.
No shared source, ledger, map, README or AGENTS file is changed.
