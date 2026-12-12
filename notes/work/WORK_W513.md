# W513 — Try the corrected treble-eye address as a split key (Codex worker, GPT-6, 2026-12-12 07:10:07–07:29:07 UTC)

## Result
Neither original split produced readable English or Finnish. Both stopped at nine consecutive letters or spaces.
The joined-key control reached 18, matched or exceeded by 12 of 199 shuffled packets (p = .065).
All nine literal readings, including three alternate feedback readings, re-encrypted exactly.
The six-position progression also rules out complete text in a broad 56-symbol repertoire at either literal drift under a common output bijection and zero or unit wire feedback.
This does not settle other uses of the string or show that the punctuation was meant as a cipher clue.

## Test as fixed before running

GATHER_2218 F2218-16 prints a hyphen. CHECK_2218 image 149 corrects the local string to `treble.eye+knower`. Use only these three uppercased fields, with punctuation as separators. The photograph supplies no arithmetic. Targeted treble/knower searches of notes/IDEAS.md and data/research-map.json found the gathering entry and no such trial. W004 supplies the chart, W478 the physical reader and W488 a precedent for the null and independent replay.

Use queue E, L and K. Reconcile JSON physical rows, CSV digits and values, sort the union after dropping each external cell, preserve both external cell and 66, and restart on each of the nine payloads in natural order. A is W060 ALPHABET. B is stable unique TREBLE followed by unused A. Ranks are zero-based in A, including the emitted wire rank c. At t starting from zero add the current cyclic step rank to a zero-initialized accumulator s, then emit the A rank of B[(plaintext rank + s + cyclic addend rank + f times previous c) mod 83], previous c initially zero. Use (step,addend) in order (EYE,KNOWER), (KNOWER,EYE), (zero,TREBLEEYEKNOWER), each with f=0 then 1. Include the matched feedback version of the joined control too. Only the first two arms can support the claim.

Check all ranks, joined verse letters from EN and FI runo I, single wire changes and independent forward replay including framing. Read all six full actual packets. Score the longest within-panel contiguous letters (including lowercase) or spaces. Compare the six-arm maximum to 199 maxima from uniform payload permutations per panel rejecting adjacent doubles including the 66 join, Python Random seeded by big-endian SHA256(W513|N|case), decimal 1 through 199. Read the full winning null packet. Break ties by earliest draw, arm, panel, start. One primary upper tail (1 + number at least observed)/200, Holm .05 across inferential tests. Require p ≤ .05, strictly shorter control maximum, English or Finnish clauses on two panels and continuation on a third under the same original setting, exact replay and no similarly readable null. A calibrated miss gives no support within scope. No key fitting or contact.

### Follow-up 1 — Replay and preserve opening structure

Replay every N case from CSV digits with explicit Fisher–Yates swaps and a second inverse using finite differences of successive unkeyed emissions. Verify the entire score matrix and actual and winning texts. Add 199 global label permutations fixing the marker (W513|labels|case, same seed convention), preserving all equality patterns, testing the identical six-arm maximum. Use Holm on the two tails, require both for corroboration and inspect the strongest label null. The primary result stands separately.

### Follow-up 2 — Six-clock necessary condition

Both splits increase their shift every six cells by a constant D (64 for EYE steps, 80 for KNOWER steps). That remains true for phase, sign, pre/post advance, different rank assignments to the two words and arbitrary initial offset. Retain the TREBLE chart. For each cell form z = inverse keyed wire position minus f times previous rank (wire or inverse keyed, initial zero). In column r=t mod 6, z minus floor(t/6)D must be a translate of allowed plaintext ranks. This is a feasibility certificate, with no recovered shifts, fitted key, language model or candidate text. Even allowing six independent translates, count at least how many cells must leave each palette. Sum the minimum violations over columns, first for pooled panels with common translates and then allowing separate panel translates. Check fixed D with f=0,1 and all 83 D by all 83 feedback multipliers in both conventions. Report lower bounds for the whole packet, any three full panels (independent translates) and any one full panel. Also relax D and feedback separately by panel. Count a strict repertoire contradiction only for a positive minimum. Zero leaves feasibility open for the real split.

Use A[:30], all 45 letters/spaces and those 45 plus eleven punctuation characters (period comma exclamation question colon semicolon apostrophe double quote hyphen and both parentheses, 56 symbols). For robustness count one bad wire as affecting at most two conditions, one without feedback. Require supplied rank and bilingual positive controls, independently replay by literal translate counting, and compare tiny exhaustive examples. No additional p-values.

### Follow-up 3 — Could TREBLE have been applied to a different output chart?

Retain the six literal additive schedules and the ascending wire feedback convention. Relax just the keyed output mapping to *any* fixed bijection. Repeated occurrences of the same wire label require one common keyed position y. Each occurrence with known shift h permits only y in h+palette. Compute a lower bound on forced outsiders by summing, over labels, the minimum violations over y (drop injectivity). Strengthen without fitting any chart by counting forced losses at each cost threshold j. For every j≥0, rows and columns require distinct partners of cost ≤j to avoid paying at least j+1. Count isolated rows or isolated columns, taking the larger count at each threshold, then sum those counts. Also use fixed cyclic intervals of keyed positions as Hall subsets, subtracting the distinct available labels from each interval size. Take the largest deficiency per threshold including singletons and the full interval. No inferred mapping or plaintext. Report all-panel and best three-panel lower bounds in the three palettes. Require positive costs to contradict perfect repertoire membership. Zero gives no conclusion. Independently audit by cover counts, test supplied-key books with permuted charts and verify threshold logic by tiny exhaustive assignment. No statistical claim.

### Follow-up 4 — Local survival under wire errors

Test the possibility that damaged glyphs or punctuation hide local passages, keeping the six exact settings. For each of the three palettes compute the minimum number of payload substitutions to make each entire panel conform, respecting the original no-double rule at the 66 join and throughout. Also minimize substitutions allowing only a contiguous 24, 40, or 64 cells per panel to be constrained, anywhere, leaving all other cells unconstrained in plaintext but charging edits everywhere including the predecessor and checking both seams. Report minima for one, two and three panels, and the least achievable maximum per panel over any triple. A budget of one changed glyph per panel fails on a triple iff the third smallest cost exceeds one. A survivor is only a repertoire possibility. No edits to the input files, no text reconstruction, no further statistical tests. Use minimum-cost DP over previous wire values and independent reachable sets by error budget. Test zero-cost supplied examples, tiny enumeration and endpoint corruptions.

### Follow-up 5 — Relax chart and schedule together

For the progressive split, combine the two relaxations. Let each residue r have its own arbitrary bijection, absorbing its additive constant. A wire label c in that residue then needs a single position y compatible with every occurrence after shifts floor(t/6)D + f·previous wire. Keep common reset and pool all panels. For every D=0…82 and f=0,1 count the per-residue Hall losses of Follow-up 3. Report the two literal drifts, minimum total by f, and even a separate choice of D,f per residue. To check whether release of cross-residue consistency matters, also relax the other way. Keep one common chart but ignore injectivity, and consider each of the 15 pairs of residues. For each of 83 relative translations sum labelwise minimum violations of the combined two columns. Take the smallest bound over translations and sum across disjoint pairs, taking the strongest of all 15 perfect pairings. Combine the two global bounds by maximum only. This eliminates the arbitrary chart and shifts without solving for them. A positive minimum contradicts full clean coverage. Report zero as inconclusive. Verify every bound by a different enumeration and check supplied-key cases. No new scores or plaintexts.

### Follow-up 6 — Ambiguity in ciphertext rank

The emitted W004 rank equals the numeric label. The other plausible convention is the previous symbol's position in B. Test that alternative in all three feedback arms, retaining all six earlier arms in each maximum. Use the same 199 N and 199 label draws, primary reading and control rules, and Holm over all four tails. This is a sensitivity test on seen data, with no change to the primary verdict. Check rank grids, K and wire pulses, independently encode all outputs and inspect the three new readings plus the strongest null of each expanded menu.

### Follow-up 7 — Resolve inconclusive pair bounds by simultaneous compatibility

The 56-symbol pair tests give zeros. Test D=64,80 and f=0,1 for that palette and all 83 drifts with f=0 for the 45-symbol case where the joint minimum also vanished. Discard injectivity. For each residue r and label c intersect all sets palette + floor(t/6)D + f·previous wire for its occurrences. Each of six residue constants rotates one column of these sets. A label requires a nonempty six-way intersection after rotation. Count only how many relative rotation tuples leave every label possible, removing one common rotation by symmetry. A zero proves impossibility even with the relaxed chart. A positive count is inconclusive, never a recovered chart or reading. Return counts only. Cross-check two decompositions (different fixed residue and partition of the remaining rotations) plus unrestricted, contradictory and supplied controls. When zero, count disjoint groups of labels that each contradict perfect membership by testing fixed cyclic buckets, ranks modulo k for k=2,3,4,5,6,8. Each such group forces at least one outsider. Take the strongest bound, without summing across partitions. For speed, bucket tests only need a Boolean verdict. This is a finite necessary-condition test, with no plaintext scoring or selection.

## What was run

From the repository root, with the installed Python 3 and Apple Clang, one process at a time suffices. The build script puts executables and compiler temporaries under generated/work_W513. No downloads or additional packages. The 11 JSON receipts total 54,300 bytes, with a maximum of 13,048 bytes.

```sh
sh scripts/work/W513/build.sh check chart_check repair joint compat cover
for task in screen audit bounds recount chart chart_replay repair joint position verify compat edges cover closure
do
    python3 -B "scripts/work/W513/$task.py" || exit 1
done
```

The Python scripts and C++ sources are under [scripts/work/W513](../../scripts/work/W513/). [Compact results](../../results/work/W513/) use arm numbers 0–5 in the order above. The three extra readings in position.json reuse 1,3,5 with keyed-position feedback. Payload coordinates below are zero-based, excluding both frame cells. The primary program checks W478's physical extraction against the CSV. The audit imports W004's independent digit reader through W488. The final verification also expands all 81 re-encrypted panels back into the original physical eye arrays, checks the label-null encodings and independently removes keyed-position feedback on both null ensembles.

Measured seconds from successful executions, excluding compilation, were 8.57 for screen, 7.19 for audit, 190.82 for bounds, 10.67 for recount, 84.35 for chart, 1.70 for chart_replay, 9.40 for repair, 6.83 for joint, 7.48 for position 12.00 for verify, 279.46 for compat, 10.18 for edges, 1.27 for cover and 6.87 for closure. The first audit imported W488's screen by mistake during the final replay of the label winner. Giving W513 precedence fixed the error. The local Python required binary-string population counts and the direct compiler needed an explicit SDK path. No rule changed.

## Results

### Literal readings

The chart after frame removal is exactly 0–82. There are 1,036 physical triangles, 1,027 body values and 1,018 payload values. Both letters-only Kalevala controls start at runo I verse one (PG5186 line 1242 and PG7000 line 98), NFC uppercase, first 1,018 letters. The primary six arms passed 108 supplied bilingual panel round trips, 996 rank sweeps (83 cyclic rotations in each direction per arm over 135 clocks) and 6,108 single-glyph perturbations. Each changed the same position, plus its immediate successor exactly when feedback was on and a successor existed. The alternate position tests added six full-length book round trips, 498 rank sweeps and 3,054 perturbations. The book controls test arithmetic, without conditioning encrypted verse on the no-doubles property.

| Arm | Step / addition | Feedback | Letters or spaces | Longest | Panel and start | Winning run |
|---|---|---|---:|---:|---|---|
| 0 | EYE / KNOWER | none | 561 | 9 | E1 79 | ` GDNnUjPf` |
| 1 | EYE / KNOWER | wire | 541 | 9 | E2 36 | ` FZAkÅiVN` |
| 2 | KNOWER / EYE | none | 577 | 16 | E4 45 | `ÖJÖOYÖTFJJFYJNfB` |
| 3 | KNOWER / EYE | wire | 535 | 9 | E2 23 | `iFYOdÅZÅK` |
| 4 | zero / joined | none | 545 | 11 | E2 85 | `ÖJmaZefWjAE` |
| 5 | zero / joined | wire | 579 | 18 | E4 41 | `dN cAdMnZjJbmAQoaY` |

I read the nine panels of every distinct reading, including all controls and the three extra position readings. None has coherent clauses. The two original runs include a leading space. With keyed feedback the extra maxima are 10 (original, E1 45), 9 (swapped, E2 23) and 11 (joined, W4 62). All nine distinct packets replay exactly, as expected for reversible arithmetic.

| Menu | Null | Draws ≥18 / 199 | Inclusive p | Strongest case, arm, length |
|---|---|---:|---:|---|
| 6 | within-panel N | 12 | .065 | 163, 3, 25 |
| 6 | global labels | 8 | .045 | 70, 1, 20 |
| 9 | within-panel N | 13 | .070 | 163, keyed 3, 26 |
| 9 | global labels | 9 | .050 | 159, keyed 1, 22 |

I also read all four winning null packets in full. None is readable. The label permutations act on body values with 66 fixed, leaving external cells alone. Their nominal .045 is for a control win and fails Holm even across just the two six-arm comparisons (adjusted .090 for both). Across all four tests, adjusted p is .180 for each. The two menu sizes use the same draws. The original split fails both the readability and strict control comparison independently of the tails.

### Follow-up 2 results

For a fixed column and D,f, each cell votes for all offsets that put it inside the palette. Subtracting the largest vote count from column size gives the unavoidable loss. The Python route adds 83 binary counters in parallel. The C++ replay loops over all translates. They agreed on all 507 aggregate entries after 13,778 convention × multiplier × drift combinations per palette, including the duplicate f=0 convention. The checks include 3,888 four-value samples, supplied verse and palette cycles and 120 arbitrary-feedback/drift controls.

| Palette size | Common offsets | Panel-specific offsets | Any three with separate offsets | Any one | All parameters separate per panel, all nine / any three |
|---:|---:|---:|---:|---:|---:|
| 30 | 522 | 409 | 105 | 29 | 331 / 91 |
| 45 | 336 | 233 | 53 | 13 | 158 / 39 |
| 56 | 205 | 84 | 14 | 1 | 33 / 4 |

The first four columns of bounds share D, f and previous-rank convention among included panels. For the original D=64 with wire feedback off/on and arbitrary common offsets, the 56-symbol losses are 239/245. Even the much broader 84-cell result requires at least 42 wire substitutions if that palette is mandatory, since one wire can affect at most two tests. No result here assumes the joined 15-letter control has a six-clock drift.

### Follow-up 3 results

For a fixed bijection every paired cost v contributes one unit at each threshold 0 through v−1. If q positions in an interval have only b possible partners at cost ≤j, at least q−b assigned pairs exceed j. Adding these deficits across thresholds is valid even when the witnessing interval changes. These are lower bounds. The table shows losses for a single arbitrary output chart with the literal schedule retained.

| Arm | All nine, 30 / 45 / 56 | Minimum over 84 triples, 30 / 45 / 56 |
|---|---|---|
| 0 | 365 / 196 / 39 | 60 / 17 / 0 |
| 1 | 374 / 215 / 53 | 70 / 26 / 0 |
| 2 | 379 / 195 / 49 | 67 / 17 / 0 |
| 3 | 354 / 181 / 52 | 67 / 22 / 0 |
| 4 | 327 / 189 / 50 | 50 / 19 / 0 |
| 5 | 373 / 187 / 56 | 65 / 22 / 0 |

The joined no-feedback control demonstrates why collisions matter. Ignoring injectivity gives zero loss for all palettes since all its shifts fit ranks 0–24, allowing the same position 24 for every label. For the 45-symbol case isolated rows/columns force 62 losses and intervals raise that to 189. Direct cost intersections and a second enumeration by distance to the nearest admissible column agreed on 108 aggregate entries. Checks include 120 tiny exhaustive assignment problems and 36 supplied packet/palette trials with shuffled charts.

### Follow-up 4 results

For each interval the forward DP keeps the cheapest wire prefix ending in each rank. Immediately before the window, any rank that would conflict with the second preceding wire can be dropped. Keeping it would require two edits there, and an alternative one-edit predecessor exists because at least 30 ranks can feed a feasible first constrained cell before excluding the fixed neighbor and the first wire itself. A right-hand clash can be fixed by changing the next glyph alone. The backward replay works over the full panel, propagating reachable rank sets at each error budget with both flanks unconstrained. It confirmed the forward result in all 34,884 windows including whole panels. Controls cover 18 legal plants, 2,988 endpoint replacements including unchanged ranks and 54 exhaustive two-cell windows over all 83² replacements.

Below each entry gives the minimum total changes for the easiest one, two and three panels, then the third smallest panel cost in parentheses. This last number is the least uniform budget permitting three panels. Each panel can choose its own window. The table uses the generous 56-symbol palette. Per-panel minima for all three palettes are in repair.json, where the final key component is width or full. Sorting the nine entries and taking the first one, two or three cumulative sums reproduces the table.

| Arm | 24 | 40 | 64 | Full |
|---|---|---|---|---|
| 0 | 2/5/8 (3) | 6/14/23 (9) | 13/26/41 (15) | 23/50/78 (28) |
| 1 | 1/3/5 (2) | 4/9/14 (5) | 8/17/27 (10) | 23/47/73 (26) |
| 2 | 1/2/4 (2) | 4/9/14 (5) | 10/21/33 (12) | 23/47/76 (29) |
| 3 | 3/6/9 (3) | 6/13/20 (7) | 12/26/40 (14) | 24/49/75 (26) |
| 4 | 4/8/12 (4) | 8/16/25 (9) | 14/29/45 (16) | 33/66/100 (34) |
| 5 | 1/3/5 (2) | 4/9/14 (5) | 9/18/29 (11) | 19/40/61 (21) |

No arm gets even three 24-cell windows with one edit per panel. This needs no judgment about word plausibility. A survivor in one panel would merely be a string in a character set.

### Follow-up 5 results

The Hall test here allows six different charts. The disjoint-pair test instead allows any label-to-position function common to all columns after their relative shifts. Both relax the intended bijection with six offsets. They need not relax each other, so use their maximum. Each of the 498 cases was checked by direct counts versus inverse indexing, interval unions versus distances, direct cost minimization versus rotated cost masks and recursive pairings versus all 720 orders. Twenty supplied controls gave zero.

| Palette | Wire feedback | D=64 | D=80 | Minimum combined bound over D |
|---:|---:|---:|---:|---:|
| 30 | 0 | 228 | 164 | 74 |
| 30 | 1 | 230 | 217 | 210 |
| 45 | 0 | 79 | 31 | 0 |
| 45 | 1 | 83 | 76 | 67 |
| 56 | 0 | 0 | 0 | 0 |
| 56 | 1 | 0 | 1 | 0 |

Even with independent D,f and independent bijections per residue, the 30-symbol loss is at least 74. That stronger release gives zero bounds for the other two palettes. Follow-up 6 is included in the literal tables above.

### Follow-up 8 — Keyed-position feedback with arbitrary output chart

Complete the chart sensitivity check for the three extra readings. Let y(c) be the keyed position. Every encounter of the same unordered wire pair constrains the same oriented difference y(b)−y(a), with opposite sign if traversed backwards. Distinct labels need a nonzero difference. For the first cell use a separate origin whose difference may be zero. Sum the minimum violations over unordered edges, then check every triangle of observed edges. The oriented differences must add around the triangle. Count additional losses above the three independent minima and pack edge-disjoint positive gains greedily by decreasing gain then lexicographic vertices. The sum is a lower bound, never a recovered chart. Report all-panel bounds for the literal keyed feedback arms and all palettes. A positive bound contradicts perfect membership. Check with an independent cost implementation, exhaustive small cycles and bilingual supplied controls. No language or statistical inference.

### Follow-up 9 — Injectivity on the remaining rotations

The simultaneous test leaves compatible rotations for D=80, f=0 with 56 symbols, and for D=±2, f=0 with 45 symbols where the residue-wise Hall test was also silent. For these three intersections only, test Hall directly on the six-way domains. In the first route reject if a position has no possible label or any cyclic interval has too few possible labels. Independently count the same failures by distances to neighboring positions after a different gauge and enumeration order. Check compatible totals against Follow-up 7 and use supplied controls. If any rotations survive, report that bound as inconclusive. Never construct or return a chart. No change to the original chart or score.

### Follow-ups 7 and 9 results

A common chart can only work if each wire label has a legal position across *all six* residues. The position sets rotate, and a common rotation has no effect, leaving 83⁵ = 3,939,040,643 relative possibilities. The first count intersects masks from residue 0 onward and handles the final rotation by a difference set. The second forms triples (1,3,5) and (4,0,2), then tests their possible relative rotations by label. The counts agreed, as did full, empty, singleton and eight supplied bilingual controls. No setting, chart or text was selected.

| Palette | D | f | Relative rotations passing label intersections | Lower bound from disjoint groups when none pass |
|---:|---|---:|---:|---:|
| 56 | 64 | 0 | 0 | 1 |
| 56 | 64 | 1 | 0 | 3 |
| 56 | 80 | 0 | 2 | — |
| 56 | 80 | 1 | 0 | 3 |
| 45 | 0 | 0 | 1,047,331,883 | — |
| 45 | ±1 | 0 | 76,037,838 each | — |
| 45 | ±2 | 0 | 90,672 each | — |
| 45 | 3 through 80 | 0 | 0 each | 8 each |

The two compatible rotations for the swapped D=80 case and all 181,344 for the ±2 cases fail even the singleton-position test. Some keyed position has no possible label. Forward and reversed residue orders agree. The longer interval checks were unnecessary on these packets and passed on four supplied domain controls, with the corresponding missing-position corruptions rejected. For the 45-symbol case D=0 and ±1 were already contradicted by Follow-up 5. Thus for **any single output bijection, any six common offsets and either no feedback or unit wire feedback**, the nine complete payloads cannot consist entirely of the 45 letters and spaces for any D. For D=64 or 80 even the 56-symbol restriction fails. This concerns every character of all nine payloads. It does not exclude shorter passages.

### Follow-up 8 results

When the previous position is keyed, the wire-feedback chart proof does not apply. Instead each unordered edge gives a cost for each oriented difference. In a triangle a→b→c, the two differences must add to the direct a→c difference modulo 83. Disjoint edges ensure that the packed penalties charge no observation twice, even if triangles share vertices. Each arm has 784 unordered edges including the origin and 1,311 triangles. Direct and reverse indexing agree, and 280 exhaustive small cyclic controls pass. Six supplied bilingual controls also pass. The initial version skipped doubles by incrementing a zero step on the synthetic path. Rechecking with unedited verse and explicit zero-difference loop checks produced byte-identical Eye counts.

| Keyed feedback | 30, edge → packed | 45, edge → packed | 56, edge → packed |
|---|---|---|---|
| Original | 33 → 60 | 4 → 6 | 0 → 0 |
| Swapped | 37 → 65 | 2 → 3 | 0 → 0 |
| Joined | 42 → 61 | 0 → 2 | 0 → 0 |

For 56 symbols the arbitrary-chart keyed-feedback relaxation remains open. The actual fixed chart under that convention was decoded and read in Follow-up 6.

### Follow-up 10 — Check the limit of triangle propagation

For the three open 56-symbol keyed-feedback variants only, retain all zero-cost difference sets including unobserved edges (nonzero except at origin, diagonals zero). Intersect each i→j set with all sums of i→k and k→j sets. Iterate to a fixed point or the first empty set. Compare a synchronous closure to in-place revisions. An empty set suffices for contradiction. If both reach the same nonempty fixed point, the entire local triangle check is exhausted and gives no decision about a global assignment. Validate on supplied books and on a contradictory triangle. No guessing, chart recovery or output selection.

Both schedules reached identical nonempty fixed points. Counting allowed differences once per unordered pair, the original lost 8 of 262,926 possibilities, the swapped 19 of 263,136 and the joined 5 of 263,070. The next sweep made no changes. Six supplied packets retained every planted difference, and both implementations detected the contradictory triangle. This stops local propagation without a decision on the relaxed chart.

## Limits

The direct negative covers the specified split, controls and explicitly tested rank convention. The 45-symbol palette includes lowercase a–o because the W004 chart ends at o. The 56-symbol palette still omits digits and some printable symbols. A repertoire contradiction is conditional on requiring every tested cell to belong to that repertoire. The DP assumes substitutions, fixed boundaries and unchanged clocking. None of the broader feasibility checks infers readable text. Null tails describe the run statistic under their respective randomizations, not the probability that a key is correct. All panels were previously public.

## Next

No further W513 run is warranted. The literal menu, alternate feedback convention, both nulls, local damage checks and simultaneous chart/schedule tests are complete. The unresolved 56-symbol keyed-feedback chart question discards the very TREBLE chart being tested. Further assignment search would change the question and enter unknown-key work outside this job. No fitted recovery gate, contact, commit or push.

WORK_SUMMARY id=W513 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
