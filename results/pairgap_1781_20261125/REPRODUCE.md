# Reproduce the synthetic pilot

From the repository root with the Mac research Python, run the command below. It restores the eight public source editions in ignored `generated/pairgap_1781`, checks their hashes, regenerates both score tables from the frozen seeds, and removes its scratch. The command reads the committed mask from `PROTOCOL.json`. The published Eye ciphertext is accessed only by the separate setup and Eye commands.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
  ~/eyeloop/venv/bin/python -B scripts/pg1781_run.py reproduce
```

The expected result is byte-identical calibration and holdout tables, a pooled cutoff of 141, and `POWER_STOP`. The setup mask, named dependencies and source editions are recorded in the [protocol](PROTOCOL.json).
