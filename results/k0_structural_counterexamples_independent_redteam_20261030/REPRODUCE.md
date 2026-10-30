# Reproduction and access chronology

Use Python 3; standard library only, one process at a time. All paths below are relative to the repository root. The generated directories must not already exist; move aside or remove only this task's own ignored `generated/main` and `generated/rebuild` directories before rerunning. The producer JSON was accessed only after the scientific seal. No producer implementation, helper, replay, support certificate, production pilot/corpus or step389 files were accessed.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 results/k0_structural_counterexamples_independent_redteam_20261030/census.py rehearsal
python3 results/k0_structural_counterexamples_independent_redteam_20261030/census.py main
git show 1b65d992:results/k0_source_independent_test_20261030/STRUCTURAL_COUNTEREXAMPLES.json > results/k0_structural_counterexamples_independent_redteam_20261030/generated/producer.json
python3 results/k0_structural_counterexamples_independent_redteam_20261030/compare.py main
python3 results/k0_structural_counterexamples_independent_redteam_20261030/census.py rebuild
python3 results/k0_structural_counterexamples_independent_redteam_20261030/compare.py rebuild
for f in streams.jsonl results.json sealed_report.txt manifest.json comparison.json final_report.md; do cmp "results/k0_structural_counterexamples_independent_redteam_20261030/generated/main/$f" "results/k0_structural_counterexamples_independent_redteam_20261030/generated/rebuild/$f" || break; done
```

Compare the committed CENSUS, COMPARISON, SCIENTIFIC_SEAL, SEAL_MANIFEST and report against the corresponding generated files. `PRECOMPARISON_REPORT.md` and `PRECOMPARISON_SEAL.json` preserve the before-comparison report and hashes. The comparison receipt records all producer-witness streams. The report's pre-comparison INCOMPLETE label means comparison and independent regeneration were pending at that seal, not that the mathematical census was incomplete.

UTC checkpoints on the owner-described nonsleeping Mac: start 00:32:16; initial definitions and setup 00:32:20; preliminary development pilot 00:33:00; code/protocol freeze and formal pilot 00:33:15; pilot rebuild and main start 00:33:20; main and scientific seal 00:33:35; producer comparison and clean rebuild start 00:34:02; rebuild and comparison completion 00:34:13, 2026-10-30. Main elapsed 10.72 seconds; regeneration 10.14 seconds. UTC elapsed is a conservative bound on awake elapsed given the supplied nonsleeping-machine condition; no power or event logs were read. Closeout is within the three-hour cap. Preliminary development pilot is retained ignored and is not the formal pilot. A fixture initially failed because its forged arrow table violated injectivity; it was corrected before the protocol freeze. The preliminary pipeline was rerun successfully before the formal pilot. All scientific results were produced after the code freeze.
