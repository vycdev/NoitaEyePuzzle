# Separator16 root explanations and the K24 gate

Both supplied-support K24 practice decks read all 1,027 characters and
re-encrypted all nine messages exactly. The new explanation pass cut rule
cost below 50 ms on both decks. **English rules still had a median of 10
facts against the four-fact limit, so the fresh K24 search stayed gated.**
The tracked move-and-support-withheld practice result remains K36 with
jc1966-v2.
[Intake](../results/explainrefute_1990_20261128/STAGE0.json) ·
[Gate results](../results/explainrefute_1990_20261128/STAGE1.json)

| Deck | Deletion sweeps → explanation, median CPU s | Deletion → explanation, median facts | Proposals per 1,200 CPU s at median cost |
| --- | ---: | ---: | ---: |
| EN1 | 2.276518 → 0.027824 | 2 → 10 | 527 → 43,129 |
| FI1 | 1.146418 → 0.002648 | 1 → 1 | 1,046 → 453,172 |

The comparisons use the same 20 refuted proposals per deck as step 1987.
The new timing includes writing the query, tracing, independent replay with
unmentioned memberships free, and any bounded split and final verification.
The count estimates divide 1,200 by those medians. They exclude proposing
and the learned search's mix of root survivors and tree searches.
The size limits were four facts for English and two for Finnish.
The raw medians were 83 and one. Fifteen English contradictions occurred
in glyph propagation. Seven of the English rules still cited all 83 cards
after refinement. Fourteen Finnish contradictions occurred in the bridge
check, where a single membership fact often sufficed.
[Published gate](../results/explainrefute_1990_20261128/GATE_FREEZE.json)

The bridge and move checks attach reasons to eliminated candidates and
arrow entries. The glyph checker builds position-specific dependencies
on demand for the current glyph. Grouped constraints and exhausted proof
budgets can retain the full proposal as a sufficient reason. Verification
uses the original fast checker. A rule over two facts may get up to eight
split probes within the 25 ms refinement window, with the raw verified
reason available if the reduced rule does not replay.

The intake matched all four rebuild hashes and 500 frozen query states.
The final oracle matched verdicts and state hashes on 2,000 fresh queries
each for EN1, FI1, W4 and glyph shuffle. Another 8,748 queries covered all
ternary memberships on 12 six-card decks with 35 enumerated legal keys.
All 14,170 explanations replayed, and no explanation excluded a legal toy
support or a planted practice support. A development trace had 18 unsound
toy suggestions because it cited individual positions when forcing an
action. The repaired trace requires a proof that the entire alternate
action is impossible. The development suggestions were discarded.
[Final oracle](../results/explainrefute_1990_20261128/ORACLE.json) ·
[Toys](../results/explainrefute_1990_20261128/TOYS.json)

The run began at 05:40:14 UTC on November 28. The timing gate completed
after 2,031.902 measured awake seconds. It left the four fresh plants,
matched search controls, K18 and the learned-search projection unrun.
The retained library, packet wires, query sets, rule streams and two
verified witnesses support replay. All tested decks were synthetic.
[Replay instructions](../results/explainrefute_1990_20261128/REPRODUCE.md) ·
[Retained files](../results/explainrefute_1990_20261128/RETAINED.json)

**Next task.** Test whether selecting shared membership facts across a
whole glyph-path contradiction yields English rules within the four-fact
limit.
