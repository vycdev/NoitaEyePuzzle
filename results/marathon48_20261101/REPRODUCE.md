# Exact regeneration

macOS Apple Silicon, Python3.12 stdlib only. No package, download or source file.
Run in /Users/vycdev/code/NoitaEyePuzzle-lane2, non-login shell, one serial worker.
Source/proofs/recipes/source blobs are pinned by FREEZE.json; boot754 unchanged.
Output storage must be ABSENT; do not erase historical outputs to replay. Use a
fresh isolated checkout at the pinned source blobs (and original boot), or archive
only this task's existing generated storage and compact run receipts under another
ignored task-local directory before a separately authorized regeneration. Default
commands refuse any reused scientific output path. No actual rerun is authorized
by this document after this task. No follow-up runs.

Each invocation below is a separate serial command; stop on any nonzero exit:

    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py audit
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py freeze
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py probe
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py controls
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py cold_a
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py cold_b
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py mutant1
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py mutant2
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py pilot_compare
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py forecast
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py main_a
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py main_b
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py main_compare
    /Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/marathon48_20261101/run.py delivery

Initial Git source commit precedes freeze and every scientific launch. Preserve
FREEZE raw UTC/hash/blobs on any rebase; never manufacture a new original freeze.
Seeds: no PRNG; exact arithmetic recipes in PROOFS/specs. Each native is literal.
Every full stream/report/parser/consumer is in generated/, enumerated with size
and SHA256 in GENERATED_MANIFEST.json. Receipts retain exited/terminated children,
failed gates and stderr; no relaunch planned. Final note and pending handoff are
editorial products from these complete frozen reports, not extra science.
