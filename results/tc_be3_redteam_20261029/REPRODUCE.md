# Step141 reproduction

Run from the repository root with Python3.12, SciPy and Node. Original environment: macOS Apple Silicon; Python at `/Users/vycdev/eyeloop/venv/bin/python`. There are no downloads, installations or Eye inputs. Nine exact book paths and the two saved step121 confirmation files are pinned in PROTOCOL.json; other-clone access is read-only. Missing or changed pins are a stop, never permission to substitute inputs.

The original research commands were sequential:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/run.py replay
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/run.py confirm
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/run.py finish
```

The first two precheck attempts stopped before fresh draws. PRECHECK_CORRECTIONS.json and FAILURES.jsonl preserve the explained fragment-endpoint and supplemental legacy25 issues. PROTOCOL_ATTEMPT1/2.json preserve those earlier pins; the original source snapshots remain ignored and manifested. The final full replay passes all16 saved packets and all controls before PRECHECK_PASS.json is hashed; only then can pilot/confirm run. Do not rerun historical controllers in place: exclusive writers and hash gates intentionally preserve their receipts.

To regenerate only the already-sealed pilot and confirmation seeds without changing original files:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/tc_be3_redteam_20261029/reproduce.py
```

This writes only the new ignored `generated/reproduction/` directory and refuses to overwrite it. It authenticates the original protocol/precheck/input/code pins, reconstructs the same64 pilot and256 confirmation packets, runs the frozen detector in a single-thread awaited Node child, and checks packet/score byte sizes and SHA256 hashes against the original seals. Reproduction is not a fresh cohort or new validation claim. The reproduction helper was written during closeout and was not executed as another research stage.

Namespace141000000. Balanced trial allocation scans increasing integers and interleaves the first n/2 English (`trial%9<3`) and Finnish draws from141020000 for pilot and141200000 for confirmation. All nine books appear. Key RNG is SHA256 compact JSON `[109000000,"key",16,3,trial]`, first32bits little-endian into the Python Mulberry32 port. This independent key sampler uses its own random-draw order; historical seed-to-key identity is not claimed. Source baseline stream salts reproduce the frozen step76 rule. Edit stream is SHA256 compact JSON `[141000000,"source","TB3",trial]`, first32LE; historical source-plan replay uses121000000 and the saved TB3/TB6 length. All decisions are frozen before fresh draws.

The only copied executable functions are `trimStarts`/`detect` from the frozen detector. The independent model and metrics import no historical research implementation. Their source-reference exposure and all shared designs are disclosed in the report and protocol.

One active computation at a time. Python waits while Node uses `--single-threaded --v8-pool-size=1`; numerical and UV pools are1. All temporary/cache/bulk writes are task-local generated storage. Own-process nice10 was requested but denied by the sandbox; inherited priority was used. No other process or persistent settings were changed.

The owner98%-plus-certified-equivalence recovery gate is unchanged. These supplied-key synthetic controls do not authorize a recovery attempt or any Eye run.
