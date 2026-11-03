# Reproduce step 980

Use Python 3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, Apple clang++ 21,
and one numerical worker. No additional package is required. The Python helpers
set library thread limits to one and route temporary files and caches into this
task's ignored `generated/` directory.

Read-only development inputs are the exact files pinned in PINS980.json, chiefly
`/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103/generated/`.
Do not traverse another clone, follow the 977 registry's forbidden references,
or read any Eye packet. The source-only freshness check deliberately stops
before generating fresh gate plants.

In a clean reproduction checkout, run:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_pilot.py setup
TMPDIR="$PWD/results/marathon68_980_20261103/generated/tmp" clang++ -std=c++17 -O3 -dynamiclib scripts/m68_980_cross.cpp -o results/marathon68_980_20261103/generated/cross972.dylib
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_pilot.py run
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_classify.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_forms.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_verify.py
```

Publish the proposals and content-addressed menus before the formal Stage 3
precondition check. PROPOSAL_PUBLICATION980.json records this campaign's pushed
commit. The following steps record the external source-provenance blocker,
produce the side-lane handoff, and authenticate ignored bulk outputs:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_freshness.py
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_finish.py main
/Users/vycdev/eyeloop/venv/bin/python scripts/m68_980_finish.py manifest
```

For a later development replay, use a fresh task-owned output directory and a
new administrative START time in the common helper. Keep the frozen seeds,
shapes, caps, engine and menu generation rules unchanged. Existing outputs are
guarded against reruns; no replay earns fresh owner-gate credit.

Each ignored `generated/calls/*.in` is also a complete direct native replay
input. Feed it to the byte-identical sealed `generated/engine` and write the
result to a new owned filename. CALLS.jsonl pins every original input/output.
The full generated manifest stays ignored; GENERATED_MANIFEST980.json commits
its SHA, byte count, file count and sorted path/hash stream digest. Binaries,
temporary files, development failures and bulk logs remain ignored.

The first audit's injected-fault self-check used nominal H3 word digits. Its
correction takes the documented canonical residues modulo 3/4; no saved search
output or grade changes. Both the failed audit log and successful recount are
preserved in the generated manifest.
