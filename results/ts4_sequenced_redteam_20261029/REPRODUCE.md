# Reproduction and stop

The commands below read only the specified historical synthetic closure and write only under this task's generated directory. Set NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle, PYTHONDONTWRITEBYTECODE=1, and repository-local TMPDIR/XDG_CACHE_HOME. One Node process, `--single-threaded --v8-pool-size=1`, and single-thread numeric environment variables are required.

1. Verify REBUILD_SEAL.sha256. Run `node --single-threaded --v8-pool-size=1 results/ts4_sequenced_redteam_20261029/precheck.cjs results/ts4_sequenced_redteam_20261029/generated/replay-new.json`.
2. Run `/Users/vycdev/eyeloop/venv/bin/python results/ts4_sequenced_redteam_20261029/check_metrics.py`; its current output path overwrites the task-local metrics receipt.
3. `copied_precheck.cjs` intentionally preserves the failed comparison: it runs the copied step148 source routine on step121 TB3 anchor seeds. It stops on the first ciphertext mismatch; do not treat that as a valid historical TB3 seed replay or run fresh plants.

The generated runtime snapshot and receipts are ignored; GENERATED_MANIFEST.json lists their size and SHA256 as observed at closeout. It includes copied public dependencies but no synthetic packet dumps. Historical inputs remain in lane 2 and books in lane 1. Do not call historical scripts that write into those clones.
