# Reproduce the saved-carrier comparison

Requires Python 3.12 standard library and the four exact step430 generated/rebuild carriers, authenticated against step430 GENERATED_MANIFEST.json. No factory or scorer is imported. From repository root, run with a single worker and numerical pools of one. This creates a new empty directory inside this task's ignored generated area; use a new name for another run.

```sh
env PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import importlib.util,pathlib
p=pathlib.Path('results/nat_eight_baseline_comparison_independent_audit_20261030').resolve()
s=importlib.util.spec_from_file_location('audit',p/'audit.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
arr,inv=a.read_inputs();out=a.export(p/'generated/reproduction',arr,inv)
print(out['prose'])
PY
```

Compare result.json with the SHA256 in GENERATED_MANIFEST.json. Running development.py requires an absent generated/development directory and is a simplified schema rehearsal with the limitations recorded in the report. Postseal.py needs the sealed result and step430's comparison receipts. Input and output hashes, sizes and frozen script hashes are in GENERATED_MANIFEST.json, FREEZE.json and the step430 manifest; no unpinned library or external download is required.

The follow-up v2 full-schema rehearsal and replay have hard-coded fresh destinations. To repeat them, first move `generated/full_schema_rehearsal_v2` and `generated/supplementary_v2` to distinct backup names within this task's ignored generated directory, then run the following from the repository root with the same single-thread environment shown above:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/nat_eight_baseline_comparison_independent_audit_20261030/full_schema_rehearsal_v2.py
/Users/vycdev/eyeloop/venv/bin/python results/nat_eight_baseline_comparison_independent_audit_20261030/supplementary_replay_v2.py
```

The rehearsal regenerates its synthetic carriers and the replay reauthenticates the step430 carriers. The rehearsal receipt includes a clock, so its hash changes on rerun; make a new supplementary freeze with that receipt's updated hash before running the pinned replay. Compare result content apart from clocks and elapsed timings; the originally frozen v2 receipt and its recorded hashes remain the evidence of this run. The earlier supplementary v1 was retained as a flawed preliminary rehearsal, not credited as full-schema coverage.
