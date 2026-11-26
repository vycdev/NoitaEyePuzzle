# Reproduce the 1801 W4 practice draw and replay

Use the lane 1 checkout on Apple Silicon with Python 3.12 from `~/eyeloop/venv`.
The frozen 119-file source set is recorded in [PINS.json](PINS.json).
The local native assets were copied from the hash-verified step 1791 build.
Keep the source books and checked packets in `generated/sealw4na720_1801/`.
The [generated manifest](GENERATED_MANIFEST.json) records byte counts and SHA-256.

To verify the opened pilot and reconstruct both draws in memory, run:

```sh
~/eyeloop/venv/bin/python -B scripts/sn1801_replay.py pilot
```

The replay uses the seeds in [PILOT_PROTOCOL.json](PILOT_PROTOCOL.json) and
the exact source exports and normalized-body digests recorded there. It
checks regenerated packet and answer bytes and physically replays decisions
that carry a legal key. It leaves the original receipts in place.

A completed sealed panel can be checked with
`~/eyeloop/venv/bin/python -B scripts/sn1801_replay.py sealed`. The command
requires the earlier seed digest check and pushed decisions. The sealed
seeds and answer files stay local, and the replay leaves permissions alone.

The original stage entry points are `scripts/sn1801_panel.py stage0`,
`scripts/sn1801_panel.py pilot`, and `scripts/sn1801_panel.py sealed`.
The experimental entry points publish checkpoints to origin as part of the
protocol. The recorded run uses two workers, 19 starts per plant, and a
2,400 CPU-second reader allowance. The exact proposal work vector, source
URLs, framing, launch threshold, and success rule are in the protocol
receipts.
