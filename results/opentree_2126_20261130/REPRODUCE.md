# Reproduce ot2126-v1

Run on macOS with Python 3.12, the pinned PySAT backend, and the original
read-only sibling checkout at `../NoitaEyePuzzle`. Use an empty step 2126
results directory for a fresh replay. The [freeze](FREEZE.json) records the
five step sources, public-book downloads, frozen range tier, public geometry
receipt and stage rules. Restore the four books to their recorded
`generated/books/pgNNNN.txt` paths, and put each download URL on a line in the
corresponding `pgNNNN.url` file. Obtain the books from the recorded public
mirrors and verify their SHA-256 hashes.

Set the start clock before running the checks.

```sh
mkdir -p results/opentree_2126_20261130/generated/books
~/eyeloop/venv/bin/python -B - <<'PY'
from datetime import datetime, timezone
import json
from pathlib import Path
from time import CLOCK_UPTIME_RAW, clock_gettime

path = Path("results/opentree_2126_20261130/START.json")
with path.open("x") as stream:
    json.dump({"utc": datetime.now(timezone.utc).isoformat(),
               "start_awake": clock_gettime(CLOCK_UPTIME_RAW),
               "hard_awake_s": 14400, "clock": "CLOCK_UPTIME_RAW"}, stream)
PY
~/eyeloop/venv/bin/python -B scripts/ot2126_protocol.py
~/eyeloop/venv/bin/python -B scripts/ot2126_run.py stage0
~/eyeloop/venv/bin/python -B scripts/ot2126_run.py stage1
```

The source generator folds accents into a 26-letter alphabet and selects
continuous windows from the middle half of each book. At a fork it switches
to occurrences with the same current word stem
and distinct next letters or space, enforcing the published fork shape. The
key size is drawn uniformly from 8 to 16 per sheet. The practice ciphertext
and evaluator answers have separate files. The checker receives ciphertext
and only the tested partial space and equality pattern, always with the
full size range. Each verdict is a refutation, a certified consistency
decision, or an unresolved call at the one-CPU-second micro-pilot cap.
The cap is checked between construction steps and native SAT slices.

The retained [call journal](CALLS.json) identifies tree cells by the frozen
ciphertext trie traversal, in body order and then clock order. A sibling
row gives its edits against the true pattern at that clock. Nonnegative
values denote named letter classes, `-1` is a space, `-2` is an unnamed
letter, and `-3` or an absent entry is undecided. Named classes are anonymous
to the language. Refutations can occur in deterministic board propagation
or at a SAT horizon. Only a full-body decision certifies consistency.

A known letter advances the deck. An unnamed letter can use any occupied
non-space site and takes the same advance. An undecided cell can use any
occupied site, with a space move conditional on hitting the space site.
Closure starts a new board after an undecided cell because its effect on
the previous board is unknown. The SAT equations still connect the decks
on both sides. The known equalities, all-different reader sites, reset and
move permutations, and support bounds remain in force.
