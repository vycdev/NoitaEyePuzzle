# Pending IDEA rows — step 2288 (lane 3), community delta sweep, 2026-12-07

Lane 3 does not own `notes/IDEAS.md`; lane 1 folds these in. None of the nine was tested. Each
predicts something about the published glyphs or the way they were made, not about a document.

| Id | One-line hypothesis | Expected observation | Test | Result |
| --- | --- | --- | --- | --- |
| I2288-1 | The same-symbol agreements at positions 20, 22 and 24 across three message branches are a header **template** (a separator or short word at fixed places), not a cipher fingerprint. | The shared symbols must play the same role in every group: two of them are the last symbol of another group's header, so a separator at 20/24 should also close the shorter headers (E3 at 9, W2/W3 at 5) or mark the first word boundary after them. | Template crib over positions 18–30 in Finnish and English text with a word-boundary constraint; ~2 h, no key fitting. | NOT TESTED (gathering only). |
| I2288-2 | A deck with small shuffles (s = 2–3) should show **partial** resync, so one-cell matches at the seven divergence→agreement points should outnumber what a letter model gives, even though 3-cell resync is near-impossible. | The one-cell match at east-4/west-4 24 and its neighbours behave differently from the seven full resyncs; the count of 1-cell matches per point separates the two model classes. | Freeze a counting rule, then count 1-cell matches at the seven points for both classes; ~1 h. Needs a frozen rule first (a test at the eyes' own parameters). | NOT TESTED. |
| I2288-3 | The fixed-point count of a copy composite is a cheap transitive-group fingerprint: under any transitive action on 83 points the composite of two copy maps has about one fixed point (the m6→m7→m8 composite has exactly one). | A copy composite with two or more fixed points between strongly aligned copies would refute the S83/deck family faster than a commutativity test, since the count is directly readable from aligned copies. | Enumerate fixed points for the 13 strong copy pairs under a predeclared alignment rule; ~1 h. | NOT TESTED. |
| I2288-4 | If the word-progressive model is right, the 20/22/24 agreements plus the "east-4 position 24 must be a one-letter word" condition require word starts at exactly those positions. | A stem crib across east-4/east-5 25–41 should succeed when word starts are assumed at 20, 22, 24 and fail otherwise, keeping the observed equal/different pattern. | Declare the boundary rule, then run the stem crib on Finnish and English corpora; ~2 h. | NOT TESTED. |
| I2288-5 | The rare glyphs are stamped header cells, so their occurrences should be confined to fixed header columns: comp-1's four labels (14, 32, 55, 59) at T1 offsets 14/15 and T3 offsets 11/14, and comp-2's two (18, 80) at T3 offset 15 and West 1's first position (FR202, July 2026). | A sweep of the nine published bodies should find those six labels only at those columns, or at the analogous header offsets of the other groups; one occurrence in a message body, outside the header band, refutes the placement as stated. | Read the nine bodies' glyph positions from the published transcription and tabulate where the six labels occur; ~45 min, no key fitting. | NOT TESTED. |
| I2288-6 | East 3 raw 63–108 is one continuous plaintext whose partner walls change at 91 (the Noita Research Lab join, 2026-12-02). | If the join is a real copy, a crib over 63–108 must read as one unbroken text with no word-boundary restart at 91, and the same 46 positions must be recoverable from the six partner murals at their stated offsets (E4 72, W4 75, E5 73; E1 58, W1 60, E2 70) up to glyph renaming. | Build the 46-cell alignment table from the published coordinates and test one Finnish/English crib across the whole span with word boundaries free; ~2 h, no key fitting. | NOT TESTED. |
| I2288-7 | One glyph decides which way East 3's printed bands run: the January eight-glyph pattern survives only in the ordinary traversal, and the three candidate orders predict different values at the cell after raw 129. | An independent read of that cell must match exactly one of the three published candidates (20 at raw 130 under the ordinary order, 45 at raw 52, 80 at raw 26), and that match fixes the order any distress crib on East 3 should assume. | Identify the printed glyph after raw 129 from an independent image or transcript; ~30 min, no cipher work. Needs an image read, which the gathering step forbids. | NOT TESTED. |
| I2288-8 | The 23- and 19-move copies were produced by a deterministic direction rule rather than independent signs, so the sign of a raw edge cannot depend on where in the copy you start. | Within the two three-panel families, every reciprocal raw pair the corpus contains must be traversed in opposite directions; one reciprocal pair traversed the same way inside a copy refutes the rule for that family. | Tabulate the reciprocal pairs inside the two copy families and their sign under a declared rule; ~45 min, a count, no key fitting. | NOT TESTED. |
| I2288-9 | The Waite sentence the outstanding Hermetic reading proposes recurs on a third wall under a third whitespace convention: it already fills East 2 with spaces kept (81 characters from raw 37) and East 1 with spaces removed (67 from raw 32). | Exactly one further suffix among the seven unused walls should align to that sentence under one declared convention; a screen of all seven finds zero or one, and a zero undercuts the recycling reading. | Screen each unused wall's suffix against the sentence's formatting variants with no key and no letter mapping; ~45 min. | NOT TESTED. |

## Two-sentence summary for the ledger

The community record published nothing new about the eyes between 2 and 7 December except four new
sections in a Korean research log (deck odds revised to about one part in twenty thousand, a failed
suffix crib, and a same-symbol agreement at positions 20, 22 and 24 that looks like a shared header
template) and one r/noita post that rules out single-alphabet affine and is otherwise a re-run of
known results. The wikis, the archived copy, every other public repository, the issue trackers and
the committed Discord export were unchanged; three passes with different instruments (Fandom's
activity log, the wiki archives, Hacker News, arXiv, GitHub's user/issue/commit/repository feeds,
the langlink and backlink lists, the Russian fork) found no further carrier, no readable text
appeared, and the log's six new scripts were read in full and change no number. A third pass also
read three July 2026 field reports the record had only sampled: they add two items on the
reliability of the published transcription, one claimed "closure" that reduces the puzzle to four
plaintext header values without giving any of them, and one placement idea; none is a window delta.
A fourth pass re-read the one live carrier's commit log (nothing after 5 December) and four more
reports from that ledger — an exclusion of offsets that depend only on East/West or on three
triplet groupings, an edit-distance floor on all thirty-six panel pairs, the eight-glyph pattern
that favours the ordinary East 3 band order, and a bound on how the copied paths' directions could
have been chosen. A fifth pass read three more reports from the same ledger: one dated inside the
window that finds the outstanding Waite sentence uniquely selective yet fails the "whole body is one
extract" version on the preceding text, one that excludes order-blind key families for that reading
from four short inputs, and one that shows no glyph set read as spaces fits two walls of one Kalevala
edition. The note now claims 39 sources, 36 items and nine ideas, over the ~25-item
guidance because the ledger's unread reports are genuine structural statements on named
properties; the reading span reached about 95 minutes, still short of the 120-minute floor.

## Where each row comes from

- I2288-1 and I2288-4: `Neontree0720/lumencrypt-research` §32 and §33 (2026-12-04 to 12-05).
- I2288-2 and I2288-3: §30 (2026-12-03) and the Reddit post's fixed-point observation (2026-12-04),
  read against the record's deck-model notes.
- I2288-5: `Null-H3x/Eyes` Field Report 202 (July 2026), read in the third pass.
- I2288-7: the Noita Research Lab's "A documented eight-glyph pattern distinguishes three East 3
  band orders" (undated, pre-window), read in the fourth pass.
- I2288-8: the same ledger's "Copied raw paths constrain independent direction choices" (undated,
  pre-window), read in the fourth pass.
- I2288-9: the same ledger's "The Waite line is unusually selective" (2026-12-02, inside the window),
  read in the fifth pass; its June–July premises are quoted from that report.
