# Step 1829 · W4 reader budget

The frozen reader recovered the Finnish practice message exactly, but none of the three English practice decks yielded readable text after roughly 900 CPU seconds each. Two English decks repeatedly hit the memory limit and the other stopped adding saved constraints, so the pilot did not qualify for a long job and the cause of the recovery limit remains open.

| Test | Tier | Result |
| --- | ---: | --- |
| 1829-REBUILD | 1 | PASS. Six original inputs matched hashes. Four planted keys replayed all 36 messages. Both shuffles matched the archived prefix and suffix glyph counts. [Inputs](../../results/budgetw4_1829_20261126/STAGE0.json) |
| 1829-RESUME | 1 | PASS. Finnish 1,027/1,027 in 33.63 CPU s and five-card toy 162/162. Interruption restored a proposal and saved proofs and preserved the completed toy slice. [Controls](../../results/budgetw4_1829_20261126/STAGE1.json) |
| 1829-TRACKED | 1 | W4, 83 cards, supplied sites, 600/720 supplied letters. English 0/3 legal keys. CPU s 902.55/901.27/901.50 and peak RSS GiB 4.59/5.27/5.05 for 600 floor, 720 floor and 720 non-adjacent. Memory stops 0/4/5, with no new fixed rows or saved conflicts in the last third. NO-GO for long job. [Pilot](../../results/budgetw4_1829_20261126/STAGE2.json) · [Report](../BUDGETW4_20261126.md) |
