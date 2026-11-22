## Step 1622 · ROWREFINE29

Postponing rare deck moves made the formula smaller, and the small tests found the same legal keys. Only the original solver read the entire Finnish practice text, so the English run and its shuffle stayed unrun.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1622-ROWREFINE29-EXACT | Defer complete rare-letter rows of interior deck copies with every known observation in place, then restore the first violated row on the same solver. | PASS. Five exhaustive sets matched, with 1,200 legal keys among 37,920. One restoration excluded a false fork history and preserved the four-cycle key. Initial clauses fell by 325,618 on FI1 and 383,936 on EN0. [Build](../results/rowrefine29_1622_20261122/BUILD.json) |
| 1622-ROWREFINE29-960 | Compare stock and refinement on opened 29-card W4 at 960 letters with the true F layout supplied. | UNCLEAR. At 300/30 awake seconds on FI1, stock qualified 1/1 with 1,027/1,027 letters and all nine replays. Refinement qualified 0/1 and capped at prefix with zero candidates or restored rows. EN0 at 300/45 and its pinned suffix shuffle stayed unrun. [Report](../ROWREFINE29_20261122.md) |
