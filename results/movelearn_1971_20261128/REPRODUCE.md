# Reproduce step 1971

The [freeze](FREEZE.json) records the exact input allowlist, compiler, binary
digest, case order and decision rules. The development packets come from
[step 1966](../joinlow_1966_20261128/PRACTICE_PACKETS.json). The supplied-move
intake uses the archived EN1 K12 packet. The fresh generator, if gated in,
uses the public book editions pinned by step 1941 and the corrected step
1965 adjacent-repeat handling. The text, keys and glyphs in all solver
packets are synthetic.

Use Apple Clang and Python 3.12 with SciPy. Rebuild the timed binary from the
repository root with the same flags used in validation.

```sh
clang++ -std=c++20 -O3 -Wall -Wextra -Werror scripts/ml1971_v1.cpp -o results/movelearn_1971_20261128/generated/ml1971-v1
```

Reproduce a single recorded solver run using its pinned `wire` file and
the recorded per-case CPU cap. The last argument is zero to enumerate all
reachable keys within the CPU budget. Obtain the awake deadline from
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` plus the available seconds. Put
the output files under the task's ignored `generated/` directory.

```sh
results/movelearn_1971_20261128/generated/ml1971-v1 \
  packet.txt keys.jsonl status.json progress.jsonl CPU_CAP AWAKE_DEADLINE 0
```

The two controllers are `scripts/ml1971_toys.py` for `intake` and `validate`,
and `scripts/ml1971_run.py` for `freeze`, `ladder`, `controls`, `draw`,
`fresh` and `near`. Use a disposable checkout and new clock record for a new
run. The timed controller checks that the frozen files match the committed pins
and that the freeze is on origin/main. A new `draw` is only eligible after the
controls pass. Commit and push the seeds before running `fresh`.

The exhaustive oracle checks that the selected wrong toy patterns admit zero
keys. A repeated ordinary token can occur in a legal plaintext, so the
repeated-token edit alone does not establish rejection.

Key counts are mechanical representatives. They quotient unused reset
assignments and uncribbed letter naming and are distinct from plaintext
replay classes. A CPU cap leaves counts as lower bounds. Root domains are
the first fixed point. Other snapshots are the best values at individual
visited nodes. Peak learned arrows count nonidentity assignments beyond
the supplied arrows in any visited branch, including speculative decisions.
The phase clocks cover propagation. The remainder includes initialization,
search branching, snapshotting, any replay emission and budget checks.
