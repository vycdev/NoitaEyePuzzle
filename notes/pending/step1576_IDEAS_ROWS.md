# Step 1576 FREQSPLIT43

The Finnish pilot showed that exact search could reject some wrong move-row groups quickly, but the 43-card English decoder removed at most 2.94% of a letter's candidates and fixed no rows. The English decoder and baseline used their full paired budgets without a readable certificate, and the suffix-shuffle control was rejected at the root.

| Step | Idea | Test | Result |
|---|---|---|---|
| 1576-FREQSPLIT43 | Recover frequent move rows by refuting whole groups of legal possibilities | Freeze a type and moved-card partition, audit its exactness on seven- and nine-card toys, then gate a 43-card English pair on a 43-card Finnish pilot. | Tier 1, SPLIT-NONE. Eight nonempty Finnish first-card cubes refuted. At 43 English, 23 refutations removed at most 2.94%, with no fixed rows. Neither paired arm certified by 3,600 CPU s. Shuffle UNSAT at root. [Report](../FREQSPLIT43_20261121.md) |
| 1576-FREQSPLIT83 | Check if the fast wrong-row refutations carry across to the compact 83-card formula | True space row and three distinct seeded wrong rows, with the full English text and floor readers, 120 CPU s each and a 5 GiB watchdog. | Tier 1, one wrong row UNSAT in 0.007 CPU s. True and two wrong rows capped, with native slice overruns recorded. No certificate at 4.13 GiB. [Report](../FREQSPLIT43_20261121.md) |

| Cards | Crib | Extra key clues | Decoder vs baseline | Budget |
|---:|---|---|---|---|
| 43 | Full 1,027, floor readers | None | Zero certificates in both arms, largest row cut 2.94%, no fixed row | 3,600 CPU s each, paired, 4 GiB per child |
