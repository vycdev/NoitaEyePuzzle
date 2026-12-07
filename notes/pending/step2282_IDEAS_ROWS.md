# Step 2282 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-07, read-only gathering ("Fifteen letters for four gospels: what Osiander's combination code
actually marked"). Full note: `notes/gather/GATHER_2282.md`; receipts:
`results/gather_2282_20261207/RECEIPTS.md`. Lane 1 folds these into `notes/IDEAS.md`; this is the only pending
file this step touched and lane 3 folded nothing. Measured with `date -u`: start **16:07:49 UTC**, reading
closed **about 17:39 UTC**. Reading about **72 minutes** by the wall clock (the brief's 120-minute floor was
short by about three quarters of an hour; recorded, not padded — this run twice mistook local file times, two hours ahead of
UTC, for `date -u` readings), fetching and refusals about **18 minutes**, and drafting about **25 minutes**,
inside the three-hour limit. Nothing was run: no test, script, score,
simulation, fit, family narrowing or key, and no eye input file was opened, hashed, searched or measured.

**Two-sentence summary.** I read Osiander's own 1537 *Harmoniae evangelicae* in the Munich digitisation and
found that his fifteen letters are one per non-empty subset of the four gospels (A Matthew alone through
P all four, no J), printed small above the running text and governing every word until the next such letter,
with a capital letter plus chapter number at the page head and, for divergent wording, the alternative set in
the margin under its own letter and a tie-symbol. The code therefore labels membership and nothing else:
order is carried by vertical position in his synopsis, by that margin field, or by splitting the passage into
separate events, with the reasons argued in a separate book of annotations — which is what his critics
attacked and what his successors abandoned.

Final counts for the step: **6 bodies (S2282-1..6), 29 information items (F2282-1..29), 4 ideas
(I2282-1..4), none tested**. Refusals, dated: PRDL 403 (16:53), Google Books API 429 (16:54), archive.org no
harmony in the first 40 of 117 hits (16:55), MDZ site search for a later copy no results (17:10), WRS course
PDF 404 (17:16), no open den Hollander (17:17), e-rara.ch bot check (17:30), OpenAlex no open copy of the
Spanish history-of-harmonies article (17:39).

## Idea rows

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2282-1 | **Extremes first.** A membership code over many texts is expensive (2ⁿ − 1 values: Osiander needed Q and R as soon as Acts and 1 Corinthians entered, and NA28 abandoned letters for numbers as majuscules passed three hundred), so a maker with nine bodies would keep only the cheap values, "unique to one" and "common to all". | If the window marks are membership marks, two values dominate: one confined to stretches unique to a single body and one shared by all nine; intermediate membership values are rare or absent, and no value splits by position inside a window. | 45 min, published positions only | unrun |
| I2282-2 | **Two fields, not one.** Harmony practice separates a dense running field (membership, one mark per stretch) from a sparse second field (divergent wording in the margin, own letter plus tie-symbol), and the maker's own additions use a third channel, type size. | Any mark system on the eyes should split into two populations of different density and different positional statistics — a dense field tracking the aligned windows, a sparse field clustering where windows disagree; one homogeneous population refutes it. | 1–2 h, published positions and glyph classes only | unrun |
| I2282-3 | **Silence is a value.** In the synopsis "not in this text" is marked by nothing at all — blank ruled column, or FINIS — so absence carries information and is never symbolised. | Inside a window, an unmarked position is a category, not missing data: unmarked stretches align across windows more often than marked ones, and no glyph is reserved for "absent". | 1 h, published positions only | unrun |
| I2282-4 | **Order lives outside the code.** A membership mark cannot say "same passage, different order"; that information was carried by vertical displacement in a synopsis, by a margin variant with a tie-symbol, or by splitting the passage into two events, with the justification in a separate prose book. | If the nine bodies are versions of one content, correspondences should be recoverable from order-free set information alone (which bodies share a stretch), while any order information sits in a second channel; a single channel encoding both refutes it. | 1 h, published positions only | unrun |

## Relation to the accepted I2279-2

I2279-2 stands: a mark can name the set of texts containing a passage. This step supplies its mechanism and its
limits — one letter per non-empty subset (fifteen for four gospels, because Latin has no J); a *range* scope
("until another letter of the same kind"); the mark printed above the text, not in a margin; a single letter
(P) for the all-four case; Q and R showing the alphabet grows with the number of texts; and a second field plus
a second book carrying order and doubt, so a membership mark is not expected to be the only channel.

## Observation rows (record only, no SIGNAL)

| ID | Observation | Source |
| --- | --- | --- |
| G2282-1 | Osiander's fifteen letters are one per non-empty subset of four gospels, printed small above the running text with a scope running to the next such letter; the all-four passage takes the single letter P. | S2282-1 |
| G2282-2 | At the head of a page and where a chapter begins, a capital letter with a chapter number lists which evangelists' chapters are on that page face (A.26 B.14 C.22 D.18 at Harmony IV.18), so the head is a membership list that changes with membership. | S2282-1 |
| G2282-3 | Where wording or order differs, the text carries the common letter and a tie-symbol, and the other wording sits in the margin under its own letter with the same symbol; the maker's own additions are set in small type. | S2282-1 |
| G2282-4 | In the Elenchus membership is column presence at a height: four filled columns at one height for a four-gospel entry, one for a single-gospel entry, blank ruled space for an absent gospel, FINIS where a gospel's column ends. | S2282-1 |
| G2282-5 | The order question is answered by multiplication of events (three or four cures of blind men at Jericho) and by prose in a separate book of annotations, never by a mark in the text. | S2282-1, S2282-2 |
| G2282-6 | In a reading-siglum apparatus absence is ambiguous — agreement with the text, or an unrecorded minor lacuna — which a complete membership code avoids by giving every stretch a value. | S2282-3 |
| G2282-7 | Where circumstances differ the maker rules that the events differ (John's cleansing, the synoptics' and Mark's become three), and the two cleansings then sit in two different books of the Elenchus, so no height can align them. | S2282-1 |
| G2282-8 | At the hardest case (the Gadarene demoniacs) the maker writes that he has only "thin and uncertain conjectures", yet the text still prints a definite membership value: doubt is argued in a second book, never flagged in the code. | S2282-1 |

The twenty information items (F2282-1 … F2282-20) are in the note's Information table with links, excerpts and
one line each on why they may matter.
