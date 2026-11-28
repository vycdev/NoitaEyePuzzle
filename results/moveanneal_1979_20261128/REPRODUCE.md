# Replay step 1979

Use macOS, Apple Clang and the repository's Python 3.12 puzzle environment
with SciPy. The sources and the exact input allowlist are in
[PILOT_PLAN.json](PILOT_PLAN.json). For missing historical synthetic inputs,
start with the replay instructions for
[step 1976](../cribcontent_1976_20261128/REPRODUCE.md) and
[step 1965](../spacefree_1965_20261127/REPRODUCE.md). The native scorer
includes the unchanged cc1976-v1 implementation.

Run the commands in a disposable checkout with this step's generated
directory and stage receipts initially absent. Use a fresh copy of the
historical inputs. Only this step's own receipts are written.

```sh
py=~/eyeloop/venv/bin/python
"$py" -B scripts/ma1979_run.py intake --start "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$py" -B scripts/ma1979_run.py validate
"$py" -B scripts/ma1979_run.py pilot
"$py" -B scripts/ma1979_audit.py
```

For individual score replay, expand the 16 `p=q` entries in
[PILOT.csv](PILOT.csv) into 83 integers in destination-slot order, filling
remaining slots with their indices. Pass that row on standard input to
`ma1979-v1 PACKET 0.12 AWAKE_DEADLINE`. `PACKET` is the pinned wire for the
specified deck, control kind and crib. `AWAKE_DEADLINE` is a future value
on Python's `time.CLOCK_UPTIME_RAW` clock. The output contains both
opening scores, the exact solver's receipt and any witness. Native CPU
caps can change node counts and output on another machine. The audit
verifies the observed witness count and independently recomputes sampled
return scores. [Local replay manifest](RETAINED.json)
