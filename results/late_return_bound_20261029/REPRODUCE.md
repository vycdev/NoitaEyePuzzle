# Reproduction and exact scope — step256

Run serially from `/Users/vycdev/code/NoitaEyePuzzle-lane2`. Python is
`/Users/vycdev/eyeloop/venv/bin/python`; the shell has no `python` alias.
Required existing public packages: numpy, scipy, z3-solver, ortools. No
installation or download was performed. Scientific scripts set numerical
thread pools to1; Z3 threads and CP-SAT search workers are1.

All generated paths belong to `results/late_return_bound_20261029/generated/`.
Set TMPDIR there when compiling. Compilers, executables, SMT formulas, CP-SAT
models, supplied synthetic paths/keys, predictions and constructed words are
ignored bulk, listed with SHA256/size in GENERATED_MANIFEST.json. Do not run
over the historical `open('x')` prediction paths. Preserve them and use a
fresh clone or a separate owned reproduction directory.

## Primary exact checks

Compile `finite.cpp`, `algebra.cpp`, `card_word_finite.cpp` and
`partition_bound.cpp` with `clang++ -O3 -std=c++17`, putting executables below
the owned generated directory. Run each executable serially. Their stdout is
respectively FINITE.json, ALGEBRA.json, CARD_WORD_FINITE.json, and the generated
partition_bound.json. Integer enumeration results must agree exactly;
measured durations need not reproduce byte for byte.

Using `-B` on the explicit venv interpreter, the scientific dependency order is:

1. `rational_checks.py`, `full_bank_witness.py`, `even_full_bank.py`.
2. `protocol.py` after FINITE.json exists. This seals the original theory,
   predictor, verifier and finite enumerator before saved outcome-field access.
3. `predict.py`, then `validate.py` in that order. The former creates and
   seals64 conditional predictions; the latter first accesses outcome fields.
4. `conditional_certificate.py`, `relaxation.py`, `partition_audit.py`,
   `card_word_cuts.py`, `finite_negative_audit.py`.
5. `realize.py --packet 0 --N 83 --seconds 300` and `realization_audit.py`.
6. `action_bound.py --index 0 --L 31 --seconds 600`.
7. `color_lift.py` (300s capability cap, solved in about11s).
8. `realize_bv.py --kind color --seconds 1800` (proved UNSAT in about.27s).
9. `action_bv.py --indices 0 --L 31 --seconds 900`.

No order beyond dependencies is scientifically binding after step3. Source-
aware extensions were developed after the saved prediction/reveal. They do
not amend that prediction. No power or efficacy pilot is called by any file.

## Inputs and outcomes

Only these lane8 generated files are opened:

* `results/tb3_fresh_onset_baseline_20261029/generated/main_v2_packets.jsonl`
* `results/tb3_fresh_onset_baseline_20261029/generated/main_v2_scores.jsonl`
* their exact producer `GENERATED_MANIFEST_V2.json`.

SAVED_INPUT.json pins the packet file and selects the first64 TB3 records in
file order. It contains32 EN and32 FI. PREDICTION_SEAL.json precedes saved
count reveal. The JSON parser necessarily consumes records containing
outcome fields; predict.py only accesses identifiers, language, plaintext and
key. This is field-use separation, not technical file isolation. Known paths
and keys are allowed by the task, so these exact conditional forecasts are a
mechanics check, not an unconditional S0 forecast or a new population sample.

No Eye file or scratch path is needed or permitted. Named prior reports and
code were read for conventions; READ_SCOPE.json records the access boundary.
Public source text was already embedded in the supplied synthetic packets;
no source regeneration, corpus download or other-clone write was necessary.

## Later runs and clocks

The original common.py clock is deliberately anchored to the original
2026-10-29T20:00:51Z start and aborts after12600s. Do not edit that historical
anchor to pretend a later run belongs to the original budget. For later
reproduction, import common first, set common.OUT/common.GEN to a new owned
reproduction directory, and replace `common.clock` with a new clock explicitly
labeled as a later run before importing/running a scientific module. Copy the
needed task source files into that directory so its newly generated protocol
pins its own inputs. A simple driver can use runpy.run_path with those module
bindings; keep the original receipts and manifests unchanged. UTC and runtime
statistics are not byte-replay targets.

START.json originally contained an estimated monotonic start field. It is not
used for charging time; CLOCK.jsonl uses UTC elapsed conservatively on the
owner-described never-sleep Mac and logs monotonic values at each checkpoint.
The final start receipt labels that estimate explicitly.

`nice -n10` was attempted and denied by the sandbox; computations remained
serial at inherited priority. The realization audit completed normally; an
exact-command attempt to stop only that task-owned helper could not access
the sandbox process service and had no effect. The session then returned its
normal PASS result. No unrelated process was selected or changed.

## Mathematical interpretation

THEORY.md is the pre-outcome derivation. SUPPLEMENT.md, the report and exact
receipts distinguish four different objects: the containing independent-key
S0 action-law problem; the non-increasing-sequence relaxation; the output-word
collision relaxation; and supplied-source-path action feasibility. A sharp
maximum for a relaxation is not an attainable deck-law maximum. In particular
neither1 nor1/2 is claimed as the full containing-class S0 optimum.

PB/SMT positive results require independent physical replay; negative results
only concern the explicitly constrained word/subclass. Timeout results stay
UNKNOWN. No capped result supplies a family exclusion or recovery-gate credit.
