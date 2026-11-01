# Exact regeneration

Use /Users/vycdev/eyeloop/venv/bin/python -I -S -B followed by the UNCHANGED
/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py
and the absolute path of run.py or admin.py in this directory. Non-login pipes;
one invocation at a time. All names must have absent generated storage and absent
NAME_RUNTIME.json; preserve old attempts by using fresh names in a separate
checkout, never delete or overwrite the original receipts. No public data needed.

Run arguments, in this frozen order:

1. run.py probe probe
2. run.py controls controls
3. run.py catalogue pilot_a A
4. run.py mutant pilot_shift A shift_output
5. run.py mutant pilot_drop0 A drop0
6. admin.py pilot
7. ONLY IF pilot passed: run.py catalogue main_a A
8. run.py catalogue main_b B (storage absent; B cannot read primary outputs)
9. admin.py compare (after BOTH full semantic/report/consumer seals)
10. admin.py manifest

Before/after every stage run admin.py checkpoint STAGE DETAIL. Original freeze:
admin.py freeze immediately after the full pre-outcome Git commit. FREEZE.json
records original raw commit/UTC and every scientific blob; preserve through rebase.
Do not repair science after cold pilot. An audit/cost failure stops dependencies.
Numeric CPU/timestamps are machine-dependent; physical/certificate/report/audit
streams are deterministic. Inspect neither Eye data nor private/historical answers.
