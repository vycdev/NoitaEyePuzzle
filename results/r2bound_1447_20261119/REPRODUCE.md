# Reproducing step 1447

The model, caps, input hashes, scores, selector and random seeds are listed in
[PROTOCOL.json](PROTOCOL.json). [STAGE0.json](STAGE0.json) gives the allowlisted
step-1393 and step-1436 files and their hashes. The saved step-1400 null is the
local step-1436 port. All packets and diagnostic keys are revealed practice data.

Use the Mac workspace and Clang with CommonCrypto. Run the controller with the
absolute venv Python and bytecode disabled. A replay with new wall timings needs
its own start receipt and protocol freeze. The existing receipt hashes refer to
the original executions, including their timings.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rb1447_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rb1447_run.py exact
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rb1447_trial.py freeze
```

Publish the freeze before running the timed practice cases.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rb1447_trial.py validation
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rb1447_trial.py bite
```

The panel and reduced-prefix stages require their respective continuation gates.
The controllers write copied packets, the materialized source, binary, native
outputs and separately timed child receipts in ignored `generated/rb1447/`. The
planted path probe uses the packet seed plus 1,447,000. The exhaustive toy
generator and toy language table are in `scripts/rb1447_oracle.py`. The
600-second OFF replays run once with both bound observations and again with the
original binary for an uninstrumented throughput measurement.
