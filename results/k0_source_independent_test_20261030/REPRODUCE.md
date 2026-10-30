# Reproduction

From the repository root, with Python3.12 in the owner venv, Node and clang++:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_source_independent_test_20261030/reproduce.py new_unique_tag
```

Use a never-used alphanumeric/underscore tag. The runner writes only to this
study's ignored generated/replay_<tag>/ directory. It verifies the original
pilot seal, copies the implementations with only output/root path adaptations,
reconstructs all six exact toy cells and their independent scatter certificates,
and regenerates the320 calibration and128 evaluation packets. It requires
byte-identical packet/score files and an identical final verdict. It does not
read Eye data or draw Stage3. REGENERATION_VERIFIED.json records the tested run.
Every regenerated packet is the SAME original trial, not a fresh validation draw.

The39 original definition/public-corpus inputs are pinned in INPUTS.json. All9
books were available in this clone; no downloads or installations were needed.
NumPy is not needed by the study. SciPy supplies only Clopper-Pearson beta
quantiles; the scientific sampler/scorer is otherwise stdlib Python plus the
pinned Node factories. The compiler is used only for the exact finite census.
All worker/numerical pools are1. The original output files are exclusive-create.

To audit already present bulk without resampling, copy audit.py to an owned
new output wrapper or invoke its nonwriting checks; the original audit command
is recorded in CLOCK and uses exclusive-create FINAL_AUDIT.json. Do not delete
or overwrite the historical receipts to make an audit command rerunnable.

The report and pending handoff are the only notes written. Shared ledgers,
AGENTS, README and map files are untouched. The generated manifest includes
original/development carriers and the separate verified reconstruction.
