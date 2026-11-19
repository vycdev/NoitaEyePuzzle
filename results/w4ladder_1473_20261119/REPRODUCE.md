# W4LADDER reproduction

Use the repository root and the pinned macOS Python runtime. Start in a clean copy with the required ignored inputs listed below. The four commands reproduce the stage checkpoints and make task-local commits at the freeze and seal boundaries. The panel command applies only when the development receipt authorizes it.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4l1473_run.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4l1473_run.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4l1473_run.py stage2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4l1473_run.py stage3
```

Stage 0 verifies the sources at `f4042695a`, uses the exact opened 1466 replay packet and archived certificate stream, and rebuilds both pinned root exporters. The row control uses the opened 1414 English packet and catalogue in the paths recorded in [PINS.json](PINS.json). Stage 1 compares the 1414 source and key generator with its opened English reference. Its sampler uses the original ordered `generated/hw1321/moves.npz` and the original read constraint. For A and B, reject a draw when its type is outside that rung, then continue consuming the same RNG sequence. Full W4 repeats the unmodified sampler and its odd-move sanity check.

The development source files are the public, previously used 1412 books pinned in the freeze. The generator takes a new passage draw for this run. Within a language, all three rungs use the same passage and start the key RNG from the same seed. The frozen 1471 control and the channelled encoding share each full-W4 packet and root export. All runs use the pinned C1 language assets and rules.

The watchdog records launch disk space, peak RSS and the exit of every solver child. Process commands and absolute uptime deadlines are in the launch receipts. The stage controller regenerates deadlines on replay. Native compiler metadata and runtime statistics can vary by machine. Synthetic input seeds, source hashes, and move and text checks are in the stage receipts.
