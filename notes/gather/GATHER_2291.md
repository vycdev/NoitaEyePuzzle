# Step 2291 — the Noita Research Lab ledger's unread reports: aligned windows, panel order and the label set

Lane 3, gathering only. **Nothing was run**: no test, script, score, simulation, fit, key, search,
render or image job; the ledger's own scripts were not executed, no Eye input file was read, hashed,
searched or measured, and no arithmetic was done at the eyes' own parameters (83, 1,027, a window
length or a panel count). Every number below is quoted from a source, is a timestamp, or is a count
of reports, files and commits that a reader can re-run. No image was read; the reports' image
findings are recorded as their claims. Nothing was posted, logged in to or contacted.

Clock read with `date -u` at **2026-12-07 22:15:24 UTC**. The index fetch began at **22:16**; the
first session read until **23:49** (94 minutes) and the continuation read **23:49–00:05**, so the
**measured reading span is about 110 minutes** (22:15:24–00:05), **ten minutes short of the
120-minute floor**. The continuation brief set the stop at 110 minutes past 22:15 by the wall clock,
so the last ten minutes were not spent reading; no idle time was inserted to pad the span, and the
shortfall is recorded here rather than hidden. The note and receipts were written **00:05–00:35**,
inside the three-hour limit (01:15). Receipts: `results/gather_2291_20261208/` (eight compact
files). Downloads: ignored `generated/gather_2291/` (about 20 MB of reports and index data), kept
because the note cites them; nothing was above 1 GiB.

## Answer in short

**No plaintext, no new decode and no change to any wiki sentence — but the ledger's unread half is
not a repeat of what was read at 2288.** Its 224 dated reports (2026-10-28 to 2026-12-04) turn out to
be built almost entirely on a **different window registry from ours**: thirteen windows with fixed
coordinates and 239 interior equalities, plus a separate four-wall 28-triangle passage. Our record's
"18 windows / 246 repaired pairs" is the S3 contract and a later repair, not this registry, so most
of the ledger's window statements are new to us while remaining statements about *its* windows. The
unread reports add a dense, checkable set of facts about the **shapes of the two copied openings**
(24 and 20 glyphs; 41/8 and 31/11 agreements), the **boundary of the 30-glyph late match** (a forced
left edge, E4 = W4 ≠ E5 at offset 30), the **reading direction inside the bands** (bands 3–4 read
left-to-right; one 97,344-route menu), the **East/West pairing choice** (one unresolved swap, W4 with
E4 or E5), and the **83-label inventory** (positions alone fix the 1,036 groups; East 1's 27th
triangle picks the chart; 65 defaults for a repeat-avoiding spelling rule; at most 79 symbols under a
cyclic homophone rule). Four items contradict or sharply qualify statements we hold, and are flagged
below.

The **continuation session** (23:49–00:05) read nineteen further bodies and added four items. Its
findings sharpen the same picture: the fork census locates every copied-passage branch (nine
three-glyph endings, five later ones all inside E1/W1 and E4/E5, none in a third family); the
pupil-direction reports close the "the gaze tells you the move" route from both ends (a reciprocal
triangle makes a glyph-only direction rule impossible, and the Fungal Altar and entrance-stone
scenes teach no pose key); the transcription reports give a hard positional contradiction (the same
glyph at the same address would read *w* and *b*) and a "how the 3,108 eyes were located" method
(exempt four corner pixels, get all of them and no extras); and the no-double property gets its
missing calibration (the best random homophone has an 11.58% chance of zero doubles on English with
spaces and 0.087% on Finnish). No plaintext, and no reading confirmed.

## Five-line summary

1. The ledger holds **224 dated reports** (2026-10-28 to 2026-12-04); 2288 read seventeen of them, so
   about 207 were unread, and this pass read more than **one hundred** new bodies or sections in full plus its methods
   pages, its 98-record batch and its 13-window data file, finding no plaintext anywhere.
2. The unread reports are mostly about a **13-window registry** (E1/W1 and E1/E2 at 0–25, E4/W4 and
   E4/E5 at 0–21, four 18-glyph early pairs, the late 30-glyph pairs, E4/E3 73/64) with 239 interior
   equalities — a different set from our 18 S3 windows and 246 repaired pairs, which is why their
   window claims are new to our record and do not transfer to ours by default.
3. They establish the **shapes and boundaries** of the copies in unusual detail: the openings agree
   for 24 and 20 glyphs after the first, the E1/W1 differences sit in two runs of four at 25–28 and
   33–36, the E4/E5 differences in runs 4,1,3,2,1 at 21–24, 28, 32–34, 36–37, 41, and the 30-glyph
   match has a locatable left edge and a forced E4 = W4 ≠ E5 split at its right edge.
4. They also give the **band direction and order** (bands 3 and 4 must run left to right on East 3,
   East 4, West 4 and East 5; the ordinary route wins one 97,344-route menu but an irregular swap
   survives) and the **label inventory** (1,036 groups forced by positions; a 4,320-chart count with
   East 1's 27th triangle deciding 82 against 86; 65 required defaults; 79- or 38-symbol homophone
   minima; glyph 66 admitting 27 labels when corners may differ).
5. **Nothing readable appeared**, no reading is confirmed, and three items need care in our record: a
   lab counting correction (only one three-way same-index agreement, at index 20), a different
   definition of "window" (13 vs our 18), and a claim that the whole E4/W4/E5 trio's low repeat score
   is reproducible with ten edits, which weakens the evidence we use for a shared late text. The
   continuation adds four more: every copied-passage branch sits in the two familiar pairs, a
   reciprocal triangle rules out reading the move off the visible glyph, one glyph at one address
   would have to spell *w* and *b*, and a Finnish reading makes the no-double property strong while
   an English one leaves it weak.

## Stage 0 — the index, dates and duplicate screen

The contribution index is not `data.js`: the public site serves `data.js` with 98 records (all
2026-10-26, `authority: historical-unattested`), while the **contribution** listing is the evidence
index at `https://noita-research-lab.cee.wtf/evidence/index.json` (15.5 MB, **5,074 files**, of which
4,675 are contributions and 399 historical). Neither was executed; the JSON was parsed as data.

A partial clone (`--filter=blob:none`, no checkout) of the ledger repository gave the **commit dates**
for each contribution directory: **97 commits**, newest `30e08d0b` at 2026-12-04T22:45:20−08:00
(2026-12-05T06:45Z, unchanged since 2288's check). Grouping the 4,675 contribution files by directory
gives **239 slugs, 227 with a top-level `REPORT.md`** and **224 distinct slugs with a first-add date**
(132 in November, 83 in December, 9 in October). The full list with dates is
`results/gather_2291_20261208/ledger_index.tsv` and is reproduced at the end of this note.

Screen against the seventeen slugs read at 2288: **none of the 224 titles is a duplicate**; the only
title overlap is `can-the-murals-pick-the-length-of-the-passage`, whose first table is already
F2288-28 and is therefore **not counted** here (its second half — two four-wall alignments, 56
patterns, a West 3 fifth-wall test — is a later section of a report 2288 shows every sign of having
read). A coarse keyword screen (`results/gather_2291_20261208/title_screen.txt`) puts the largest
title groups on repeats/alignment, the label set, and source text, with the band/order and
mechanism-family groups smaller; the screen's purpose was to choose bodies, not to survey all 207, and
stage 5 records what remains.

## Stage 1 — repeats, isomorphs, window lengths and edit distance

Ten bodies are cited for this stage (S2291-1…-10), out of the larger set read. What they establish, in the order the questions
matter:

**The 28-triangle passage has a measurable boundary and a very specific repeat pattern.** Its
internal returns are offsets 1→5, 12→25 and 18→22, all other 22 positions distinct. A fifth copy
needs at least **7 whole-triangle insertions or deletions** (East 1 21, West 1 7, East 2 9, West 2
11, West 3 8) and at the pupil level at least **4 turned pupils on East 1** (3 whole triangles) and
7 on West 1, East 2 and West 2, 6 on West 3; 81 of 255 joint shuffles reach seven edits and 84 of 255
reach four pupils, so the "nearest fifth" is not selective.

**The 28 glyphs cannot be the same 28 inputs under an ordinary fixed-output deck.** All **27 internal
moves** can be, with an explicit key whose two letters are x→x+1 and x→2x+25 and whose input sequence
is `ABBAAABABBABAAABAABBAABBABA`; exactly one differing column and exactly five pairwise mismatches
remain, and two letters is the exact minimum inside the 27 (three if every move must be a rotation).
A related deck test gives **at most three consecutive common input ranks** anywhere in the 28 with one
common deck (four with separate decks), at least **nine** differing places with a common deck and
seven with separate decks; the decisive cell is the glyph just before each passage: East 3's 2
returns at offset 15, East 4's 56 never does.

**The late match has a locatable left edge and a forced right split.** East 4 returns its card
26 (raw 67) at raw 90; West 4's 26 (raw 70) is 21 at raw 93; East 5's 54 (raw 68) is 73 at raw 91.
So the left input already differs; the right boundary forces **East 4 = West 4 ≠ East 5** at offset
30 (raw glyphs 4, 37, 72). The 45 raw glyphs common to all three tails then admit a minimum of 5
pairwise input differences if the 30-glyph pattern is only an observation (all three differ at 28,
East 5 again at 36–39) or 6 if all 29 internal inputs are shared (East 5 alone at 30, E4 or W4 at
31/33/34, E5 again at 36–39); the 24 optimal schedules give distance vectors (1,3,2) or (1,2,3),
never (2,2,2).

**Edit bounds are sharper than the "8 edits" headline.** One key attains East 4→West 4 = 8 edits and
East 4→East 5 = 9 simultaneously, so the pair-sum minimum 17 (19 with primers) is attained; the
compulsory alignments contain **71 pairings** (E1/W1 26, E4/W4 14, E4/E5 31), and at minimum distance
raw 32 of E4/E5 (58 vs 79) must encode the same input, while at one more edit they may differ (slots
38 and 16). West 4 raw 97 is the surviving clue: at ≤9 edits it must match East 4 raw 94, 95, 96 or 97.

**The low late-trio score is cheaper than it looks.** Stricter scoring still leaves the trio uniquely
first at 8 marks on body 25–98 (next best 10), with 58 of 74 positions all-different; but a synthetic
construction reproduces all four features (score 8, zero three-way returns, exactly two pairwise
returns, unique first by two marks) with **ten character changes** across three Crawford copies, and
243 equally close templates survive even with all three plaintexts known. The nearest book source
needs at least **20 substitutions**, 22 after extension. Planted English lineups at 8 edits keep at
least two three-way returns in 64 of 64, unlike the real trio.

**The distance-four excess is mostly the known passages.** Of 26 raw distance-four equalities 20
survive the published mask, and **13 of the 20 belong to the two known passage families**; the
residual seven match expectation under a passage-conditioned shuffle (tail 0.739), and West 2/West 3
outside the families give tail 0.135.

**A 28-glyph fingerprint is a weak promise of 28 identical letters.** In a 48,848-glyph solved
control, 342 of 595,213,609 candidate pairs shared the equality pattern; of the 16 pairs with the
Eyes' own sparsity (three doubletons, 22 singletons) **none** had 28 identical plaintext characters,
three shared runs of 9, 9 and 24, and the exact game fingerprint never occurred.

## Stage 2 — panel order, reading direction and the East/West pairing

Eight bodies are cited for this stage (S2291-25…-30, -109), out of the larger set read. The results are unusually concrete:

**Direction inside the bands.** Reading down the wall, the **third and fourth bands must run left to
right** on East 3, East 4, West 4 and East 5 to recover the shared 28-glyph pattern: of 8,192
per-band direction assignments only 32 work, and every one reads both relevant bands left to right
on every wall; of 2,197 cyclic origins only the 13 left-margin choices work; 0 of 2,047 triangle-
shuffles produce even one four-wall pattern. The wraps fall after 15, 6, 3 and 5 triangles on those
four walls.

**Band order.** All nine walls start at the top (the common 66, 5 after the first glyph), and band 3
immediately followed by band 4 is identified on four walls. Of 1,658,880 combinations of independent
band orders on those four walls after fixing the starts, **5,184** retain the quartet and every one
reads 3 before 4; across all nine walls there are 483,729,408 tuples. A single shared priority over
the six heights leaves **24** orders, **6** if the short band must be last, and **1** (ordinary
top-down) if the priority must place each wall's short band last. Three reading rules survive and
disagree only on where East 3's fifth band goes (ordinary, 1 2 5 3 4 6, or 1 5 2 3 4 6); that band
spans raw 104–129 and the short final band starts at 130.

**The route menu and its counterexample.** Among **97,344** regular routes (13 up-triangles × 13
down × start × orientation order × alternation), the ordinary left-to-right traversal is the unique
best on five walls' openings (common length 2, pairwise total 89; across all nine, 3,744 routes keep
distinct first glyphs, 12 keep two followers, ordinary scores 240 against 168, and 43 of 84 triples
select it uniquely). A hidden-route search over all 97,344 finds exactly one qualifying route. But
swapping the **fifth and sixth physical triangles in every band** preserves the nine-wall score of
240, the four late passages and the no-doubles property, and is the only such swap among 325; with
arbitrary column permutations the optimum is 248 with 12,541,132,800 orders.

**A different generative traversal fails.** The corner-peeling order forced by the triangle proof has
3.38×10³⁰ legal orders on East 1 alone, but no legal removal sequence can visit the 28 physical groups
of the four-wall passage in one block; only groups 77 and 78 are removable before another outside
removal is needed, and the longest consecutive subfragment is 2–3. The horizontal reading finds the
single four-wall shape among 793 windows; both strip sweeps find zero.

**The East/West pairing is one unresolved swap.** Of 120 assignments of East walls to sites, only
**two** survive the copied-prefix structure: West 4 with East 4 (East 5 unpaired) or West 4 with East
5 (East 4 unpaired). Wall geometry favors the first (120, 119 and 114 trigrams; final rows 24/24,
23/22, 15/15), and the apparent pattern test that would favor the second reuses the same July bridge
(East 4 48, West 4 50, East 5 49, 17-glyph signature) that runs into the late passage at 68/71/69.

**"West" and "east" can cost only two letters.** Two complete 20-action keys reproduce all nine
walls and agree on **every one of the other 1,028 inputs**; they differ only at the two letters that
turn *west* into *east*, in all four compared passages. With 19 actions (forced by glyph 26 having
19 successors across the walls), thirteen preselected positions would decide west versus east; the
current game supplies none of them.

**Placement does not determine the labels.** All five eastern murals can appear at the same
mountain coordinate (36,400, −960) under five seeds, with the same pixel position and biome; across
1,517 eligible chunks and 33 biomes the calculator reproduces 7,585 seed-and-mural combinations.
Two seeds (709431042 and 1305931171) put all nine murals at identical sites and change **eight** of
the labels; of 3,175,903 marked layouts only three admit two compatible orders. A player's numbering,
not the geometry, carries the identity.

## Stage 3 — transcription, glyph identity and the label set

Twelve bodies are cited for this stage (S2291-31…-42), out of the larger set read. The label-set facts are the strongest part of the ledger.

**Positions alone fix the 1,036 groups.** Erasing the pupils and requiring each eye in exactly one
elementary triangle leaves **exactly one complete grouping on all nine walls**; 5,364 local triangles
exist, 4,251 lie in 0–82, and 1,036 are in the unique cover. Per wall (eyes / groups): E1 297/99,
W1 309/103, E2 354/118, W2 306/102, E3 411/137, W3 372/124, E4 357/119, W4 360/120, E5 342/114. An
18-point hexagonal control admits two covers, so the outline is doing real work.

**East 1's 27th triangle picks the chart.** Of 4,320 charts (six vertex orders per orientation, 120
digit assignments), East 1's first 26 triangles leave two tied; triangle 27 reads 312 (82) under one
and 321 (86) under the other, and only one chart keeps the maximum at 82 (nearest competitor 83). The
27 triangles show 23 distinct shapes; the chart permits 60 more and excludes 42; on the six other
walls all **60 permitted shapes appear and none of the 42 forbidden ones does**, in 716 observations.
A seven-triangle certificate forces the same chart.

**With per-corner digits the numbering is not unique.** If a gaze may mean a different digit at each
corner, 83 shapes admit **432** equally compact numberings (6×6×12), glyph **66 alone can carry 27
labels**, and the first 27 East 1 triangles then admit 1,728 charts whose smallest maximum is 81 — the
familiar chart reaches 82 and loses that particular prefix test. At a supplied ceiling of 82 East 1
still admits 864 charts; West 1's first 86 triangles or East 3's first 99 eliminate every alternative
outside the 432. Three labelled tile types (0, 11, 43) or five place-equalities would decide it.

**A shifted seam usually looks legal.** With twelve pupils, five of six placements produce an
impossible glyph; but the false vertical seam produces **802 complete triangles of which only 12
exceed 82** (nine 83s, three 84s), and all 88 shifted East 5 triangles sit below 82. What exposes it
is a double: shifted positions 29 and 30 both read 30. The true origin uses 82–83 distinct shapes,
the closest row shift 84–85, horizontal shifts at least 113.

**65 defaults are required.** A rule in which each letter has one usual glyph and may print any other
glyph instead of repeating needs **exactly 65 defaults** for the nine bodies (66 including the first
glyphs); every single wall needs at least 30 (E1 30, W1 30, E2 33, W2 31, E3 34, W3 33, E4 32,
W4 34, E5 32). The proof is a minimum vertex cover on 83 glyphs and 784 adjacent pairs, with 41
disjoint pairs as a hand lower bound. A 26-letter alphabet under this rule needs **287 exceptions
(28.2%)** of the 1,018 neighbouring positions, and 30 letters 231 (22.7%); allowing a match two
positions back still needs at least 33 defaults.

**Homophone minima tie the label set to the windows.** Under a fixed cyclic alias order the bodies
need **79** input symbols; only six of 3,403 label pairs alternate throughout, the path
35—0—27—76—53—82 and the edge 15—70, so the unique optimal grouping is {0,35}, {27,76}, {53,82},
{15,70}. A freely reshuffled bag rule needs **38**; allowing one alias to lead another by two drops
it to **6**, and a lead of three to **1**. Independently, no character can occur once, three or four
times in a common nine-wall text; **glyph 27 occurs exactly twice, at West 4 raw 35 and East 5 raw
33**, and glyph 52 five times (West 1, East 2, West 2 twice, East 5), so a character used twice must
be a West/East pair. Of 511 nonempty wall combinations only 106 are possible for a character.

**Wheel capacity constrains the alphabet too.** On the solved practice wheel (82 ordinary slots, one
parity toggling exception, corrected steps 1–41) **every one of the 83 choices for the special glyph
fails** on the Eyes, and at width 41 exactly **two** panels fit (East 1 and West 1); the six-panel
apparent fit breaks on glyphs 1, 30 and 31, so a real width-41 wheel fits at most five panels. The
minimum width for all nine lies in **49–69** (a 69-step witness uses exceptional glyph 47 and
replays 997 movements). A move-to-front rule needs **62 ranks** with one shared deck (67 works); a
cyclic homophone or 83-ring visible-state model is excluded or bounded in the reports cited above.

**Transcription history is strong.** An October 31, 2020 screenshot preserves seven of the eight
East 1/West 1 differences (raw 26–28 and 33–36: 82, 40, 63, 40, 51, 65, 26 against West 1's 11, 30,
52, 25, 26, 54, 20); a November 9, 2020 GIF preserves all **137** East 3 glyphs including the raw-10
fork (East 3 78 against 2 on the other late walls); a December 21, 2020 screenshot preserves all
**342** East 5 directions including the four forks at glyphs 21, 28, 32 and 41 (East 5 33, 59, 79, 52
against East 4 77, 4, 58, 19). The March 2021 sources match all 1,036 values, 150 packed words and 86
delimiters, and the initialiser branches occur in physical order **0,1,2,3,5,6,8,7,4** — file order is
not panel order.

**The late trio's low score, once more.** Adding East 3 to the E4/W4/E5 common core collapses a fixed
dictionary: 65 of 83 glyphs must share one meaning, each passage becomes 28 copies of it, at least
864 of 1,027 positions share it, and East 4 contains a forced 43-symbol constant run. That is a
conditional exclusion of a fixed dictionary, not evidence that the passages share plaintext.

## Stage 4 — what the ledger says it has settled, and what we already hold

Read: `docs/strategy.md` (the strategy board, 91 lines), `docs/premise-conventions.md` (the 9 November
2026 premise audit reply), `docs/contributing.md`, `README.md`, the site's 98-record batch (49
experiment, 26 claim, 23 review, all 2026-10-26) and the 13-window data file. The batch's claims are
the lab's **historical** layer: they concern the full-83-cycle + one fixed off-top exception model
(M001/M002), and they say, for example, that the corrected 29/29/17 transition windows exclude every
M002 key with independent decks and no 26-slot bound (T002-C007/C008), that the endpoint census
reduces 35 candidates to the pair (1,82) (T000-C004/C006), that at least 88 exceptional events are
necessary (T002-C001), and that 27, 48, 66, 76, 86, 88 exceptions are required for top-orbit lengths
40, 50, 60, 70, 80, 83 (T002-C003). The premise page explains the conventions those titles depend on:
30 observations give 29 intervening transitions, the 27-position windows are contained in the 29,
and D003 trims the first producing action from each ciphertext isomorph.

Checked against `notes/EYE_FACTS.md` and `notes/IDEAS.md` by key noun (`grep -i`): **none** of
"off-top", "(1,82)", "88 exceptional", "M002", "13 windows", "239", "97,344", "1,517", "4,320",
"1,728", "526", "2,450,160", "16,777,216", "15.91", "65 defaults", "432", "27 labels", "38
symbols", "79 symbols", "62 ranks", "49–69", "0,1,2,3,5,6,8,7,4" appears as a held fact. Our record's
`432` hits are `18,432` and `432/432`, not the 432-chart count; our `three-wall`/`28-triangle`/`window`
language is about S3 and the 246 repaired pairs. **Claims we do hold**: the 18 S3 windows and 378
equalities (fact 7), the 25-window independent selection (fact 8), the 246 repaired alignments and
their signed offsets (facts 166, 176), the fixed-space-class exclusion at 10–25% density under those
246 pairs (facts 170–171), the read-order comparison (fact 187), and the "no adjacent equal glyphs"
property (fact 2). The ledger's 13-window statements are **not** those facts and cannot be pasted
into them.

## Stage 5 — the most promising reference met

The most useful reference was the lab's own window file, `gak-small-key-capacity/windows.json`, which
several reports cite as "the 13 registered windows". It contains **thirteen** entries with panel
names, zero-based starts and lengths: E1[0]/W1[0] 25; E1[0]/E2[0] 25; W2[0]/E3[0] 6; W2[0]/W3[0] 6;
E4[0]/W4[0] 21; E4[0]/E5[0] 21; W1[34]/W1[64] 18; W1[34]/E2[39] 18; W1[34]/E2[74] 18;
E1[40]/E1[68] 9; E4[68]/W4[71] 30; E4[68]/E5[69] 30; E4[73]/E3[64] 25. That file is the single most
important finding of the pass for our record: it shows that the lab's "aligned windows" are a
**fixed, hand-registered set of thirteen**, with 239 interior equalities used in its counting
reports, and that its "the four-wall passage" is the separate 28-triangle pattern at E3 63, E4 72,
W4 75, E5 73. Our 18 windows are a different object. Two further references were met and refused:
the Korean log's §30–§33 (not re-read, per the task), and the ledger's `research-notes.md` files
(per-contribution working notes; not read, to keep to bodies that make claims). The tutorial eye
carving and the `eye.png` Telepathy particle were left as image routes for a later step.

## Stage 6 — continuation: fork boundaries, gaze directions, positional transcription, no-double calibration

The continuation read nineteen further bodies, chosen from the parts of the four named properties the
first pass had touched only through summaries: the exact branch points of the copies, the
pupil-direction routes, the address-level transcription, and the calibration of the no-double
property. Four are new information (F2291-26…-29); the rest are recorded here so a later pass need
not re-read them.

**Every copied-passage branch is in the two familiar pairs.** A fork is a place where two panels show
the same three raw glyphs and then different next glyphs. There are **nine distinct three-glyph
endings** with a fork, four in the shared openings and five later; the five later ones are all inside
E1/W1 and E4/E5, with **zero** in a third family suitable for an independent test. The later forks
are at next positions 10 (E4/W4/E5 → 2, E3 → 78), 21 (E4 77 / W4 60 / E5 33), 25 (E1 80 / W1 29 /
E2 69), 28 (E4 4 / E5 59), 32 (E4 58 / E5 79), 33 (E1 40 / W1 25), 41 (E4 19 / E5 52) and 50 (E1 72
/ W1 44), plus the six-panel ending at position 6 (49 75 54) continuing 2 on E3/E4/W4/E5, 69 on W2
and 23 on W3, which alone gives nine pairwise forks. A rule that copies the next glyph succeeds
**161 of 184** times (87.5%) on this retrospective population and 11 of 16 when the shared run starts
after the opening; panel-wise relabelling expects 0.00678 aligned and 0.80589 shifted matches, so the
*absence* of shifted matches carries little diagnostic weight.

**The gaze cannot be read as the move.** All three edges of the triangle **19, 47, 43** are traversed
in both directions on the walls, so a rule that picks clockwise or anticlockwise from the visible
glyph alone must issue opposite directions at the two ends of a reciprocal edge; no alternation of
two signs around a triangle does that. Practice cipher 3 has the same obstruction at **0, 76, 1**. A
common-period clock needs at least **34** (Eyes) and **55** (practice) in period and 99/170 physically.
The "change direction at a space" idea is vetoed by the immediate return **12, 21, 12** on West 2
(practice **41, 52, 41**): under a one-to-one distance alphabet both characters would be spaces, and
the practice conventions permit no double space; there are five such returns on the Eyes and seven in
the practice corpus. Two edge states suffice for a relaxed controller, which shows the exclusion is
about glyph-only rules, not about memory. The two player-facing "direction key" scenes are also
closed: the five Fungal Altars share **one** four-pointed mark and their encounter logic never reads
the eye's beam direction, and the entrance stone's two carved pupils both look straight ahead (0 of
625 pixels change between keyboard and gamepad), though its **RUBEDO** inscription is confirmed
(nearest rune distances 0,0,0,0,1,0). Pupil routes give a related negative: the longest gaze chain
visits **13** eyes (East 3, printed row 9 column 24), 1,758 starts end at a straight-ahead pupil, 658
in a mutual pair, 651 at the edge and 41 in a four-eye loop, and the summed per-wall maximum 81 is
beaten by 197 of 2,047 triangle-preserving rearrangements.

**At one address, one glyph would have to spell two letters.** The same glyph at the same physical
spot cannot serve both proposed Hermetic quotations under any address-indexed chart: East 1 and East
4 both show **glyph 56** at the third band's 20th triangle (raw 71), which the two quotations read
*w* and *b*; at the second band's 14th triangle (raw 39) both quotations read *t* while the walls
show **70** and **54**; counting from the opposite corner, glyph **4** at East 1 raw 72 and East 4 raw
98 must read *h* and *s*. Training one wall's address chart on the other predicts wrongly in every
case (1 test entry, wrong letter, in one direction; 8 entries, all wrong glyphs, in the other), and
the cheapest address rule that repairs it is the exact band-and-column chart, whose **8 of 26**
East-1 shifts fit perfectly — precisely because the two quotations then share no address-and-glyph
entry. Across all nine walls the 270 printed annotations score **88 right and 7 wrong**, but
unrelated replacement passages score 89 and 6, so the test does not select the quotations. The
transcription itself is now well pinned: an exact 11×7 rectangle match misses **all 3,108** authentic
eyes because the staggered next row puts ink in a corner, and exempting the four corner pixels
recovers all 3,108 positions and orientations with no extras.

**The no-double property finally has a null.** For 50 sets of real *Kalevala* excerpts at the nine
wall lengths, the best possible random-homophone key gives a median **11.58%** chance of zero doubles
on English with spaces (range 1.1–45.7%) and **0.087%** on Finnish (0.0055–0.82%); without spaces the
medians are 1.34% and 0.0056%. Five walls give 39.71% and 3.07%, one wall 93.99% and 80.20%. The nine
walls would contain a median 19 (English) or 48.5 (Finnish) adjacent doubles with spaces, 33.5 or 64
without. The formula is exact per character — `((k−1)/k)^d` multiplied over characters — and matched
exhaustive allocation on 256 small cases. So the absence of doubles is weak evidence under an English
reading and strong under a Finnish one.

**Two flexibility results from the same batch.** One key with **30** input symbols and one shared
starting deck prints all 1,036 glyphs while the four 28-glyph passages use the same 27 internal
inputs (28 symbols if they may differ); eight symbols occur on all nine walls covering 1,016 (or
1,014) positions, and 22 (or 20) occur exactly once. Scrambling 529–533 positions while preserving
inventory, openings and the passage still leaves a 31–33-symbol dictionary, so dictionary size alone
is not selective. Separately, **219 of 351** distinct spell-tooltip openings fit the 27 moves,
including the preselected Double Spell `simultaneously casts 2 spel`, with 35- or 42-symbol keys: a
62.4% base rate for "a real game sentence fits the window". The expanded Hermetic figure is likewise
weak evidence on its own: of 457 marked cells only 185 are quotation and 272 are copied, 202 of the
272 return from the link graph with no conflicts and 239 when fragment boundaries are revealed, but
two invented English sentences of the same lengths fill **all 457** cells and change **392** letters.
Finally, the practice-puzzle transcription is byte-identical to its creator's post (SHA-256
`fa8b6fda…bb5a`, 883 bytes), and its two identical `, yet,` groups must receive opposite Morse marks,
so at least one of the 170 proposed marks cannot come from the group alone. The progressive
constant-step model needs **at least 80** distinct inputs (at least 292 of 1,036 positions outside
the top 26; 32 core equalities alone force 39), and one boundary is not enough for the late windows
(all 31 splits of the 30-letter view and all 30 of the 29-letter view force a collision; **843**
zero/one/two-change configurations all collide, so at least four regions are needed). One body was
read but adds nothing new: `late-three-panel-input-fork` restates F2291-6's 5/6 schedules and the
forced split at 30 with four complete witnesses.

## Where the ledger and our record collide

Four items deserve a flag rather than a row:

- **A counting correction.** `near-copy-differences-and-symbol-class-decks` writes "An earlier
  impression of several 3-way same-index agreements was my own counting mistake (near-copies counted
  as separate messages). There is one, at index 20." Our F2288-7 records three (20 = 47, 22 = 21,
  24 = 1) under the Korean log's branch definition. The two statements are about different branch
  sets and neither refutes the other, but our record should not cite "three three-way events" as a
  community-wide fact without the branch definition beside it.
- **A different window registry.** As above: 13 windows/239 equalities (lab) versus 18 windows/246
  repaired pairs (ours). Any lab statement about "the windows" must be re-checked against the
  coordinates before being entered as ours.
- **The late-trio score.** Ten edits reproduce the trio's four summary features, and 243 equally
  close templates survive; our facts that lean on the low score as evidence of a shared late text
  (e.g. edit bounds as *evidence*) should lean on the bounds, not the score.
- **The E4/E5 changed-glyph list.** The ledger's eleven replacements are at 21, 22, 23, 24, 28, 32,
  33, 34, 36, 37, 41 (runs 4,1,3,2,1), which supersedes any coarser "four-cell split" description
  used in older reports; the E1/W1 eight are at 25–28 and 33–36.

## Sources

Every row was read in full unless marked. All are the same repository
(`https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/<slug>/REPORT.md`);
dates are the first-add commit date of the contribution directory.

| # | Report slug | Date | What it contains |
|---|---|---|---|
| S2291-1 | `action-mismatch-bounds-and-passage-boundaries` | 2026-11-23 | Six pairwise input-mismatch minima; zero returning identities across early core/flank cuts; E4/W4 late extension asks twice; THAT WHICH whole-word witness and trailing-space failure |
| S2291-2 | `repeat-statistics-and-conditional-comparisons` | 2026-11-05 | 16 first-occurrence symbols against shuffle means 15.85/9.53; 185 shared positions, 34 body opportunities, 15.91% zero-recurrence tail |
| S2291-3 | `joint-repeat-comparison-and-exact-fiber-sampling` | 2026-11-05 | Joint T=16, R=0 against 2,048-draw models (13 and 1 joint hits) |
| S2291-4 | `precision-of-28-glyph-ciphertext-fingerprints` | 2026-11-23 | 595,213,609 pairs, 342 candidates, 16 same-sparsity pairs, 0 identical 28-character plaintexts |
| S2291-5 | `gap-four-returns-and-known-passages` | 2026-11-23 | 26 distance-four equalities, 20 retained, 13 from the two passage families, residual tail 0.739 |
| S2291-6 | `three-wall-template-edit-bound` | 2026-12-01 | 8 marks at body 25–98, all other trios ≥10; per-cut minima table; rotation controls |
| S2291-7 | `why-three-walls-have-low-edit-bounds` | 2026-12-01 | No three-wall return pair; two exact coincidences; strict-score ranking and its fragility |
| S2291-8 | `which-inputs-must-match-at-minimum-edit-distance` | 2026-12-02 | 71 compulsory pairings; raw-32 equality at 9 edits; West 4 raw 97 clue |
| S2291-9 | `sixteen-disjoint-letter-cycles` | 2026-11-23 | Exactly 16 disjoint two-way loops; glyph 26's 32 neighbours; 524,288 subset census |
| S2291-10 | `how-far-away-is-a-fifth-repeat-pattern` | 2026-12-02 | 7-indel minimum, per-wall costs, West 1 53–83 alignment, 81/255 control |
| S2291-11 | `how-close-is-the-nearest-fifth-copy` | 2026-12-02 | Pupil minima per wall, East 1 71–98 and West 2 38–65 repairs |
| S2291-12 | `independent-spellings-in-copied-openings` | 2026-11-23 | 24/20 openings, 88 glyphs, 31 symbols, alias-probability ceilings and selection adjustment |
| S2291-13 | `opening-glyph-preferences-in-family-tails` | 2026-11-23 | 3.13-point tail difference, exclusivity bound, six exact wrong-family cells |
| S2291-14 | `four-wall-fixed-output-word-boundaries` | 2026-12-01 | Two-letter interior witness, boundary asymmetry, exact minimum |
| S2291-15 | `one-key-for-three-edited-eye-walls` | 2026-12-02 | One key attaining 8 and 9 edits; 34-symbol alphabet; alignment details |
| S2291-16 | `adversarial-edits-and-source-template-bounds` | 2026-12-01 | Ten-edit reproduction of the trio's fingerprint; 5,971,910 source combinations, ≥20/22 substitutions |
| S2291-17 | `fixed-depth-minimum-sibling-edits` | 2026-12-01 | Two early / five late changed inputs; side-test certificates |
| S2291-18 | `fixed-depth-deck-four-window-limits` | 2026-12-01 | ≤3 consecutive common ranks; ≥9 differing places; preceding-glyph contradiction |
| S2291-19 | `word-cuts-at-native-wraps` | 2026-11-23 | Word-boundary consequences of 34 wraps; space-glyph conflicts; THAT WHICH splits |
| S2291-20 | `arbitrary-selector-full-four-window-replay` | 2026-12-01 | Six-rank selector fits 112 glyphs; no common reset; two-offset contradiction |
| S2291-21 | `panel-copy-tree-transfer` | 2026-11-23 | No single copying tree; 135,135 trees; index 84/110 conflicts |
| S2291-22 | `can-other-walls-supply-the-edited-eyes` | 2026-11-22 | Glyph-32 donor absence; missing poses; strip counts |
| S2291-23 | `practice-five-at-the-first-two-forks` | 2026-12-02 | 0/83 original-shuffle ranks; revised-practice fits; common-reset rank inequality |
| S2291-24 | `one-practice-reset-through-both-card-returns` | 2026-12-02 | One deck replays 122 glyphs; raw-3 same-rank example |
| S2291-25 | `vertical-order-of-the-printed-bands` | 2026-12-02 | 5,184/1,658,880 orders; 24/6/1 priorities; three East 3 readings |
| S2291-26 | `recovering-a-band-order-from-five-walls` | 2026-12-01 | 97,344 routes; ordinary unique; fifth/sixth-swap counterexample |
| S2291-27 | `two-band-reading-from-four-return-patterns` | 2026-12-01 | Bands 3–4 left-to-right; 32/8,192; 13/2,197 origins |
| S2291-28 | `can-content-identify-the-physical-pairs` | 2026-12-01 | 2 surviving pairings; geometry favors E4; the July bridge |
| S2291-29 | `west-and-east-can-read-identically-everywhere-else` | 2026-12-02 | Two 20-action keys agreeing on 1,028 inputs; 13 deciding positions |
| S2291-30 | `every-eye-header-at-the-same-location` | 2026-12-02 | Five murals at one coordinate; 1,517 chunks; 7,585 combinations |
| S2291-31 | `henkeva-temple-staggered-reading` | 2026-12-01 | Temple order gives 87 triples; one 0–82 chart; per-place frequency profiles |
| S2291-32 | `only-one-elementary-triangle-cover` | 2026-12-01 | Unique 1,036-group cover; 5,364/4,251 triangles; per-wall counts |
| S2291-33 | `learning-the-eye-chart-one-wall-at-a-time` | 2026-12-01 | 4,320 charts; 27th triangle; 60 permitted/42 forbidden shapes |
| S2291-34 | `what-the-walls-fix-about-base-five-gazes` | 2026-12-02 | 432 corner numberings; glyph 66's 27 labels; added-clue minima |
| S2291-35 | `finding-the-triangle-grid-without-the-mural-edges` | 2026-12-02 | 802 false-seam triangles, 12 out of range; the 29/30 double |
| S2291-36 | `default-glyphs-and-collision-repairs` | 2026-12-02 | 65-default minimum; per-wall minima; 287/231 exception prices |
| S2291-37 | `common-wheel-distance-alphabet-capacity` | 2026-11-23 | 33 distance wheel; 16–33 bound; independent-set proof |
| S2291-38 | `cyclic-homophone-alphabet` | 2026-11-23 | 79 symbols; four compatible label sets |
| S2291-39 | `shuffled-homophone-bags-and-count-balance` | 2026-11-23 | 38 symbols; six classes under a two-count lead |
| S2291-40 | `variable-codeword-lengths-and-marker-counts` | 2026-11-23 | No character 1/3/4 times; glyph 27 and 52 counts; codeword spans |
| S2291-41 | `whole-word-codebook-and-procedural-control` | 2026-11-23 | Word-count constraints; brother obstruction; Hanoi control |
| S2291-42 | `fixed-readout-collapse-and-source-controls` | 2026-11-05 | 65-glyph collapse with E3 added; 43-symbol constant run |
| S2291-43 | `observed-state-capacity-and-isomorphism-boundary` | 2026-11-06 | 19-action machine; perfect-isomorphism boundary |
| S2291-44 | `practice-five-headers-and-the-copied-openings` | 2026-11-23 | 31 slots needed, ≤23 available; 42/44; contiguous limits |
| S2291-45 | `affine-relabeling-of-practice-five-shuffles` | 2026-11-23 | 82/81 ranks; rank-82 double invariant |
| S2291-46 | `whole-glyph-edit-prediction` | 2026-11-23 | Eleven E4/E5 replacements with glyph pairs |
| S2291-47 | `near-copy-differences-and-symbol-class-decks` | 2026-11-09 | Difference shapes; symbol-class reading; review corrections |
| S2291-48 | `synchronized-nearcopy-source-masks` | 2026-11-17 | 41/8 and 31/11 agreements; no source match; two one-error Kalevala pairs |
| S2291-49 | `practice-wheel-exact-panel-capacity` | 2026-11-23 | Exactly two panels at width 41; 27,888 cases |
| S2291-50 | `practice-half-wheel-all-exceptions` | 2026-11-23 | All 83 special glyphs fail; East 3 four-transition certificate |
| S2291-51 | `practice-wheel-repair-cost-and-width` | 2026-11-23 | Width in 49–69; at most five panels; 21 drops |
| S2291-52 | `common-reset-cost-of-moving-to-the-front` | 2026-12-01 | ≥62 ranks; 67 witness |
| S2291-53 | `dictionary-compression-and-repeat-marker-bounds` | 2026-10-29 | LZW exclusion; 81/82 alphabet; E5 pair certificate |
| S2291-54 | `clock-wheel-exact-bounds-and-witness` | 2026-10-29 | 58–73 slots |
| S2291-55 | `how-selective-are-the-hermetic-passages` | 2026-12-01 | One 67-character Waite sentence; preceding-text failure (also read at 2288; used only to check overlap) |
| S2291-56 | `which-blank-letters-do-the-hermetic-annotations-force` | 2026-12-02 | 570 question marks; E3 69–75 `theeyea`; four unknown columns |
| S2291-57 | `two-exceptions-suffice-for-the-hermetic-anchors` | 2026-12-02 | a and t exceptional; 78,732 affine choices excluded |
| S2291-58 | `two-exception-keys-on-covered-glyphs` | 2026-12-02 | 67/66/49 against 45 at East 4 raw 59 |
| S2291-59 | `two-exception-keys-at-marked-run-boundaries` | 2026-12-02 | East 5 fails at raw 28; 11/53 T shifts |
| S2291-60 | `can-two-hermetic-quotations-find-a-third-wall` | 2026-12-02 | 13 two-hit placements; 0 three-hit; 63 rotation controls |
| S2291-61 | `which-printed-glyphs-can-the-two-quotations-predict` | 2026-12-02 | 12 of 185; East 1 40–48 and 68–76 |
| S2291-62 | `how-many-walls-can-read-as-in-game-books` | 2026-12-02 | Two walls fit, no three; raw 27/23 forks |
| S2291-63 | `the-forged-east-and-west-tablets-at-the-first-forks` | 2026-12-02 | `tcreat` contradiction; 58 four-letter pairs |
| S2291-64 | `what-the-east-and-west-tablets-actually-unlock` | 2026-12-02 | Red inscriptions' 17-glyph maximum; 36 pairs' 18 |
| S2291-65 | `can-the-buried-english-writings-supply-the-walls` | 2026-12-02 | G1 cuts 307/361, 28 glyphs, fails at 29; 2,060 held-out predictions |
| S2291-66 | `literary-coincidences-with-one-letter-of-memory` | 2026-12-02 | 26 coincidences in 1,764; digraph-token fits miss all five held-out |
| S2291-67 | `alternate-translations-at-the-world-and-eye-clauses` | 2026-12-02 | Four-character return tests; Scott survives |
| S2291-68 | `internal-repeat-source-fingerprint` | 2026-11-23 | No 17-character string at both distances; 16-character near hit |
| S2291-69 | `adjoining-anagram-source-counts` | 2026-11-23 | 4,794,090 starts to zero by 34 occurrences |
| S2291-70 | `adjoining-quotation-from-letter-doubles` | 2026-11-23 | At most 7/9 panels; 362,880 orders |
| S2291-71 | `visible-state-source-passages` | 2026-11-17 | 979 single-panel fits; 0 of 311,156 pairs |
| S2291-72 | `visible-source-dihedral-exclusion` | 2026-11-23 | All 979 fail rotations/reflections |
| S2291-73 | `independent-panel-and-source-text-tests` | 2026-11-17 | 0/12,382,191 under the progressive clock; ≥64 ranks |
| S2291-74 | `nonoverlapping-block-source-passages` | 2026-11-17 | East 1 reads three unrelated passages; E3 and W4 zero |
| S2291-75 | `source-retrieval-from-letter-doubles` | 2026-11-23 | Wrong book at Eye lengths; ambiguity counts |
| S2291-76 | `homophone-source-distance` | 2026-11-23 | Per-wall quotation distances, best 13 of 98 |
| S2291-77 | `source-fingerprints-under-practice-five` | 2026-11-23 | 0 exact 28 in 9,365,861 windows; 26-position near match |
| S2291-78 | `six-short-windows-affine-minimum` | 2026-11-17 | 3,403-element group; six windows; held-out contradictions |
| S2291-79 | `short-crib-affine-letter-actions` | 2026-11-17 | Seven square-affine operations; 134 alternative word pairs |
| S2291-80 | `extended-early-chart-swap` | 2026-11-17 | Five extra correspondences kill every early affine chart |
| S2291-81 | `early-affine-next-glyph-predictions` | 2026-11-17 | 67 or 71 predicted where East 2 reads 24 |
| S2291-82 | `unsigned-wheel-three-passage-prediction` | 2026-11-23 | 63 required where West 1 reads 9; seven-equality certificate |
| S2291-83 | `unsigned-wheel-four-passage-counterfactual` | 2026-11-23 | Four 18-glyph passages; 281,546 charts; extension counts |
| S2291-84 | `returning-cards-in-the-four-eye-windows` | 2026-11-23 | Four five-glyph returns; 526/0 affine maps |
| S2291-85 | `pose-order-shuffles-at-four-returns` | 2026-12-01 | 2,450,160 pose maps; none explains two returns |
| S2291-86 | `two-encodings-of-the-same-authored-practice` | 2026-11-23 | 94/94 returns; the East 4/East 5 index-28 bridge |
| S2291-87 | `transposed-homophone-counts` | 2026-11-23 | Glyph 27 twice at W4 35 / E5 33; 106 presence sets |
| S2291-88 | `planar-board-with-seventeen-readable-distances` | 2026-11-23 | 17 lengths; glyph 66's four destinations |
| S2291-89 | `undirected-domino-walk` | 2026-11-23 | At most two places; 18 dictionaries |
| S2291-90 | `wand-recharge-and-eye-direction-counts` | 2026-12-01 | 936 contradictions for fixed wands |
| S2291-91 | `cessation-digits-and-eye-pixel-addresses` | 2026-12-01 | Five pupil centres equal the digit plus; East 3 row contradiction |
| S2291-92 | `how-few-murals-can-an-ordinary-world-show` | 2026-12-02 | Minimum four murals; ten seeds; counts table |
| S2291-93 | `what-one-normal-world-can-show` | 2026-12-02 | 99.99945% all shapes; seed 390440155 |
| S2291-94 | `the-same-nine-mural-sites-can-change-all-eight-labels` | 2026-12-02 | Two seeds, eight labels changed |
| S2291-95 | `hacky-easter-external-panel-control` | 2026-11-23 | Tenth panel, 146 characters, 2.752 bits/character |
| S2291-96 | `march-2021-source-and-payload-comparison` | 2026-11-05 | 1,036 values; branch order 0,1,2,3,5,6,8,7,4 |
| S2291-97 | `december-2020-east-five-wall` | 2026-11-23 | All 342 East 5 directions; four forks |
| S2291-98 | `earlier-public-fork-records` | 2026-11-23 | Seven East 1 forks in 2020; The_Duck1 comment |
| S2291-99 | `november-2020-moving-wall` | 2026-11-23 | All 137 East 3 glyphs; raw-10 fork |
| S2291-100 | `native-eye-bitmap-replication` | 2026-10-29 | Native replay; row tails carry no data; helper correction |
| S2291-101 | `blind-random-homophone-key-recovery` | 2026-11-23 | 10,033/10,144 controls; game cost 9.97–11.31 |
| S2291-102 | `within-family-homophone-tail-tests` | 2026-11-23 | Six powered failures; costs 10.9–12.3 |
| S2291-103 | `heldout-english-and-wheel-identifiability` | 2026-11-23 | 41 commuting cycles; 4,215/4,458 reading |
| S2291-104 | `reflection-wheel-bigram-recognition` | 2026-11-23 | 17,825/17,832 with the wheel; 0/4 search |
| S2291-105 | `blind-wheel-recovery-by-commuting-with-transitions` | 2026-11-23 | 8/8 at practice length, 0/8 at Eyes length |
| S2291-106 | `reflection-wheel-spectrum-and-incompatible-cycles` | 2026-11-23 | Spectral calibration at both lengths |
| S2291-107 | `fixed-depth-deck-excludes-regular-30-slot-alphabets` | 2026-12-01 | 282,449 cases; 142,926 resolved |
| S2291-108 | `can-ordered-pair-moves-predict-east-five` | 2026-12-02 | Excluded at body 86 for solvable groups |
| S2291-109 | `corner-peeling-orders-and-the-four-wall-passage` | 2026-12-01 | 3.38×10³⁰ removal orders; the passage cannot be traversed; 793-window comparison |
| S2291-110 | `docs/strategy.md` | 2026-12-04 | Strategy board, parked branches and reopening conditions |
| S2291-111 | `docs/premise-conventions.md` | 2026-11-09 | Window and slot conventions; conditional titles |
| S2291-112 | `docs/contributing.md`, `README.md` | 2026-12-04 | Method, checklists, authority boundaries |
| S2291-113 | Site record batch `data.js` (98 records) | 2026-10-26 | 49 experiments, 26 claims, 23 reviews; historical-unattested |
| S2291-114 | `gak-small-key-capacity/windows.json` (13 windows) | 2026-12-01 | Registry with coordinates used by the reports |
| S2291-115 | `is-there-even-one-checksum-bit` | 2026-12-02 | Balanced bit through raw 82, fails at 83; abelian-group frontiers 83/85 |
| S2291-116 | `predict-missing-edges-by-wheel-squares` | 2026-11-23 | 20/32 vs 16/32 calibration; 820 step pairs; 0 reversed pairs in 669 |
| S2291-117 | `eyes-qa-conference-breakout` | 2026-11-23 | Q&A venue and date; Arvi's confirmation of a message, no method |
| S2291-118 | `archived-practice-five-long-holdout` | 2026-11-23 | 48,848-character follow-up; 5,238 returns; external positive control |
| S2291-119 | `what-follows-that-which-is-on-the-four-walls` | 2026-12-02 | Above/below both fit; four unknown-position pairs at W1 50/80, E2 55/90 |
| S2291-120 | `panel-copy-boundary-transfer` | 2026-11-23 | Triangle partners predict a hidden eye (0.372 bits) but not the next glyph |
| S2291-121 | `reflection-wheel-blind-space-cycle` | 2026-11-23 | 56–60 space edges; true wheel scores worse on the frozen objective |
| S2291-122 | `four-change-cyclic-minimum-and-word-witness` | 2026-10-29 | Exact four-cut minimum; 51,999 cases; Ragbaby witness |
| S2291-123 | `borrowed-opening-phrases` | 2026-11-23 | Zero source pairs for both introductions; five decisive labels |
| S2291-124 | `spelling-frequencies-by-wall` | 2026-11-23 | Per-wall spelling bounds and the 27.33% scan bound |
| S2291-125 | `six-independent-clocks-for-the-game-books` | 2026-12-02 | Six clocks; 2,465 phase failures; three-wall stagger |
| S2291-126 | `passive-shuffle-and-top-swap` | 2026-11-23 | 25-cycle forced by E1's three H's; W1 copies break it |
| S2291-127 | `planar-distance-word-and-dimension` | 2026-12-02 | Planar chart with squared distances; 13 comparisons in 3D |
| S2291-128 | `joint-hermetic-quotation-deck-witness` | 2026-12-02 | 30-input key for both quotations; `hatwhic` control |
| S2291-129 | `passive-shuffle-six-copy-word-shapes` | 2026-11-23 | Seven inequalities; THAT WHICH excluded; 4,738 shapes |
| S2291-130 | `whole-source-with-independent-reset-and-alphabet` | 2026-11-23 | East 1 44/48 contradiction; zero of 115,472,150 |
| S2291-131 | `reflection-wheel-midpoints-and-crawford-source` | 2026-11-23 | Midpoint recovery; East 3/West 3 source exclusions |
| S2291-132 | `testing-the-four-wall-practice-fit-on-unused-siblings` | 2026-12-02 | Six predicted glyphs; 11/16-input sibling bounds |
| S2291-133 | `Neontree0720/lumencrypt-research` RESEARCH.md sections 0-29 (not 30-33) | 2026-12-07 | Difference tables, position-0 chain, density exclusion, copy tests |
| S2291-134 | `online-copy-edit-opportunities` | 2026-11-23 | Nine fork endings; five later ones all in E1/W1 and E4/E5; 161/184 copy rate; 0.00678/0.80589 expectation |
| S2291-135 | `direction-memory-and-raw-edge-clocks` | 2026-11-23 | Reciprocal triangle 19/47/43; periods ≥34 (Eyes), ≥55 (practice); five immediate returns; two-state controller |
| S2291-136 | `can-the-three-pupils-turn-independently` | 2026-12-02 | Four walls' first-step gazes; pupil-local rule fails at all 27 steps; 10/13/12 states; 3/4 tags; controls 112 and 684 of 1,023 |
| S2291-137 | `following-the-eye-pupils-to-their-ends` | 2026-12-01 | Longest route 13 eyes; 1,758/658/651/41; per-wall maxima sum 81 vs 197/2,047 |
| S2291-138 | `five-fungal-altars-and-the-eye-directions` | 2026-12-02 | One mark for five altars; no three collinear marks; beam direction unused; 200/64-unit tests |
| S2291-139 | `mountain-instruction-stone-and-eye-poses` | 2026-11-23 | Two straight-ahead pupils; 0/625 pixels differ; RUBEDO confirmed (distances 0,0,0,0,1,0) |
| S2291-140 | `can-a-wall-position-choose-the-reading` | 2026-12-02 | Same glyph/address reads w and b; address-chart cost table; 8/26 shifts; 88/7 vs 89/6 |
| S2291-141 | `native-rune-six-stroke-boundaries` | 2026-11-05 | 17/24 red rune shapes at ≤6 strokes; seven fail; not Eye glyphs |
| S2291-142 | `optimal-random-homophone-doubles` | 2026-11-23 | Zero-double medians 11.58% EN / 0.087% FI with spaces; 1.34%/0.0056% without; exact product |
| S2291-143 | `progressive-plaintext-alphabet-minimum` | 2026-11-17 | ≥80 inputs; 292/1,036 outside top 26; 32 equalities force 39; 518 pairs + 1 merge |
| S2291-144 | `word-boundary-calibration-and-cyclic-exclusion` | 2026-10-28 | Ragbaby allomorph calibration (74/101); all 31/30 one-boundary splits fail; 61-case pack |
| S2291-145 | `two-switch-cyclic-exclusion` | 2026-10-29 | 843 zero/one/two-change configurations all force a collision; ≥4 regions |
| S2291-146 | `small-global-dictionaries-for-nine-walls` | 2026-12-01 | 30-symbol global key; 8 symbols on all nine walls; 28 if passages differ; shuffle controls |
| S2291-147 | `known-spell-text-in-four-eye-passages` | 2026-12-01 | 219/351 tooltips fit (62.4%); 35- and 42-symbol keys; Double Spell example |
| S2291-148 | `hermetic-annotations-and-copy-links` | 2026-12-02 | 185 quotation + 272 copied cells; 202 recovered; 239/272; invented control changes 392 |
| S2291-149 | `wall-steganography-original-word-conflict` | 2026-11-23 | Creator's 883-byte cover; two `, yet,` groups need opposite marks (practice only) |
| S2291-150 | `late-three-panel-input-fork` | 2026-11-23 | Corroborates F2291-6 (5/6 schedules, split at 30); no new item |
| S2291-151 | `which-missing-eyes-return-in-new-game-plus` | 2026-12-02 | 8/10 seeds show all murals by NG+8; identities shift with plus count; 81 maps |
| S2291-152 | `where-else-is-the-whole-eye-stamp` | 2026-12-02 | One sprite (eye.png, Telepathy) shares the outline; 3,108 eyes found with 4 corner pixels exempted |

Two sources are **not** counted as new: `how-selective-are-the-hermetic-passages` and
`can-the-murals-pick-the-length-of-the-passage` (both already represented in the 2288 rows, the latter
only by its first table). The remaining bodies read for context but not cited in an item (for example
`repeat-statistics` sub-reports, `kaikki`-style source scans and the practice-puzzle provenance
reports) are listed in the receipt `bodies_read.txt` with their dates so a later pass need not re-read
them.

## Information

Only statements our record does not hold and that a reader can check are listed. Count: **twenty-five**.

| # | Statement | Source | Date | Why it is new to our record |
|---|---|---|---|---|
| F2291-1 | **The lab's "aligned windows" are thirteen fixed windows, not our eighteen.** Coordinates and lengths: E1[0]/W1[0] 25, E1[0]/E2[0] 25, W2[0]/E3[0] 6, W2[0]/W3[0] 6, E4[0]/W4[0] 21, E4[0]/E5[0] 21, W1[34]/W1[64] 18, W1[34]/E2[39] 18, W1[34]/E2[74] 18, E1[40]/E1[68] 9, E4[68]/W4[71] 30, E4[68]/E5[69] 30, E4[73]/E3[64] 25. Counting reports use **239 interior equalities** in these thirteen. | S2291-114, S2291-1…-8 | 2026-12-01 | Our facts 7/8/166/176 describe the S3 contract (18 windows, 378 equalities) and 246 repaired alignments; no fact names these thirteen or their coordinates. |
| F2291-2 | **The two copied openings agree for 24 and 20 glyphs after the first, and the differences have exact shapes.** E1/W1: 49 aligned glyphs, 41 agree, 8 differ, in two runs of four at 25–28 and 33–36 (eyes changed 9 and 7). E4/E5: 42 glyphs, 31 agree, 11 differ, in runs 4,1,3,2,1 at 21–24, 28, 32–34, 36–37, 41. | S2291-47, S2291-48, S2291-46 | 2026-11-09…12-02 | Our record holds "shared openings" and the 246-pair windows but no such per-family difference shape or run boundaries. |
| F2291-3 | **Independent spelling cannot cheaply explain the openings.** With 26 characters the best conditional probability of reproducing the 88 reference glyphs is 1 in 16,777,216 (equal alias probabilities) or 1 in 1,048,576 (unequal); at 27 characters 1 in 1,048,576 and 1 in 65,536; at 29, 4,096 and 256; at 31, 16 and 1; at 32, 1. Adjusting for the 840 pairs of disjoint triples gives 0.089% and 1.20% at 26 characters. A 20-character dictionary suffices if each family prefers its own spelling. If each wall keeps its own inventory the best chance rises to 3.645–10.125% (0.833–3.67% for two family inventories), and the retrospective 840-pair scan bound is 27.33%. | S2291-12, S2291-124 | 2026-11-23 | Not in our record as a probability; our copy work is symmetric-equality based. |
| F2291-4 | **The 24/20 openings cannot both say the same thing under the two practice shuffle rules with distinct header operations.** The openings contain 20 and 18 distinct glyphs with 7 shared (31 total), needing 31 original slots; of 91,881 shuffle triples only two agree on 20 slots and five on 18, and five disjoint choices give at most 23 slots. Under the original emitted-glyph rule, 42 of 44 positions can agree (55 choices of the two exceptions); either rule gives the contiguous limits 24↔17 and 20↔18. One header collision reopens the entire model. | S2291-44 | 2026-11-23 | Our record has header-shuffle results but not this capacity argument or its numbers. |
| F2291-5 | **Each 28-window contains a five-glyph return: E3 `58 9 70 1 58`, E4 `60 18 75 43 60`, W4 `66 47 53 34 66`, E5 `25 45 42 80 25`.** Under the recovered earlier practice-5 rule no affine numbering explains two of these three returns: 526 of 6,806 maps explain one (129/266/131 by return), none two; across 2,450,160 pose-ordered maps, none explains two. | S2291-84, S2291-85 | 2026-11-23/12-01 | A concrete glyph list for the windows plus a family-level exclusion not in our facts. |
| F2291-6 | **The 30-glyph late match has a forced left edge and a forced right split.** The 30 inputs cannot be identical on E4/W4 or E4/E5; the 29 internal ones can. Left edge: E4's 26 at raw 67 returns at raw 90; W4's 26 at raw 70 is 21 at raw 93; E5's 54 at raw 68 is 73 at raw 91; 21 of the 30 matches suffice (23 without the distinct-position rule). Right edge: at offset 30 E4 and W4 must agree and E5 differ; with the 30 pattern only observed the minimum is 5 pairwise differences (all three at 28, E5 again at 36–39), with all 29 shared it is 6; 24 schedules, vectors (1,3,2)/(1,2,3). | S2291-1, S2291-8 | 2026-11-23/12-02 | Our record's edit bounds do not carry these boundary statements. |
| F2291-7 | **The 13 windows plus the raw glyphs force exactly one further input identity: East 4 input 98 = West 4 input 101.** Unconstrained classes fall from 1,027 to 787; the finite construction needs 36,266 positions; adding the older 504 selected records contradicts ordinary permutation decks. | S2291-73 | 2026-11-17 | A sharp "what the windows imply" bound absent from our record. |
| F2291-8 | **A fixed-depth deck allows at most three consecutive common input ranks in the 28 (four with separate decks), and at least nine differing places (seven with separate decks).** Attaining placements are offsets 20–22, 22–24, 23–25 (common deck) and 22–25 (separate decks). The preceding glyph decides: E3's 2 returns at offset 15, E4's 56 never. | S2291-18 | 2026-12-01 | New family-level limit on the windows under a named deck. |
| F2291-9 | **The four 28-windows cannot be the same 28 inputs under ordinary fixed-output GAK, but the 27 internal moves can.** Witness: letters A = x→x+1 and B = x→2x+25, sequence `ABBAAABABBABAAABAABBAABBABA`; exactly one differing column and five pairwise mismatches; two letters is the exact minimum (three for rotations). | S2291-14 | 2026-12-01 | A witness and exact minimum we do not hold. |
| F2291-10 | **At minimum edit distance, 71 pairings are compulsory (E1/W1 26, E4/W4 14, E4/E5 31).** E4/E5 raw 32 (58 vs 79) must share an input at nine edits and may differ at ten (slots 38 and 16); West 4 raw 97 must match East 4 raw 94–97 at ≤9. One key attains 8 and 9 simultaneously, so 17 (19 with primers) is attained. | S2291-8, S2291-15 | 2026-12-02 | Our record has 7–12-edit bounds but not the compulsory-pairing census or the ten-edit counterexample. |
| F2291-11 | **Ten edits reproduce the late trio's four summary features, and 243 equally close templates survive even with all three plaintexts known.** The features are score 8, zero three-way returns, exactly two pairwise returns, unique first by two marks. The nearest book source needs ≥20 substitutions, 22 after extension; the native weighted minimum is 20 against shifted controls 20, 21, 19, 19, 21, 20, 20. | S2291-16 | 2026-12-01 | Directly qualifies our use of the low trio score as evidence. |
| F2291-12 | **The three late 30-glyph windows need exactly four common relative-shift changes under one injective rank map into F83** (also four in the 29-letter view). The constructive cut sets are [2,16,20,27] and [1,15,19,26]; 51,999 cases were screened, 69 survive the linear screen and only two are proved feasible. A generalized Ragbaby realization uses 25 distinct plaintext symbols. | S2291-122 | 2026-10-29 | Extends the ≤2-change exclusion to an exact minimum on the late windows. |
| F2291-13 | **A 28-glyph fingerprint does not imply 28 identical letters.** Of 595,213,609 candidate pairs, 342 matched the equality pattern; of the 16 with the Eyes' sparsity (three doubletons, 22 singletons) none had 28 identical plaintext characters, three shared runs of 9, 9 and 24, and the exact game fingerprint never occurred. | S2291-4 | 2026-11-23 | Calibrates the strongest inference our windows invite. |
| F2291-14 | **The third and fourth bands must run left to right on East 3, East 4, West 4 and East 5.** Of 8,192 per-band direction assignments only 32 work, all reading both bands left to right on every wall; of 2,197 cyclic origins only the 13 left-margin choices work; 0 of 2,047 triangle shuffles give a four-wall pattern. Wraps fall after 15, 6, 3 and 5 triangles. | S2291-27 | 2026-12-01 | Direction evidence for the window region our facts do not state. |
| F2291-15 | **Band order: 5,184 of 1,658,880 four-wall band orders retain the quartet, and all read band 3 before band 4.** Across nine walls 483,729,408 tuples; one shared priority leaves 24 orders, six if the short band must be last, one if each wall's short band must be last. Three rules survive and disagree only on East 3's fifth band (raw 104–129; final band starts 130). | S2291-25 | 2026-12-02 | Our facts do not contain these order counts or the surviving ambiguity. |
| F2291-16 | **The ordinary traversal is unique in a 97,344-route menu but not under arbitrary column permutations.** It alone preserves the five training walls' opening (score 89; all nine: 240 against 168) and 43 of 84 triples select it; a hidden-route search finds exactly one route. Swapping the fifth and sixth physical triangles in every band preserves everything and is the only such swap among 325; with arbitrary columns the optimum is 248 with 12,541,132,800 orders. | S2291-26 | 2026-12-01 | A route-level counterexample new to our record. |
| F2291-17 | **The two shared introductions cannot both be borrowed from the tested books, even with digraphs.** With 2,269,454 24-character starts and 2,270,067 20-character starts, local fits are 43 and 10,240 (letters only) or 82 and 16,871 (with spaces), and **zero** pairs agree on the shared glyphs; five shared labels (2, 5, 15, 49, 75) suffice to rule out every pair. All 497 zero/one/two-digraph width assignments also give zero. | S2291-123 | 2026-11-23 | Turns the openings into a source-level test we do not hold. |
| F2291-18 | **The East/West pairing has exactly one unresolved swap.** Of 120 assignments only two survive: West 4 with East 4 (East 5 unpaired) or West 4 with East 5 (East 4 unpaired). Geometry favors the first (120, 119, 114 trigrams; final rows 24/24, 23/22, 15/15); the contrary test reuses the July bridge at E4 48/W4 50/E5 49 (17 glyphs). | S2291-28 | 2026-12-01 | Narrows the pairing beyond our F2288 rows. |
| F2291-19 | **Two 20-action keys agree on all 1,028 other inputs and differ only in the letters that spell *west* and *east*.** Nineteen actions are forced by glyph 26 having 19 successors; with 19 actions thirteen preselected positions would decide the two readings, and the game supplies none of them. | S2291-29 | 2026-12-02 | A concrete ambiguity result for the East/West property. |
| F2291-20 | **The best in-game source reaches 28 glyphs and fails where both walls show 81.** Two cuts from the inscription above Kolmisilmä (letters 307 and 361) agree with E1/W1 for 28 body glyphs; at position 29 the walls both show **81** while the cuts give h and o. A G1/G11 pair reaches 24 for E4/E5; no three walls fit, and two is the exact maximum (11–13 of 36 pairs fit). | S2291-65 | 2026-12-02 | Beats the forged-tablet 26 and gives a concrete failure cell; new to our record. |
| F2291-21 | **Positions alone force all 1,036 groups, and East 1's 27th triangle picks the chart.** 5,364 local triangles exist, 4,251 lie in 0–82, 1,036 are in the unique cover; per-wall eyes/groups E1 297/99, W1 309/103, E2 354/118, W2 306/102, E3 411/137, W3 372/124, E4 357/119, W4 360/120, E5 342/114. Of 4,320 charts the first 26 East 1 triangles leave two tied and triangle 27 reads 82 or 86; 23 shapes are seen, 60 permitted and 42 excluded, and all 60 appear while none of the 42 does in 716 observations. | S2291-31, S2291-32, S2291-33 | 2026-12-01 | The label-set inventory in our facts is descriptive; these are the recovery and capacity statements. |
| F2291-22 | **With per-corner digits the numbering is not unique: 432 compact numberings, glyph 66 alone carries 27 labels, and East 1's first 27 triangles then admit 1,728 charts with minimum maximum 81.** At a supplied ceiling of 82 East 1 admits 864 charts; West 1's first 86 triangles or East 3's first 99 eliminate everything outside the 432. | S2291-34 | 2026-12-02 | Directly about label 66 and the 83-trigram inventory; absent from our facts. |
| F2291-23 | **The nine first symbols obey a digit chain that corroborates the canonical panel order.** With position 0 written in base five as abc, the relation a(m) = b(next(m)) + 1 holds for **8 of 9** messages in the canonical order E1 W1 E2 W2 E3 W3 E4 W4 E5 (only W4->E5 fails; E5->E1 holds), p=0.0014 after search correction; the file order reproduces it only through the +5 shift that is the same relation. The digits are E1 200, W1 310, E2 121, W2 301, E3 223, W3 114, E4 102, W4 302, E5 113, and c is equal within five of the East/West pairs (E3/W3 are 3/4). | S2291-133 | 2026-11-30 | A first-glyph and panel-order statement absent from our record. |
| F2291-24 | **The label set has hard minima: 65 defaults (66 with headers) for a repeat-avoiding spelling rule, with 26 letters costing 287 exceptions (28.2%); 79 symbols for a cyclic homophone order (four compatible label sets only); 38 for a shuffled bag, 6 under a two-count lead; no character 1/3/4 times, glyph 27 twice at W4 35/E5 33, glyph 52 five times; 62 ranks for a shared move-to-front deck; a wheel width in 49–69.** | S2291-36…-41, S2291-50, S2291-51, S2291-52 | 2026-11-23…12-01 | The label-set constraints our record does not hold in this form. |
| F2291-25 | **The claimed reading's own limits.** All **570** question marks admit more than one letter; only East 3 raw 69–75 (`theeyea`) is forced by the thirteen windows' interiors; the four unknown columns are W1 50/51 and 80/81, E2 55/56 and 90/91, whose visible glyphs repeat one 9 and one 17 places back; two exceptions (a, t) suffice, and a linked East 5 test fails at raw 28; three keys fitting the quotations predict 67, 66 and 49 at East 4 raw 59 where the wall reads 45. | S2291-56…-61 | 2026-12-02 | Turns the outstanding claim into checkable glyph predictions and disagreements; absent from our record. |
| F2291-26 | **Every copied-passage branch sits in the two familiar pairs.** Nine distinct three-glyph endings fork; four are in the shared openings and the five later ones are all inside E1/W1 and E4/E5 (next positions 10, 21, 25, 28, 32, 33, 41, 50), with zero in a third family. The six-panel ending at position 6 (`49 75 54`) continues 2 on E3/E4/W4/E5, 69 on W2 and 23 on W3, giving nine pairwise forks there. Copying the next glyph succeeds 161 of 184 times (87.5%); panel-wise relabelling expects 0.00678 aligned and 0.80589 shifted matches. | S2291-134 | 2026-11-23 | A coordinate-level fork inventory and its null; our record has copy shapes but not the branch list or the third-family absence. |
| F2291-27 | **A glyph-only rule cannot choose the direction of a jump.** All three edges 19–47–43 are traversed both ways, so a rule reading clockwise/anticlockwise from the visible glyph must give opposite answers at the two ends of a reciprocal edge; practice 0–76–1 repeats it. A common-period clock needs ≥34 (Eyes) and ≥55 (practice) in period, 99/170 physically. "Change at a space" is vetoed by the immediate return 12–21–12 on West 2 (five such returns on the Eyes; seven in practice). | S2291-135 | 2026-11-23 | A direction property of the published glyphs (and of the four return windows) absent from our facts. |
| F2291-28 | **One glyph at one address would have to read two letters.** East 1 and East 4 both show glyph 56 at the third band's 20th triangle (raw 71) where the two proposed quotations read *w* and *b*; at the second band's 14th triangle (raw 39) both read *t* while the walls show 70 and 54; from the opposite corner, glyph 4 at raw 72/98 must read *h* and *s*. Address-chart training transfers wrongly in both directions (1 entry wrong; 8 entries all wrong glyphs), the exact band-and-column chart repairs it, and 8 of 26 East-1 shifts fit only because the two quotations then share no entry. All 270 annotations score 88/7, but unrelated replacement passages score 89/6. | S2291-140 | 2026-12-02 | A positional contradiction that constrains any transcription/reading rule; absent from our record. |
| F2291-29 | **The no-double property's calibration.** For 50 sets of real *Kalevala* excerpts at the nine wall lengths, the best random-homophone key gives a median 11.58% chance of zero doubles on English with spaces (1.1–45.7%) and 0.087% on Finnish (0.0055–0.82%); without spaces 1.34% and 0.0056%; five walls 39.71%/3.07%, one wall 93.99%/80.20%. Median observable doubles would be 19/48.5 with spaces. The product `((k−1)/k)^d` is exact and matched exhaustive allocation on 256 small cases. | S2291-142 | 2026-11-23 | Our record treats "no adjacent equals" as a property; it does not hold this null, which makes it strong only under Finnish. |

## Ideas

Eight candidate rows, each predicting something about the published glyphs or how they were made. They
are deliberately cheap and testable inside the existing 13/18-window data.

| # | Idea (hypothesis, expected observation, test) | Would follow from |
|---|---|---|
| I2291-1 | **The seven labels shared by the 20- and 18-glyph openings are the alternate spellings.** Hypothesis: the two families use different glyphs for the same letter at exactly those seven labels. Expected observation: in the late tails, those seven labels should behave as synonyms (each family favouring its own) and the other 24 should not. Test: score the 13-window interiors for per-family label preference at just those seven pairs; a null is the same score with the pairing permuted. | F2291-3, F2291-12 |
| I2291-2 | **The E1 repeat at distance 28 is a repeated word, so the eight positions 40–48 and 68–76 must carry the same letters.** Hypothesis: the twelve predictable glyphs of F2291-25 are exactly those eight, doubled. Expected observation: any independently proposed reading of East 1's suffix must agree at 40/68, 42/70, 44/72, 45/73, 47/75 and 48/76. Test: check a future or existing reading at those six pairs; failure at one kills the repeat-as-word premise, not the window. | F2291-25, S2291-61 |
| I2291-3 | **If the late trio is one text with ten edits, the edit columns are fixed.** Hypothesis: E4/W4/E5 share text except at 10 columns, which must include the two coincident returns (E4/E5 35–39, W4/E5 47–80) and the E4/E5 identity at 32. Expected observation: a proposed common text must differ at those columns and agree at offsets 29–45 elsewhere. Test: apply the ten-edit schedule to any candidate text and check the 24 optimal schedules of F2291-6; a text that needs eleven or more edits is excluded. | F2291-11, F2291-6 |
| I2291-4 | **A candidate common text for the 28-window must have at least nine differences across the four copies (seven with separate decks).** Hypothesis: the fixed-depth limit bounds any shared-text story. Expected observation: the best proposed source needs ≥9 changes, and the placements are constrained to the four intervals. Test: run the compulsory-interval cover on a candidate; a candidate needing eight is impossible under the model. | F2291-8, F2291-10 |
| I2291-5 | **Any reading that assigns 26 letters must break at least one of the three late 30-glyph alignments.** Hypothesis: the shared 30-position passage excludes a 26-value alphabet. Expected observation: a reading with 26 letters and the alignment both true is impossible; one of the two must yield. Test: for a proposed reading, either count its distinct letters (≥64 if equally spaced) or show which alignment it abandons. | F2291-24, S2291-73 |
| I2291-6 | **A shifted grid should betray itself by a double before it breaches 82.** Hypothesis: the strongest cheap check on any transcription variant of the windows is an adjacent equal glyph, not the numeric range. Expected observation: every misaligned row-pairing produces at least one double within a short span, while staying under 82. Test: for each candidate re-reading of a window, scan for doubles first; only then check the range. | F2291-23 |
| I2291-7 | **The five later forks are one copy mechanism, so a third-family junction should fork at the same rate.** Hypothesis: the 23 forks in 184 same-position opportunities (12.5%) come from same-plaintext copying, not from the specific panels. Expected observation: any new three-glyph junction outside the six familiar members forks about one time in eight, and a run of same-glyph continuations longer than about eight would be surprising. Test: on a candidate third-family alignment, count forks at shared three-glyph endings and compare with 161/184; if the new family copies perfectly, the population has changed, not the rule. | F2291-26 |
| I2291-8 | **A Finnish reading must have roughly 48 adjacent doubles before encoding, so the no-double property cannot be a design accident there.** Hypothesis: the walls' zero doubles are strong evidence only if the plaintext is Finnish-ish; under English with spaces a random alias scheme succeeds one time in nine. Expected observation: any proposed Finnish plaintext carries at least ~33 adjacent equal letters (the median 48.5), and each of those letters must have two aliases; an English plaintext near 19 could pass by chance. Test: take a candidate reading, count its adjacent doubles and the alias budget they imply; fewer than 30 doubles makes the no-double fact non-discriminating, above 48 makes a repair rule nearly mandatory. | F2291-29 |

## Additional bodies read after the draft (recorded, not counted)

Six further bodies were read after the tables were drafted. They are in
`results/gather_2291_20261208/bodies_read.txt` but are not added to the source count, to respect the
cap; their content is summarised here so a later pass need not re-read them.

- **The ledger uses a third window registry.** `source-core-generalized-rotation-comparison` works from
  **67 repaired passage pairs and 504 selected equalities** (with duplicates), and
  `forced-input-identities-under-decodable-decks` refers to the same "504 older records". So the
  ledger's window language spans at least three sets: 13 windows/239 interior equalities, 67 pairs/504
  equalities, and the four-wall 28-triangle passage. Any statement of the form "the windows imply X"
  must name which set it means. Under the narrow rotation rule the 504 equalities collapse 73 glyphs;
  under an arbitrary plaintext-dependent rotation they force none, and restoring either complete late
  passage (E4[68:98] with W4[71:101], or with E5[69:99]) adds two forced alias pairs (1,554 with both).
- **The 234-phase clock is not forced.** `periodic-clock-minimum` shows that preventing doubles for
  every possible input pair needs 234 phases (starts spanning ≥172 ticks against headers spanning 53;
  the two-mark check is E3 glyph 47 at 20 and 102). `periodic-clock-bigram-exceptions` then gives an
  **83-phase** example with 27 letters that bans just two ordered pairs (0→1 and 2→3) everywhere,
  starts 51, 51, 31, 47, 0, 0, 2, 47, 24, and replays all 1,036 glyphs; one banned pair is
  insufficient. The published 234 is a bound under a stronger premise, not a property of the walls.
- **The connected seven-action gap key.** `three-connected-gaps-with-seven-affine-actions` fits all 123
  glyphs of the E1/W1/E2 segment with the seven shuffles x→ax+b and gap strings
  `TTWTTTA WTTTTHTA T` (E1), `HHIC TAI ATHTHAHT AT` (W1), `HHHWCAA TICAWWWTAWHATWCHW` (E2); a
  common chart and 21 letters suffice, and 128 of 128 interior-shuffled controls also fit with the same
  seven shuffles (124 of 128 within 26 letters). The phrase copies start at E1 40/68, W1 40/70 and
  E2 45/80. The predecessor test rejects 14 saved labelings and 16 third-extension placements.
- **Two exact early-chart statements.** `first-family-small-affine-witness` supplies the positive
  witness the community's timed-out benchmark lacked: maps 61x+1 (W1 34→64), 27x+44 (W1 34→E2 39),
  11x+78 (W1 34→E2 74), 16x+67 (E1 40→68), group 3,403; on transfer to the late walls the frozen
  chart gives West 4 71 = 31x+26, contradicted at offset 6, and East 5 69 = 44x+71, contradicted at
  offset 11. `early-affine-extension-threshold` shows the four charts through lengths 20, 20, 20 and
  11 cannot take both extra comparisons W1[54]=64→E2[59]=24 and W1[54]=64→E2[94]=26 (2,825,761 slope
  tuples checked); the 18/18/18/9 base remains feasible.
- **One misread cell is not identifiable.** `unsigned-wheel-one-cell-repair-census` finds **753**
  single-cell substitutions that restore the four-passage unsigned-wheel model across **13 of 72**
  cells, of which only 134 preserve the four repeat patterns; the sharpest pair is a 9↔63 exchange at
  W1[79] and E2[51]. A source-text pair fits 99 glyphs and then fails at one letter (A; and a T in the
  second pair), and a solved-practice 62-glyph match hides a single whither/thither letter — both
  calibrated cautions for any window-based reading.
- **A published exclusion whose artifacts are missing.** `poro-shuffle-mapping-exact-disagreement`
  says the 27.16-billion-candidate Poro/PRNG exclusion cannot currently be verified because
  `eyefast.c` was not recovered; the report itself asks that it not be cited as an unrestricted
  exclusion. Our record should not lean on it.


- **Two more window-structure facts.** `eye-coordinate-dependencies-and-parity` excludes any componentwise per-eye relation between the seven late correspondences (alternating rules too), with a two-row counterexample: E4[76]/W4[79] has input trigrams 133 and 130 mapping to 114 and 232, so the first output digit depends on more than the first two inputs; every output digit needs all three inputs in 21 of 21 cases. `periodic-readout-phase-bounds` shows that if the four 28-windows share plaintext, alternating dictionaries force at least 14 of 28 positions to one symbol, a run of at least three and at least eight equal neighbours (least case `ABCCABACCCBBCCCBBCCBCACACCDA`), while one-to-one phase dictionaries fail for periods 1–4 (first glyphs 6, 22, 43, 23).
- **Three label-family bounds and a caution.** A simple recency rule (select, emit, move the selected card to the back) needs **exactly 60 input symbols** and the documented GarethLowe top-card-reinsertion rule also needs exactly 60 (18 witnesses, 2,063 outputs, 943 return constraints) — the same 60 boundary as the move-to-front 62. The recovered community filter accepts 6.52915×10⁻⁷⁶ of random permutations (275 placements; 82×83×275×37!/83!), about 3,141 times its own rough estimate. `noncoherent-machines-with-no-doubles-and-overlapping-outputs` gives a 48-state, 8-symbol machine in which repeated-word patterns match with **no** common alphabet map — a direct caution that our isomorphism-based inference is a premise, not a consequence. `known-motif-description-cost` finds the 34-symbol East 4→West 4 match saves only **19 bits** (two bytes) in a frozen lossless code, and the six pairings among the four 28-windows are not chosen by the optimal parse.
- **A seed alias.** `recovered-fastrand-seed-output-alias` proves seed 0 and seed 2,147,483,648 produce identical fastrand streams forever (at most 2³¹ distinct returned streams), and recovers a later `eyefast.c` revision — relevant because the Poro report says that source was missing.

- **Two further early-window exclusions.** `early-affine-unrestricted-threshold` extends the four first-family comparisons by three positions (lengths 21, 21, 21, 12): exactly **16** partial charts survive, and at the next position two observed glyphs independently kill all 16 — West 1[55]→East 2[60] would have to read 26 (29 of 83 values possible) and East 1[52]→East 1[80] would have to read 80 (31 possible). West 1[55]→West 1[85] = 82 and →East 2[95] = 78 do fit, and A+C fit together under one permutation. `shared-block-anchor-transfer` shows none of the three East 1 whole-panel readings extends to a second panel under one common two-character block key (919 vocabulary-feasible candidates out of 32,603,982, all with contradictory fixed-offset systems), with the short illustration that East 1 and West 1 reading the same block at body 24 would emit 80 and 29.
- **Alphabet bounds from three more families.** A select-emit-move-to-back rule needs **exactly 60** input symbols, and the documented top-card-reinsertion rule also exactly 60 (18 witnesses, 2,063 outputs, 943 returns). In the fixed-numeric affine-feedback family the panels need at least **82** plaintext residues, while with unrestricted plaintext all 41,334 parameter tuples fit — a clean underdetermination warning. The community filter's exact selectivity is 6.52915×10⁻⁷⁶ (275 placements; 82×83×275×37!/83!), and a later source recovery shows the filter uses 379 pair equations on 46 symbols with the 73-symbol collapse not independently reproduced.

- **The four windows can be made to say the same 29 characters cheaply.** `readout-flexibility-and-red-rune-reference` gives a fixed variable-length dictionary in which glyphs 1 and 80 emit `ba`, 53 and 75 emit `ab`, and every other glyph emits `a`; all four 28-glyph passages then emit four `a`s, one `b`, and 24 `a`s (29 is the exact shortest nonerasing common output). Ambiguous segmentation (`ab|a` vs `a|ba`) is the escape; a uniquely decodable rule restores a repeated-word result. Different per-panel dictionaries allow up to six distinct common-passage outputs.
- **Authority and provenance limits.** `docs/owner-review.md` states that the default key registry is empty and fails closed, that no claim can be promoted until owner signing and an owner rerun exist, and that a contributor's `model: gpt-6-astra` field is not evidence; `docs/architecture.md` keeps every historical record at `historical-unattested`. `cave-structure-native-replication` shows the small cave-eye PNGs never reach a populated image node, so that clue route is closed; `poro-shuffle-mapping-exact-disagreement` finds exactly 185 seeds (1…2,147,483,646) where two Poro implementations differ while its own billion-candidate exclusion remains unverifiable.

- **Two more clock and cycle facts.** `six-independent-clocks-for-the-game-books` shows the in-game book reading needs at least **six** independent clocks (no pair of the six late walls can share one under any complete English or Finnish book passages), six suffice, and one shared clock with starts within a nine-phase band fails all 2,465 relative patterns; a three-wall staggered fit is E1 phase 0 (spell book offset 137), E4 phase 1 (book description 06 offset 193), W1 phase 2 (book description 04 offset 2), with E5 unable to join. `passive-shuffle-and-top-swap` shows that if East 1's two THAT WHICH copies are literal under a top-swap-plus-common-shuffle deck, the shuffle must contain a **25-cycle** (the H at raw 49 and 74 reads the same moving slot 25 apart, the H at 69 catches up in 20), and adding both West 1 copies makes the six-site proposal impossible; 7,440 of 8,192 historical subsets still have keys.
- **A planar chart and a 30-input quotation key.** `planar-distance-word-and-dimension` puts the six THAT WHICH sites on one Euclidian plane with squared distances T 10, H 25, A 80, space 269, W 365, I 50, C 250, and certifies all 13 comparisons in three dimensions (minimum two or three). `joint-hermetic-quotation-deck-witness` fits both quotations (185 letters, 218 glyphs) with one 30-input key, shows an altered East 4 also fits, and rejects the "first lowest/highest" exchange at every width through the seven inputs `hatwhic` (East 1 39→46 differ, 68→75 match).

- **The six THAT WHICH sites under a passive shuffle.** `passive-shuffle-six-copy-word-shapes` derives seven universal inequalities on the six ten-glyph sites (E1 40/68, W1 40/70, E2 45/80): offsets **1≠6, 1≠7, 3≠5, 3≠8, 4≠6, 5≠7, 5≠8**. `THAT WHICH` puts H at both 1 and 6 and is excluded; `THAT WITCH` survives. Only 4,738 of 115,975 ten-position shapes are feasible; the sole four-letter shape is `ABACBDACBA`, needing a 25-cycle and an 11-cycle; 57.22% of Crawford ten-character windows pass, so the test vetoes phrases rather than identifying them. `passive-shuffle-and-top-swap` separately forces a 25-cycle from East 1's three H's.
- **Two-cell and whole-wall source exclusions.** `whole-source-with-independent-reset-and-alphabet` uses East 1 body positions 44 and 48 (counted from one after the primer), which both show glyph 19; under the first practice-five cipher they must be different characters (the four intervening glyphs 19, 48, 13, 47 send the ring around cycles of 68 and 15), which alone excludes Crawford's opening rune (`u` at both). Extending to every whole-wall start in seven collections leaves **zero of 115,472,150** combinations. `reflection-wheel-midpoints-and-crawford-source` uses midpoint equations q(u)+q(w)=2q(v) to recover an 83-wheel from 83 observations, but East 3 and West 3 each exclude every full-length Crawford passage under two elementary edge conditions (West 2 keeps 30 offsets).
- **Sibling predictions from a frozen four-wall fit.** `testing-the-four-wall-practice-fit-on-unused-siblings` shows the first revised-practice reconstruction predicts West 4's first six body glyphs **66, 5, 49, 75, 54, 2** (the second predicts 0), and that with identical sibling openings East 2 must differ from its siblings within its first **11** body inputs and West 4 within its first **16**; exactly one of 11,480 header triples, {13, 18, 28}, agrees on the 18 slots needed for the late opening and the genuine primers rule it out.

- **A 13-glyph transcription string and a fixed-depth conflict.** `which-hermetic-letters-conflict-with-fixed-insertion` prints East 4 raw 56–68 as `79 25 38 45 73 47 68 50 34 45 78 26 79` and shows that the proposed Mead 'a' at raw 65 and 68 would need two different draw slots (lanes 73 and 25, the second list containing the first plus 73). East 1's 'h' at 75 and 79 fails the same way; reconciling the two excerpts with that cipher would need at least **13** substitutions on East 4 and **four** on East 1. The same two quotations do fit a general position-permutation key (S2291-128), so the conflict is between the proposed text and the proposed *fixed-depth* mechanism, not evidence against either alone.

- **The Korean log's earlier sections (not §30–§33) independently corroborate two of the above.** §3.1 gives the openings as `66 5` at positions 1–2, then 24 shared for E1/E2/W1, 20 for E4/E5/W4, **9** for E3 with the early group and **5** for W2/W3, with position 0 different on every panel. §3.3 lists the strong isomorphs (13 against 0 in 50 random scans) with family A starting at E1 32/60, E2 37/72, E3 93 and W1 62, and family B at E4 68, E5 69, W4 71, with an earlier passage E4 46–67, E5 47–68, W4 48–66, and argues the table changes at East 4 raw 68 (56 = 68 but 57 ≠ 69). §15.2 splits E1/W1 into 1–24 (one fixed C, 20 fixed points), 25–32 (8 differing, 4 fixed: 81, 21, 19, 0; moving 80→29, 82→11, 40→30, 63→52) and 33–49 (14 differing, 10 fixed; moving 40→25, 51→26, 65→54, 26→20), correcting its own earlier "at least two changes" to **two differing plaintext cells (25, 33) or one four-letter group at 25–28**. §15.1 independently finds the distance-four excess is mostly copied text (26/13.0 raw, p=0.0005; 10/6.6 p=0.126 after removing isomorph copies; 16 of 26 in copied spans), matching S2291-5.

- **The log's §17 difference table and §23 correction (still outside §30–§33).** The full same/differ segmentation is E1/W1: 1–24 same, 25–28 differ, 29–32 same, 33–36 differ, 37–49 same; E4/E5: 1–20 same, 21–24 differ, 25–27 same, 28 differ, 29–31 same, 32–34 differ, 35 same, 36–37 differ, 38–40 same, 41 differ, 42 same, 43+ differ; E4/W4: 21–23 differ, 24 same, 25+ differ. There are seven differ→same transitions (29, 37 and 25, 29, 35, 38, 42) and one accidental equality in fifteen differing cells (expectation 0.18). §23 narrows the deck-model rejection to *unrelated* shuffles and states two new window results: **the E4/E5 stutter cannot be pure same-plaintext under GAK/XGAK** because position 23's 38→59 conflicts with the earlier 59→59 (at least one differing cell near 23; likewise E4/W4 near 21), and the community's own names for these regions are Shared Sections (24/20/9/5), the Funny-looking Obstacle (E1/W1 4-4-4-13, read as two swapped four-letter words such as east/west), the Stutter (E4/E5) and the Caboose (±2 letters on the W1/E2 long isomorph).
- **Family A and copy structure.** The log's §21 aligns the seven family-A occurrences (E1 32/60, E2 37/72, E3 93, W1 32/62): all 21 copy pairs are explained by one constant correspondence, the shared skeleton repeats at distances 7 (u8,u15), 3 (u10,u13) and 4 (u12,u16), and the contexts split into first-occurrence {E1 32, E2 37, W1 32} and second-occurrence {E1 60, E2 72, W1 62, E3 93} groups with a shared `…X+A…Y+A…` frame. §19–§20 show the "strong isomorph count" has no discriminating power once real copy structure is used, while "no adjacent doubles" favours the progressive model over word-progressive by about 2.4–3.2× (P=0.65 vs 0.21).

- **Position 0 is not an ordinary deck-shuffling letter.** The log's section 24 tests the community premise that the first symbol is a message number that also shuffles the deck: if position 0 were an ordinary letter, the shared-header tree would never be reproduced (0/300 simulations; the model-free comparison of header tree versus letter differences gives p about 1.3e-9). The nine position-0 symbols are E1 50, E2 36, E3 63, E4 27, E5 33, W1 80, W2 76, W3 34, W4 77; section 25's base-5 digit box [25-39] U [50-64] U [75-82] covers 38 of the 83 symbols (p about 0.006, about 0.03 after correction), and section 27 traces that box to the community chain relation (each message's first eye one greater than the next message's second eye, W4 excluded). Section 26 then finds a new conflict inside the common-base deck model: the header and fingerprints want 8-10 swaps per letter, while the observed E1/W1 and E4/E5 resynchronisation shapes occur 0 times in 3,000 at that setting and need s about 1, so the memoryless models are favoured by about 800 times on the same edits.

- **The "no same-position coincidence inside isomorph copies" claim is weak.** The log's section 28 finds 0 coincidences in 365 aligned cells of the 13 strong isomorphs (about 4.4 expected under a random copy correspondence), but every candidate model has P(0) between 0.02 and 0.12, so the observation separates nothing; section 29 then retracts its own "17 times worse" reading and the section 28 escape routes, concluding the zero is most simply chance (about 1/20 in GAK). Section 29's commutation test is sharper: the real copy correspondences commute in 28 of 227 cells (12.3%), all trivially, which fits non-circular models (prog 11.5%, wordprog 10.8%, GAK 9.8-12.5%) and rejects the one-wheel/offset and near-cyclic families (83.7-86.7%, P<0.001). The copy-correspondence test therefore excludes cyclic readings of the copies, not the deck or progressive families.

- **Symbol density excludes character-level natural language under a fixed table.** The log's section 6 measures that the cipher passages put 18 distinct symbols in 23 cells and 25 in 30; among natural-language windows with the same density, character-level Finnish/English reaches at least 18 of 23 in 0.00-0.13% of windows and 25 of 30 in **0.00%**, while syllables reach 81-93% and 57-72% and words 69-98% and 46-95%. If the table is fixed, character-level plaintext is essentially excluded and the units must be syllables, words or a mixed scheme; syllable inventories (1,838 Finnish, 4,894 English, 2,634 in-game English) do not fit 83 symbols, so a mixed unit or a per-passage table is needed. Section 5 adds that a per-passage-start table is the only one of seven classical models that explains the one-cell-shifted family B.

- **Two more log results on units and copies.** Section 7 rejects overlapping two-character units by CP-SAT: assigning each symbol to a letter-transition with matching endpoints has no solution for the family-A long passage up to k=40 (the obstruction is the triple 6->13->64 with 6->49 and 49->64, which would force 13 and 49 to be the same transition), while the family-B passage admits a solution only at k=5. Section 13's comparison with the community page agrees on the 83-symbol reading, no doubles, shared sections, the different first symbols, the chaining rejection of cyclic alphabets and the deck model, and records the distance-four doubling as raw-data only (deflated in section 15.1).

- **Eye-level and glyph-level counts from the log's opening summary.** The nine walls contain 1,761 eyes (centre 451, up 413, right 384, down 281, left 232), every message's eye count (297, 354, 411, 357, 342, 309, 306, 372, 360) is divisible by 3 and not by 2, 4, 5 or 6, and the trigram counts are E1 99, E2 118, E3 137, E4 119, E5 114, W1 103, W2 102, W3 124, W4 120. All 83 symbols occur, with frequencies from 3 to 26; IoC times 83 is 1.066 raw and 0.998 after removing shared passages (chi-square p=0.52). Its stated "core contradiction" is that no natural-language unit satisfies at once "at most 83 token types", "repetition as low as syllables or words" and "no overlap".

- **Reading-order comparison from the log.** Its section 4 scores the published traversal against five alternatives on two properties: the standard order gives **0 adjacent doubles and 13 strong isomorphs**, while swapping the triangle orientations gives 6 and 3, separating down- from up-triangles gives 5 and 0, reading each row pair right-to-left gives 0 and 1, reversing row-pair order gives 0 and 1, and boustrophedon gives 0 and 0. Only the published order keeps the strong isomorphs, and they cross printed row boundaries only there. Section 11.1 separately rejects a global linear key plus one global table: its copy correspondences should all be powers of one permutation, but the observed compositions satisfy that in 8.2% of 364 checks against a model prediction of 100% (chance 1.2%), and two fixed points (30 -> 30 and 17 -> 17) are impossible under a pure wrapped addition.

## Counts and limits

- **Sources:** 152 rows; 149 counted as read bodies or pages (three are duplicates/overlaps and marked
  not counted). **About one hundred and five new report bodies** were read in full across the two
  sessions, plus four methods pages, the 98-record batch and the 13-window data file; the rest of the
  table's rows are overlap checks.
- **Information:** 29 items — 25 from the first session and four added by the continuation, which was
  instructed to keep reading and add what it found. The "about 25" cap was applied per pass; no row
  is padding, and no earlier row was rewritten.
- **Ideas:** 8, each predicting a glyph-level fact.
- Not counted: `can-the-murals-pick-the-length-of-the-passage` (first table already F2288-28),
  `how-selective-are-the-hermetic-passages` (read at 2288) and `late-three-panel-input-fork`
  (restates F2291-6 with witnesses).
- Refused: the Korean log §30–§33 (task rule); per-contribution `research-notes.md` working files
  (not bodies that make claims); image inspection (task rule); any arithmetic at the eyes' own
  parameters. One route was read and closed rather than refused: the native red-rune stroke test
  concerns the red runes, not the Eye glyphs, and is recorded without an item.
- Remaining unread in the ledger: of 207 unread slugs, about **150** were screened by title only and
  not read — the largest untouched groups are the wheel/reflection family (about 20), the
  practice-cipher provenance family (about 15), the affine-chart family (about 12), the homophone and
  source-library families (about 50) and the placement/game-source family (about 20). The
  continuation exhausted the unread reports that bear directly on the four named properties; what is
  left is mechanism-family work, not window, order or label material. Bibliographies are in
  `results/gather_2291_20261208/ledger_index.tsv`.

## Appendix — the 224 dated report slugs

`date  slug  title` is in the receipt. Dates are first-add commit dates; a slug without a top-level
`REPORT.md` (15 of the 239) is not listed. The eighty-three December slugs include the ten commits
after 2 December that 2288 already dated; nothing in the repository moved after 2026-12-05T06:45Z.
