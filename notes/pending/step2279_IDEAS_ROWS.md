# Step 2279 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-07, read-only gathering ("A harmony without columns: how a sequence carries alignment, and
what a horizontal rule marks"). Full note: `notes/gather/GATHER_2279.md`; receipts:
`results/gather_2279_20261207/receipts.md`. Lane 1 folds these into `notes/IDEAS.md`; this is the only
pending file this step touched and lane 3 folded nothing. Measured with `date -u`: start **14:00:19 UTC**;
first session ended about **15:25 UTC** after about **60 minutes of source reading**, **12 minutes**
fetching/refusals and **40 minutes** drafting and committing; a continuation session ran **15:26:41–15:55
UTC** and read one further body for about **15 minutes**. Total reading about **75 minutes** and total
drafting/fetching about **55 minutes**. **The 120-minute reading floor was not met**, by about three quarters
of an hour, and that is recorded rather than padded. Nothing was run: no test, script, score, simulation, fit,
family narrowing or key, and no eye input file was opened, hashed, searched or measured.

**Two-sentence summary.** I read twelve printed and machine bodies about putting four texts on a page
without parallel columns — a 1977 review of Swanson's *Horizontal Line Synopsis*, Hill's 1894 translation of
Tatian's *Diatessaron*, a 1997 thesis that measures order-disagreement in three synopses, a 2025 thesis on a
Greek lectionary, a 2023 article on the early modern harmony genre, a 1993 review of Neirynck's *Minor
Agreements in a Horizontal-line Synopsis*, a 2013 paper on the Orrmulum, James Strong's 1852 hybrid
"parallel and combined" harmony, Stevens and Burton's 1893/1910 harmony of numbered sections, Broadus's
1893/1903 sectioned harmony offered for reading straight through, and two machine-alignment studies — and
found that alignment is always carried
by something other than the text being aligned: the sequence plus a citation or number, a marginal source
sign, a continuous underline along the shared text, white space with a "continued below" note, a
cross-reference, or a table elsewhere. The one book that names a
"horizontal line" uses it to underline the exact parallel (with unmatched matter in italics), not to mark a
gap, while Stevens and Burton print a rule through "what in Luke is but one paragraph" and say so; and the
measured literature shows the recoverable order changes threefold with the editor's
segmentation (Aland 11, Huck-Greeven 5, Orchard 18 disagreements between Matthew and Mark).

Final counts for the step: **12 bodies (S2279-1..12), 34 information items (F2279-1..34), 8 ideas
(I2279-1..8), none tested**. Three sessions: 14:00:19 UTC start; second about 15:26; third 15:42:33–15:56.
About **80 minutes of reading** in total, so the 120-minute floor was still not met (recorded, not padded).
A preceding session's "15:55" close is corrected in the note's Stage 5c, which carries this session's body.

## Idea rows

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2279-1 | The mark sits on the parallel, not on the gap: Swanson underlines the base text and its exact parallels end-to-end and italicises the rest, so a maker following this convention marks agreement rather than boundaries. | A glyph class recurs only at positions where the messages agree, and divergence is carried by a change of class rather than by a separator; if equal and unequal positions share one class and no class is confined to agreement, this fails. | 40 min, published positions and types only | unrun |
| I2279-2 | A combination label, not a slot label: Osiander's harmony used fifteen letters to denote which pericopes are in which evangelists, so a mark can name the set present rather than a position. | Window marks take a small fixed set of values, one per membership pattern actually used, repeat across windows with the same membership, and never split by position within a window. | 45 min, published positions only | unrun |
| I2279-3 | Start marked, end unmarked: in a continuous-text lectionary the incipit (ἀρχή) is always given while the τέλος is often not transferred, so an unmarked end is normal. | Every window begins with a short recurring formula-like run, while window ends share no common closing pattern and vary more than starts; a shared closing run would refute it. | 30 min, positions only | unrun |
| I2279-4 | Three grades of correspondence: Hill's Table II separates exact, parallel-only (italic verse numbers) and omitted, so an alignment can be graded rather than binary. | Pairs of windows fall into exact, systematically near-exact (one consistent difference) and unrelated groups; if every pair is either identical or unrelated, the graded model fails. | 1 h, published positions only | unrun |
| I2279-5 | The lost contrast: the Orrmulum marks units by bold/non-bold initials and a paragraphus that the printed edition flattens, so a marked model reduced to one glyph list leaves the contrast only in position. | Some windows show a strict positional alternation of two otherwise identical glyph classes at unit starts, recoverable from position but not from glyph identity; random placement refutes it. | 45 min, positions and types only | unrun |
| I2279-6 | The seam is drawn inside a unit: Stevens and Burton run a section boundary "through what in Luke is but one paragraph" and name the gospel whose paragraphing they preferred, so an alignment boundary can fall where the text does not divide. | A window boundary falls inside a continuing run, the tail of one window and the head of the next form a smoother local continuation than either window's own end or start, and no special glyph marks the boundary. | 40 min, published positions only | unrun |
| I2279-7 | A pointer where the parallel will not fit: where juxtaposition would break a unit the editor sets a cross-reference instead of showing the parallel, so a short recurring tag can stand for correspondence. | At the positions where two windows diverge most, a short recurring run appears that does not match the other window but resembles a formula repeated elsewhere; no such tag at maximal-divergence points refutes it. | 45 min, published positions only | unrun |
| I2279-8 | A doubled address: Broadus prints the same correspondence inline at the section and again in a number-keyed outline and appendix, so a maker could carry one alignment locally and as a cross-window series. | Some ordering of the windows from their first few positions reproduces the same pairing that adjacent positions give within a window; if no cross-window ordering matches any within-window pairing, this fails. | 1 h, published positions only | unrun |

Nearest existing rows: I2276-1, I2276-2, I2276-3, I2276-13, I2276-14 and I2271-2. None of the seven above
restates them.

## Observation rows (record only, no SIGNAL)

| ID | Observation | Source |
| --- | --- | --- |
| G2279-1 | In the one book titled a "horizontal line" synopsis, the line is an underline of the base text and its exact parallels, and the unmatched matter is italic; the line therefore asserts correspondence, not a boundary or a gap. | S2279-1 |
| G2279-2 | A one-sequence harmony can carry a parallel as two near-identical passages set back to back ("inclusive, not exclusive"), so adjacency and repetition do the work of a column. | S2279-2 |
| G2279-3 | The same two gospels yield 5, 11 or 18 order-disagreements in three standard synopses, and the same block (the Sermon on the Mount) is placed in three contexts; the count is a property of the segmentation, not of the text alone. | S2279-3 |
| G2279-4 | A continuous-text lectionary marks reading bounds only by marginal abbreviations (ἀρχή/τέλος/ὑπέρβα) and a table elsewhere, and the end marker is optional. | S2279-4 |
| G2279-5 | The harmony/synopsis distinction is modern; early moderns treated one sequence versus columns as one choice within a genre, and used combinatorial letters (Osiander's fifteen) to name which gospels are present. | S2279-5 |
| G2279-6 | A period editor states the two failure modes outright: parallel columns leave the reader without any mark telling where to look, while a single continuous text loses the source; his hybrid marks the leading text by type size and side, a dash for a break in verse order, and grades scholarly consensus in a table with four symbols. | S2279-8 |
| G2279-7 | A harmony of numbered sections carries correspondence by the section grid, uses blank space (and a small-type "Paragraph continued below") where paragraphing is unequal, puts a cross-reference where a parallel cannot be shown, runs a printed line "through what in Luke is but one paragraph", and states a gospel's absence by the number of columns rather than by a mark; the section numbers stay fixed across editions while the text under them changes. | S2279-11 |
| G2279-8 | A sectioned harmony can be offered for reading straight through ("as a connected and complete Life of Christ"), with italic notes between sections as the only pause, and can print the same alignment twice — inline at the section head (which names its members) and in a number-keyed outline and appendix. | S2279-12 |

The thirty-four information items (F2279-1 … F2279-34) are in the note's Information table with links,
excerpts and one line each on why they may matter.
