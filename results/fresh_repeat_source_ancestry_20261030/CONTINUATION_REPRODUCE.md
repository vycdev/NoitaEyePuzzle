# Step 577 continuation reproduction and stop

The original 532-pinned closure remains under this task's ignored `generated/closure`; its exact restore procedure is in REPRODUCE.md. The preliminary `pilot2` is preserved and pinned by CONTINUATION_BULK_MANIFEST.json. It passed 16-packet literal replay, physical checks, matched source/key and detector comparison, but it cannot authorize main because its unsupported-equal control was missing.

The following command reproduces the amended hand-control failure without generating fresh pilot or main data:

```sh
export NOITA_DATA_ROOT="$PWD/results/fresh_repeat_source_ancestry_20261030/generated/closure"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
node --single-threaded --v8-pool-size=1 results/fresh_repeat_source_ancestry_20261030/continuation_controls577.cjs
```

It exits nonzero at `unsupported equal alignment`. The assertion is a conjunction; the failing component has not been localized. Under CONTINUATION_SPEC.md, the addition of this missing test was the one permitted harness correction and the failure stops the run. `pilot3`, `main3`, and `rebuild3` were never generated. No detector threshold or source law was tuned and no Eye input was accessed.
