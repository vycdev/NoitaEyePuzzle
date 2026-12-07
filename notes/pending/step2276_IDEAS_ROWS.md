# Step 2276 — pending Tier 1 rows (lane 3)

Lane 3, 2026-12-07, read-only gathering ("A printed synopsis: how a parallel page marks a source change and
a gap"). Full note: `notes/gather/GATHER_2276.md`; receipts: `results/gather_2276_20261207/receipts.md`.
Lane 1 folds these into `notes/IDEAS.md`; this is the only pending file this step touched and lane 3 folded
nothing. Measured with `date -u`: start **12:00:40 UTC**; screen 12:00–12:04; reading 12:04–13:45 (≈101 min by the clock,
which included seventeen page images examined at length — about 19 minutes short of the brief's 120-minute
floor, recorded rather than padded); writing 13:45–14:10. Nothing was run: no test, script,
score, simulation, fit, family narrowing or key, and no eye input file was opened, hashed, searched or
measured.

**Two-sentence summary.** I read thirteen printed documents — six parallel gospel layouts (Rushbrooke 1880,
Tischendorf 1864, Wright 1906, Huck 1907, Stevens and Burton 1893, Throckmorton 1957), three manuscript
catalogues with canon tables, an 1843 facsimile survey, a 1920 Book of Kells study, an 1893 palaeography
handbook and a 1913 encyclopedia article — and found that nothing in the running words marks a change of
source: the marks are the column boundary, a change of type or colour at word level, a heading that names
each gospel's range, or a number resolved through a table outside the text. A gap is marked in the heading
("MATTHEW WANTING."), by a printed contents list with verse counts, by a bracketed comparison, by a dot-leader
in an index, or by nothing at all; columns are extremely ragged (three of four can be blank on one page, and
a ruled frame can stand empty to its foot); and a gap in the source is told from a lacuna only by a separate
register of damaged witnesses — so the page is evidence about where a mark can sit and how ragged a marked
set can be, never about substitution or a recovered source.

## Idea rows

| ID | Hypothesis | Prediction about the published glyphs | Rough cost | Status |
| --- | --- | --- | --- | --- |
| I2276-1 | Slot-relative mark: Rushbrooke's code means a different relation in each column ("the spaced type in the first column is identical with the capitals in the second"), so one glyph feature can carry different information by position. | A rare variant is confined to one side of an edge in one window class and to the other side in another, with no fixed global meaning; one fixed meaning everywhere argues against a slot-relative label. | 45 min, declared positions and types only | unrun |
| I2276-2 | One complete member: every printed parallel set reads one column whole and inserts the rest (Rushbrooke prints Mark "at full length … those parts alone of St. Matthew and St. Luke being inserted which are parallel"). | Exactly one message lacks an internal window edge that the others have, or its edge set is a proper subset of theirs. | 30 min, positions only | unrun |
| I2276-3 | Permuted slot identity: Tischendorf re-assigns the columns per section (§ 3 prints Matthew and Luke; § 47 prints Mark and Matthew), so column position does not name a fixed member. | For at least one window the message-to-slot assignment that fits the others fails; one assignment fitting every window argues against a re-assignable grid. | 45 min plus a declared permutation search | unrun |
| I2276-4 | Blank-as-alignment: Stevens inserts blank space inside a column and labels it "Paragraph continued below", so a blank can be a spacing device rather than an absence. | A short, repeated, non-textual run sits immediately before the longest internal filler of a window; filler with no such announcement reads as absence. | 40 min, positions and types only | unrun |
| I2276-5 | Frame width is data: Stevens prints four columns "whether blank or filled" to state which gospels are involved, and "There are no two-column pages". | Empty-cell extents equal filled-cell extents window by window; a narrowed frame at an empty window argues against the frame-width reading. | 30 min, published positions only | unrun |
| I2276-6 | Paragraph-level grid: the editor aligns paragraphs, not words, and says "No printed page can adequately exhibit the exact character of the parallelism". | Corresponding windows differ in length and no equal-length repair is forced by any stated rule. | 40 min, positions only | unrun |
| I2276-7 | Counts drift by convention: Ussher's correction ("He who reckoned before me counted six score to the hundred") shows a count that differs by a rule, as do the varying Eusebian section totals. | Boundary offsets among the messages are a small set of uniform shifts rather than scattered differences. | 30 min, positions only | unrun |
| I2276-8 | A lacuna has a token and a source gap does not: catalogues write "lacuna" in the leaf sequence and scribes write "hd hs = hic deest", while an evangelist's missing parallel has no token in the text. | Any message with an internal absence also carries an extra non-textual element (a distinct c0 or a separate panel mark) that the others lack. | 25 min, published positions only | unrun |
| I2276-9 | Decoration states arity: on the canon page the number of evangelical symbols equals the number of gospels in that canon, so the frame's ornament repeats the row's count and can drift from it. | Ornament count equals filled slots on most pages and differs on some. | needs shape descriptions, not authorised here; 2 h | unrun |
| I2276-10 | Doubtful blocks are handled by omission, displacement or small type, never by a new mark: W.538 omits Mark 16:9-20, Rushbrooke moves it to an Appendix, Stevens prints it in smaller type. | A window absent in one message is present elsewhere, either displaced or typographically distinguished; uniform treatment argues against a copy-with-editorial-marks reading. | 30 min, positions only | unrun |
| I2276-12 | A marginal key can point to places, not sections: Rushbrooke's margin gives page numbers and its text gives "[Compare Matthew 58]" (p. 114A), so the margin holds pointers into the set rather than labels of it. | A repeated positional mark equals another message's start or a previous window's location rather than a class label. | 35 min, positions only | unrun |
| I2276-11 | An all-stop edge is ambiguous: a tight unit (Rushbrooke p. 70) and a section end (p. 100) both stop every column together, so I2273-15's "all nine stop together = frame boundary" needs a second criterion. | All-stop edges should be commoner where the next window restarts with a heading-like run than where it continues mid-sentence. | 45 min, positions only | unrun |

## Observation rows (record only, no SIGNAL)

| ID | Observation | Source |
| --- | --- | --- |
| G2276-1 | Nothing in the running words marks a change of source on any of the six layouts read; the marks are position, type/colour, headings, or an external table. | S2276-1 … S2276-6, S2276-13 |
| G2276-2 | A missing parallel is named in the heading ("MATTHEW WANTING."), replaced by a contents table ("Here follow … 47"), or left entirely blank; the same printed blank serves four meanings on one page. | S2276-1, S2276-2, S2276-5 |
| G2276-3 | A gap in the witness is registered away from the cells (LACUNAE IN MSS; "lacuna" in a collation formula; "hic deest"; a copyist's unglossed passage), which is the only way a reader tells it from a gap in the source. | S2276-2, S2276-7, S2276-12, S2276-10 |
| G2276-4 | "Wanting" is used in 1843 for a leaf cut out and in 1880 for an evangelist's missing parallel; the word carries no distinction, the place of the note does. | S2276-10, S2276-1 |
| G2276-5 | The canon table is a separate ruled grid, re-dimensioned per canon, whose rows are ruled equal while the data stop early, and whose lone numbers mean "proper to one evangelist". | S2276-6, S2276-9 |
| G2276-6 | The page index marks partial verses with a leading or trailing dot-leader and doubtful ones with brackets, and its entry for a "wanting" column is the *compare* passage, so the index cannot tell a parallel from a similarity. | S2276-1 |

The twenty-six information items (F2276-1 … F2276-26) are in the note's Information table with links,
excerpts and one line each on why they may matter.
