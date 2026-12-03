# W159 — Try the Sampo titles on ragged double column orders (Codex worker, GPT-6.2 Sol, 2026-12-03T19:23:15Z–19:43:59Z UTC)

## Result

SALT, SAMPO, MAGNUMOPUS and TRUEKNOWLEDGE produced zero legal Eye bodies under either exact tag rule, including the single-pass and straight-order controls.
All 16 double-pass plants recovered every body and replayed every glyph. No complete legal Eye text was available to read.
The glyph counts rule out both registered tag rules under any within-body permutation of the declared chart, with or without the leading 66.
The expanded title test also rules out a 30-pool position-tag model with arbitrary label assignments for all 60 supplied routes.
The Eye Messages remain unsolved. Other tag mechanisms and routes remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T19:24:50Z before opening either derived Eye input. The targeted ledger and map check found I2151-5 and W125's supplied-rank synthetic transfer, the ADFGX direction-stream entry with a differently fractionated alphabet, W004's additive clock, and the earlier fixed-cycle 78-pool certificate on the observed order. The latter uses alternation in a label-pair projection and does not apply under an intervening permutation. W159 combines two specified ragged column passes with a fixed tagged alphabet and literal title orders. [W125](WORK_W125.md) · [W004](WORK_W004.md) · [F2213-55](../gather/GATHER_2213.md#information) · [Checked title indices](../check/CHECK_2213.md) · [Earlier cyclic-pool bound](../HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound)

- Use only `data/derived/messages.json` and `data/derived/trigrams.csv` as Eye inputs. Work in natural E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Drop only raw index 0 and retain body cell 0 (66) as ordinary encrypted material per the queue convention. Both tag clocks start at zero on each body. Rank the pooled 83 canonical body labels by numeric value. Map zero-based ranks in contiguous blocks to `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `, three per symbol for A–W then two per symbol for X, Y, Z, Å, Ä, Ö and space. Within a block, increasing rank gives tag 0, 1, and where applicable 2.
- For exactly SALT, SAMPO, MAGNUMOPUS and TRUEKNOWLEDGE, width equals the normalized title length and the first pass order sorts `(letter, original index)`. Encryption writes a left-filled row-major grid and reads the columns top-to-bottom in that order. The second pass starts at index zero and applies either the same order or its reversal. Each pass has the physical short columns of that pass's input length and no padding. Decode in the opposite sequence. Run this menu for two supplied tag rules. Occurrence uses the count of earlier occurrences of the same symbol in the body modulo its block width. Position uses the zero-based plaintext cell index modulo the decoded symbol's block width. A body is legal exactly when all recovered tags match. All 16 double settings are primary. The eight one-pass settings (keyword order) and eight straight-order double settings (increasing physical columns in both passes) are separate controls.
- Make 16 supplied-setting plants, one nine-body packet under each primary setting, using fixed authored full English and Finnish bodies with space and no punctuation, placed in the listed order. Generate paired single and straight double ciphertexts from the same bodies for each keyword and tag rule, eight packets per control arm. The plant encoder uses physical rows and the primary decoder uses the W125 arithmetic rank maps. Check exact text and glyph replay on all plants under their own settings. In each primary plant body also change only the tag at its first plaintext cell to the next tag in the same block, and require exactly one detected error with the text projection unchanged. Also apply both double candidates for the same title and tag to each paired control packet and report exact recovery or aliases. A negative-control alias is a measured limitation and does not alter the Eye criterion.
- Draw 39 matched controls from `Random(20261203159)` with one 64-bit draw per packet, then `Random(packet_seed)` across bodies in natural order. Freeze body cells `[0,24)` in each and uniformly shuffle the remaining multiset with rejection for adjacent equal glyphs, including across the splice. Allow 10,000 attempts per body and log accepted draw numbers. Run the entire 32-setting menu on each control and the Eye packet. No p-value or tag-score selection is used.
- Rebuild complete forward and inverse permutations independently for each used length and setting using physical grids. Compare signed adjacent source-rank differences and exact break offsets, with a break defined as a difference other than `+w²` for doubles or `+w` for singles. Check tags independently by re-encoding the decoded text with the supplied rule and recording every differing source cell. Rebuild the physical Eye stream from JSON rows and compare to CSV digits and values, including the raw frame. Every legal complete body must re-encrypt exactly through the independent tag encoder and physical grids. Read every complete legal Eye and matched-control output verbatim, with no free spaces, respelling, or rearrangement. The bar is two coherent full English or Finnish bodies and coherent continuation of at least one full sentence or multi-clause passage in a third, all under the same setting, with independent exact replay of all nine glyph streams under that setting. Halt widening on a credible readable lead. Completed checks and zero qualifying settings give NOTHING for this literal menu. A failed implementation control blocks interpretation. A capped search stays UNKNOWN. No fitted recovery and no owner gate.

## What was run

All stages used Python 3.9.6 on PATH. The plant-only preflight at 2026-12-03T19:28:03Z stopped because the W125 index-map helper was passed a tape where it expects a length. I corrected the adapter before any Eye input was opened or any test rule changed. The 2026-12-03T19:28:13Z rerun passed the supplied controls. The completed main run opened the derived data after the controls passed.

| Stage | UTC start on 2026-12-03 | Runner seconds | Work completed |
| --- | --- | ---: | --- |
| Literal menu | 19:28:17 | 8.990 | 16 primary and 16 control plant packets, 32 Eye settings and 39 matched null packets |
| Follow-up 1 | 19:32:17 | 3.134 | Histogram bounds and 3,403 graph decisions per frame |
| Follow-up 2 | 19:34:28 | 20.906 | 30 routes in each of two frames, 39 matched null packets per frame |
| Follow-up 3 | 19:36:11 | 1.939 | Exact alias census for 12 hypothetical title profiles |
| Follow-up 4 | 19:38:47 | 3.995 | 60 supplied routes in each of two frames, plus 60 planted and 60 damaged packets |
| Follow-up 5 | 19:39:40 | 0.167 | Four word-shuffled, tag-legal no-double packets |

Regenerate from the repository root. The corresponding receipts record protocol and source hashes. The main screen was replayed after two punctuation-only edits to the protocol text. Its original protocol digest was `d8421d1c3a4d18d9ad22d1d2e9b80595dc024592ffa4bf0e5ded85cb2b440903` and every other receipt field was reproduced. Follow-up 1 was replayed after its note parser was changed to stop at the next subsection, preserving the rule, protocol digest and numerical results. Follow-up 4 was replayed with an added per-body assertion on all 540 damaged controls. The seven receipts total 1,822,072 bytes, with a largest file of 786,141 bytes. No package installation, web download or fitted-key recovery was used.

```sh
mkdir -p scripts/work/W159 results/work/W159 generated/work_W159
printf '*\n' > generated/work_W159/.gitignore
python3 -B scripts/work/W159/trial.py screen
python3 -B scripts/work/W159/count_bounds.py
python3 -B scripts/work/W159/phase_relaxation.py
python3 -B scripts/work/W159/break_aliases.py
python3 -B scripts/work/W159/residue_singletons.py
python3 -B scripts/work/W159/readability_controls.py
```

## Results

### Registered literal menu

The reconstructed JSON triangles and CSV agree on all 1,036 trigrams and their 3,108 eye orientations, including the nine raw frames. After dropping raw index 0 the nine lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113, for 1,027 cells. The increasing chart was exactly 0–82. The independent physical grids and arithmetic maps agreed for both directions and all tested body lengths. Their independent tag encoders agreed on every mismatch, including its source and ciphertext coordinate.

| Route arm | Eye settings | Legal Eye bodies | Legal matched-shuffle bodies | Supplied settings replayed |
| --- | ---: | ---: | ---: | ---: |
| Reused order | 8 | 0/72 | 0/2,808 | 72/72 |
| Reversed second order | 8 | 0/72 | 0/2,808 | 72/72 |
| One keyword pass | 8 | 0/72 | 0/2,808 | 72/72 |
| Straight double order | 8 | 0/72 | 0/2,808 | 72/72 |

Every Eye body had a tag conflict under every setting. Across all four arms the mismatches ranged from 58 to 100 per body. All 144 injected single-tag errors were detected at the exact cell despite an unchanged text projection. Applying a double candidate to its matched single or straight planted packet gave 0/288 legal or exact-text bodies. In the 39 shuffles, 786–801 cells changed per packet and the longest rejection needed 17 draws. Every shuffle retained the first 24 cells, body counts and no-doubles. The complete legal-output file was empty for both Eye and null packets. [Trial](../../scripts/work/W159/trial.py) · [Physical replay](../../scripts/work/W159/replay.py) · [Receipt](../../results/work/W159/screen.json)

### Follow-up 1 as fixed before running

Recorded at 2026-12-03T19:30:25Z after the literal screen. Test whether any within-body permutation could satisfy either tag rule from the counts alone. Use the fixed 83-label chart in the registered frame and, separately, after removing body-leading 66 as a uniform indicator. Report all nine bodies in both frames. This follow-up produces structural certificates and uses no text or inferred route.

- For occurrence tags, each block of size `h` and total count `m` must have the tag count vector of the first `m` steps of a cycle of length `h`. Check the registered phase zero and all `h` starts independently per block and body. Sum the exact number of within-block changes required to reach a legal histogram, half of the sum of absolute differences. Use the quotient and remainder formula and independently count a literal cyclic tape.
- For position tags, each glyph requires one of five `(width, tag)` categories. The 2- and 3-residue demands compete for the same cells. Check every one of the 32 subsets of categories with its eligible source cells counted modulo six. The maximum positive demand minus capacity is the minimum number of tag changes after any permutation, because it is the unmatched count in the corresponding bipartite graph. Independently compute that count with an integral flow over five demand and six residue nodes. Check the original offset zero and every offset 0–5, which covers all pairs of per-width offsets. Allow a separate offset per body for the relaxed case. A positive deficit in any body rules out all permutations within that declared tag and framing rule. The 39 shuffles preserve these histograms exactly.
- For occurrence tags only, also remove the fixed label-to-block assignment while retaining one shared pool partition across bodies. Two labels can share a pool only if their counts differ by at most one in every body. Use the compatibility graph for all 3,403 pairs. Isolated labels disprove a partition into only size-two and size-three pools, and fewer than 69 triangle-eligible labels disprove the 23 required triples. Any verified set of at least 31 pairwise incompatible labels rules out at most 30 pools even when singleton and larger pools are allowed. Construct a lower-bound witness by repeatedly choosing the smallest-degree remaining vertex, with numeric tie breaks, once from each prescribed first vertex, then keep a largest such set. Verify graph membership by direct per-body label recount and replay every incompatibility in the witness. Failure to find a certificate leaves that relaxation open.
- Before grading either Eye frame, use eight fresh occurrence packets and eight position packets from `Random(20261203159 + 100000)`, with legal phases, the nine registered lengths and supplied physical permutations. Cycle through widths 4, 5, 10, 13 twice and require zero deficits. Exhaust all five-category tapes of lengths 0 through 5 at all six offsets for the position oracles. Exhaust all one-pool tag histograms through length six for widths two and three for the occurrence oracles. Any oracle discrepancy blocks the relevant claim. Cap at 120 seconds in one process.

### Follow-up 1 results

All nine bodies in both frames violate the occurrence counts even with a separate start per pool. For example, E1 counts labels 3, 4 and 5 as 1, 2 and 3. Six emissions from a three-tag cycle require two of each. The position rule is impossible at every one of its six offsets in W2, W3 and E5 in both frames. For W2 alone, 36 size-three tag-2 glyphs are present and a single residue can hold at most 34 positions.

| Frame | Minimum occurrence-tag changes per body, free phases | Minimum position-tag changes across offsets in W2 / W3 / E5 | Pairwise incompatible labels with any occurrence pool assignment |
| --- | ---: | ---: | ---: |
| Keep body-leading 66 | 15–22 | 2 / 1 / 3 | 54 |
| Drop body-leading 66 | 14–22 | 2 / 1 / 2 | 53 |

With arbitrary shared pools, in the two frames only 112 and 113 label pairs had compatible counts. Exactly 32 labels were eligible for any triple in either frame, short of the 69 required. The 54- and 53-label independent sets establish lower bounds on the number of cyclic occurrence pools under any within-body permutation. All 2,809 incompatibility witnesses replayed by direct counts. Both count methods agreed on all 1,512 tiny position histograms from 23,436 tapes and all 112 tiny occurrence histograms. All 144 full-size planted bodies passed at the planted phases. [Count certificates](../../results/work/W159/count_bounds.json)

### Follow-up 2 as fixed before running

Recorded at 2026-12-03T19:33:23Z. The count obstruction allows a different position-tag phase per width or per body, but the strongest simple counter-hypothesis allows a separate phase for every symbol within each body. Test this relaxation with the same chart under the two frames above. Run both double routes for the original four keys and the remaining normalized forms of the fourteen regular F2213-55 titles, 15 distinct keys including both `SALT` and `THESALT`. The added forms are `THESALT`, `OURMATTER`, `HERMESBIRD`, `WHITEEAGLE`, `THEGREENLION`, `REDLION`, `CELESTIALRUBY`, `MAGNESIA`, `THEVESSELOFTHEPHILOSOPHERS`, `OURBLESSEDSTONE` and `PHILOSOPHERSSTONE`. Use uppercase A–Z with spaces and apostrophes removed. There are 30 double routes per frame. [F2213-55](../gather/GATHER_2213.md#information)

- After a supplied inverse route, each appearance of the same symbol must impose the same phase `(tag − source position) mod block width`. Stop no more than the infeasibility claim at a first contradictory pair, and retain counts of incompatible symbols and the minimum number of tag changes after any per-symbol phase. Independently rebuild each tape with physical rows and compare every set of phase residues by literal tests under all possible phases, without inferring an Eye key or displaying an Eye text. Any contradictory body rules out that complete setting. A survivor would show only tag compatibility and leave readability UNKNOWN.
- Generate one positive packet per route using the nine registered lengths and `Random(20261203159 + 200000)` in menu order, body by body. Sample separate phases within block widths, then body symbols uniformly from the 30-symbol alphabet. Encode with physical grids and require zero contradictions. For each plant body, choose the first symbol block in alphabet order with three or more occurrences and two distinct tags. Swap the tags at the first qualifying pair of source positions to generate a same-histogram negative. Require a conflict that survives free per-symbol phases. Also run 39 prefix-24/histogram/no-double null packets per frame from the 64-bit draws of `Random(20261203159 + 200001)`. Use the same packet seed in both frames and the primary shuffle budget. Null comparison is exact feasibility only. The runner is capped at 120 seconds in one process.

### Follow-up 2 results

All 540 Eye route–body settings fail even with a free phase per symbol. Each body would need 33–62 tag changes with the 66 kept or 30–63 with it dropped. No match occurred in either frame's 10,530 shuffled route–body settings. All 270 fresh supplied-setting plants passed and all 270 same-histogram swaps failed. [Per-symbol phase checks](../../results/work/W159/phase_relaxation.json)

### Follow-up 3 as fixed before running

Recorded at 2026-12-03T19:34:40Z. Use only the nine registered lengths. For each of the original twelve double routes (reused, reversed and straight at each width), generate its hypothetical full break profile and count all same-width ordered pairs of arbitrary column orders that would match it on every length. Also count matching reused and reversed orders separately. This does not use or infer source ranks from Eye labels. A profile identifies its route in the menu iff the count is exactly one.

- Prove and validate the short-grid rule by using the intermediate tape. A same-column second-pass step spans `w` cells and is a nonbreak exactly when the two sites stay within the same first-pass column. Joins are breaks. When `n <= w²`, no source-rank difference can equal `w²` and all edges break. Otherwise the number of nonbreaks is `n − w²`. Verify the complete offset sets against physical grids and W125 arithmetic for every pair of orders at widths 2–4 and lengths 0 through `w²+2`, including empty columns.
- At widths 4, 5 and 10, enumerate possible first-pass column-height sequences at the longest informative length. Try each compatible second order by matching its literal output break segments against the target. For every other informative length, undo that second order on the binary profile and recover the first-pass height sequence. Intersect the ordered threshold signatures across lengths and count first orders by their exact within-signature factorial multiplicity. For widths 4 and 5, require agreement with an independent complete search of all 576 and 14,400 order pairs using direct rank composition. At width 10, repeat the complete sieve starting at the second-longest informative length and require the entire surviving second-order set and its first-order multiplicities to agree. Check each true title setting is retained. At width 13 the arithmetic all-break identity gives the exact count `(13!)²` directly. No null or probability is attached to these exact hypothetical aliases. Any cap leaves the affected alias count UNKNOWN, and disagreement blocks identification. Cap at 120 seconds in one process.

### Follow-up 3 results

When a step spans one first-pass column boundary, its source-rank difference reduces modulo `w` to the difference between distinct physical columns. When it stays inside a first-pass column, stepping by `w` on the intermediate tape advances the source by `w²`. For `n > w²`, a second-pass join jumps backward on the intermediate tape. The join either changes the first physical column or jumps backward inside that column, so it also breaks. A first column of height `h` then supplies exactly `h − w` nonbreaks. These rules reproduced all offsets in 11,404 tiny route–length checks and all 108 registered double route–body profiles.

| Title width | Matching order pairs per hypothetical profile | Matching second orders | Consequence at these lengths |
| --- | ---: | ---: | --- |
| SALT, 4 | 1 | 1 | Identifies both passes |
| SAMPO, 5 | 1 | 1 | Identifies both passes |
| MAGNUMOPUS, 10 | 6 | 1 | First-pass columns 3, 4 and 5 have identical height signatures |
| TRUEKNOWLEDGE, 13 | 38,775,788,043,632,640,000 | 6,227,020,800 | Every edge breaks at all nine lengths |

Each row applies separately to its reused, reversed and straight plant profile. At width 10 the two anchors at 136 and 123 cells each reduced the second order to eight candidates before the whole panel left one. At width 13 the largest message has 136 cells, below the `13²` stride, so there is no informative edge. The Eye data supply no independent observations of the source ranks needed to test these geometric predictions. [Alias counts](../../results/work/W159/break_aliases.json)

### Follow-up 4 as fixed before running

Recorded at 2026-12-03T19:37:39Z. Drop the fixed chart and permitted pool sizes for the position-tag model. Allow any fixed partition into at most 30 nonempty symbol pools. Within each body each pool may have any bijection from its tags to the residues modulo its size. A label with two source positions in the same body has a return gap divisible by its pool's size. Gaps from different bodies can be combined without requiring phase agreement. If a label's gap gcd is 1, its pool must be a singleton. At least 30 such labels plus any further observed label disprove the 30-pool bound. This is a feasibility certificate and recovers no partition, phase or text.

- Check the 15 title orders from Follow-up 2 with all four ordered pairs drawn from the ascending keyword order and its exact reversal, in each of the two uniform frames. No other orders are inferred or tried. Independently invert using the physical grid, recompute each gap gcd from the first source occurrence within each body, and check all saved source-to-cipher coordinates. Report the full-panel singleton count and individual-body counts. Save the first 30 singleton witnesses per route and frame in numeric label order, with the successive gaps that bring the gcd to one. Any absence of a witness leaves that case open. This exact check uses no statistical null.
- Before opening the follow-up Eye inputs, plant one nine-body packet under each of the 60 routes using `Random(20261203159 + 300000)`. Partition randomly labeled glyphs into thirteen pools of width five, four of width three and three of width two. Change the residue-to-glyph bijection independently per pool and body, and draw random pool identities at the nine registered lengths. Force the first pool at source positions 0, 5, 10 and 15 and the second at position 6. Check that the real pool width divides every observed gap gcd. Swap the glyphs at source positions 5 and 6 for an isohistogram negative, forcing the original source-cell-zero glyph to become a singleton via gaps with gcd one. Independently verify the tiny residue condition on all three-symbol tapes of lengths 0–6 for widths 2–5. Cap at 120 seconds in one process.

### Follow-up 4 results

The exact full-panel counts ranged from 66 to 76 forced singleton labels across routes with the leading 66 kept and 61 to 73 with it dropped. Thus all 120 route–frame settings contradict a 30-pool position tag even if chart, block sizes and tag assignments are free within the declared model. For example, under reused SALT with 66 kept, label 1 has source gaps 41 in W1 and 59 in W2. A shared pool width must divide both. All 60 arbitrary-naming plants passed, the planted glyph was flagged in all 540 histogram-preserving damaged bodies, and all 13,116 tiny residue checks agreed. [Keep-66 witnesses](../../results/work/W159/residue_singletons_keep_66.json) · [Drop-66 witnesses](../../results/work/W159/residue_singletons_drop_66.json)

### Follow-up 5 as fixed before running

Recorded at 2026-12-03T19:39:03Z. The Eye-matched shuffles inherit the count obstruction, so add a second readability control that passes the tags. For one packet each under SALT/reused/occurrence, SAMPO/reversed/position, MAGNUMOPUS/reversed/occurrence and TRUEKNOWLEDGE/reused/position, shuffle the words of the nine authored bodies with `Random(20261203159 + 400000)` in that order. Keep the whole word multiset, exact character histogram, space count and length of each authored body. Encode with the supplied setting, accept the first changed word order with zero adjacent ciphertext doubles, and cap rejection sampling at 10,000 attempts per body. Require all 36 outputs to pass exact inversion and independent physical replay. Read all 36 in full against the unchanged two-bodies-plus-continuation bar. A qualifying control would show that readability needs adjudication even when tags and preservation checks pass. No Eye input or new language scorer is used. Cap the runner at 120 seconds in one process.

### Follow-up 5 results

All 36 controls preserved the word and character histograms, passed the no-double constraint and replayed exactly. The largest rejection count was 72. I read all 36 decoded strings verbatim. Ordinary words and short phrases survived, but no full body or sustained passage was coherent. [Readability-control receipt](../../results/work/W159/readability_controls.json)

## Limits

The registered literal screen decides the supplied title, chart, tag and framing menu. The count certificates extend that scope only under their stated tag rules and bodywise permutations. The free-chart position result still assumes a shared partition, one constant bijection per body and pool, and one of the tested exterior routes. Other frames, dynamic pools, skipped or reset emissions within a body, non-bijective tags and unrelated transpositions remain open. The supplied plants repeat the same authored source across settings and serve as implementation controls. Only 24/144 primary plant bodies happened to have no doubles. The separate shuffled-word controls isolate readability when no-doubles, all tags and exact replay hold. All checks completed within their caps and received no owner gate credit.

## Next

No additional W159 run is warranted. More title orders leave the registered count obstructions intact, and further break-profile work needs source-rank anchors that the Eye bodies do not supply. The five follow-ups exhaust the useful variations inside this item before the planned hour.

WORK_SUMMARY id=W159 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
