# Shrinking width-four conflicts · Step 1823

**No readable text appeared. The archived rank pilot passed on 0 of 3 English decks.** The wrong Finnish move stayed first through the suffix tie-break alone. The exact reader stayed closed at zero runs and zero CPU seconds. Stage 3 opened no fresh decks or sealed job. [Pilot](../results/shrinkcore_1823_20261126/STAGE1.json) · [Reader gate](../results/shrinkcore_1823_20261126/STAGE2.json) · [Fresh gate](../results/shrinkcore_1823_20261126/STAGE3.json)

The ledger and research map showed related work and no exact repeat. Step 1798 used conflicting routes to select move rows for relisting. Step 1812 added sparse suffix constraints. Step 1815 deleted proposed row and site pins with the known letters held, and step 1819 could drop rows that left a cheap segment contradiction. This step deletes individual supplied letter and glyph observations as well as proposed row pins, then uses step 1821's suffix score to break ties. [1798](ROWREPAIR_20261126.md) · [1812](LAZYSUFFIX_20261126.md) · [1815](FREESITE6_20261126.md) · [1819](RELEASE720_20261126.md) · [1821](LANGRANK_20261126.md)

The run started at 07:50:05 UTC on November 26. The precheck verified 119 frozen reader sources, 18 reader assets, and the archived release code, scorer and rank files. The five planted keys replayed all 45 messages forward and backward. On 24 tiny decks, brute force confirmed every returned core, found a legal completion for each of 1,192 proper subsets, and placed the injected wrong move in all 24 smallest cores. The deletion order found the smallest size in 21 of 24 cases. Forty further reset censuses checked the hidden-glyph trace, with 20 native refutations and zero false ones. [Pins](../results/shrinkcore_1823_20261126/PINS.json) · [Checks](../results/shrinkcore_1823_20261126/STAGE0.json)

After a deletion, contiguous observations remain linked by their known moves. A run after a gap gets an unconstrained starting deck, and only runs starting at clock zero share the original reset. The proof rebuilds adjacent-glyph constraints and propagates possible sites through the hidden glyphs when a retained run reaches them. Each call has a 0.45-second awake cap. Each distinct proved core gives every implicated row a vote worth one divided by the number of its pinned rows. [Frozen rule](../results/shrinkcore_1823_20261126/PILOT_RULE.json) · [Rank seal](../results/shrinkcore_1823_20261126/RANK_SEAL.json)

| Archived case | Proved / tried | Retained letters / rows | 1819 rank | 1821 rank | Core only | Core + suffix |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| English floor, 600 | 8/11 | 12–186 / 7–17 | 12.5 | 6.75 | 12.5 | 12.5 |
| English floor, 720 | 14/15 | 27–429 / 9–20 | 16 | 3 | 17 | 17 |
| English non-adjacent, 720 | 17/18 | 17–164 / 9–18 | 13.5 | 4.5 | 14.5 | 14.5 |
| Finnish floor, 600 | 0/0 | — | — | — | — | — |
| Finnish non-adjacent, 720 | 0/1 | — | 1 | 1 | 8.5 | 1 |
| Matched floor shuffle, 600 | 8/12 | 12–152 / 7–15 | — | — | 17 | 17 |
| Matched non-adjacent shuffle, 720 | 14/14 | 7–166 / 5–17 | — | — | 15.5 | 15.5 |

Ranks are medians for the known wrong moves. The shuffles use the wrong moves of their matched parent decks. Nine initial checks capped and one completed without reproducing the archived proof. The 61 proved outputs yielded 60 distinct cores within decks. Only 24 of 61 reduced the number of proposed rows, so the median stayed at 14. Just one of the twelve English top-four slots held a wrong move. One English floor core had 402 unresolved final deletions. The pilot spent 2,907.58 worker CPU seconds. [Per-case records](../results/shrinkcore_1823_20261126/STAGE1.json) · [Totals](../results/shrinkcore_1823_20261126/TRACKED_ROWS.json)

| Date | Step | Solver and model | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-26 | 1823 | Sparse conflict deletion and suffix tie-break, W4, 83 cards, sites supplied | 600 and 720 | Archived rank cutoff 0/3 English, 0 reader runs | 0.45 awake s per subproof, two workers |

One restart removed an unused inherited diagnostic log and kept the original pilot deadline. All inputs were synthetic. The tracked proof records and reproduction commands contain the evidence for this run. [Restart](../results/shrinkcore_1823_20261126/PILOT_RESTART.json) · [Retention](../results/shrinkcore_1823_20261126/RETENTION.json) · [Reproduction](../results/shrinkcore_1823_20261126/REPRODUCE.md)

NEXT: Measure whether two interleaved width-six move rows can be recovered with the reset, sites and other moves supplied on archived practice decks.
