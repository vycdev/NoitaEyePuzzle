# Reproduction

Run in a throwaway checkout, or copy the task directory to a new directory at
the same depth under `results/`. Do not overwrite this run's frozen receipts.
All computation is sequential, with one active worker. Python was
`/Users/vycdev/eyeloop/venv/bin/python`; NumPy is the only numerical dependency.
The C++ programs use C++17 and no external libraries. Historical code is only
imported/read; its writing entry points are never invoked.

Create a fresh `START.json` in that task directory, recording current UTC and
`time.monotonic()`, cap12600 and delivery reserve1200. Preserve this run's
original START/FREEZE files in the historical checkout. Set the numerical thread
environment to1 (common.py does this before NumPy import).

From the repository root, replacing the result-directory name if copied:

```sh
mkdir -p results/full_partition_scaling_20261029/generated/tmp
export TMPDIR="$PWD/results/full_partition_scaling_20261029/generated/tmp"
export PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/regression.py
clang++ -O3 -std=c++17 results/full_partition_scaling_20261029/prefix.cpp -o results/full_partition_scaling_20261029/generated/prefix
results/full_partition_scaling_20261029/generated/prefix 5 0 results/full_partition_scaling_20261029/generated/prefix_N5_0.tsv
results/full_partition_scaling_20261029/generated/prefix 5 1 results/full_partition_scaling_20261029/generated/prefix_N5_1.tsv
results/full_partition_scaling_20261029/generated/prefix 7 0 results/full_partition_scaling_20261029/generated/prefix_N7_0.tsv
results/full_partition_scaling_20261029/generated/prefix 7 1 results/full_partition_scaling_20261029/generated/prefix_N7_1.tsv
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/confidence.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/prefix.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/forecast.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/validate.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/main.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/scaling.py
clang++ -O3 -std=c++17 results/full_partition_scaling_20261029/posterior.cpp -o results/full_partition_scaling_20261029/generated/posterior_enumerator
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/posterior.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/mask_exact.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/walk_marginals.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/scaling.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/large_N_bounds.py
/Users/vycdev/eyeloop/venv/bin/python results/full_partition_scaling_20261029/chernoff_bounds.py
```

The final posterior sample counts depend only on the four excluded timing
pilots and the predeclared budget rule. To reproduce *this exact cohort*, use
the saved `POSTERIOR_SAMPLE_PLAN.json`:128 draws per N5 cell and64 per N7 cell.
Fresh-case tags are197400000+cell_index*10000+sample. Main law-estimation tags
are197100000+cell_index*10000+sample,2048 per cell. Both enumerate N ascending,
then scales1,2,4. The historical generator's142000000 seed salt is preserved;
fresh tags remain within namespace197000000. Confidence pilots use NumPy
multinomial counts from exact pilot laws with2^28 represented draws; they are
not2^28 newly encrypted packets or evidence that a full-law sampler is cheap.

The posterior worker was paused once and resumed with a proven sufficient
source-factor signature cache, retaining its original cohort and4800-second
deadline. MEMO_EQUIVALENCE.json gives exact Fraction replay against its sealed
pre-cache outputs. POSTERIOR_MEMO_AMENDMENT.json pins both versions; the original
source copy is included in the ignored bulk manifest. A fresh run's timing
pilots may select different counts after this optimization. To replay this
exact cohort directly, import `make_case`, `posterior`, and `grade` from
posterior.py, loop over the six cells with fixed counts128/64, and call those
three functions at the saved tags; do not invoke the adaptive main/resume
controller. All exact coefficients, source probabilities, posterior masses and
selected witnesses reproduce; elapsed-time fields naturally differ.

`prefix.cpp` mode0 uses action-word site queries; mode1 uses explicit physical
deck updates. Their complete integer coefficient files must be byte-identical.
`prefix.py` aggregates exact Fraction prior weights and tests the frozen CI
tolerances. `source_probability.py` independently marginalizes the complete
source by rational arithmetic; the historical157 vector scorer must agree
after its omitted tree normalizer6. Every posterior coefficient witness and
selected output is re-encrypted; per-case posterior files are sealed before
grading against that case's plant.

All bulk coefficient tables, packet digests, posterior masses, certificates,
native executables and bytecode remain under ignored `generated/` (bytecode
cache is redirected there in the final housekeeping run). Their sizes and
SHA-256 hashes are in GENERATED_MANIFEST.json. Decimal column-entropy replay
uses80 digits. No Eye, private fixture, natural text, game or external source
is needed. `forecast.py` records this run's measured37.0275-second N7 primary
rate, rather than pretending that a new machine has the same throughput.

Original native compile commands inherited the shell's temporary-directory
setting; placement of their transient compiler intermediates was not audited.
The commands above explicitly pin TMPDIR for reproduction. All retained
executables, coefficients, packets, source snapshots and task data are in the
repository. Early module bytecode paths were separately relocated and logged
in CACHE_HOUSEKEEPING.json; historical scientific source files were unchanged.
