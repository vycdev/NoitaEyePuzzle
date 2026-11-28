Supplying the 16 touched positions let the exact solver recover every arrow and read both practice decks from their K24 equality patterns. Spaces alone capped keyless, and the crib-only ranker missed a full top-24 capture on all six decks.

| Date | Step | Tier | Idea | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1981 | 1 | Split the Separator16 move into touched positions and arrows, then infer the touched positions from repeated glyphs near spaces. | The supplied-support pattern runs read 2/2 decks, recovered 32/32 arrows, and re-encrypted 18/18 messages. Both spaces-only runs capped keyless and all four controls exhausted keyless. Inferred support captured 0/6 full top-24 sets, with median top-16 hits 3.5 versus 3 for shuffles and 4 for W4. | [Report](../MOVESUPPORT_20261128.md) |

| Date | Step | Solver | Family version | Crib and K | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1981 | su1981-v1 and ss1981-v1 | Separator16 with supplied support or with support ranked from the crib | Equality pattern and spaces-only at K24, 107 distinct cells per deck | Supplied support read 2/2 pattern and 0/2 spaces-only. The four controls exhausted keyless. Inferred support captured 0/6 full top-24 sets. The K24 joint handoff, K18 and fresh reads were gated out. | 1,200 CPU s per solver plant, 120 per solver control, at most two workers. Ranking took under 2.3 CPU s per case. |

NEXT: Measure support identifiability on fresh synthetic decks with the full space schedule supplied, using exact constraints across multiple spaces.
