# W086 — Test uniform-pupil glyphs as terminal markers (Codex worker, GPT-6.2 Sol, 2026-12-03T11:51:33Z–2026-12-03T12:03:02Z UTC)

## Result

Zero of nine final glyphs belong to the uniform-pupil class. The exact orientation-matched upper-tail probability is 1.000, and the four-label planted ending passes.
Only two panels have a class member in the last eight cells. No common trailer length reaches more than two panels anywhere after index 24.
The physical closing-row and three two-equal-pupil tests also give no enrichment lead. A class marker at the canonical endpoint is absent in all nine panels, and no decoding was attempted.

## Test as fixed before running

Protocol recorded 2026-12-03T11:53:02Z. W086 and checker I2209-3 pose a visual-class delimiter that can vary in literal glyph value. Targeted searches of `notes/IDEAS.md`, `data/research-map.json` and `notes/EYE_FACTS.md` found the shared-closing tests ENDFIELD1844/1845, endpoint formulas FRAMESUM1831/1833 and TRAILER1960, and a forward terminal-padding result. W048 in the queue tests literal agreement. These use cross-panel equality, endpoint formulas or framing, respectively. The exact uniform-pupil terminal-count test did not turn up.

- **Inputs.** `data/derived/trigrams.csv` in canonical E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Use zero-based indices strictly greater than 24 in every eligibility pool. The terminal cell is the final canonical cell in each panel. Use `data/derived/messages.json` physical rows for independent verification. `scripts/corpus.py` documents the convention and provides a read-only loader and triangle routine. Its normalization entry point writes outside the work item, so it is outside this run.
- **Fixed class and statistic.** Prespecify `000`, `111`, `222`, `333`, `444` (base-five values 0, 31, 62, 93, 124). The sum of observed memberships at the nine final cells is the statistic. Only labels present in the relevant data contribute counts. Check literal digit equality against base-five conversion of every record and replay the equality predicate using numeric membership.
- **Primary null and rule.** One independent uniformly drawn eligible cell in each panel, with the same stored up/down triangle orientation as its terminal and the terminal itself eligible. If panel i has mᵢ hits in nᵢ eligible cells, the exact upper tail is the inclusive coefficient sum from the observed hit count through nine in ∏ᵢ[(nᵢ−mᵢ)+mᵢz], divided by ∏ᵢnᵢ. Primary menu size one. At least four hits and p ≤ .05 is a lead. Fewer than four closes the stated terminal-count prediction. Four or more at p > .05 is descriptive. The null is conditional on the in-panel eligible positions and assumes independent pseudo-ends across panels.
- **Controls.** Use nine synthetic panels of lengths 60 through 68 with alternating stored orientation, row-pair IDs from floor(index/12), and a repeated cycle of legal nonmember values 1, 7, 13, 30, 32, 92, 94. Plant 000, 111, 222 and 333 at the first four terminals, then in a matched packet move those glyphs to 12 indices before their respective terminals, restoring the terminal background. Both have equal class counts in the matched pools and no adjacent repeats. The terminal control must flag with four hits. The middle control must yield zero and p=1. A three-terminal replay on the same first three planted panels must stay below the hit bar regardless of its tail. Check the theoretical predicate across all 125 values.
- **Independent replay and secondary control.** Reconstruct the physical triangles from the row coordinates in `messages.json`, check each cell is consumed exactly once, and compare the resulting indices, orientations, row pairs, glyphs and values against CSV. Recompute the exact tail from the 512 binary inclusion masks with rational arithmetic. Two descriptive sensitivity pools keep the same statistic: admit index 24 in the primary pool, and, separately, keep index >24 but restrict to the last cell of each physical row pair with the terminal orientation. The latter asks if ordinary physical row endings provide a different baseline. These are robustness diagnostics, with no extra opportunity to call the primary result a lead.

### Follow-up A — Allow up to seven trailer cells

A uniform glyph could be followed by a short trailer. Use the same class and predeclare widths 2, 4 and 8. For each panel draw one uniform pseudo-end whose entire preceding width-eight window, including the pseudo-end, starts after index 24 and has exactly the terminal eight-cell orientation pattern. The true end is eligible. Narrower windows are nested suffixes of this same draw. For each width count panels containing at least one member. Compute inclusive marginal upper tails and an exact joint min-p adjustment across the three widths using the panel counts in four categories (closest marker in last 2, last 4 only, last 8 only, absent). Grade a lead only if a width has at least four hits and the joint probability of any width meeting that hit bar and attaining a marginal tail at least as small is ≤ .025. Report the individual panel positions. Independently enumerate the 4⁹ category selections. Controls move the first four markers to fixed distances 1, 2, 4, 7 from their ends, and to distance 12 in a separate packet. The former must register 1, 2, 4 panels at widths 2, 4, 8 and flag at width eight, the latter none. No larger width or offset is eligible for a lead.

### Follow-up B — Allow one exceptional pupil

The adjacent visual classes are exactly two pupils equal, at canonical digit positions 1=2, 1=3 or 2=3, with the third different. Use the primary orientation pools and the count of true terminal hits for each class. Treat each cell as one of the three classes or other. Use exact inclusive tails and the same three-test joint min-p rule as A, with at least four hits and a family-adjusted probability ≤ .025. A and B therefore charge a combined six follow-up settings across two families. Replay by enumerating the 4⁹ selections and check the equality partition over all 125 values. For each class plant four distinct labels of that class at the first four terminals over a cycling all-distinct background `(7, 13, 19, 27, 38, 42, 59)` and move them to distance 12 in its matched middle control. For controls, form labels by putting an exceptional pupil of value `d+1` in the required position and assigning the other positions `d`, for d=0 through 3. Reject an implementation if the intended terminal class fails to flag or any matched middle control flags. The all-distinct background has no positive two-equal class memberships. Two inconsistent background examples in the draft were corrected to preserve the stated all-distinct control before any run.

### Follow-up C — Allow the final physical row pair and bound the trailer

Recorded 2026-12-03T11:57:03Z after the primary and A/B results and before deriving the new row-prefix pools or scanning all tail distances. Use the same class. A maker working from the display could put the marker anywhere in the final physical row pair. For each panel take its final row pair of width w in canonical cells. The null pools the first w cells of each physical row pair, including the final one, if all w indices are >24 and their orientation pattern matches the final pair's. Count panels with a marker anywhere in the resulting window. Compute the inclusive exact upper tail from one independent row choice per panel. This exploratory seventh follow-up setting clears a numerical bar only with at least four hits and p ≤ .05/8 (one primary and seven follow-up comparisons). A crossing would need confirmation after this sequential extension. Use the nine deterministic panels above with labels 0,31,62,93,124,0,31,62,93 at all nine ends versus the same labels at distance 12. The end plant must hit 9/9, clear the numerical bar and retain its exact null under the move. The middle control must hit 0/9. Reconstruct the pools and exact coefficients independently.

For arbitrary trailer length, compute deterministic feasibility bounds without a rarity score. For each panel find the minimum backward distance d from its final cell to a uniform glyph strictly after index 24, or record that none exists. The fourth smallest minimum bounds any rule allowing body-specific trailer lengths with markers in four panels, and the maximum bounds an all-nine rule when every panel has a member. Also compare fixed d across panels throughout the eligible body to ask whether a single common length could hit four or nine. Count at most once per panel at each d. These are compatibility checks over every possible eligible offset, with no significance claim or data-selected marker class. Replay the search by counting all eligible uniform indices after transforming them to end-relative coordinates. The staggered and middle-only plants must give four-panel minima 7 and 12 and must distinguish a shared distance (12 in the middle plant) from variable lengths (no shared four-hit distance in the staggered plant).

### Follow-up D — Quantify sensitivity to partly marked panels

Recorded 2026-12-03T11:59:49Z, after the Eye screen and before evaluating these calibration numbers. Hold each of the eight tests' original null pools, hit bar and tail cutoff fixed. From its exact null distribution derive the least score in its support that would attain a lead or, for C, clear the exploratory bar. In every size-four and size-six subset of panels with a nonempty eligible marker pool for a given setting, force the selected panels to draw an eligible hit. Leave all other panels at their original conditional null. Compute exactly the probability of reaching the frozen critical score. Summarize the minimum, mean and maximum across subsets, the number of feasible subsets and the maximum eligible marker support. Verify from the original Bernoulli factors using the distribution conditioned on the selected panels all hitting. Use three numerical cross-checks: forcing at least the critical number is certain; forcing no panels recovers the null rejection probability; a tiny heterogeneous case with seven panels, threshold five, and four planted panels can be checked as one minus the product of the three remaining failure probabilities. This post-screen sensitivity diagnostic can qualify the scope of negatives. It does not provide new Eye p-values or simulate an encoder or a fresh ciphertext.

## What was run

Run in the following order from the repository root. All five scripts use the Python 3.9.6 standard library. The plants and exact enumerations require no random seed. The two corpus inputs were only read. Total program runtime was about 14 seconds, including the independent replay.

| Command | Work | Receipt |
| --- | --- | --- |
| `python3 -B scripts/work/W086/terminal.py` | One primary setting, two sensitivity pools, 125 theoretical triples and three nine-panel controls | [terminal.json](../../results/work/W086/terminal.json) |
| `python3 -B scripts/work/W086/followups.py` | Three trailer widths and three two-equal classes, with eight nine-panel controls | [followups.json](../../results/work/W086/followups.json) |
| `python3 -B scripts/work/W086/geometry.py` | One physical row-pair setting, 112 possible common trailer lengths and four control measurements | [geometry.json](../../results/work/W086/geometry.json) |
| `python3 -B scripts/work/W086/replay.py` | 3,108 physical pupils, 1,036 CSV cells, nine exact binary distributions and ten exact joint distributions | [replay.json](../../results/work/W086/replay.json) |
| `python3 -B scripts/work/W086/sensitivity.py` | Scores needed to pass the eight frozen tests and two exact calculations on each of 1,456 eligible forced subsets | [sensitivity.json](../../results/work/W086/sensitivity.json) |

The replay independently assigns each physical pupil to a triangle from its row parity and column residue. It compares all coordinates with the JSON geometry and every reconstructed field with the CSV. It enumerates 512 masks per binary distribution and 262,144 category selections per joint distribution, including zero-weight selections. The replay agrees on all 112 common-distance counts.

## Results

### Primary and physical replay

Three of the five theoretical labels occur. The full corpus counts of `000`, `111`, `222` are 6, 11, 19. Strictly after index 24 the counts are 6, 11, 13 in 811 total cells. The primary pools retain 13 class members in 408 orientation-matched cells. All nine terminal glyphs were checked against the physical triangles.

| Panel | Final index | Stored orientation | Final glyph | Matched members / cells | Nearest uniform glyph | Distance before end |
| --- | ---: | --- | --- | ---: | --- | ---: |
| E1 | 98 | up | `143` | 1/37 | `111` at 89 | 9 |
| W1 | 102 | up | `033` | 2/39 | `222` at 99 | 3 |
| E2 | 117 | down | `114` | 0/47 | `000` at 78 | 39 |
| W2 | 101 | down | `031` | 2/39 | `111` at 75 | 26 |
| E3 | 136 | up | `044` | 1/56 | `000` at 128 | 8 |
| W3 | 123 | down | `240` | 2/50 | `000` at 77 | 46 |
| E4 | 118 | up | `034` | 2/47 | `111` at 92 | 26 |
| W4 | 119 | down | `110` | 2/48 | `111` at 114 | 5 |
| E5 | 113 | down | `131` | 1/45 | `111` at 97 | 16 |

The terminal result is **0/9, exact upper p = 1.000**, with 0.29389 expected hits. Zero has probability 0.74079 under the frozen null. Four or more would have had probability 0.00010350. Admitting index 24 yields the same zero hits and expected count 0.29070. Matching only physical row-pair ends also yields zero, with expected count 0.20000. Four of those nine edge pools contain only the true end, which limits that sensitivity pool.

The four synthetic endings are `000`, `111`, `222` and `333`. They flag with p = 0.00000854964. The matched middle plant gives 0/9 and p = 1 with the same null coefficients. The three-ending control gives 3/9 and p = 0.00016244, below the required hit count.

### Follow-ups A–C

| Setting | Panels hit | Expected | Marginal upper p | Panels at the true end or in the true window |
| --- | ---: | ---: | ---: | --- |
| Uniform in last 2 | 0 | 0.722 | 1.00000 | — |
| Uniform in last 4 | 1 | 1.422 | 0.79274 | W1 |
| Uniform in last 8 | 2 | 2.630 | 0.79794 | W1, W4 |
| Terminal 1=2 only | 2 | 1.538 | 0.47240 | E2, W4 |
| Terminal 1=3 only | 1 | 1.166 | 0.71874 | E5 |
| Terminal 2=3 only | 2 | 1.486 | 0.45490 | W1, E3 |
| Uniform in final physical row pair | 3 | 4.000 | 0.87037 | E1, W1, W4 |

None reaches the four-hit bar. The trailer pools contain 376 matched eight-cell windows. The staggered trailer control gives 1/2/4 hits across widths 2/4/8 and adjusts to p = 0.00047619 at width eight. The distance-12 control hits none. Each two-equal plant flags its registered class at adjusted p = 0.00000854964. All three matched middle controls stay at zero. The final row-pair control hits nine ends at p = 0.0000762079 and the matched preceding-row control hits zero.

If trailer lengths may vary by body, the smallest allowable maximum is **9 cells** for four panels and **46 cells** for all nine. Each is a necessary bound and is attained by choosing a nearest member separately in each relevant panel. A single common trailer length yields at most **2/9 hits** across all 112 eligible distances. The only ties at two are distances 26, 66 and 76. The staggered and middle-only controls reproduce the four-panel minima 7 and 12, and only the distance-12 control permits four hits at a common distance.

### Follow-up D

The primary reaches its bar with four forced hits. Eight panels have eligible primary hits, and all 70 allowed four-panel subsets pass with certainty under the calibration. The wider pools change the power substantially.

| Setting | Least passing score | Four forced, power range | Six forced, power range |
| --- | ---: | ---: | ---: |
| Terminal uniform | 4 | 100% | 100% |
| Uniform in last 2 | 4 | 100% | 100% |
| Uniform in last 4 | 5 | 43.7–68.2% | 100% |
| Uniform in last 8 | 6 | 27.9–60.8% | 100% |
| Terminal 1=2 only | 5 | 51.9–68.0% | 100% |
| Terminal 1=3 only | 5 | 36.1–61.5% | 100% |
| Terminal 2=3 only | 5 | 44.1–71.2% | 100% |
| Uniform in final physical row pair | 8 | 1.6–14.8% | 6.3–44.4% |

Conditional-mask enumeration agrees exactly with every power calculation. No candidate plaintext was generated.

## Limits

The zero and the offset bounds are finite corpus facts for the uniform-pupil class under the canonical reading. The upper tails and conditional power use independent pseudo-end selections across panels. Related panels could violate that assumption. The count of observed hits suffices to decide the prespecified primary without the assumption.

The orientation-based rules condition on the archived corpus and the declared coordinate grouping. The exploratory row-pair test has low sensitivity to partial marking, and the trailer bounds allow arbitrarily chosen body-specific offsets once their required distances are admitted. Other visual classes, compound markers and framing changes remain open. No key search or planted recovery gate was run.

## Next

None within this item's scope. The canonical endpoints, short trailers, physical closing rows and every eligible common trailer length are covered, and the power audit quantifies the partial-marker cases. Testing a new visual grammar or traversal requires a separate prediction.

WORK_SUMMARY id=W086 verdict=NOTHING readable=no gate=none eye_data=yes minutes=11
