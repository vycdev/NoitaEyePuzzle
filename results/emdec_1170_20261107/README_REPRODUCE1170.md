# Reproduce EMDEC1170

Use Python3.12 with NumPy and SciPy, Apple clang++, and one library thread. The campaign used `/Users/vycdev/eyeloop/venv/bin/python`; the scripts set numerical thread counts and all temporary/cache paths before importing NumPy. No package was installed for the experiment.

Do scientific regeneration in a separate disposable clone of the final commit. Preserve the committed receipts as the reference; never run the campaign `stage0`, `flow`, `common`, `pilot`, `ladder`, `gate`, `stage4`, `eye` or `close` entry points as a replay: those are the historical campaign controllers, and some commit/push or can conditionally access Eye input. The additive em1170_final40_close controller also commits/pushes and is not a replay entry point. The low-level commands below do not post or read Eye input.

1. Restore the exact twelve public books and bigram table with `scripts/em1170_restore.py`. It verifies every raw and normalized SHA from SOURCES1170, and the rebuilt table SHA from LM_FREEZE1170. A changed remote edition is an external source-version mismatch, not a substituted corpus.
2. Under the libproc supervisor, run `scripts/em1170_build.py cert`, `scripts/em1170_build.py viterbi`, and `scripts/em1170_build.py null`. These build only ignored local assets.
3. `scripts/em1170_inputs.py ladder` regenerates the exact1065 source/key/null packets from seeds1170100000-1 and1170150000-1 using the committed source metadata. `gate` regenerates1170400000-3/1170450000-3 only if that historical stage was actually reached. This writes copies of input seals in the disposable clone; the committed originals remain the reference.
4. Export a rung specification with `em1170_ladder.rung_spec(row, rung)` from the regenerated input seal. K exports only the naming; C24/C12 export only the declared opening letters; R exports ciphertext only. Do not include diagnostic_truth in a fresh solver packet. Save the exported spec under generated/em1170/inputs.
5. `scripts/em1170_hmm.py INPUT.json UNIQUE_REPLAY_TAG` regenerates the40-iteration EM proposals. `scripts/em1170_pipeline.run(spec,cap,UNIQUE_REPLAY_TAG)` runs the same proposal/certification pipeline under supervised children, with cap600 forK/C24/C12,900forR and300fornulls. Set EM1170_REPLAY_UTC_START to the current UTC ISO timestamp in the disposable clone, giving the replay its own measured3.5hour window. Use a new tag so the original output and iteration logs remain untouched. Compare numerical outputs and reencryption, not timing or compiler Mach-O UUIDs.

For report-only A27v3 scoring in the disposable clone, first run scripts/cm1164_readability.py under the same supervisor to regenerate the exact public11/84training texts and verify their historical hashes, then scripts/em1170_score.py to rebuild the owned scoring assets. These update copied readability receipts in that disposable clone; the committed originals remain the reference. They do not import Eye input or post anything.

Example supervision, after importing em1170_common has created the storage directories:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/cm1164_limit.py --cap 600 --memory 6442450944 --mode libproc --receipt generated/em1170/logs/restore_replay.monitor.json -- scripts/em1170_restore.py
```

All original commands, exact input/output sizes and hashes, monitor receipts and specs are recorded in CHILDREN1170, the output seals, and GENERATED_MANIFEST1170. Regenerate only synthetic data; this recipe grants no Eye access. The original LM, amendment, decoder freeze, seeds, caps, success rule and exposed-only diagnosis scopes are authoritative. This is procedural separation in one executor workspace, not a claim of an independent blind evaluator.
