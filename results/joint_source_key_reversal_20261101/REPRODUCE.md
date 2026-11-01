# Exact regeneration, step833

No packages, corpora, downloads, seeds, target inputs or compiler are needed.
Python3.12 standard library only; macOS/Apple Silicon runtime used. Preserve
the committed sources and original freeze pin. Run in an empty copy of this
task's **own repository path**, with its generated directory absent/empty;
do not overwrite the retained attempt or another lane's files. Create
results/joint_source_key_reversal_20261101/generated/{tmp,cache} first.
Existing compact receipts may be written again only in that explicitly separate
reproduction checkout, never in the historical task directory.

Every Python invocation has this exact prefix (the absolute754bootstrap is
unchanged; task scripts override its cache/temp before any task I/O):

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B /Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py
```

Append the absolute task script path plus arguments. The original execution
sequence was admin.py prepare; Git commit of the paper/protocol/all source and
limits; admin.py pinfreeze; supervise.py rehearsal; supervise.py controls;
supervise.py pilot_A; supervise.py pilot_B; supervise.py pilot_compare;
supervise.py pilot_claims; supervise.py budget; supervise.py main_A;
supervise.py main_B; supervise.py main_compare; supervise.py account;
admin.py verify. Each catalogue supervisor sequentially launches its scientific
producer and a separate final-consumer process, and collects both.

The original hardcoded start/cutoff timestamps are historical and intentionally
make late reruns stop. For an authorized fresh reproduction, change timestamps
in a **new version before a new freeze**, record both source versions, and retain
all original pins. This changes runtime admission only, not the scientific
domain. The following exact shell commands regenerate every scientific stream
in a new, repository-local empty directory without changing frozen sources or
historical receipts:

```sh
task_python=/Users/vycdev/eyeloop/venv/bin/python
task_boot=/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py
task_base=/Users/vycdev/code/NoitaEyePuzzle/results/joint_source_key_reversal_20261101
task_replay="$task_base/generated/reproduction_833"
test ! -e "$task_replay" || exit 1
mkdir -p "$task_replay/generated/tmp" "$task_replay/generated/cache"
cp "$task_base/recipes.py" "$task_base/algorithms.py" "$task_base/science.py" "$task_base/consumer.py" "$task_replay/"
"$task_python" -I -S -B "$task_boot" "$task_replay/science.py" controls "$task_replay/generated/controls"
for task_packet in pilot_A pilot_B main_A main_B; do
  task_algorithm="${task_packet##*_}"
  "$task_python" -I -S -B "$task_boot" "$task_replay/science.py" catalogue "$task_algorithm" "$task_replay/generated/$task_packet" || exit 1
  "$task_python" -I -S -B "$task_boot" "$task_replay/consumer.py" "$task_replay/generated/$task_packet" || exit 1
done
"$task_python" -I -S -B "$task_boot" "$task_replay/science.py" claims "$task_replay/generated/pilot_claims"
for task_stream in SEMANTIC.json PATHS.jsonl LAWS.jsonl ZEROS.jsonl DECISIONS.json REPORT.md; do
  cmp "$task_replay/generated/main_A/$task_stream" "$task_replay/generated/main_B/$task_stream" || exit 1
done
```

Each destination must be absent; scripts enforce no overwrite and seal full
producer outputs. This is an ordinary deterministic replay, not a claim of
original prospective order, a new recovery gate or a rerun of the historical
runtime admission. The supervisor's original interruption rehearsal owns only
its newly created child handle. The original route schedule, pilot forecast and
collection records remain in the compact committed receipts.

admin.py manifest records every generated file's size/SHA256. No large stream
is committed. Core stream hashes are in REBUILD.json; full generated outputs,
faults, original commit object, logs and original combinatorial preparation are
listed in GENERATED_MANIFEST.json. The extra deliver.py script was added only
after sealed science; it summarizes existing outputs, folds ready handoffs,
and runs administrative checks. It is not part of the scientific proof/pilot.
