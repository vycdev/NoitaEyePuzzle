# W731 — Use a shared clock digit to select the previous letter’s row (Codex worker, GPT-6, 2026-12-14 12:34:58–13:51:28 UTC)

## Result
None of the 768 literal settings decoded a complete panel. The longest legal prefix was five characters.
Even with an arbitrary digit shared across panels at each clock, every setting fails from reset and again in a later block with freely chosen entering letters.
The contradictions do not rely on treating identical glyph runs as repeated plaintext. They persist with two simultaneous shifts on the original columns.
All 98,400 wider tables with one shift movable among three locations fail both at the first triple’s split and in later passages.
This rules out these uses of the generated rows. The Eye Messages remain unsolved.

## Test as fixed before running

Initial protocol on 2026-12-14 after 12:36:20 UTC, before loading the Eye packet or trying the model. W720 A tested fixed rows, B allowed one fixed renaming, C1 compared deletion indices at five rejoins, D studied periods on sample prose. W721 tested linear feedback. W688 supplies the three stops. Targeted searches of notes/IDEAS.md and data/research-map.json for previous-letter rows, shared clock/digit, stable deletion, Park–Miller, 234899046 and W720/731 found related history (IM7-N02 previous-letter nomenclator columns, game-seeded XGAK transition rows, previous-rank tail rotation and Prouhet memory), no identical shared shift of these rows. Here every position gets its own common digit, even nonperiodic, with no prose or copy premise in the main decision.

* Inputs per batch 42. Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order independently against digits of data/derived/trigrams.csv. Check the known c0 deal, c1,c2 = 66,5, common lengths 24 and 20 from c1 in the first and last triples. Already exposed, no fresh statistical prediction. From S=234899046 advance s ← 16807s mod p, p=2147483647, R(n)=floor(((n−1)s+floor(p/2))/p). Identity deck, swap i with R(i+1) for i descending from 82. Cross-check results/work/W671/deck.json including all draws. Use (B,stream) = D9 after nine at 1465118639, D after 82 at 278659395, D after extra R(1) at 1914101305. Count the deal once. From c1 or c3, reset each panel, retain earlier fields verbatim. At payload clock t=c−frame take y = index in B with preceding glyph deleted (SD), initially delete B[0] or 5 respectively. Check W721 physical lists against inverse positions.
* Use W720 w720lib.py for A+1 fresh identity(82) shuffles from each continuation, descending i=81..1 with R(i+1) each, orient all as written or all inverted. A=27 EN or 30 FI, x keyed per W709's eight keywords, unique in-alphabet uppercase keyword letters then unused A–Z (also ÅÄÖ in FI) then space. C(x)=x or floor(82x/A). Row mode y=Q[(previous x+k[t]) mod A][C(x)], sentinel row A unchanged at t=0. Output mode y=(Q[previous x][C(x)]+k[t]) mod 82, sentinel A also shifted. Literal digits are R(A) or R(82) immediately after all rows, consume even ignored k[0]. Invert all 3×2×2×2×2×2×8=768 settings on all panels. Stop at first illegal letter. Independently try every letter forward, re-encode every legal prefix including the frame, read every complete panel. Require sustained English or Finnish under one setting across all nine and independent exact reconstruction of every wire for a solution. Stop widening on credible readable text. No significance claim for short prefixes.
* Decision only, 96 cells (the eight names alias for arbitrary ranks). Before reset propagation, screen **every sliding eight-clock block** starting at t≥24 through longest length minus eight. Drop ended panels, even inside blocks. Begin with all A possible separate predecessors per active panel. For a fixed digit path use the image of each panel's set under the partial inverse of the emission rule. A path survives iff all required images are nonempty. Use exact support masks to intersect digits before expanding, stop a feasible block on first witness. An empty layer proves impossibility even with free entry. From reset separately propagate attainable tuples of ranks with a common digit, merge duplicates and forget finished panels. Record first dead clock and counts. Count a transition as one jointly supported state/digit extension examined after exact bitset filtering (including duplicates before merge), limit 5,000,000 per traversal per cell, per start for separate blocks. Never infer emptiness from a cap. Replay emptiness independently by explicit forward letter trials or backward preimages. Each verified empty block or reset suffices to reject a cell. Report any incomplete traversal separately. Survival is inconclusive, no digit selection or text extraction on this arm.
* Optional variant adds equal **current** plaintext within E1/W1 raw c[29,33),[37,50) and E4/E5 c[25,28),[29,32),[38,41), checked against the wires. No equality just before a run. In a block constrain only included positions. Preserve any pair correlations or verify them directly on a fixed path. Unconditional emptiness implies conditional emptiness. Report additional failures separately.
* Controls before decision. Exhaust a tiny analogue over permutations, digit paths, entering states and short observations, compare to direct enumeration, including equality, panel endings and cross-panel conflict. Use Python Random(731) per batch 42. Use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, runs outside language letters to one space, strip. Check both languages and both laws on literal and nonperiodic supplied streams including four-letter forks with simultaneous rejoins, independent round trips, and conflicts where isolated panels pass but no common digit works. Check cap handling. Failed checks or unverified rejections stay UNKNOWN. No fitted Eye key, no gate, no statistical ranking. NOTHING if all settings are contradicted, UNCLEAR for unresolved cells without another certificate.

### Follow-up 1 — Localize contradictions and the copy assumption

Fixed after the main run. All 96 cells fail from reset and the t=24 block. Four eight-clock blocks pass without equality and fail with it, all raw [38,46). For every verified unconditionally empty block with earliest failing clock t, use its failing prefix as an interval. A change to one raw glyph at c affects only ranks c and c+1, so include the raw predecessor when packing intervals disjointly. Also pack rank intervals without that extra predecessor, and report a late-only bound using c≥50. Maximize the number of disjoint intervals by earliest finish, verify by independent dynamic programming and a matching hitting set, and check which clocks all cells reject in common. This bounds fixed-frame substitutions only, with unchanged parameters. Count a hit even if the change may not help. No error fitting. Test synthetic overlapping and touching intervals against exhaustive hitting sets.

On the four conditional-only windows enumerate every length-eight digit path surviving the ordinary free-entry test and check which disjoint pair requirements each path can meet, keeping only counts. For each pair test all single equality locations and equality on its whole clipped run. Check by matching trajectory signatures vs simultaneous pair reachability. Compare with separate single-panel feasibility. Count whether one pair alone suffices to reject, both are jointly needed or neither, and the earliest indispensable position if applicable. Retain the five-million supported transition cap, do not report any digit or letter choice.

### Follow-up 2 — Two independent shared digits at once

Fixed after Follow-up 1. Test the stronger union y=(Q[(previous x+r[t]) mod A][C(x)]+s[t]) mod 82 with both offsets arbitrary and independent at every clock. It includes a switch of mechanism at any time, as well as either mechanism alone. Keep B/continuation, orientation, alphabet size and C fixed, giving 24 distinct tables after merging frames. Drop the opening through raw c20 except for equal previous letters within each of the first and last triples, forced by their identical SD index prefixes, common reset and row injectivity. Before c21 the other three panels may enter independently. At c21..24 the first triple still has identical observations and identical rank. At c25 split it from a single common predecessor. Examine raw [21,70), no copy constraint. Empty by c69 rejects both frames for this stronger law, even with arbitrary earlier common injective rows that preserve those prefix identities. Survival is inconclusive.

For one fixed digit history the middle panels can retain separate sets. Shift all incoming ranks to make one last-triple anchor zero, absorbing its value into the arbitrary row shift. This chooses no actual key. Initially those three are all zero in this gauge. Propagate them as singletons and the other groups as sets. Intersect joint digit support before branching. Split the first triple by predecessor at the fork to preserve correlations. Merge identical states where useful. Cap at 5,000,000 supported extensions per cell per traversal including split branches. Check by independent forward enumeration with a different digit representation. Validate on exhaustive small cases and both books, with genuinely simultaneous nonzero shifts. Report caps as UNKNOWN for this extension, independent of the primary decision.

**Follow-up 2 control handling, before the simultaneous-shift Eye traversal.** Breadth-first expansion on the four independent nine-panel plants admitted EN52 and FI28 through all 49 clocks but capped on EN0 and FI72. These two traversals remain UNKNOWN. Add a depth-first positive test on the same four plants stopping at first feasible path, plus deterministic checks of every planted transition against both digit representations at its true incoming tuple, within separate identical caps. Retain the original breadth-first decision and five-million cap on each real table.

### Follow-up 3 — Propagate across the fork as a relation

The simultaneous-shift breadth-first run closed all 12 EN tables but hit the cap on all 12 FI tables near the first-triple split. Fix a distinct exact traversal on the same input and model with the same cap. Precompose the c24 and c25 inverse relations. For the first triple a single c24 letter must explain all three c25 cells, and the same two pairs of shifts must work on every panel. Intersect these two-clock supports before branching. Charge one transition per supported first pair and one per surviving second pair and first-triple split, before merging. Compare an E4-relative and a separately generated E5-relative implementation, including completed EN layers as a check. Retain the original capped results. Verify the composition vs brute force on the tiny fork and the supplied bilingual controls. A second version, if necessary, may filter by the c26 supports as well, charging each nonempty prefix of the supported three-clock paths. Only verified exhaustion counts.

### Follow-up 4 — All affine column embeddings and a movable shared digit

The two-shift relation now has contradictions for all 24 tables. Its remaining column assumption is strong. For each of the 3 continuations, 2 orientations, 2 alphabets and both base rules Bx=x or floor(82x/A), test every fixed C(x)=(a Bx+b) mod 82, a,b in 0..81, keeping every injection on the A actual letters, including nonunits when legal. Deduplicate identical ordered column vectors within an alphabet. Use the same SD traces and Q. Independently at each clock allow a common digit applied at **one** of three places, also allowing the place to change at every clock. Either shift the previous rank mod A, shift the input column mod 82 before Q, or shift the SD index mod 82 after Q. Include zero once. This adds a third mechanism and allows nonstandard steps and offsets. It does not combine the three shifts at one clock.

Use free entry for raw [50,58), past all five rejoins, then disjoint starts 58,66,74,82,90 only if still needed. All nine panels cover them. The two frames here alias. Test by forward images and independent backward preimages, composing the latter from explicit forward emissions. Stop a cell at the first independently verified empty block. Cap at 5,000,000 supported transitions per direction per cell per block, even on plants. A surviving or capped block provides no exclusion. Record per-cell outcomes and menu totals, no inference from survivor counts. Check deduplication independently, exhaust tiny mixed-law tables vs direct text and digit trials and plant nonunit and unit bilingual examples with all three mechanisms. Use two single-thread workers. Bound this follow-up to 60 elapsed minutes, stopping new cells after 55 minutes, unvisited cells UNKNOWN. No statistical claim, plaintext search or inference of a digit path.

### Follow-up 5 — Check the affine menu at the first-triple split

Fixed during the late-window calculation, before trying mixed affine shifts on the opening. The time limit on Follow-up 4 may leave a gap in its late free-entry coverage. Independently of that outcome test **all** 98,400 distinct mixed affine tables at raw [25,37), immediately after the first triple separates and before the 13-glyph rejoin. Same three choices per clock as Follow-up 4. E1/W1/E2 must enter c25 with a single common previous letter, forced by their identical SD index prefix from either reset. Allow the other six ranks to be arbitrary and separate. Split the triple explicitly over its common incoming rank, with no later copy premise. Do not mix column vectors within a path. Reject a table for the reset law if and only if this relaxation empties with independent replay. This question differs from free entry in late passages. It cannot certify any missing late windows.

Use inverse columns and forward domain images, independently replay by explicit letter trials and separate triple propagation. Cap each traversal at five million supported extensions including incoming-rank branches, count failures by first raw clock, report surviving or unvisited cells as UNKNOWN. Exhaust a tiny split against a brute oracle and verify EN/FI plants with a true common predecessor. Start the scan only after both Follow-up 4 workers exit. Limit the scan to 12 minutes, two workers at most.

## What was run

Scripts under `scripts/work/W731/`. Python 3.12.15 with NumPy 2.5.4 from the existing ~/eyeloop/venv (system python3 lacks NumPy), Apple clang++ 21.0.0, single-threaded, two jobs at most. Only W731 files written, including local compiler temporary files. Reproduction from the repository root, picking the existing interpreter by PATH. Temporary inputs are rebuilt from the stated repository files. No downloads.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
w=scripts/work/W731
g=generated/work_W731
mkdir -p "$g" results/work/W731
export TMPDIR="$PWD/$g" CLANG_MODULE_CACHE_PATH="$PWD/$g/clang-cache"
for app in search dual positive join affine
do
    clang++ -O3 -std=c++17 -Wall -Wextra "$w/$app.cpp" -o "$g/$app"
done
python "$w/inputs.py" controls
"$g/search" tiny
"$g/search" conflict < "$g/conflict.in" > "$g/conflict.txt"
"$g/search" plant < "$g/plant.in" > "$g/plant.txt"
python "$w/inputs.py" eyes
"$g/search" blocks < "$g/eye.in" > "$g/blocks.txt"
"$g/search" reset < "$g/eye.in" > "$g/reset.txt"
python "$w/local.py"
python "$w/dual_inputs.py" plant
"$g/dual" tiny
"$g/dual" inspect < "$g/dual_plant.in"
"$g/positive" "$g/dual_states.in" < "$g/dual_plant.in"
python "$w/dual_inputs.py" eyes
"$g/dual" eyes < "$g/dual_eyes.in" > "$g/dual.txt"
"$g/join" tiny
"$g/join" plant < "$g/dual_plant.in" > "$g/join_plant.txt"
for j in 0 1
do
    "$g/join" eyes "$j" < "$g/dual_eyes.in" > "$g/join$j.txt" &
done
wait
python "$w/receipts.py" dual
python "$w/affine_inputs.py" plant
"$g/affine" tiny
"$g/affine" plant "$g" < "$g/affine_plant.in" > "$g/affine_plant.txt"
python "$w/affine_inputs.py" eyes
```

The Python driver uses W720's rows, keyed alphabets and inverse SD indices. An independent swap-pop deal checks all 82 draws, all slots, row permutations and the jump of 81(A+1) steps. W721 reconstructs from the CSV base-five digits and checks physical deletion lists, then encodes each trace. In literal inversion, forward letter trials use those independent rows and physical lists. All returned ranks are converted through each of the eight keyed alphabets and back. The free-digit traversals receive integer observations and restricted row tables, no language scores.

The primary block test works because, conditional on a common digit history, arbitrary entering ranks are independent. If the set for a panel is S, its new set consists of the x such that some p in S emits the observed index under that digit. By induction the product is exact. A rank may have several predecessors. The reverse verifier enumerates all forward letters, unions **all** preimages and starts with all terminal ranks. It excludes the sentinel from block preimages and checks every shortest rejected prefix. At free entry every first row shift gives the same product. Only one representative is needed there. Optional tests keep full pair correlations on surviving paths and compare against matching entire equality signatures. The two constrained pairs are disjoint. The reset solver uses packed tuples and sorted deduplication, cross-checked against explicit digit trials and a base-A hash set. The layer widths must agree, including zeros.

Control draw order in `inputs.py` is Random(731), continuation, orientation, alphabet, columns, frame then mode in the order of CELLS. Within each, W709 keyword order, nine book offsets, two four-letter changes using nonzero offsets in each affected position, then a free random digit tape on the first keyword, redrawn if it has *any* proper period. Finally independent two-clock tapes and letters per panel until no common pair works. Control lengths 96/101/107/112/136/119/124/111/121. Each extension restarts Random(731). Follow-up 1 draws interval starts then ends. Follow-ups 2–3 draw nine offsets, row tape then output tape. Follow-up 4 draws column offset, shuffles the list of locations, draws nonzero digits, then nine offsets. Follow-up 5 shuffles three 12-place groups and copies 24 initial letters from the first draw to its two partners. The tiny suites use enumeration.

**Follow-up 4 implementation note.** With both directions, the first Finnish tables take about 0.14 seconds per cell compared with about 0.02 in English. Optimize only evaluation order, preserving the original traversal and time limits. Require identical statuses, depths and edge counts on a replay sample in both directions plus the same tiny and planted checks before using any faster code. Keep completed rows, log any partial file boundary and replay the interrupted cells. Unfinished scope at the fixed time stays UNKNOWN.

For the larger menu the equivalent clean command sequence, following the preceding commands, is

```sh
clang++ -O3 -std=c++17 -Wall -Wextra -DFAST "$w/affine.cpp" -o "$g/final"
"$g/final" tiny
"$g/final" plant "$g" < "$g/affine_plant.in" > "$g/check_plant.txt"
diff "$g/check_plant.txt" "$g/affine_plant.txt"
for j in 0 1
do
    "$g/final" eyes "$g" "$j" 3300 < "$g/affine_eyes.in" > "$g/affine$j.txt" &
done
wait
clang++ -O3 -std=c++17 -Wall -Wextra -DFAST "$w/fork.cpp" -o "$g/fork"
python "$w/fork_inputs.py" plant
"$g/fork" tiny
"$g/fork" plant "$g" < "$g/fork_plant.in" > "$g/fork_plant.txt"
python "$w/fork_inputs.py" eyes
for j in 0 1
do
    "$g/fork" eyes "$g" "$j" < "$g/fork_eyes.in" > "$g/fork$j.txt" &
done
wait
python "$w/summary.py" fork
python "$w/summary.py" primary
python "$w/summary.py" affine
python "$w/receipts.py" manifest
```

Actual continuation points in the sorted column vectors of table 8 were 1916/1931 (even/odd shards), then 3636/3663. I interrupted only my own launches to speed up mask evaluation and restarted incomplete cells from scratch. The scalar program and each adopted optimization agreed on 50 EN and 50 FI cells including all per-block counts, and on the 24 plants. The optimization in `fast.inc` preorders panels by domain size for two expensive layers, intersects masks in groups and pads short lists with a zero-image entry. It preserves the digit order. The initial two-panel mixed-law tiny control had no negatives, so I expanded it to four panels before the mixed-law Eye trial.

## Results

**Source and controls.** All 1,036 raw glyphs agree. Removing only c0 gives 1,027 events and removing c0–2 gives 1,009. Deal tail 50 80 36 76 63 34 27 77 33, both shared fields and both prefix lengths check. All three stream states agree. In development the tiny oracle caught a reversed unpacking order in the independent base-A replay. I fixed that before the Eye run. A synthetic free tape repeated its endpoint, so I required rejection sampling for nonperiodicity before testing the controls.

* For A=2, three SD indices, all 6³ tables, both mechanisms, lengths (2,1) and (2,2), all observations, all subsets of aligned equalities, reset and free entry, the oracle and traversals agree on 326,592 decisions (153,864 feasible). Zero-budget controls triggered the cap as expected.
* Literal controls pass 6,912 panels / 788,736 events. Nonperiodic controls pass 864 panels / 98,592 events. The 96 free packets pass both exact reset implementations and all 480 sampled blocks in both directions. Each packet has two pairs equal before t=27, differing at every letter t=27..30 and rejoining simultaneously at t=31 through 44. Physical glyph equality need not start immediately. Both wire pairs rejoin at 32 in 41 packets and at 33 in 6. All 96 joint digit conflicts reject even though each panel has its own verified digits. They fail at t=0 in 47 and t=1 in 49.
* Control generation took 9.32 s, final tiny/conflict/plant checks 0.07/0.08/1.90 s, input and literal trials 0.32 s, all primary block traversals 23.36 s, reset 0.40 s. All frame and legal-prefix forward replays pass.

**Literal trials.** All eight keyword orders are distinct in each language. Of 6,912 panel trials the counts reaching exactly 0,1,2,3,4,5 legal letters were 4,944 / 1,248 / 480 / 192 / 8 / 40. No complete panels. The maximum occurs only at D9, written, identity columns, c3, output shift. I read all distinct five-character prefixes. In keyword order they were EN `JBDVM IBDVL HACVO JECVO FASVL GUBSK EMJVH GMUSK` and FI `MSYDY LTYDY OSYCY OTYCY LTYSY KQYBY HQYJY JPXDX`. No sustained text. The 768 settings share 96 numerical traces of legality, as the same keyed rank is used on both axes.

**Arbitrary shared digit.** Every row in this table covers 24 cells and 2,496 blocks. Failure t is zero-based, inclusive, in the payload. Peak is the largest merged reset layer.

| Alphabet and shift | First reset failure t, range | Peak | Failure t in free block starting 24 | Empty blocks | Pass before copy condition |
|---|---:|---:|---:|---:|---:|
| EN27 row | 0–8 | 26 | 26–27 | 2,116 | 380 |
| FI30 row | 0–9 | 59 | 27–29 | 2,066 | 430 |
| EN27 output | 10–17 | 729 | 28–30 | 1,816 | 680 |
| FI30 output | 17–21 | 4,105 | 29–31 | 1,694 | 802 |

The unchanged sentinel alone kills 41/48 row cells. The output shift avoids that issue but every reset layer sequence also dies. The free block at t=24 rejects **all 96** without knowing any entering letters or any equalities. There are 7,692 empty blocks in 9,984 checks. Aligning the two frames by raw clock removes duplicate trials and leaves 3,894 empty out of 5,040. Every common raw start c27..95 except c38 rejects every cell. These are overlapping deterministic certificates, not independent samples. Reset traversals used 605,145 supported edges each. Block totals were 81,340,306 forward and 104,142,470 reverse, plus 236,470 and 216,832 in explicit copy checks. The largest single reset and block counts were 29,853 and 220,518. No primary caps or discrepancies.

**Follow-up 1.** Interval packing passed 500 small hitting-set checks. In row mode each cell has at least 17 disjoint rank contradictions and 14 disjoint predecessor-expanded contradictions. In output mode those minima are 10 and 9. Thus even a repair by raw substitutions anywhere in the nine panels requires at least nine changes, fixed frame and deck, because each expanded interval must be touched. Counting only expanded intervals entirely at c≥50 still requires at least 10 changes for row and six for output. These are lower bounds.

Adding the copy rule kills no further reset cells. It removes four passing blocks (two after merging frames) at raw [38,46), all FI30 inverted rows, identity columns, output shift. The exhaustive path replay took 1.30 s including packing. Cells 25/27 (D9) have 82, 5,709, 40,041, 12,381, 817, 26, 2, 1 viable paths after successive events. Cells 73/75 (D singleton) have 82, 5,244, 40,120, 12,710, 972, 45, 2, 1. Every panel alone has a trajectory on the surviving path, and E1/W1 can agree throughout. For E4/E5 the D9 path cannot give equality at c38 but permits equality at 39 and 40. On the singleton path **each** of 38,39,40 separately rules out equality. This local conditional result contributes nothing to the unconditional rejections.

**Follow-ups 2–3.** A common shift of all predecessor ranks merely changes the free row digit. Subtract the incoming E4 rank, so its possible addressed row and next rank determine both digits. The verifier instead anchors E5, enumerates row shifts and intersects possible output shifts from forward letter trials. Both retain all possible first-triple predecessors at the split. Joining the c24 and c25 relations restricts the c24 digit pairs to those with support through the fork. The three-clock check also requires c26 support. Each nonempty path prefix is charged, including repeated destinations. The two traversals agree on every completed layer, including the shared layers of the different traversal lengths.

* All 15,552 tiny two-shift tests agree with the direct oracle (14,016 feasible). Both anchors verify all 196 supplied plant transitions. Both depth-first searches find solutions on all four independent-entry plants (largest 4,162,686 edges), and the breadth-first caps described above remain caps. On the Eye traces ordinary breadth-first propagation rejects all 12 EN tables, with all 12 FI traversals capped. Wall time 44.65 s.
* The joined version agrees on 23,328 tiny decisions (17,904 feasible) and accepts all four full-size controls, requiring the three-clock version for EN0. The two-clock check closes 22/24 tables. Its two caps (24,56) close with the three-clock check. For EN the first empty raw clocks are c30 (8), c31, c32, c33 and c34. FI dies at c38 (5), c39 (5) or c40 (2). Largest final count 4,974,976. Control and Eye wall times 27.78 s and 48.28 s respectively. No table remains open under this two-shift law. It uses prefix identities forced from reset, unlike the free-entry certificates above.

**Follow-up 4.** For identity C, 80 slopes are legal. Only 0 and 41 have additive order below 30. For EN the spread rule is exactly 3x, so the slopes already include it. For FI the spread puts x and x+15 exactly 41 columns apart, ruling out every even slope. All 40 units work. Python and C++ agree byte for byte on the sorted unique vectors. The 6,560 EN and 9,840 FI placements times six row banks give **98,400 tables**. At each event there are A + 81 + 81 digit/location choices (zero once).

The four-panel two-clock tiny enumeration agrees on 1,417,176 decisions, 1,201,176 feasible. Both directions accept 24/24 mixed-location language controls, including nonunit slopes. The two workers ran the late-window screen from 12:54:30 through 13:47:10 UTC including optimization and restarts. On final reconciliation the odd shard lacked the last 89 IDs from table 88. I ran exactly that missing suffix from index 9663 in 6.00 s within the original time limit. There are no missing, repeated or capped cells.

| First empty raw window | EN | FI | Total |
|---|---:|---:|---:|
| [50,58) | 39,360 | 56,031 | 95,391 |
| [58,66) | 0 | 2,849 | 2,849 |
| [66,74) | 0 | 147 | 147 |
| [74,82) | 0 | 11 | 11 |
| [82,90) | 0 | 2 | 2 |

In 101,584 block decisions the two directions agree throughout. There were 31,488,301,473 forward and 33,906,144,910 reverse edges, maxima 982,461 and 1,157,155 per block. Even the two tables reaching the fifth check (56/6331 and 88/8009) had separate entry at every tested block. Their passes do not demonstrate continuity. No test needed [90,98).

**Follow-up 4 replay check.** With the larger scan closed, recompile the scalar traversal without `FAST` and compare every line for the 13 cells reaching at least [74,82), including all earlier blocks of those cells. No further settings. Require identical statuses, depths and edge counts. This checks the optimized mask ordering on the hardest cases separately from the forward/backward comparison.

The scalar replay agreed on all 54 blocks across the 13 cells in 4.53 s. Reproduce with `clang++ -O2 -std=c++17 -Wall -Wextra "$w/affine.cpp" -o "$g/scalar"` followed by `python "$w/replay.py"`.

**Follow-up 5.** The split oracle accepts 839,160 of 1,417,176 tiny cases with identical decisions from the two implementations. The 24 bilingual plants with a genuine common prefix all pass. In 179.93 s both traversals reject all 98,400 tables, each using 443,890,779 supported transitions in total, maximum 22,345. No cap. The first empty clocks were c28 (535), c29 (35,616), c30 (41,315), c31 (19,639), c32 (1,240), c33 (54) and c35 (one, table 56 vector 5613). Only the common incoming letter at c25 constrains the first triple. In particular these failures require no repeated-text claim about c29.

### Reading the receipts

All compact results are in `results/work/W731/`. `literal.json` indexes cells 0..95 by continuation (D9, D stop, D singleton), orientation (written, inverse), language (EN, FI), columns (identity, spread), frame (1,3) and shift (row, output), last axis fastest. Prefix vectors follow panel order. `controls.json` and `primary.json` summarize control counts and group results. `decisions.json` records reset widths, block depths starting at t=24 (8 means feasible), extra conditional failures, edge totals and interval packings. Its copy rows encode E1/W1 then E4/E5 whole-run compatibility as bits. `dual.json` uses each group of four cells' first ID, and retains the original capped results. A joined bill counts the supported first, second and optional third edges. A minus sign denotes empty, plus feasible, question mark capped.

`affine.json` and `fork.json` take the first ID of each group of eight. Each position in a string is the zero-based lexicographic rank of a distinct column vector in its alphabet. In `affine.json` the first rejected window starts at 50 + 8 times the digit in `rejected_at`. The two depth strings give maximum surviving lengths from each end of that window. In `fork.json` a hexadecimal depth d means the first empty clock is 25+d. `manifest.json` records sizes and SHA-256 of generated numerical inputs and full decision logs. The eight compact files total 512,720 bytes, largest 298,036. No staging, commit or push.

## Limits

These exclusions depend on the exact row construction, common payload clock, one preceding rank of memory, SD order, 27 or 30 letters and the stated column and shift choices. The two simultaneous arbitrary digits were tested on the original columns. The wider affine menu lets a **single** shift change location at each clock. Neither result covers arbitrary changing permutations, asynchronous starts, extra state or other decks. The disjoint-interval bounds concern substitutions only, with the original alphabets and two original shift laws. No null ranking, fitted Eye recovery, gate credit or conclusion about the origin of the known deal.

## Next

One sharper extension would allow a fixed, arbitrary permutation of the preceding ranks before adding the shared row digit. With W720's rows supplied, test a decision-only relaxation on the two forks that requires the same permutation throughout, starting with tiny exact and full-size planted controls. Estimate 75–90 minutes for a first screen, with any capped branches unresolved.

WORK_SUMMARY id=W731 verdict=NOTHING readable=no gate=none eye_data=yes minutes=76
