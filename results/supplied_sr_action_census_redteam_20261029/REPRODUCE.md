# Reproduction

Use the exact authenticated lane2/lane4 paths recorded in PINS.json. The six declared producer documents are available at the lane8 path in the task; this clone's matching copies were used for the pre-census contract and INPUTS/SELECTED, and their SHA-256 equality to lane8 was checked at closeout. No generated outputs from another clone are inputs. From repository root, one worker and numerical pools=1:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export TMPDIR="$PWD/results/supplied_sr_action_census_redteam_20261029/generated"
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_prepare.py
clang++ -O3 -std=c++17 results/supplied_sr_action_census_redteam_20261029/step195.cpp -o results/supplied_sr_action_census_redteam_20261029/generated/census
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_rehearsal.py
results/supplied_sr_action_census_redteam_20261029/generated/census < results/supplied_sr_action_census_redteam_20261029/generated/input_0_0.txt > results/supplied_sr_action_census_redteam_20261029/generated/pilot.txt
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_finish.py rehearsal
for i in {0..7}; do for j in {0..3}; do results/supplied_sr_action_census_redteam_20261029/generated/census < results/supplied_sr_action_census_redteam_20261029/generated/input_${i}_${j}.txt > results/supplied_sr_action_census_redteam_20261029/generated/rows_${i}_${j}.txt || exit 1; done; done
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_finish.py census
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_compare.py
/Users/vycdev/eyeloop/venv/bin/python results/supplied_sr_action_census_redteam_20261029/step195_scatter.py
```

Reproduction overwrites ignored generated data, SELECTED, PINS, REHEARSAL, PILOT, CENSUS and COMPARISON and changes timestamp fields. Preserve the original seals separately before replay; do not claim reruns as the original seal. CENSUS_SEAL.json pins all candidate records and witness arrays. Historical compare requires step184's exact lane8 summary, controls, and generated rows and is allowed only after the independent census is sealed. `step195_compare.py` was written after that seal, and compares integer fields exactly, floats within 1e-10, every historical heldout bit and filter flag, and selected action and ciphertext hashes. FINAL_PINS.json records the final audit; GENERATED_MANIFEST.json lists the ignored bulk, which can be regenerated.
