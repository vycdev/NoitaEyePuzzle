# Step 2329 — Tier 1 rows for lane 1 to fold into `notes/IDEAS.md`

Lane 2, step 2329, 2026-12-08. Reading only; no test was run, so both rows are **unrun** and both carry a cost.
Report: `notes/gather/GATHER_2329.md` (23 bodies, 43 facts: 29 on the 83-label order, 14 on adjacent repeats).
The third sitting added **no new row**: it added facts F2329-39 to -43 and five corroborations, and the report
explains why the two candidate rows below already cover what those facts force.

**Two-sentence summary (plain English).** I read twenty-three French and Italian books, articles, dictionary
entries, encyclopedia entries and printer's manuals about how old cipher keys were laid out and how their makers
stopped the same symbol appearing twice in a row. Several show that a key's numbers can be read off their
neighbours — a French archive says the numbers between two known words can only mean the words alphabetically
between them, an Italian encyclopedia opens a whole cipher by how far each group sits from the front of the book,
a 1581 Italian key actually solved in 1873 labels its ten alphabets in letter-pairs so the key letter picks the
row, and Trithemius himself writes that one known number lets a cunning reader compute the whole alphabet — but
none of them describes a genuinely new way of preventing two equal symbols from touching: the primary sources
say why, since Alberti told writers never to double a letter and to vary the sign, Trithemius hid a doubled
letter behind a dot rather than writing it twice, and a 1581 solver treats a repeated sign as proof of a
compound cipher rather than a doubled letter.

| # | Date | Tier | Idea | Hypothesis and expected observation | Test and cost | Status |
| --- | --- | --- | --- | --- | --- | --- |
| I2329-1 | 2026-12-08 | Tier 1 | A free "use as many different signs as possible" rule and a doubled-letter sign leave different repeat-distance traces | If the maker followed the Italian maxim "utilizzare il maggior numero di segni diversi ed evitare le ripetizioni" (F2329-10), repeats are suppressed beyond the immediate neighbour and the deficit decays over the first few lags; if only a doubled-letter class was in use, the deficit sits at lag 1 and longer lags match a marginal-preserving null. | Repeat counts by lag on the stored windows against a null that keeps lag 1 empty and preserves each label's marginal. Overlaps the recorded descriptive "lag 2 deficit" row, which does not discriminate the two mechanisms. 1 h, no solver. | unrun |
| I2329-2 | 2026-12-08 | Tier 1 | A two-part label (row number + permuted page) leaves a detectable block partition in the label set | F2329-6's labels join an arithmetic row number to a *conventionally renumbered* page, and F2329-5 says block-level frequency is the only lever left on such a book; so labels sharing a block behave as near-substitutes (equal frequency, similar neighbour profiles, little cross-block co-occurrence), while a single-pool key shows no partition surviving the null. | Fit a partition to the published label frequencies and neighbour profiles; compare within-block homogeneity against a null that preserves every marginal and breaks only block membership. 2 h, stored windows only, no key and no search. | unrun |

Neither row duplicates an entry in `notes/IDEAS.md`: `grep -ci` for "variety" gives 3 hits, none about a
maker's variety rule; the nearest recorded row is the descriptive lag-2 deficit, which I2329-1 extends rather than
repeats. The third sitting's best fact (F2329-39) is the ordered rack that I2329-2 already covers, now with a
primary citation; the one fact that could have become a row (F2329-42, an index carried by a second channel) needs
a variant inventory the record does not have, so it stays a fact.
