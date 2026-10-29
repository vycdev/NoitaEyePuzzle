# Step212 reproduction

Run from this repository root with `/Users/vycdev/eyeloop/venv/bin/python`.
Set `PYTHONDONTWRITEBYTECODE=1`, all numerical thread variables to1 (also set
by common.py), and TMPDIR to the owned ignored generated/tmp directory.
No packages or downloads are needed. NumPy and Python3.12 suffice.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/precheck.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/experiment.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/experiment.py pilot
```

Only when STAGE2_PILOT.passed is true:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/experiment.py margin
```

Always finish verification and reporting, including a binding-stop result:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/verify.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/finalize.py
```

For this completed margin suite, run the later verification-only support audit
and reporting polish after the frozen finalizer. These helpers have separate
post-result seals and do not amend the scientific freeze:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/support_audit.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/lm_source_prior_margin_20261029/closeout.py
```

Export `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1` before launching Python so
the limits also apply at NumPy import. The experiment uses indexing, counting
and reductions, with no BLAS matrix operations. The sandbox rejects lowering
priority with nice; do not infer a successful priority change from that command.

Before an output seal, normalize the two compact CSV receipts to LF, matching
Git's text normalization. This changes serialization only, not parsed values:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
base = Path('results/lm_source_prior_margin_20261029')
for name in ['CASE_METRICS.csv', 'WRONG_CLASS_SCORES.csv']:
    p = base / name
    p.write_bytes(p.read_bytes().replace(b'\r\n', b'\n'))
PY
```

The persistent clock belongs to this run and must not be reset to extend it.
A later authorized reproduction uses a new owned directory and clock, with
the same frozen science settings. Saved step170102 replay is exact; the
copied model/objective/classes retain their historical byte hashes. Only the
new experiment substitutes the212 namespace for walk randomness. The main
checkout's nine public-book files are read only and verified against the
historical pins; no historical private or Eye body file is needed.
