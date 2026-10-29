# Regeneration and verification

Run from repository root, serially, with `/Users/vycdev/eyeloop/venv/bin/python` or compatible Python 3.12. `generated/` is ignored. Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1` throughout. The model is synthetic and self-contained. `PROTOCOL.md` specifies the fixed grid, selectors, state/time caps and equality schema. `study.py` supplies independently represented physical and inverse traversals, `pilot.py` and `gate_extra.py` exercise the pilot and report machinery, `witness.py` replays a positive path, and `audit.py` independently decodes it and supplements the support-subset check for N=0–3.

```sh
P=results/persistent_mask_law_independent_redteam_20261029
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python "$P/study.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$P/pilot.py"
/Users/vycdev/eyeloop/venv/bin/python "$P/gate_extra.py"
/Users/vycdev/eyeloop/venv/bin/python "$P/study.py" main
/Users/vycdev/eyeloop/venv/bin/python "$P/witness.py"
/Users/vycdev/eyeloop/venv/bin/python "$P/report.py" "$P/generated" "$P/generated/REPORT.md"
/Users/vycdev/eyeloop/venv/bin/python "$P/audit.py"
/Users/vycdev/eyeloop/venv/bin/python "$P/short_audit.py"
STEP319_OUT="$P/generated/clean" /Users/vycdev/eyeloop/venv/bin/python "$P/study.py" main
/Users/vycdev/eyeloop/venv/bin/python "$P/report.py" "$P/generated/clean" "$P/generated/clean/REPORT.md"
STEP319_OUT="$P/generated/clean" /Users/vycdev/eyeloop/venv/bin/python "$P/witness.py"
STEP319_OUT="$P/generated/clean" /Users/vycdev/eyeloop/venv/bin/python "$P/audit.py"
for f in grid.json predicate.json boundary.json support.json reference.json brute.json witness.json additional_audit.json REPORT.md; do cmp "$P/generated/$f" "$P/generated/clean/$f" || exit 1; done
```

The original main seal hashes the six tables, witness and report before predecessor receipt access; `SUPPLEMENT_SEAL.sha256` covers the later independent witness/subset audit, also before that access. Both seals, time-dependent pilot receipts and clean copies are itemized with sizes and SHA256 in `GENERATED_MANIFEST.json`. Pilot timing values vary by machine; compare scientific data rather than their timing bytes. No downloaded corpus or predecessor executable is required. For reconciliation only, the opened receipt is `results/lf_family_joint_card_20261029/THEORY_CHECKS.json`.

After sealing, `reconcile.py` opens only the explicitly allowed predecessor receipt. Run it once normally and once with `STEP319_OUT="$P/generated/clean"`, then compare the resulting `reconciliation.json` files.

The length-by-length short audit was added after sealing and predecessor reconciliation as a validation of the already sealed study; it produces no scientific table.
