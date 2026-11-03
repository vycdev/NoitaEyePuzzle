# Step952 reproduction

Use Python3.12 with numpy and clang++ with C++17 on Apple Silicon. Set all BLAS/OpenMP thread counts to1; common.py does this. Only owned952paths are writable. Reproduction of synthetic stages must use a fresh copied952generated directory; one-shot Eye searches must never be rerun in this authorized campaign.

1. `python -B scripts/a27_eye952_pins.py` checks/copies public caches and frozen libraries.
2. Before each rule, `python -B scripts/a27_eye952_plan.py RULE` checks long-job status and measured budgets. Do not access long-job work directories.
3. `python -B scripts/a27_eye952_gate.py --rule RULE --mode all --resume --workers W` invokes946unchanged; `--mode collect --workers 1` explicitly repeats its independent collector.
4. `python -B scripts/a27_eye952_runner.py validate RULE` invokes947unchanged on its frozen seeds. No Eye input access.
5. `python -B scripts/a27_eye952_freeze.py RULE`; artifact check, commit/push protocol, record pushed SHA, then the unchanged947frame once and947eye once through952runner. Actual re-execution requires new owner authorization; reproduction commands do not grant it.
6. `python -B scripts/a27_eye952_recount.py RULE` audits sealed outputs; `python -B scripts/a27_eye952_finish.py` recounts947B3 and produces combined report/ledger/bulk manifest. Finish is a one-time ledger writer.

`a27_eye952_control.py RULE` coordinates these stages and rule-by-rule admission. `after-all` is used only to attach after the separately launched first all-mode command. No scientific configuration changes; all seeds remain byte-frozen946/947contracts. Generated FILE_MANIFEST.json contains every952bulk file SHA/size and is itself pinned by GENERATED_MANIFEST.json.

Replay synthetic stages in an isolated clone with a fresh administrative START timestamp and the same limits; preserve the archived run and its one-shot sentinels. Such replay grants no fresh gate credit. The authenticated public946/947 source caches used here must be present or regenerated from their pinned public books. Archived bulk hashes authenticate this run; administrative absolute paths and timestamps can differ on replay. Any actual-input rerun still requires new owner authorization.
