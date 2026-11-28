# Separator16 symmetry clause replay

The original join uses first-occurrence tokens for letters seen in the pattern,
fixes the space reader to site zero and orders the remaining reader sites.
The new join expresses the last rule with cumulative Boolean bounds.
The two joins use the same legal puzzle keys.

For space at site `s`, move old site `p` to `p-s mod n`. Rotate the reset
deck by the same amount and conjugate the space move. The ordinary advance
commutes with this coordinate change. Reads, moves, the space support size
and complete message replay are preserved. Space selects a unique rotation.
Crib token IDs follow first occurrence across all nine messages in packet
order, with space using its reserved ID. Letters outside the crib can be
renamed in increasing site order because their names appear in no input
constraint. Distinct reader sites give one such naming for each orbit.

For each anonymous reader, the clause chain defines `B[p]` as the
disjunction of its one-hot site variables through position `p`.
For each adjacent pair `a,b` in the anonymous token list, the join imposes
`B_b[p] -> B_a[p-1]` at every position. This holds exactly when the
site for `a` is smaller than the site for `b`. The cumulative variables
are fully determined by the site assignments. The oracle counts raw keys
with the supplied equality-token IDs fixed and with every space site and
anonymous naming free. It compares complete key sets by physical enumeration,
the partitioned unrestricted join, the archived join and the cumulative join.

The [freeze](FREEZE.json) pins the solver source, binary backend, resource
launcher, library, archived packets, timing rule and gates. The
[oracle](ORACLE.json) records every toy and the original and new clause counts.
The freeze also counts the changed clauses directly from the full-size crib
reader domains before the first full-size solver call.

From the lane 1 checkout with the archived step 1999 store and venv:

```sh
mkdir -p results/symbreak_2005_20261128/generated
~/eyeloop/venv/bin/python -B scripts/sb2005_oracle.py results/symbreak_2005_20261128/generated/replayed-oracle.json
```

The original timed run executed `scripts/sb2005_run.py freeze`, committed its
result, then executed `scripts/sb2005_run.py pilot` and
`scripts/sb2005_run.py development`. The failed 24-cell gate triggered the
30-cell comparison on the same opened decks. The controller reads the archived
four-deck comparison and uses the saved awake clock and two single-threaded
workers. The retention manifest lists the native build, input packets and
witnesses used for the final checks. [Manifest](RETAINED.json) · [Replay audit](REPLAY_CHECK.json)
