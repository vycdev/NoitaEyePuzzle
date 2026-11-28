# Reproduce step 1993

The experiment uses the archived step-1966 synthetic packets, the four public book pins
in the protocol, and macOS with CaDiCaL 1.9.5 through Python-SAT. Prepare the same
public editions from the source pins if the ignored copies are absent. The step-1966
reproduction note covers its archived inputs and evaluator packets.
[Base reproduction](../joinlow_1966_20261128/REPRODUCE.md)

Run the stages from the repository root on an isolated copy with a clean local work
directory and a new UTC clock receipt. Use the recorded freeze and seeds for a
replay of this experiment. Timing can change which warm horizon finishes under
its CPU limit.

```sh
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py intake "$(date -u +%Y-%m-%dT%H:%M:%S+00:00)"
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py stage1
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py archive_membership
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py freeze
# Push the freeze before producing the pilot packets.
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py pilot
# For a new run with a passing pilot, draw once and push the seeds and pilot receipt.
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py draw
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py fresh
# Run the final feasibility check only after the fresh gate passes.
~/eyeloop/venv/bin/python -B scripts/ws1993_run.py feasibility
```

For a packet-level replay with an existing local build, use a new directory
under this step's ignored `generated/` area. Copy or regenerate just the
solver's `input.json` there. The worker writes its status and optional
witness beside the copy. For the original solver, use a packet with the
integer `width` field and add the argument `fixed` after the input path.

```sh
work=results/widesep_1993_20261128/generated
"$work"/ws1993_limit 5368709120 900 ~/eyeloop/venv/bin/python -B \
  scripts/ws1993_worker.py "$work"/replay/input.json
```

The saved packet and witness pins are in the stage receipts. The evaluator
stores the synthetic truth separately. The first witness is re-encrypted
and decrypted against all nine messages before scoring. The seed and
frame are sufficient to rebuild the synthetic truth. The launcher and
guard library are kept locally with their source and SHA-256 pins, so
replay can use the same CPU and private-memory limits.
