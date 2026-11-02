# Reproduction

Use a fresh checkout/output directory; preserve this generated snapshot rather
than overwriting its key-batch output files (the committed JS uses exclusive
creation). Python3.12, NumPy/SciPy, Node and clang++ are the only dependencies.
No package was installed. On this host Python was available by absolute venv
path, despite the supplied PATH description.

Required ignored inputs are the public books at
`results/eye_map_source_20261030/generated/books.json`, the exact synthetic
`REAL_0.json` through `REAL_127.json` plans under lane2's
`results/k0_redteam_dose_20261102/generated/plans/`, and the key-only JS vendor
closure listed in KEY_DEPENDENCIES.json. All have content hashes in the compact
manifests. Do not regenerate the REAL plans by opening Eye site files: use the
authorized saved synthetic plans. The unrun main would also require the saved
881 mainplans; it is not part of the completed experiment or manifest.

```
mkdir -p results/yield_kernel_20261102/generated/tmp results/yield_kernel_20261102/generated/cache
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python -B results/yield_kernel_20261102/study895.py
python -B results/yield_kernel_20261102/diagnostic895.py
node --single-threaded --v8-pool-size=1 results/yield_kernel_20261102/dependencies895.cjs
python -B results/yield_kernel_20261102/finish895.py
```

For a later wall-clock replay, relocate START and the new clock/output location
in a separate replay copy while preserving seed functions and frozen scientific
files; do not silently overwrite this receipt. Original start is fixed in code.
Kernel keys:895100000..895100511; probe RNG is SHA256 canonical
`[895,"probe",machine,index,bin,depth,rep]`. IA/key sources retain885 seed
conventions; door keys retain886; T1/T7 retain891. Pilot source seeds REAL
895300000+i, T1 895400000+i, T7 895500000+i, i0..127. Pilot I_ARC key seeds
895300000+i; English/Finnish alternate. No replacement seeds or build repairs.

KERNELS.json is sealed before any historical yield comparison or book-text
generation. The generated pilot_forecasts.json is sealed before all384 pilot
encryptions; its hash remains in FORECAST.json. Post-hoc diagnostic and report
code change no prediction or final label. The frozen pilot stops UNPOWERED;
the implemented main/requirement branches remain unexecuted and unvalidated.
The original 4-hour deadline includes closeout. No task helper remains running.
