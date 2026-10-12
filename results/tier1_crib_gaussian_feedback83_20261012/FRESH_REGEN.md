# Fresh offline regeneration

Python standard library only, executed with Python 3.12.10. No download/login needed.
Run from a checkout containing the exact named input files in INPUTS.json.
Use a new output directory; run refuses to overwrite an existing RESULT.json.

```text
python scripts/tier1_crib_gaussian_feedback83.py --root . --out results/tier1_crib_gaussian_feedback83_REGEN --stage controls
python results/tier1_crib_gaussian_feedback83_20261012/CONTROL_GENERIC_SUPPLEMENT.py --source scripts/tier1_crib_gaussian_feedback83.py --out results/tier1_crib_gaussian_feedback83_REGEN
python scripts/tier1_crib_gaussian_feedback83.py --root . --out results/tier1_crib_gaussian_feedback83_REGEN --stage run
python scripts/tier1_crib_gaussian_feedback83.py --out results/tier1_crib_gaussian_feedback83_REGEN --stage verify
```

The controls stage copies exact executed source to generated/SOURCE.py and pins raw bytes.
Run requires that exact unchanged source hash and the successful controls before reading
canonical inputs. All manifests use raw file bytes, without newline substitutions.
All literal alphabets/cribs, complete derived parameters, exceptional gain states,
rank gaps and contradiction witnesses are emitted. Large bulk stays in ignored generated/.
If a complete hit exists, outputs are CRIB_HIT and reading PENDING until all uncribbed
full/header/body strings are actually inspected. No candidates yields zero reading credit.
No blindness, fitted recovery calibration, null, p-value or family-wide exclusion claim.

The main controls stage emits43 checks. The compact supplement replays the additional
positive generic-rank2 and partial-corruption calculation executed inline before the
canonical run, bringing CONTROL.json to44 checks. This supplements controls only;
it changes neither the held main source nor the equations, key menu or actual results.
The packaged helper itself was not rerun in this investigation. Its derivation data
and the live executed PASS are in CONTROL.json.
