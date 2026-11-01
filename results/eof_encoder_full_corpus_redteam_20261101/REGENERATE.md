# Regeneration without overwriting the retained audit

Dependencies: Python3.12 standard library only; no packages, downloads, compiler,
seeds or historical ignored data. Original source seal430702ed47130e98657bb1c1afa31e82d8ac1864;
FREEZE.json preserves all original source blob IDs/sha256s and raw commit/UTC.
PROTOCOL.md fixes the domain, faults, serialization and gates. The absolute754
bootstrap is unchanged. Scientific code has not changed since that seal.

Run from the repository. Use a NEW empty directory under ignored generated/;
never remove/overwrite the retained outputs. For example:

```sh
mkdir -p results/eof_encoder_full_corpus_redteam_20261101/generated/replay/results/eof_encoder_full_corpus_redteam_20261101/generated/tmp
mkdir -p results/eof_encoder_full_corpus_redteam_20261101/generated/replay/results/eof_encoder_full_corpus_redteam_20261101/generated/cache
mkdir -p results/eof_encoder_full_corpus_redteam_20261101/generated/replay/results/prefix_acceptance_normalizer_20261101
task_replay_dir="$PWD/results/eof_encoder_full_corpus_redteam_20261101/generated/replay/results/eof_encoder_full_corpus_redteam_20261101"
cp results/eof_encoder_full_corpus_redteam_20261101/*.py "$task_replay_dir/"
cp results/prefix_acceptance_normalizer_20261101/boot754.py "$task_replay_dir/../prefix_acceptance_normalizer_20261101/boot754.py"
task_py=/Users/vycdev/eyeloop/venv/bin/python
task_boot="$PWD/results/prefix_acceptance_normalizer_20261101/boot754.py"
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" precheck
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" interrupt
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" controls
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue pilot_A A none
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue pilot_B B none
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue pilot_omit_input A omit_input
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue pilot_omit_output A omit_output
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue pilot_fixed_reset A fixed_reset
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" pilot_gate
```

This reproduces the deterministic full scientific streams and fault decisions.
Only after the complete gate and a new inclusive factor2 CPU forecast pass,
run these commands serially:

```sh
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue main_A A none
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" catalogue rebuild_B B none
"$task_py" -I -S -B "$task_boot" "$task_replay_dir/worker.py" main_compare
```

All four lawful OBJECT/DECISION/REPORT/CONSUMER files should reproduce the hashes
in MAIN_COMPARE.json, with11,360,263 compared bytes per pair. CPU/timestamps/log
and manifest hashes naturally differ. The historical comparison uses only the
explicit committed compact835 JSON allowlist in compare_history.py; it is optional
for semantic regeneration and needs the same relative receipt layout. Do not run
the original supervise.py after its frozen2026-11-01 science cutoff: it correctly
refuses. A later supervised audit requires its own new authorization/clock/budget,
not editing or regrading this freeze. This recipe is documentation; no replay
or new follow-up was started during delivery.
