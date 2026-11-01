# Exact regeneration

Original pre-outcome freeze624892a0ee6d6a38ed173824f63b82854a6afa8f,
2026-11-01T19:19:44.271930Z. FROZEN_PINS.json and ORIGINAL_FREEZE_COMMIT.txt
retain original UTC, raw commit and all scientific SHA256/size pins through
rebases. No scientific file changed after that freeze. Only stdlib Python3.12;
no installation, network source, seed or private input is needed.

Preserve the original generated directory. In a fresh checkout with the frozen
files and the unchanged754bootstrap, create the task-local generated/tmp and
generated/cache directories. The following commands reconstruct each deterministic
scientific stream; every named output directory must initially be absent.
The original supervisor is deliberately tied to the original three-hour UTC
window. For later reproduction, use the literal worker commands below instead
of changing its frozen deadline. Stage UTCs/PIDs/CPU readings are administrative
and will differ; six semantic/report/consumer streams are byte deterministic.

```sh
task850_dir=results/finite_transducer_reciprocity_20261101
task850_boot=results/prefix_acceptance_normalizer_20261101/boot754.py
mkdir -p "$task850_dir/generated/tmp" "$task850_dir/generated/cache"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$task850_boot" "$task850_dir/controls850.py"
/Users/vycdev/eyeloop/venv/bin/python -I -S -B "$task850_boot" "$task850_dir/oracle850.py"
for task850_spec in cold_A:A:none cold_B_absent:B:none mutant_second:A:second mutant_inverse:A:inverse main_A:A:none main_B_absent:B:none
do
  task850_name=${task850_spec%%:*}
  task850_tail=${task850_spec#*:}
  task850_algorithm=${task850_tail%%:*}
  task850_mutation=${task850_tail#*:}
  /Users/vycdev/eyeloop/venv/bin/python -I -S -B "$task850_boot" "$task850_dir/worker850.py" emit --algorithm "$task850_algorithm" --mutation "$task850_mutation" --output "$task850_dir/generated/$task850_name"
  /Users/vycdev/eyeloop/venv/bin/python -I -S -B "$task850_boot" "$task850_dir/worker850.py" consume --output "$task850_dir/generated/$task850_name"
done
```

Compare semantic.jsonl, physical.jsonl, certificates.jsonl, decisions.jsonl,
report.json and consumer.json to the original GENERATED_MANIFEST.json. All
lawful routes have the six identical hashes in REBUILD.json; mutant hashes
are distinct and retained. Their REJECT consumer status is expected semantic
sensitivity. TABLES.json is the explicit input catalogue; prepare850.py regenerates
it byte exactly but also rewrites PREPARATION.json, so use a fresh checkout.
The independent tiny oracle has no native-table enumeration and no A/B imports.

One author's algorithmic diversity, no human independence or technical blinding.
Shared helpers: schema850 serialization/accounting, worker850 catalogue/report
assembly, and the same separately authored consumer850. A/B share no transform,
inverse, decision or graph routine. B reads TABLES and its own absent output
directory; it is never passed an A result or pathname.

Preparation corrections were BEFORE the original freeze and any outcomes:
made the capped control a genuine zero-edge decision budget; counted both
producer and consumer launches for all reserve-equivalents (31, not24);
set7-second per-child CPU limit; raised the label envelope300k ->600k ->700k
to include complete JSON parsing/serialization; charged repeated graph/summary
visits, all report rows and hash/comparison bytes. Syntax-only checking and
literal input generation produced no scientific decision. No failed pilot,
scientific repair, relaunch or selected smaller domain occurred.
