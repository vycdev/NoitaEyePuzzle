# W227 — Read physical pupil roles through paired Morse letters (Codex worker, GPT-6.2 Sol, 2026-12-04 02:32:08–03:02:10 UTC)

## Result

None of the 450 fixed single-pupil charts produced a complete Morse body.
Separate up/down charts and relative-pupil charts produced partial passes, at rates the matched shuffles also reached. Every partial parse failed the Playfair pair rule.
The positions of the dividers alone rule out all three four-mark menus, even with clipped ends or reversed reading.
Allowing decimal Morse rescued twelve all-nine outer fragments. None produced a complete nine-body parse and none had legal inner pairs.
This closes the stated geometric menus. No readable Eye text or recovery-gate result emerged.

## Test as fixed before running

Frozen at 2026-12-04T02:33:21Z. Exact inputs are `data/derived/trigrams.csv` for the first implementation and `data/derived/messages.json` plus the CSV for physical replay. Use the canonical triangle reading and E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Drop raw index 0 only. Expected body lengths from fact 1 in `notes/EYE_FACTS.md` are 98, 102, 117, 101, 136, 123, 118, 119 and 113. Each glyph emits exactly one role from one fixed coordinate in the ordered three-pupil tuple, with the same chart in all bodies and both orientations. Enumerate all 150 surjections of the five direction values to dot, dash and divider on each coordinate, for 450 declared projections. Keep identical effective projections in the census if the observed directions make any of them coincide.

Split at each divider. A complete body has at least one standard A–Z Morse letter, a divider immediately after every letter, no empty tokens, and no trailing marks. A–Z only. Check complete plain Morse and even length as separate stages. For each all-nine even projection, try the two literal Playfair squares, MAGICK and KOLMISILMÄ, formed by NFKD folding to A–Z, folding J to I, then retaining the first occurrence of each character in the keyword followed by the alphabet. Group raw inner letters in aligned pairs starting at body letter 0. Fold inner J to I for the square, reject pairs equal after folding, and never remove apparent padding. Inverse Playfair shifts same-row letters left and same-column letters up, with standard rectangle corners otherwise. On replay, the canonical 25-letter square emits I. An observed Morse J therefore fails exact replay if the canonical square emits I there. The outer alias index is the zero-based rank of the observed full trigram in the sorted bank of 0–124 base-5 triples that emit its role at that position. Re-encode the padded plaintext through Playfair and Morse and use those exact observed indices to reproduce the outer glyphs, including independent physical-cell and CSV checks. Alias indices are side information for round-trip verification.

A readable lead requires two complete coherent English or Finnish bodies, coherent continuation in at least one other body, and exact replay of all nine under one setting. Read every complete nine-body output, including plain-Morse controls. Partial parsing and accidental words earn no credit. If no all-nine even projection exists, no inner chart is applicable and the finite primary scope fails. For diagnostics, report per-body admissible counts, best numbers of complete bodies under any single projection, and all-nine counts. Compare both best-completion scores to their own menu-wide inclusive plus-one upper tails in the 39 shuffles. These descriptive tails do not replace the literal readability rule.

Input guard correction at 2026-12-04T02:40:38Z. The CSV guard incorrectly expected glyph 66 at raw index 0. Inspection of the two leading values confirmed that 66 is at raw index 1 in every panel. Raw indices 0 are 50, 80, 36, 76, 63, 34, 27, 77 and 33. The guard now checks raw index 1. The first Eye invocation stopped before projection. The frozen raw-index-0 trim, parser and scoring rule are unchanged.

Qualification precedes opening the Eyes. Generate 24 synthetic nine-body carriers at published body lengths from reproducibly sampled English or Finnish sentence templates, legal Playfair padding, and random no-double aliases from all 125 glyphs. Balance 8 packets per coordinate and 2 per coordinate × keyword × language. For each carrier, generate one matched odd-token control by replacing one inner mark of an early 3/4-mark token with a divider in a designated body. Generate one matched malformed-run control by replacing a divider between short letters with a mark to create an overlength run in that body. Keep nine lengths and raw no-double structure, with one changed glyph per control. Rotate the edited panel by carrier index. Require all 24 supplied projections to survive and decode/replay all nine at the exact padded source, the odd controls to remain complete plain Morse but fail even parity at the supplied projection, and the malformed controls to fail plain parsing there. Report whether any other projection survives the controls.

Pre-Eye qualification correction at 2026-12-04T02:35:39Z. The first English template generator exhausted its 4,096 draws on the first 98-glyph body. Broaden the templates with optional time phrases so the same length targets remain reachable. Preserve the seed, cap, balance and all scoring rules. The first attempt produced no completed packet and no Eye run.

A second pre-Eye correction at 2026-12-04T02:36:23Z also makes the English adjective optional and adds shorter English and Finnish place phrases. A separate template-only pilot showed that the previous template left several target lengths unreachable or too rare. Use the same qualification criteria, lengths, seed and draw cap.

Pre-Eye source protocol at 2026-12-04T02:37:13Z. English under KOLMISILMÄ reached the draw cap for length 98. Enumerate the finite sentence template catalog once per language and keyword, add English adjective-of-state sentences for the shorter lengths, and sample uniformly from exact-length catalogs without reusing a sentence. An empty catalog is a qualification failure. The first catalog lacked Finnish 98-glyph examples under KOLMISILMÄ, so at 2026-12-04T02:39:16Z apply the same adjective-of-state and optional-adjective expansion to Finnish. No change to balance, the planted chart, the two controls or the Eye decision rule. The Eye inputs have not been opened.

For the Eye comparator, shuffle each body's suffix from body index 24 separately, keeping the first 24 body glyphs, lengths and exact body histograms. Sample uniformly by rejecting permutations with adjacent doubles, including the join. Draw 39 nine-body packets and apply the same 450-projection menu. Deterministic independent Python RNG seeds are 227120401 for carriers and 227120402 for shuffles. Cap each null body at 10,000 attempts and report UNKNOWN if exhausted. The finite source catalog above supersedes the original 4,096-draw source cap. Reuse the A–Z table from `scripts/tier1_morse.py` and the physical reconstruction in `scripts/work/W086/replay.py`. Verify the parsing and inner transform by different implementations.

Prior overlap was checked with targeted Morse, Playfair and I2141-2 searches in `notes/IDEAS.md` and `data/research-map.json`. A01 tested center-delimited, flattened physical directions with row or message framing and a language score. A06 and A07 tested relative turns and gap durations. The I2141-2 checker also rejected a separate assumption that all 246 repaired copy ties preserve one role. W227 adopts none of those ties and tests the previously unrun combination of one physical coordinate per triangle, strict terminated Morse, even inner counts and two fixed Playfair charts. The first-divider constraint and distinction between raw glyph adjacency and projected syntax follow F2141-16/-18/-19. See [check](../check/CHECK_2141.md) and [gathering note](../gather/GATHER_2141.md).

## What was run

The Python stages were run from the repository root with `python3 -B` (Python 3.9.6). Only the two named Eye files supplied target data. The W086 physical replay rebuilds triangles from JSON rows and checks the declared geometry, digits and numeric CSV independently.

| Stage | Scripts in `scripts/work/W227/` | Main / replay seconds |
|---|---|---:|
| Qualification | `screen.py qualify`, `replay.py qualify` | 13.47 / 2.42 |
| Fixed-coordinate Eye trial | `screen.py eyes`, `replay.py eyes` | 0.82 / 1.00 |
| Split by triangle orientation | `oriented.py`, `replay_oriented.py` | 6.51 / 11.16 |
| Pair admissibility in partial parses | `pair_factor.py`, `replay_pair_factor.py` | 3.12 / 6.87 |
| Minimum role changes | `distance.cpp`, `distance.py`, `replay_distance.py` | 12.36 / 27.25 |
| Pupil-pair relations | `relations.py`, `replay_relations.py` | 23.20 / 67.64 |
| Divider certificate | `divider_certificate.py`, `replay_divider_certificate.py` | 3.77 / 36.46 |
| Decimal Morse factors | `decimal_morse.py`, `replay_decimal.py` | 6.21 / 44.02 |
| Decimal factor pairs | `decimal_pairs.py` with both parser routes | 1.83 |

Build the distance executable as follows, recreating the output directory if needed.

```sh
mkdir -p generated/work_W227
TMPDIR="$PWD/generated/work_W227" clang++ -std=c++17 -O3 -Wall -Wextra -Wpedantic scripts/work/W227/distance.cpp -o generated/work_W227/distance
python3 -B scripts/work/W227/distance.py
```

The primary and orientation-matched nulls each comprised 39 nine-body packets. Every body accepted a histogram-preserving, prefix-24, no-double shuffle. Rejection sampling took 1–26 draws per body (1,003 total) in the primary cohort and 1–19 (1,008 total) in the orientation-matched cohort. Follow-ups 2–7 reuse the matching packets where their frozen settings specify those cohorts. They are correlated checks.

### Follow-up 1 — Separate up- and down-triangle projections

Fixed at 2026-12-04T02:41:09Z after the primary found no complete plain-Morse body under any projection. Read the same raw-index-0-trimmed bodies. Permit different fixed coordinate and role assignments for the two physical triangle orientations. Cross the 450 up choices with the 450 down choices for 202,500 joint settings. No body-specific settings. Retain the same grammar, pair rule, two keywords, exact replay and readable-text requirement.

Add a framing diagnostic that treats each body as a contiguous factor of a legal letter stream. The captured interval may start or end inside a letter. Require its interior terminated tokens to be legal A–Z, and both edge fragments to be completable. There is no parity test on fragments. A factor alone earns no readability or cipher credit.

Enumerate the 75 divider-only choices per orientation (three coordinates times all size-1, size-2 and size-3 divider direction sets). Screen all 5,625 joint divider choices for no consecutive dividers and no five consecutive marks. For the strict test also require a terminal divider and no leading divider. Expand every surviving divider choice to all legal dot/dash splits and test the full alphabet. For the factor test, use only its two internal span constraints as filters before checking the tokens and both fragments. Report independent direct-window witnesses for the filter and serial-parser replay of every surviving setting.

Qualify using the 24 stored padded carriers re-aliased under different planted up/down choices, seed 227120403, using physical orientation patterns from the nominal panels. Rotate the altered body as in the main qualification. Rebuild the odd and malformed mutations under the new aliases and crop each legal wire from its first divider through the position before the last divider to exercise both open ends. Require the exact chart to recover all clean wires, the odd and malformed variants to fail the expected stage, and all cropped wires to pass the factor test while failing the strict test. Compare the Eyes against 39 new prefix-24 no-double shuffles that additionally preserve separate up/down suffix histograms. Use seed 227120404, independent of the primary shuffles, with the same cap and descriptive max-completion tail calculation. Report the factor tail as descriptive.

### Follow-up 2 — Test whether the partial passes carry glyph information

Fixed at 2026-12-04T02:44:13Z after the split-orientation menu reached two strict bodies or seven factors. For each accepted body and setting in that menu, compare its full wire with the nine orientation-only role assignments (one constant role for up, one for down). Count exact matches at body and packet levels and replay the failure witnesses. Under this counter-hypothesis, a wire can parse solely because adjacent triangles tend to alternate orientation.

Test a second necessary condition on each factor's fully delimited interior letters. Omit the material through the first divider and after the last divider. Require a nonempty interior with at least one full pair, no J in the canonical Playfair wire, and some alignment of consecutive nonoverlapping digraphs with no equal letters. The two possible pair phases are allowed independently per body because the earlier material is outside the factor. A strict body uses only the canonical phase and includes every letter. A factor without a complete pair supplies no admissibility credit. Use the same 202,500 geometry settings, both Playfair keys on any admissible strict output, and exact replay at the observed alias indices. Read and record distinct complete body outputs for the strict subset. Compare the maximum numbers of compatible bodies per setting against the same 39 orientation-matched null packets, with inclusive plus-one tails treated as descriptive. The original readability rule still requires all nine complete bodies.

Use the 24 cropped positive cases from follow-up 1. In one body per packet, take the earliest three consecutive complete interior letters whose total Morse width can be represented by three equal-width letters, searching bodies cyclically from the previously designated edit body. Replace them with three copies of E, I, S or H of the same total width. Re-alias the affected positions using the supplied settings, seed 227120405, and preserve no doubles. The modified bodies must keep complete Morse syntax as factors and fail both pair phases. Independently check the pair admissibility decisions using direct pair comparisons and the Morse tree.

### Follow-up 3 — Measure the minimum changes required by the paired grammar

Fixed at 2026-12-04T02:46:31Z after every exact strict and factor parse failed the Playfair pair condition. Keep every observed cell and the frozen framing. For each of the 450 original and 202,500 split-orientation settings, find the minimum number of role substitutions needed to reach a legal stream of complete A–Z Morse letters in consecutive legal Playfair pairs. The target grammar has J excluded, one terminal divider per letter and no aligned equal pair. Use one setting across all nine bodies and sum distances before minimizing. No insertions, deletions, plaintext scoring or corrected streams. This is a fixed-menu diagnostic. A positive distance certifies that fewer substitutions cannot rescue those projections, even before language or keys enter.

Compute the exact minimum with dynamic programming over two-letter boundaries. In the split menu, a divider-versus-mark grammar with lengths 1–4 and even letter count supplies a lower bound for each of the 5,625 joint divider choices. Expand every choice whose bound can tie or beat the best exact cost. Compare the minimum with the original 39 shuffles for the original menu and the 39 orientation-matched shuffles for the split menu. Use inclusive lower tails. The distance is descriptive, with no change to the literal lead rule.

Check exact costs against exhaustive enumeration on all length-4-through-7 ternary wires, and targeted J and equal-pair negatives. Verify zero distance on the supplied clean wires from all 24 plants, then independently verify the Eye minima using a run-state divider automaton and direct enumeration of the 600 legal pair words at each candidate boundary. Preserve scores and edit counts only. Stop with UNKNOWN on any unfinished distance cohort at the item deadline.

### Follow-up 4 — Try a role carried by the relation between two pupils

Fixed at 2026-12-04T02:50:47Z. The single-pupil split menu still requires substantial changes. Test the next local geometric feature: use one of the three ordered slot pairs, with the smaller slot first, and classify the pupils as both centered, first only centered, second only centered, parallel, opposite, clockwise quarter-turn or counterclockwise quarter-turn. Headings use the recorded up/right/down/left cycle. Reversing the slot order only renames classes already covered by all surjections. Enumerate all 1,806 seven-class surjections for each pair, giving 5,418 additional charts per orientation. Cross the resulting 5,868 choices per orientation and require at least one relation chart. There are 34,230,924 new settings and 180,999 new paired divider choices. Observe the same grammar, pair and exact replay rules, with the same open-factor diagnostic and inner pair condition as in the previous follow-ups. An all-nine exact pass is necessary for the literal lead, and the same readability requirement applies.

For each fixed divider choice compute its coverage on every two-cell and five-cell window. Intersect the choices that avoid consecutive dividers and cover every five-cell window with at least one divider. Check endpoints for strict parsing, then test every dot/dash refinement of remaining choices. Apply the full new menu to the 39 existing orientation-matched shuffles and report inclusive upper tails for maximum complete body counts. Run the independent scalar divider-mask replay on the Eyes and all nulls. Use the same 24 source packets for known-chart tests with re-aliased glyphs, seed 227120406. Balance the three slot pairs. Include both-relation and mixed unary/relation charts, one odd-token and one malformed-run variant per carrier. Require all clean carriers to remain admissible with exact replay and each error to fail its expected stage. Complete negative coverage closes only the declared feature menu.

### Follow-up 5 — Certify what can be ruled out from divider positions alone

Fixed at 2026-12-04T02:53:55Z. Intersect divider-only choices across the nine bodies for the original shared unary chart, split unary charts and relation-added charts. Ignore dot and dash identities, ignore ends and parity, and allow any marks within a nonempty run. Reject adjacent dividers and runs longer than a common bound. Census bounds 1–8. A zero count at a bound rules out every literal chart in that menu for any intact factor of such a stream, including whole-body reversal, which preserves both interior constraints. A survivor earns only binary feasibility. Never emit a textual reconstruction.

For bound four, report the smallest set of complete bodies needed to eliminate the joint menu, if any, and the shortest common prefix length that does the same. Exact minima must be checked by exhaustive body subsets and a separate scalar scan over divider placements. Compare the shortest-prefix statistic on the already frozen 39 matching shuffles for each menu. Interpret prefix ties as conditional on the fixed 24 glyphs, with no cipher claim from a prefix inside that conditioning.

### Follow-up 6 — Test the four surviving five-mark divider choices with decimal Morse

Fixed at 2026-12-04T02:55:47Z. Two split-unary and two relation-added divider choices survive when the maximum mark run grows from four to five. Test whether any dot/dash assignment on these shapes yields complete standard A–Z and 0–9 Morse in every body, with even token count as a separate test. Check the same all-nine factor rule with incomplete ends, allowing leading suffixes and trailing prefixes of any standard letter or digit. The original shared-coordinate menu has no divider candidate at this bound. This tests the alphabet extension only. The literal 5×5 Playfair charts have no numeral cell, so do not substitute a new key square.

Repeat the same full divider prefilter and all refinements for each of the 39 existing orientation-matched null packets. Report all-nine setting counts and inclusive upper tails as diagnostics. Qualify using all ten decimal Morse codes inside a terminated even-length sequence, valid fragments through decimal tokens, and malformed five-mark words from outside 0–9. Verify all admitted settings independently from physical glyphs and a separate digit table. If the four Eye shapes cannot yield a common legal factor of decimal Morse, stop expanding this task.

### Follow-up 7 — Check pairing on the surviving decimal fragments

Fixed at 2026-12-04T02:57:36Z. The split-unary menu yields twelve common decimal factors and no complete parse. For those settings and every all-nine decimal-factor survivor in the same 39 controls, check the necessary condition for a paired layer on the enlarged alphabet. Read only the completely delimited interior symbols and allow either digraph phase independently per body. A phase must contain at least one full pair and every such pair must use distinct symbols. Keep all A–Z and 0–9 names, with no I/J folding in an alphanumeric alphabet. One setting must pass all nine. A positive means only that the fragment grammar survives, with no decoder. Qualify on the clipped `ET0123456789` wire and on the same form with a fully captured `111` triple. Use independent extraction from physical glyphs and a direct positional pair comparison.

## Results

### Qualification and primary menu

The planted projection recovered and re-encrypted all 216 padded synthetic bodies. The independent replay checked 24 clean and 48 edited packets, all 248 recorded padding positions, all 88,573 ternary streams of lengths 0–10 and all 1,352 combinations of the two literal squares and one input letter pair, in both transform directions. The J test accepted J at the Morse stage and failed an attempted I re-emission at the original glyph indices. Twenty-one clean packets had exactly one all-nine projection, two had two and one had three. Parity-free parsing accepted each of the 24 odd controls, while even parsing admitted zero settings on any of them. The 24 malformed controls had zero all-nine plain or even settings.

Physical replay reconstructed 1,036 triangles and all 3,108 pupils, including the nine removed leading glyphs. Coordinate 0 used only four of its five direction values, yielding 378 distinct effective projections from the 450 declared settings. All nine bodies had zero complete plain-Morse settings and zero even-Morse settings. The 39 primary shuffles also had no individually complete body under any projection. Both inclusive upper tails were 40/40. The primary result therefore stops before the inner charts.

### Orientation and relation menus

The table gives the largest number of passing bodies under one setting. Parentheses give inclusive whole-menu upper tail counts out of 40 orientation-matched packets including the Eye observation. A factor can omit partial endpoint tokens.

| Menu | Declared settings | Strict plain | Strict even | A–Z factor | Pair-admissible strict / factor |
|---|---:|---:|---:|---:|---:|
| Single pupil, split up/down | 202,500 | 2 (35) | 2 (34) | 7 (34) | 0 (40) / 0 (40) |
| At least one relative-pupil chart | 34,230,924 | 3 (25) | 2 (35) | 6 (10) | 0 (40) / 0 (40) |

In the split single-pupil menu, E1, W1 and W2 each had 28 strict plain parses, and the same 28 in each were even. Under this menu I read all 84 distinct strict body strings. E1 and W1 had 9–18 aligned equal pairs apiece, and W2 had 4–10. None of those strings was eligible for a Playfair square. No accepted wire exactly matched any of the nine orientation-only assignments, so orientation alone is insufficient to reconstruct the partial parses. All 24 supplied split charts and their exact glyph aliases replayed, and the 24 odd, 24 malformed and 24 cropped variants reached their expected stages. The repeated-triplet controls passed Morse factor syntax and failed both pair phases in 24/24 cases.

The relation menu had strict plain counts of 800, 1,188, 56, 80, 0, 0, 84, 90 and 118 by body in natural order. No setting produced an all-nine plain, even or factor read. The separate scalar span replay covered all 39 shuffles and checked 24 supplied-chart witnesses, six each for unary/relation, relation/unary, different relation charts and one shared relation chart. Their 48 edited controls reached the intended stages.

### Exact substitution cost

| Menu | Minimum role substitutions across 1,027 glyphs | Null interval (minimum to maximum) | Inclusive lower tail |
|---|---:|---:|---:|
| 450 original projections | 132 | 121–138 | 28/40 |
| 202,500 split projections | 71 | 59–74 | 35/40 |

The original minimum was tied by three declared settings. Its body costs were 11, 15, 19, 12, 17, 15, 16, 14 and 13. The split minimum came from one setting with body costs 4, 8, 7, 7, 8, 7, 9, 11 and 10. Its divider grammar alone cost at least 15 substitutions. The exact branch-and-bound evaluation expanded 54 divider groups and visited 1,744 of the 202,500 exact settings. The independent proof checked all 75 original and 5,625 split divider choices and exactly reevaluated every eligible setting that could tie or improve the minima. The native recurrence passed all 3,240 short-wire enumerations, five targeted controls and the 216 clean body wires.

### Divider certificate and decimal extension

| Divider menu | Sizes of common feasible sets at maximum run lengths 1 through 8 | Earliest obstruction across common body prefixes at cap 4 | Inclusive lower tail |
|---|---|---:|---:|
| 75 shared single-pupil choices | 0, 0, 0, 0, 0, 0, 0, 0 | 9 glyphs | 40/40 |
| 5,625 orientation-split single-pupil choices | 0, 0, 0, 0, 2, 2, 2, 2 | 46 glyphs | 10/40 |
| 180,999 relation-added choices | 0, 0, 0, 0, 2, 2, 24, 26 | 46 glyphs | 27/40 |

At cap four every complete body alone excludes the primary menu. E4 alone excludes the split menu. The relation menu needs at least two bodies, and 13 such pairs suffice, including E1 with E3 and W2 with W3. The nine-glyph primary obstruction falls inside the first 24 glyphs retained in every control. At any length in this table the underlying binary constraints are invariant under reversal. The cap-four failure holds before enforcing the Morse codebook, Playfair or exact start and end marks.

At cap five, the two shapes in each menu expanded to 56 settings. The split menu had 12 all-nine decimal-Morse factors (15/40 upper tail) and zero all-nine strict or even parses. The relation menu had zero all-nine factors or strict parses. The independent decimal replay checked all 32 five-mark patterns. The primary fixtures rejected 22 non-decimal five-mark words and accepted 360 valid edge crops. Both phase checks rejected every candidate body from all 12 surviving decimal factors, even with A–Z and 0–9 as distinct inner names. No decimal survivor supports running a new inner chart.

Compact receipts are under [results/work/W227](../../results/work/W227/), including the exact primary and follow-up settings, the shuffle seeds, the 84 distinct partial strings and the independent replay reports.

## Limits

The test assumes one role per glyph and one chart shared across bodies. It covers the specified fixed pupil coordinates, orientation-specific choices and two-pupil relations. A different physical feature, position-dependent charts, grouped or fractionated streams, additional boundary roles or longer codes remain outside these menus. The divider certificate only uses bounds 1–8 and the absence of consecutive dividers.

The nulls condition on the observed histograms, no doubles and the first 24 body glyphs, with separate up/down histograms in the second cohort. Their tails are descriptive, with dependence across follow-ups. Exact alias replay is a consistency check with the aliases supplied by the observed glyphs. Synthetic known-chart round-trips earn no fitted recovery-gate credit. No fitted Eye key, exact Eye decoder or readable Eye text was obtained.

Depth work ended after the original test, seven focused follow-ups and independent checks. All four-mark divider menus failed even when sign, framing and direction restrictions were relaxed. The five-mark survivors failed pairing even with flexible phase and a larger alphabet. Further changes would require a new carrier rule or code family beyond W227.

## Next

No further run is indicated for these menus.

WORK_SUMMARY id=W227 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
