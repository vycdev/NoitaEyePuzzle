# Replay step 1992

Use Apple Clang and Python 3.12 with SciPy. All experiment inputs are synthetic.
The [step 1976 replay instructions](../cribcontent_1976_20261128/REPRODUCE.md)
identify the required archives and public books. Copy or regenerate those
in a replay checkout as needed. A replay never writes to the step 1976 paths.
The two worker limit applies across all searches in this step.

In a replay checkout, back up step 1992 receipts and clear its clock records to
start a new three-hour window. Use a separate `generated/` directory. The
intake copies and verifies the pinned 1976 executable and independently
re-encrypts its reproduced K18 English witness.

```sh
py=~/eyeloop/venv/bin/python
work="$PWD/results/spaces12_1992_20261128/generated"
mkdir -p "$work/tmp"
export TMPDIR="$work/tmp" TEMP="$work/tmp" TMP="$work/tmp"
export CLANG_MODULE_CACHE_PATH="$work/tmp"
"$py" -B scripts/ss1992_run.py intake
clang++ -std=c++20 -O3 -Wall -Wextra -Werror scripts/ss1992_v1.cpp -o "$work/cc1992-v1"
"$py" -B scripts/ss1992_oracle.py 1
"$py" -B scripts/ss1992_panels.py freeze
```

A changed compiler can produce a different binary hash. Before running the
pilot, publish the freeze commit on origin main. The pilot verifies its binary,
scripts, archived and generated inputs, and oracle pins. It uses the archived
K12 plant wires and truncates the archived W4 and shuffle control cribs to 12
while keeping their glyph streams.

```sh
"$py" -B scripts/ss1992_panels.py pilot
```

Only a passing pilot permits `fresh` and then `near` in place of `pilot`.
The fresh generator derives its four seed bundles from the committed freeze
and stores synthetic answers separately from the solver wires. The grader
opens answers after sealing the output hashes. The executable can export a
plain-text pair table through `SS1992_PAIR_TABLE`, with the same wire and a
zero CPU cap. The timed commands rebuild tables in memory without exporting
them. Optional `k9` follows a fresh pass and a clock check.
