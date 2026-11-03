# Step953 reproduction

Use the existing Python3.12 environment with NumPy, and clang++17 on Apple Silicon.
All numerical work is serial; m63_common.py pins every numerical thread count to1
and places temporary/cache/bulk outputs inside this task's ignored generated tree.
Do not overwrite the historical owned receipts or rerun the historical Eye fits.
The commands below describe the execution in a fresh separately authorized copy.

1. `python -B scripts/m63_setup.py` freezes proposals before synthetic tests.
2. `python -B scripts/m63_source.py` downloads/normalizes the frozen public books.
3. `python -B scripts/m63_hardfacts.py` executes the four-plant hard-fact cohort.
   PRECHECK_REPAIR.json documents the original decoder bug; current code is fixed.
4. `python -B scripts/m63_build.py` freezes admission and builds two local dylibs.
5. `python -B scripts/m63_campaign.py costs` performs the full-domain controls.
6. `python -B scripts/m63_campaign.py pilots` describes the original strict pilot;
   retain its failures. SOURCE_PRECHECK_REPAIRS.json records book155 and the
   ciphertext-fork correction, written before the successful frozen pilot build.
   PILOT_REPORT_REPAIR.json preserves the report-row correction after sealing.
7. `python -B scripts/m63_campaign.py pilots_fresh` uses the separately frozen
   disjoint seeds and complete depth-vector comparison. Do not relabel old outputs.
8. `python -B scripts/m63_campaign.py inequivalence`, then `... gates`, proves
   cross-model differences and runs the five fresh owner gates after freezing.
9. `python -B scripts/m63_eye.py freeze` writes the release. Commit and push the
   protocol, files and gate receipts before any Eye access. The historical original
   `run` has the retained serialized-packet hash bug and must not be rerun. Its
   already consumed raw-read guard remains authoritative. The separately pushed
   EYE_ADAPTER_REPAIR_FREEZE.json and m63_eye_resume.py authenticate the exact local
   cached933 packet and continue once without another raw read or changed solver.
   These instructions are provenance, not authorization to repeat actual fits.
10. `python -B scripts/m63_close.py audit`, then `... finish`, verifies receipts,
    pins, source windows, null invariants and seals and writes the report/manifest.

The final corrected code reads SOURCE_PRECHECK_REPAIRS.json for the deferred gate
book correction; its original public-source row and rationale are committed.
The exact source/key/null seeds and complete finite domains are in the freezes.
Answers and input-only solver packets are separate files; procedural seals are
used, not OS-enforced or human blinding. The body plaintexts concatenate literal
normalized book windows with artificial seams. No continuous-document prior is
claimed. Generated manifests exclude only local cache/tmp files.
