# Step 2282 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-07, read-only gathering ("Fifteen letters for four gospels: what Osiander's combination code
actually marked"). Full note: `notes/gather/GATHER_2282.md`; receipts:
`results/gather_2282_20261207/RECEIPTS.md`. Lane 1 folds these into `notes/IDEAS.md`; this is the only pending
file this step touched and lane 3 folded nothing. Measured with `date -u`: start **16:07:49 UTC**; first session
read to 17:39, continuation 17:39–18:05, reading stopped at 17:52, five minutes before the continuation's
110-minute mark (17:57); a third entry at 17:55 read nothing new because the mark had already been reached. Reading by the wall
clock about **71 minutes** (60 + 11), so the brief's 120-minute floor is still short, by about 49 minutes:
recorded, not padded. Nothing was run: no test, script, score, simulation, fit, family narrowing or key, and no
eye input file was opened, hashed, searched or measured.

**Two-sentence summary.** I read Osiander's own 1537 *Harmoniae evangelicae* in the Munich digitisation and
found that his fifteen letters are one per non-empty subset of the four gospels (A Matthew alone through P all
four, no J), printed small above the running text and governing every word until the next such letter, with a
capital plus chapter number at the page head and a separate margin field for divergent wording; the
continuation then read the two older apparatuses behind it and found that Eusebius put place and membership in
one margin as two numbers while Jerome's two-value code needed an explicit pair of stops to close a range, and
that the same numbered table was reused with authorship instead of membership as its key. The code therefore
labels membership and nothing else: order is carried by vertical position, by the margin field, or by
splitting the passage into separate events, with the reasons argued in a separate book of annotations — which
is what his critics attacked and what his successors abandoned.

Final counts for the step: **10 bodies (S2282-1..10), 36 information items (F2282-1..36), 6 ideas
(I2282-1..6), none tested**. Refusals, dated: PRDL 403 (16:53), Google Books API 429 (16:54), archive.org no
harmony in the first 40 of 117 hits (16:55), MDZ site search for a later copy no results (17:10), WRS course
PDF 404 (17:16), no open den Hollander (17:17 and again 0 hits at 17:44), e-rara.ch bot check (17:30), OpenAlex
no open copy of the Spanish history-of-harmonies article (17:39), MDZ JSON search endpoint 404 (17:41),
Griesbach 1822 synopsis OCR unusable (17:52), *Biblical Cyclopedia* Osiander entry 301 redirect (17:56).

## Idea rows

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2282-1 | **Extremes first.** A membership code over many texts is expensive (2ⁿ − 1 values: Osiander needed Q and R as soon as Acts and 1 Corinthians entered, and NA28 abandoned letters for numbers as majuscules passed three hundred), so a maker with nine bodies would keep only the cheap values, "unique to one" and "common to all". | If the window marks are membership marks, two values dominate: one confined to stretches unique to a single body and one shared by all nine; intermediate membership values are rare or absent, and no value splits by position inside a window. | 45 min, published positions only | unrun |
| I2282-2 | **Two fields, not one.** Harmony practice separates a dense running field (membership, one mark per stretch) from a sparse second field (divergent wording in the margin, own letter plus tie-symbol), and the maker's own additions use a third channel, type size. | Any mark system on the eyes should split into two populations of different density and different positional statistics — a dense field tracking the aligned windows, a sparse field clustering where windows disagree; one homogeneous population refutes it. | 1–2 h, published positions and glyph classes only | unrun |
| I2282-3 | **Silence is a value.** In the synopsis "not in this text" is marked by nothing at all — blank ruled column, or FINIS — so absence carries information and is never symbolised. | Inside a window, an unmarked position is a category, not missing data: unmarked stretches align across windows more often than marked ones, and no glyph is reserved for "absent". | 1 h, published positions only | unrun |
| I2282-4 | **Order lives outside the code.** A membership mark cannot say "same passage, different order"; that information was carried by vertical displacement in a synopsis, by a margin variant with a tie-symbol, or by splitting the passage into two events, with the justification in a separate prose book. | If the nine bodies are versions of one content, correspondences should be recoverable from order-free set information alone (which bodies share a stretch), while any order information sits in a second channel; a single channel encoding both refutes it. | 1 h, published positions only | unrun |
| I2282-5 | **Partition beats cover.** Every historical use of the format is either a *cover* (Osiander: a set per stretch, categories overlap) or a *partition* (Eusebian canons, psalm canons: one class per unit), and the partition is cheaper and unambiguous, so a maker under cost pressure would choose it. | If the marks on the eighteen windows are partition labels, each window carries exactly one value, no value's windows are a subset of another's, and distinct values equal classes (two windows with one value interchangeable); overlapping or nested value sets refute it. | 1 h, published positions only | unrun |
| I2282-6 | **Two counters, not one vocabulary.** The Eusebian margin prints two numbers per section — a sequential index that only increases along a body, and a class number that repeats by content — so a comparable mark system on the eyes would need two kinds of repetition, one monotone and one content-cued. | Among the repeated non-opening glyphs, one family should be monotone (or near-monotone) along each message and another should repeat by content, the two families disjoint; if every repeated glyph behaves the same way in both respects, the idea fails. | 1 h, published positions only | unrun |

## Relation to the accepted I2279-2

I2279-2 stands: a mark can name the set of texts containing a passage. This step supplies its mechanism and its
limits — one letter per non-empty subset (fifteen for four gospels, because Latin has no J); a *range* scope
("until another letter of the same kind"); a printed key elsewhere; the all-four case as its own single letter;
and, from the continuation, the two older forms of the same device: a *pair* of numbers per section (place plus
class, F2282-32), and a two-value contrast that needs an explicit closing delimiter (F2282-35). It also
contradicts a possible over-reading: the format works equally as a partition by authorship (F2282-36), so the
values alone never say what they classify, and a marker system on the eyes could be a cover, a partition or a
two-value contrast.
