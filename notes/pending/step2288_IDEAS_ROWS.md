# Pending IDEA rows — step 2288 (lane 3), community delta sweep, 2026-12-07

Lane 3 does not own `notes/IDEAS.md`; lane 1 folds these in. None of the four was tested. Each
predicts something about the published glyphs or the way they were made, not about a document.

| Id | One-line hypothesis | Expected observation | Test | Result |
| --- | --- | --- | --- | --- |
| I2288-1 | The same-symbol agreements at positions 20, 22 and 24 across three message branches are a header **template** (a separator or short word at fixed places), not a cipher fingerprint. | The shared symbols must play the same role in every group: two of them are the last symbol of another group's header, so a separator at 20/24 should also close the shorter headers (E3 at 9, W2/W3 at 5) or mark the first word boundary after them. | Template crib over positions 18–30 in Finnish and English text with a word-boundary constraint; ~2 h, no key fitting. | NOT TESTED (gathering only). |
| I2288-2 | A deck with small shuffles (s = 2–3) should show **partial** resync, so one-cell matches at the seven divergence→agreement points should outnumber what a letter model gives, even though 3-cell resync is near-impossible. | The one-cell match at east-4/west-4 24 and its neighbours behave differently from the seven full resyncs; the count of 1-cell matches per point separates the two model classes. | Freeze a counting rule, then count 1-cell matches at the seven points for both classes; ~1 h. Needs a frozen rule first (a test at the eyes' own parameters). | NOT TESTED. |
| I2288-3 | The fixed-point count of a copy composite is a cheap transitive-group fingerprint: under any transitive action on 83 points the composite of two copy maps has about one fixed point (the m6→m7→m8 composite has exactly one). | A copy composite with two or more fixed points between strongly aligned copies would refute the S83/deck family faster than a commutativity test, since the count is directly readable from aligned copies. | Enumerate fixed points for the 13 strong copy pairs under a predeclared alignment rule; ~1 h. | NOT TESTED. |
| I2288-4 | If the word-progressive model is right, the 20/22/24 agreements plus the "east-4 position 24 must be a one-letter word" condition require word starts at exactly those positions. | A stem crib across east-4/east-5 25–41 should succeed when word starts are assumed at 20, 22, 24 and fail otherwise, keeping the observed equal/different pattern. | Declare the boundary rule, then run the stem crib on Finnish and English corpora; ~2 h. | NOT TESTED. |

## Two-sentence summary for the ledger

The community record published nothing new about the eyes between 2 and 7 December except four new
sections in a Korean research log (deck odds revised to about one part in twenty thousand, a failed
suffix crib, and a same-symbol agreement at positions 20, 22 and 24 that looks like a shared header
template) and one r/noita post that rules out single-alphabet affine and is otherwise a re-run of
known results. The wikis, the archived copy, every other public repository, the issue trackers and
the committed Discord export were unchanged, a second pass against Fandom's own activity log, the
wiki archive, Hacker News, arXiv and the GitHub user and issue endpoints found no further carrier,
and no readable text appeared. The log's six new scripts were read in full and change no number,
only what the one new observation counts; no additional idea survived screening.

## Where each row comes from

- I2288-1 and I2288-4: `Neontree0720/lumencrypt-research` §32 and §33 (2026-12-04 to 12-05).
- I2288-2 and I2288-3: §30 (2026-12-03) and the Reddit post's fixed-point observation (2026-12-04),
  read against the record's deck-model notes.
