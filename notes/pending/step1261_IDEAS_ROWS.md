The six-card failure comes from finding moved supports: supplying them restores both exact puzzle certificates, while four unassisted seeds recover none. The frozen expected-width fix passes width five but fails width six; all text and names were supplied and nothing newly readable appeared.

|Tier|Hypothesis|Expected observation|Test|Result|Numerical line|
|---|---|---|---|---|---|
|1|Wrong support estimates cause the width-six cliff|True supports restore recovery|Two graded EN/FI inputs; supports, tables, four unassisted seeds|Support finding identified; no cipher SIGNAL|Supports 2/2; tables 2/2; unassisted 0/8; moved 100%/100% versus 0.76%/9.26%|
|1|Expected-width projection moves the whole-text cliff|Fresh width above four passes 90%/10% and exact replay|Frozen W(s) ladder, stopping at first failure|Largest passing fresh s=5; finite failure UNKNOWN for exclusion|s5: plants 100%, controls 0%, certificates 2/2; s6: plants 69.72%, controls 0%, certificates 1/2|

Tracked number: 2026-11-10 | 1261 | width-projected soft pass + 1259 converter | version W(s), k=26 | known letters = whole text and names | budget 600 s.

Checks: 10 full-size known-key round trips, 10,270 characters; 3 fitted exhaustive sets; fitted small s6/s8 both certify; pushed s4 certifies; 2 faults rejected. Independent final replay: 20 certificates, 20,538 characters; 20 input seeds; frozen solver unchanged and no owned worker left.

Report: notes/TCWIDEFIX_20261110.md; receipts: results/tcwidefix_1261_20261110/.

NEXT: Test an exact-six-card support latent with support-level EM on fresh W(6) plants, with whole text and card names supplied.
