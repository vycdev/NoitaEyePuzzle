# Regeneration

Dependencies: owner Python3.12, standard library only; no package acquisition,
random seeds or external inputs. Run from the repository root. The only
historical scientific inputs are the exact803 paths in COMPARISON.json, read
after SEAL and INDEPENDENT_SEAL. Never substitute saved interval lists for the
recipe inputs in work.native(). Synthetic inputs only.

Use a fresh checkout/task storage so generated/rebuild is initially empty.
Create results/native_segmentation_redteam_20261101/generated/{tmp,cache,rebuild}.
Preserve the delivered historical receipts rather than overwriting them in the
primary checkout. For each stage in order lifecycle,controls,pilot,main,rebuild,
comparison, invoke the following, replacing STAGE with the literal stage:

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B -c 'import runpy; runpy.run_path("results/native_segmentation_redteam_20261101/run.py",run_name="__main__")' STAGE
```

Clear only the fresh checkout's copied RUNTIME.json before regeneration, so
budget accounting belongs to that replay. The runner sets task-local temp/cache,
one-thread libraries, disables inherited alarms and collects every own handle.
Numerical work has a600-inclusive-CPU budget. All complete literal tiny/native
outputs are listed in GENERATED_MANIFEST.json. The rebuild files must equal the
original files byte for byte. Count domain and thresholds are frozen in
CONTRACT.md and FREEZE.json:94 strings,8836 ordered pairs plus both native pairs.

SEAL.json preserves the first independent observer, validator and launcher
hashes. FREEZE.json preserves the full pre-pilot scientific/adapter versions.
ACCESS.json explains the two launcher-only dispatch/lifecycle changes and the
pre-pilot integrated reporting review. No scientific observer or validator was
changed after its independent seal; no historical code was used before the
independent output seal. Hashes support preservation, while acceptance uses
literal object/byte equality.
