# Step 518 reproduction

One worker on macOS Apple Silicon, Python 3.12 with NumPy/SciPy and clang++.
The scripts set all numerical pools to one and use task-local temporary storage.
Only this task's directory, report and pending row are written. Do not regenerate
an existing frozen campaign in place: preserve its receipts or use a clean clone.

The conservative start is 2026-10-30 05:38:24 UTC; START.json holds the original
12,600-second monotonic budget. For a new reproduction, create a new START.json
with that reproduction's UTC/monotonic start and the same cap, documenting the
new clock separately from the historical run.

From the repository root:

```sh
P=/Users/vycdev/eyeloop/venv/bin/python
D=results/language_prior_rung_c_n7_exhaustive_20261030
mkdir -p "$D/generated/tmp"
nice -n 10 clang++ -O3 -std=c++17 "$D/enumerate518.cpp" -o "$D/generated/enumerate518"
"$P" -B "$D/run518.py" sources
"$P" -B "$D/check518.py"
"$P" -B "$D/run518.py" calibration
```

Stop after a failed exactness check (`CATALOGUE_INVALID`). If REGIME.json has
no selected_L, stop with `NO_MISS_REGIME`; this is the observed step 518 branch.
Only with a qualifying regime run `run518.py pilot`. That command rehearses
the report/finalizer and decision branches, writes PROTOCOL.json before fresh
generation, and runs/seals/grades the twelve plants and twelve nulls. Only after
P0.json says PASS run `run518.py rung` (32 plants and 32 nulls).

For the observed stopped branch:

```sh
"$P" -B "$D/audit518.py"
"$P" -B "$D/finish518.py"
"$P" -B "$D/manifest518.py"
```

The baseline tie diagnostic in BASELINE_TIES.json is a post-calibration exact
Fraction summary; it does not alter the lexicographic selection. Its full inputs
are sealed outputs and the synthetic evaluator answers in this task's generated
directory. All random namespaces are 518000000+, including paired calibration
seeds 518000000–015, independent tiny fixtures 518900000–005, prepared fresh
plants 518100000–011 and 518200000–031, and matching null namespaces 518110000
and 518210000. Fresh namespaces were not generated in the observed branch.

The nine public book files are the exact paths and SHA-256 values in the
read-only 448 SOURCE_DESIGN.json, reproduced in SOURCE_REBUILD.json. All are
present in this lane; nothing was fetched. The frozen model is rebuilt from
their first 60% and compared structurally with 448 before copying its exact
bytes. This command additionally needs these read-only lane 3 files:

* generated/language_model.json
* generated/solver/packet448000000.input.json
* generated/solver/case448000000.output.json
* generated/solver/B2448000000.output.json

Their base is
`/Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_prior_rung_c_v2_n9_20261030/`.
The saved-class check also imports the pure local read-only `latent457.py`.
No historical Eye answer is used; these are specifically authorized synthetic
saved classes. Exact pins are in CATALOGUE_EXACTNESS.json.

SOURCE_PINS.json records unchanged reference code. The local enumerator adapts
197's complete N5/N7 census; 270 supplies the same TC coefficient law, and
349's exact uniform-source likelihood is copied locally. The B2 scorer and
language model code are byte-identical copies of 448. Initial-label gauge and
global plaintext renaming match 197/270/349/448; the exhaustive catalogues include
zero-source classes and every physically consistent planted class.

Bulk files remain ignored. GENERATED_MANIFEST.json contains per-file sizes and
SHA-256 hashes, with owned code hashes and the exact regeneration commands.
