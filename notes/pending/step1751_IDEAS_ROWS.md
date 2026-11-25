# Step 1751 pending Tier 1 rows

The joint solver reproduced the Finnish text with 760 supplied letters, and neither solver recovered complete text at 600. All three controls kept the copy windows, with one proved keyless and two reaching their limits without a key.

| Tier 1 row | Test | Result |
| --- | --- | --- |
| 1751-REPLAY760 | Reproduce the opened Finnish 760-letter joint read. | PASS. 1,027/1,027 letters, nine exact re-encryptions, same witness hash, 52.51 CPU s. |
| 1751-COPYNULL760 | Apply the joint solver to two other move laws with the same English text, letters and 18 copy windows. | Both known keys replayed nine messages. Far proved keyless in 347.17 CPU s. Near capped without a key at 1,200.11 CPU s. |
| 1751-LADDER600 | Compare joint and v6 with the same proposal on fresh English and Finnish draws. | Both 0/2 reads. Wrong reset names / used rows / absent rows were 0/2/1 and 0/5/4. Windows fixed no additional planted row at root. The English case used 2,403.83 CPU s including worker overhead. The rule kept the 450-letter rung closed. |
| 1751-COPYNULL600 | Run the near move law on the same English text at the lowest attempted rung. | Nine-message and 18-window replay passed. Joint capped at 2,376.82 solver CPU s, with no key or readable output. |

[Report and receipts](../COPYLADDER_20261125.md)
