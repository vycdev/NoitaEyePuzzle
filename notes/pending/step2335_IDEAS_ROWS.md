# Step 2335 — IDEAS rows for a later lane-1 fold

Lane 2, step 2335, 2026-12-09. Reading only: no test, measurement, fit, statistic or program was run, and no
gathered idea was tested. Three rows are offered, each new reasoning from accepted `F2335-…` rows (or from two
rows read together), each predicting something observable in the published glyphs. The note that carries the
facts, the Brûlart route negative, the duplicate controls and the limits is `notes/gather/GATHER_2335.md`.

**Two-sentence summary (plain English).** I read the surviving French and Italian instructions that tell a
cipher clerk how to write, and they answer the doubled-letter question with three devices — drop the second
letter, give the double its own sign, or mark the single sign with a dot or titulus — while only one French rule
of 1750 mentions distance at all, and it is about a repeated word-sign coming "too close", not about repeated
letters. The famous claim that French practice forbade repeating a symbol within a word or line could not be
checked, because it rests on an unedited manuscript (BnF fr.17538) that is public only as barred page images;
the three rows below test what the printed rules actually imply.

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2335-1 | **A geminate class leaves a positional signature.** A key that gives each doubled consonant its own sign (F2335-6), or a titulus meaning "the preceding consonant doubles" (F2335-10), can use those labels only where the plaintext doubles; they never open a word and sit between vowels. | A small set of published labels is strongly vowel-flanked and never occurs at a window start, while ordinary consonant labels do both; a label shuffle that keeps every marginal destroys the bias. Falsified if every rare label appears at window starts. | 2 h on published positions with a declared window-start proxy; no key, no search | unrun |
| I2335-2 | **Nulls at the edges, not in the middle.** The instructions put nulls at the beginning and end of periods and lines and as random padding at the head and tail (F2335-3, F2335-7, F2335-9), never between two equal signs. | Published line or window edges are enriched for otherwise-rare or singleton labels, and stripping one edge label per window moves interior statistics closer to the marginal-preserving null than the raw text is; the effect is stronger at the tail, where the 1750 rule puts its padding. | about 1 h on published positions, one edge-strip comparison | unrun |
| I2335-3 | **A two-sign pool is a partition, not a rotation.** One rule fixes exactly two signs for the six most frequent letters and the ampersand and one for the rest, "used alternately" (F2335-5); Alberti asks only for "more" signs for frequent letters. | The published inventory contains a small set of label pairs with near-equal counts and similar neighbour profiles, one pair per frequent letter, and rare letters have no such partner; a relabelling null that keeps counts but breaks the pairing loses the match. Adjacent to I2292-6, which tests only the head's partner, not a global pairing census. | 2 h on published positions, pair census plus shuffle null | unrun |

No fold is due from this file inside its own step; lane 1 folds it at its next fold window and may strike any row
it judges a restatement.
