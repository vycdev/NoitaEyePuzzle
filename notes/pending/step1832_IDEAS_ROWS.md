# Step 1832 · Language-guided letters with sites withheld

Neither English practice deck yielded readable text after the reader received up to 15 correct extra letters per message. The English model placed the correct letter in its top three at 16 of 18 positions, but the reader could not settle any candidate check and the supply result kept the pilot closed.

| Step / tier | Hypothesis and test | Outcome |
| --- | --- | --- |
| 1832-MODELS / Tier 1 | Audit disjoint public books and freeze 27-symbol character models. Replay the known key across nine messages. | PASS. Held-out English 2.738 bits per symbol, 46.47% top 1, 81.66% top 5. Finnish 2.930, 37.05%, 79.52%. Nine replays, 1,027 letters. [Model freeze](../../results/langsearch_1832_20261126/MODELS.json) |
| 1832-SUPPLY / Tier 1 | With 27 sites withheld, extend two opened English decks from 720 letters to 810 and 855 using public-source oracle letters. Keep 720-letter proposals and the unchanged reader release rule. | UNCLEAR. All four trials capped within 450 reader CPU s each, 1,787.70 total. No keys. [Power receipt](../../results/langsearch_1832_20261126/STAGE1.json) |
| 1832-RANK / Tier 1 | Rank each of 18 first-hidden positions and check all candidates against exact card paths with guessed holds open. | English top 3 at 16/18 before and after. Finnish comparator 7/18. All 486 checks unresolved in 284.03 reader CPU s. [Power receipt](../../results/langsearch_1832_20261126/STAGE1.json) |
| 1832-TRACKED / Tier 1 | Eye-like L1249, 83 cards, 27 sites withheld, 720 supplied letters. | 0/2 oracle reads at either extension. Five-case pilot and fresh panel gated. No model commitments or Eye access. [Report](../LANGSEARCH_20261126.md) |
