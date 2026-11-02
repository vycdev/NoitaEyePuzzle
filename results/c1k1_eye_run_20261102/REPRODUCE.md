# Step933 reproduction and preservation

Use `/Users/vycdev/eyeloop/venv/bin/python` (3.12.15) on Apple Silicon macOS;
the unqualified `python` command was absent in this shell. NumPy, clang++ and
standard Python libraries suffice. No package installation or download occurred.
Numerical libraries are restricted to one thread; stages ran serially.

Original authorized invocation order, each once:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_pins933.py
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_launch933.py --stand-in --models C1 K1
git add results/c1k1_eye_run_20261102/EYE_INPUT933.md
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_frame933.py
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_launch933.py --input results/c1k1_eye_run_20261102/generated/EYE_INPUT.json --models C1 K1
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_predictions933.py
git add results/c1k1_eye_run_20261102/STAGE4_PROTOCOL933.md results/c1k1_eye_run_20261102/SCREEN_PROTOCOL.json
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_stage4_933.py
/Users/vycdev/eyeloop/venv/bin/python scripts/c1k1_eye_audit933.py
```

This is a receipt, not authorization for another Eye run. The owner gate earned
one run/model and it has been consumed. Do not delete read markers, relax
existing-output guards, reset clocks or rerun input/search as routine validation.
Synthetic reconstruction and independent report recount are reproducible from
the retained provenance, seeds and authenticated copied assets. A separately
authorized fresh run needs its own output namespace and clocks.

`c1k1_eye_launch933.py` executes the original pinned930 Python entry point via
runpy. It retains the old metadata root for frozen reads, redirects `write`,
`checkpoint` and `charge` to933, and sets the numerical asset/output directory to
owned copies of exactly the frozen bytes. This avoids modifying existing930
stand-in folders, STANDIN_TEST, MACHINE and CLOCK. Only administrative routing
differs. The frozen run itself has no raw-input adapter; step933 provides it.

Every original freeze hash and nested copied904 pin was checked; the preserved
v1 freeze hash was authenticated without accessing historical answer arrays.
Only exact allowlisted original paths were read. The frozen930 source importer
only re-issued mkdir(exist_ok=True) for its already existing directories; no930
file was changed. The frozen standalone physical verifier sets legacy temp
environment variables when imported but performs no writes; all actual task
writes remained under933. The launcher's next process restores owned paths.

Generated arrays, native libraries, public-book copies, large screen detail and
sealed full search outputs are ignored. GENERATED_MANIFEST.json records their
SHA256 and sizes. Compact receipts, new scripts, report and own pending rows
are committed. No shared ledger/map/README/AGENTS edit or research-map build.

The final checker imports no production code. Its independently written
forward equations reconstruct all32 synthetic screen packets from public-book
window provenance, verify exact ciphertext hashes, and recount every288pair
decision/model. The Eye recount uses a separately derived inverse tag/code
table and C1's necessary difference constraint. Both share definitions and
the same author; independence does not imply an independent human review.
