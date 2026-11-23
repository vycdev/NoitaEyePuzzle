## Step 1649 · LENGTHSTAGED31

The eager solver recovered all 1,027 letters of the Finnish practice text, while starting all nine messages at 24 letters reached the time limit before finding a candidate. The first 31-card test with 899 supplied letters also reached its time limit without a reading, and its matched shuffle was saved for later.

| ID | Hypothesis and expected observation | Test and numerical result | Tier 1 outcome |
| --- | --- | --- | --- |
| 1649-LENGTH-EXACT | Extending the known lengths after failed replay preserves the legal full-crop key set. | Four finite cases over 36,984 legal keys matched eager and literal enumeration. All nine small practice messages shared a 24-letter opening. A wrong key failed at letter 26, was eliminated at frontier 34, and the planted key survived. An independent check refuted the incompatible active crop. | Exact on the finite checks. |
| 1649-W4-29-899 | Starting all nine crops at 24 letters retains the opening links and gives a qualifying reading at least 25% sooner. | Eager verified in 224.631 s and selected 1,027/1,027 letters with nine exact replays and zero residuals. Length staging loaded 999,479 versus 6,801,543 clauses and capped at 300 s, still at 216 active letters with zero candidates. | UNCLEAR at the cap. Speed trigger missed. Opened FI1, 1/2 qualifying arms and zero owner-gate credit. |
| 1649-W4-31-899 | The pinned eager solver can serve 899 supplied letters on a fresh 31-card English plant with floor readers. | Eager capped at 600 s with zero candidates and 278,566 conflicts. The speed trigger kept the 31-card staged arm closed. The matched 300 s shuffle was unattempted because no reading qualified. | UNCLEAR at the cap. 0/1 qualifying arms, practice input opened, answer sealed. |

[Report](../LENGTHSTAGED31_20261123.md) · [Tracked number](../../results/lengthstaged31_1649_20261123/TRACKED_ROW.json)
