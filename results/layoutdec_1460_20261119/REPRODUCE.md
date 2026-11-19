# Reproduce the opened LAYOUTDEC practice run

Use an isolated checkout with the archived **opened** 1458 packets and answers, the corrected 1458 frontier executable and 1394 tables, and the 1455 supplied-reader dependencies and opened en0 root. The required paths, seeds and SHA-256 hashes are in [the replay pins](STAGE0_PINS.json) and [the protocol](PROTOCOL.json). This run used the Apple Silicon Mac build and the Python packages recorded in the protocol.

In a clean reproduction workspace, create an ignored work directory and set `START_UTC` in the replay namespace to the new run's current UTC start.

```sh
mkdir -p generated/ld1460
printf '*\n' > generated/ld1460/.gitignore
~/eyeloop/venv/bin/python -B -c 'import sys; sys.path.insert(0, "scripts"); import ld1460_common as c; import ld1460_replay as r; c.START_UTC = c.guard.utc(); r.run()'
~/eyeloop/venv/bin/python -B scripts/ld1460_build.py
```

Use the original freeze for the experiment settings and the published [CLI correction](CLI_CORRECTION.json) for the runnable wrappers. Publish the input hashes for a new timed reproduction before the searches. Set the runner's protocol and correction receipt paths to the newly published equivalents in that reproduction workspace. An independent build can produce a different executable digest.

```sh
~/eyeloop/venv/bin/python -B scripts/ld1460_run.py factorial
~/eyeloop/venv/bin/python -B scripts/ld1460_run.py panel
```

The per-engine receipts pin the untimed verification indexes and native witness streams under `generated/ld1460`. Wall conditions affect how much deterministic search fits inside the time cutoffs. Every scored certificate is checked with independent forward and backward physical replay.
