# Step252 reproduction

Python3.12 with NumPy/SciPy and Node are already installed. All text/key inputs
are supplied synthetic data or nine public pinned Gutenberg books. No Eye file
is needed or permitted. `INPUT_CLOSURE.json` and `PROTOCOL.json` pin the code,
normalization, public text bytes and framing. Task namespace252000000; analyzed
pilot source/key base252020000, main252100000. Each cell shares the balanced
trial list with the other cells; do not treat cells as independent observations.

Original execution order: `law_v2.py`; initial preparation seal and runtime
batch (quarantined before scoring); corrected dependency warmup/seal via
`freeze.py`; `run.py pilot`; `run.py main_grid`; `run.py replay`; `checks.py`;
compact editorial/ledger export. The original scripts use exclusive creation
and must not overwrite the published run. `generated/*_jobs.json` preserves
exact job objects and seeds; the worker's source/mask/replacement/BE3 tags are
in code and namespace252000000. The initial pilot is not used for inference.

To reproduce the analyzed streams into a new, nonexistent ignored directory:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python \
  results/source_agreement_inversion_20261029/reproduce.py \
  results/source_agreement_inversion_20261029/generated/reproduction
```

One serial child worker regenerates each packet stream with the same job list;
the independent scatter/forward, law and scalar pipeline then recounts every
packet. It compares complete packet bytes and all score objects with the saved
outputs. Clock and seal timestamps in the new receipts intentionally differ.
Choose another unused child path for a later replay. `editorial.py` derives
the compact30-cell CSV and report from these outcomes; it does not select or
generate more science cases. The known-state weighted law is an exact identity,
not a source-marginalized predictor. The two .7/L1 cells are impossible Markov
specifications and have no generated rows.
