# Unsubmitted width-five support split proposal

Use the three most frequent source symbols on each 29-card full-text practice packet. Those symbols have IDs 26, 4 and 19 on EN0 and EN1, and 26, 0 and 19 on FI1. With their true support sets supplied, all three plants replayed in 44.663–57.966 seconds. The proposed worker receives the known text and ciphertext only. It uses the same reset, floor readers and width-five model. [Diagnostic](STAGE3.json)

| Practice root | Exact three-set tuples before opening checks | Upper bound after individual row checks | Serial budget at 450 s for each tuple in that upper bound |
| --- | ---: | ---: | ---: |
| EN0 | 3,148,535,510,466,263 | 72,746,304,833,755 | about 1.04 billion years |
| EN1 | 3,148,535,510,466,263 | 77,980,230,974,352 | about 1.11 billion years |
| FI1 | 3,148,535,510,466,263 | 486,366,415,983,840 | about 6.94 billion years |

The third column multiplies separate row counts. Joint message constraints may close many of these tuples at once. The last column budgets each tuple at the observed rung cap and quantifies the scale of straightforward enumeration. [Local row counts](LOCAL_SPACE.json)

Adapt the width-four step 1651 split to the existing diagonal literal of each width-five move row. Its complement means that the site moves after the common advance. On EN0 and EN1, probe both polarities for the three selected symbols and rank by the product of propagation lengths, with ties broken by source frequency, letter ID and site. Choose up to eight flags, with at most three per symbol. Their polarities partition the entire key space into at most 256 disjoint leaves per root. Check the partition and the refuted prefixes against the literal tiny cases before running a practice root. [Width-four split](../../notes/CUBE31_20261123.md)

Reuse one solver per root. Prune by propagation first, then give the remaining leaves short round-robin solve slices with a total allowance of 12 seconds per leaf. Refutations can close prefixes and cover every leaf below them. Leave capped branches open. The two-root pilot projects at most 512 plant leaves and 6,144 seconds of plant search. With up to 60 seconds of initial formula preparation per root and two 450-second matched shuffles, the projected serial budget is 7,164 seconds, or just under two hours, before parity checks and closeout. The width-five closure rate is unmeasured.

Require both roots to produce independently replayed keys and both shuffles to be ruled out before testing FI1. Record leaf counts, prefix refutations, time to replay and open leaves. If a plant caps, use the measured open subtrees to decide whether a stronger exact pruning rule is needed. This proposal has been recorded locally and remains unsubmitted.
