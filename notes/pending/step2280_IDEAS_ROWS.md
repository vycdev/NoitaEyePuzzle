# Step 2280 pending rows (lane 2) — the check at the end: what a date-group check carries, and what a message without one loses

Reading-only step, 2026-12-07, lane 2. Start `date -u` **14:37:37 UTC**; stages checkpointed to
`results/gather_2280_20261207/checkpoints.txt`. Nothing was run: no test, script, score, simulation,
fit or key; no eye input file was opened, hashed, searched or measured; no arithmetic at 83, 1,027,
the window lengths or the panel counts — the two places where such a formula belongs are left
unevaluated with their costs. No shared file was edited: `notes/IDEAS.md`, `README.md`, `AGENTS.md`,
`notes/GATHER_SHORTLIST.md`, `data/research-map.json` and `research-map.html` are untouched, and no
other lane's pending file or note was touched.

Stage 0 screened `date-check`, `date-group check`, `date-check group`, `check group`, `check-group`,
`date group`, `message key`, `Yardley`, `M-325` and `Basic Cryptologic Glossary` over `notes/IDEAS.md`,
`notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and all `notes/gather/*.md`, with 2277 and 2275
screened explicitly. Result: the corner is genuinely unread — there is no hit at all for
`date-group check`, `date-check group` or `M-325`; `check group` appears only in 2160's Barker worksheet
and 2272's garble-table row; `Yardley` only in 2272's refusal note.

Counts for the journal line: **9 sources read / 25 claimed information rows (plus eight background
rows) / 6 ideas**. The brief caps items at about 25 and exactly 25 are claimed; eight further rows are marked † and
explicitly not claimed. The decisive reading of the run is the head/tail indicator pair in 10101,
where the rear indicator gives the end-point and so checks the body's length without a count.

## Idea rows

| ID | Idea | Predicted glyph observation | Cost | Status |
|---|---|---|---|---|
| I2280-1 | The close is a derived filler, not a check: if the maker followed the Japanese convention that message fillers carry on from the last figure of the final code-group, the last two groups of each body are arithmetically linked while interior neighbours are not. | An exact relation holds between the final two groups of a body and fails for the same window after relabelling; the final position's label set is smaller than interior positions'. Rival to I2277-5, which expects no low-entropy tail. | 45 min | unrun |
| I2280-2 | The close is a label, so it repeats: if the close is an `owari`/`tsuzuki` pair rather than a count, one or two values occupy the final position and the same label appears at an interior boundary of a multi-part text. | At most two distinct values across the nine at the final position; one of them also appears at an interior boundary; relabelled controls do not show the concentration. | 20 min | unrun |
| I2280-3 | The redundancy, if any, is a *limitation* rather than a field: if the maker used a self-checking group convention (wA+xB+yC+zD = constant) or a code limitation of the sum-parity kind, every aligned window of a declared width satisfies one exact relation and no tail field exists to find. | A small set of relations holds for every aligned window and fails for the same windows under relabelling; coefficients identical for all groups. Boundary: W357's torsion lattice proves obstructions on declared rows, it does not propose this convention. | 1 h | unrun |
| I2280-4 | The date is a keyed structural parameter, not a field: attested twice — blanks "inserted according to the date", and "the units digit of the date governs the location of the indicator in the first 10 groups". If the maker keyed a width, a blank count or a *position* to the date, the nine share one date-determined statistic and differ only where their assumed dates differ. | A small structural statistic constant across the nine, taking a few discrete values on a monthly grid; a shared run at offsets that order consistently with an assumed date order, and no single offset fits all nine. Does not restate I2275-7: the date is outside the covered set. | 2 h | unrun |
| I2280-5 | A code text leaves range limitations in every group: if the eyes are code rather than cipher, each group's positions show restricted value ranges (as one Japanese code limited its first place to 4–9 and its second to 0–5), uniform across bodies. | Position-wise value ranges inside each group narrower than the full alphabet and identical across the nine; relabelled windows lose the restriction; effect survives a body-shuffle control. | 45 min | unrun |

| I2280-6 | The constant head is a *tandem group*: if the head run is an immediate repetition of one code group — the glossary's definition, "an immediate repetition of a plain-code group which serves as a garble check" — its length is exactly twice a declared group width and its two halves are identical glyph for glyph. | The head run splits into two identical halves at exactly one interior offset; matched runs of the same length drawn from the bodies do not split identically, and relabelled controls destroy the split. Overlaps I2277-8 only where that row asserts the glyph appears once per copy. | 20 min | unrun |

## What the readings settled (for the fold)

The term is a prescriptive NSA coinage of 1955 for a practice already standard: a group carrying
day-of-month plus group count, counting every group but itself, usually last. Three kinds of terminal
check are attested — a count of the text, a repeat of the head indicator, and a key check computed
before traffic — and one kind of pseudo-check, the meaningless filler. Position is a scheduling
decision, not a field property: the same 1955 book puts the count in the preamble in one entry and at
the tail in another, a 1953 procedure moves a late count into the final instructions and has the
receiver re-file it, and Japanese systems of the same office carry a head designator (LA, CA, YO, X,
HINOKI), a checked terminal count (FUJI), or a terminal indicator (BA). The strongest case is a *pair*:
in 10101 "two figure indicators, one at the beginning and one at the end of the text, the front
indicator denoting the starting point and the rear indicator the end-point", each computed from the
figures nearest it — so start plus length equals end, and the tail checks the length without stating a
count; JBC, NE and SOSOS repeat the same habit. By 1944 a head-only indicator was the exception in that
service. The one Japanese variant that adds a tail repeat is the one recorded as never read. The
count's stated purposes are completeness and traffic volume; it is mandatory on encrypted traffic and
survives the maximum-concealment codress form, so a corpus with no close is a text with nothing
standing outside it, and where a pair was the practice it has also lost the only check on where the
message ends. The measured use is a "good groups" score: the per-group check was the scoring function
that told the analysts when an alignment was right.
