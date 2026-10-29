# Reproduction

The saved synthetic packets and their committed manifests must exist at the exact lane2/lane4 paths in `step184.py`. No source resampling or Eye input is used. From repository root, using Python 3.12 and clang++ with one worker:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
clang++ -O3 -std=c++17 results/supplied_sr_action_ambiguity_20261029/step184.cpp -o results/supplied_sr_action_ambiguity_20261029/generated/census
clang++ -O3 -std=c++17 results/supplied_sr_action_ambiguity_20261029/step184_verify.cpp -o results/supplied_sr_action_ambiguity_20261029/generated/verifier
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184.py
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_tiny.py
results/supplied_sr_action_ambiguity_20261029/generated/census < results/supplied_sr_action_ambiguity_20261029/generated/input_0_0.txt > results/supplied_sr_action_ambiguity_20261029/generated/pilot.txt
results/supplied_sr_action_ambiguity_20261029/generated/census verify < results/supplied_sr_action_ambiguity_20261029/generated/input_0_0.txt > results/supplied_sr_action_ambiguity_20261029/generated/pilot_delta.txt
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_finish.py rehearsal
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_finish.py census
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_finish.py verify
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_verify.py
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_controls.py
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_ambiguity_20261029/step184_tiny_extra.py
```

The original clock guard encodes the original task start; for later reproduction, copy the scripts into a separate task-local directory and replace the start timestamp in the copy only. Timings and clocks change across runs; compare identities, counts, predictions and witnesses, not timing bytes. The original saved seal is a historical receipt and must not be overwritten. Pilot-corruption receipt is a post-seal check of the first invariant held-out bit in the saved pilot rows. Generated input files include supplied synthetic packet bodies and keys; their manifest hashes are not independent new inputs. The separate verifier shares the candidate generator and independently evaluates Delta and inverse-scatter deck evolution.
