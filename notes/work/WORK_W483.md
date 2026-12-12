# W483 — Test the notebook warning across an explicit speech cue (Codex worker, GPT-6, 2026-12-12T01:48:59Z–2026-12-12T02:02:39Z UTC)

## Result
Neither the Finnish cue followed by the English warning nor its parity encoding fits any of the 29 complete row-pair breaks or nine starts after 66.
The warning alone fails even if the three English words can be separated by arbitrary gaps.
With a different sign cycle per letter and gaps between all six words, 40 placements survive. The shortest skips 49 signs, and shuffled packets typically give similar counts.
This closes the stated repeat-pattern prediction. It says nothing about whether the makers used bilingual text under a different encoder.

## Test as fixed before running

GATHER_2218 F2218-10 and CHECK_2218 identify the text on sheet 140. I2259-8 motivates sentences. Neither this wording nor a speech-cue test surfaced in targeted IDEAS and research-map searches. ROWLAYOUT_20261126 tested copy endpoints and forks, W099 tested tagged copies with previous-letter residues. Here the cue fixes which warning positions must repeat its signs. Known properties include no doubles, shared openings and 34 row-pair breaks. This is an all-nine compatibility screen, with no holdout or fitted key.

Use Batch 23 E, cross-check corpus.triangles on JSON rows against stored values, trigrams and CSV. Keep natural order, c0 outside, body 0 fixed at 66. At every physical row-pair change b put HAHMOVOISANOA at [b−13,b) and THISSEEMSDANGEROUS at [b,b+18), skipping incomplete payload spans. Also start the combined unit at body 1. No spaces, gap or punctuation. Compare partitions by first occurrence, enforcing both equality and inequality. Two patterns use bare letters or (letter, earlier count of this letter mod 2) from the cue start. Also restart parity at warning start with the same chart as a comparator. Plain is structurally impossible on no-double data but remains a positive control on unconstrained plants.

Count warning positions whose class occurs in the cue, requiring at least four and exact full equality. For each of three rules pool both placement types, at most one hit per distinct panel, never count multiple breaks twice. Rank lexicographically by panel count then total bound warning positions on passing panels, take max over rules. Also report separate placement counts. Distinct panels need not be statistically independent. For a lead require at least two panels for one primary pattern and both Holm-adjusted inclusive upper tails ≤.05. Include restart in null maxima, no standalone restart claim. Complete zero gives NOTHING, unresolved verification gives UNCLEAR.

Repeat full selection on N (999 independent within-panel uniform payload permutations with rejection of any adjacent equal values including 66 seam, c0 retained) and 999 independent cue permutations preserving its multiset, one order per packet with warning and eyes fixed. Python Random seeded by big-endian SHA256 of W483|arm|case, arms N and cue, cases 1..999, panels in E order. Use (1+#≥observed)/1000. Verify every decision by pair equalities, exercise each rule on planted charts and break a cross-language tie while keeping local partitions. No readable text inferred from a compatibility hit.

### Follow-up 1 — Separate the two halves and remove the boundary assumption

Fixed after the zero primary result. Scan every payload start for the 13-letter cue and independently every start for the 18-letter warning. Count full partition hits and weaker hits requiring only expected equalities (allow arbitrary class mergers). Test every within-panel ordered nonoverlapping placement pair with any gap, ignoring intervening signs. Retain all three fixed rules. For a stronger impossibility check, even discard the occurrence rule. A necessary condition for four bound positions under any common sign-to-letter chart is four warning cells with a sign previously seen for that same letter in the cue. Count that upper bound even allowing signs to stand for multiple letters. Then enforce that each sign belongs to one letter, with unlimited signs per letter. Also count the subset using ≤2 signs per letter. These relaxed hits are compatibility only. Zero rules out the respective exact condition, any survivor stays unresolved. No statistical promotion from these diagnostics. Replay by independent physical reconstruction and pairwise predicates, including primary placements. Check positives, split ties, merged classes and symbol capacity on synthetic examples.

### Follow-up 2 — Word separators, quotation marks and arbitrary inter-word material

Fixed after neither intact half met its internal ties. Keep all six words HAHMO VOI SANOA THIS SEEMS DANGEROUS intact and ordered in the same payload. Allow independently any nonnegative number of unscored glyphs at each of the five spaces, including the language switch, and arbitrary start and end. Ignore those glyphs in the occurrence clock. This includes single-space, colon and quotation encodings with distinct non-letter tokens as special cases. Test exact and equality-only compatibility for each fixed mode. Count local triplets, full sextuples and independent brute-force menu sizes by stars and bars. Give all hits with starts, and identify any exact ones on primary seams or opening. Zero closes those specific gap variants. A hit is compatibility only. Replay by joining required equal-sign pairs directly from the carrier, verify on small brute-force packets, full-size synthetic positives, and a cross-tie mutation. No score selection or additional p-value.

### Follow-up 3 — Does a larger sign repertoire rescue the six words?

Fixed after the arbitrary-gap warning failure. Keep the entire Follow-up 2 placement menu. Require at least four warning cells with their observed sign used for that same letter in the cue, and require no sign shared by distinct letters. Measure the minimum repertoire (maximum number of distinct signs seen for any one letter), first with arbitrary choices, then requiring each letter independently to cycle through its own distinct signs in a fixed order, either continuing all clocks or restarting all at the warning. Periods 1 through total letter count exhaust observable partitions as longer cycles have no new reuse before restart. Also test a common period. Count witnesses and panels, track exact ties and unscored gap cost. No preference for shorter gaps in the decision. Zero excludes that compatibility condition, any survivor is a counterexample to exclusion only. Do not infer language or fit a key. Independently enumerate by matching four cross-language positions before testing ownership and equality patterns, verify counts and individual survivors. Include arbitrary and cyclic synthetic positives and broken ties. This is a finite necessary-condition extension with no new significance claim.

### Follow-up 4 — Calibrate the flexible witnesses

Fixed after inspecting Follow-up 3. Descriptive only because the flexible models and metrics have now been selected. Repeat all six-word placements under unrestricted sign ownership per letter (each sign has one owner), continuous letter-specific cycles and restart cycles. For each report the number of placements with ≥4 bound cells, number of panels, and minimum total skipped glyphs (infinity for none). Compare high counts, high panel counts and small gaps to 999 fresh N packets and 999 cue shuffles (cut into 5/3/5 words), same generators with arms N4 and cue4. Use inclusive plus-one tails and Holm over all 18 comparisons. No upgrade of any post hoc tail to SIGNAL. Verify the accelerated count by full agreement on real placements, synthetic packets and at least one complete null panel per arm using the earlier ownership-first enumerator. An implementation discrepancy suspends interpretation until resolved.

### Follow-up 5 — How many local errors could matter?

Fixed after the gap analysis. At the 39 primary placements, compute the minimum number of glyph cells that must be treated as missing for the remaining partitions to agree, keeping the original tags and indices. This is a lower bound if four cross-predictions or no doubles must also survive. Use conflict-graph vertex cover and independently compute the same distance by maximum retained weight across disjoint partition-class pairs. Verify on all single-glyph corruptions of planted patterns. Separately allow one typed edit (deletion, substitution or insertion) independently on each side of the source, including zero edits. Use A–Z, Ä, Ö, Å and one new separator class, recompute tags from scratch, anchor the edited halves at a seam or the full edited unit at body 1, check all complete spans for exact equality and ≥4 predictions. Filter by each local partition, whose equality is independent of incoming parity, and replay local decisions by pair sets. Cross-check the product filter against unfiltered small synthetic menus with an insertion and deletion. Zero excludes these specific repair mechanisms. A positive is ambiguity only. No statistical claims or decoded text.

### Follow-up 6 — Can the primary two-panel test actually fire?

Correction to the Follow-up 5 prose and initial progress count. The unchanged script site list contains 38 placements (29 complete seams and nine starts). Five physical breaks are incomplete. Follow-up 5 ran that exact list and verified the omitted breaks would still be incomplete after one deletion. The “39” above was a hand count.

Fixed after seeing that both primary null histograms are point masses. Test end-to-end sensitivity using synthetic panels with Eye lengths and seam indices. For continuous and restarted parity separately, generate independent uniform 0..82 sign streams with fixed initial 66, excluding immediate repeats. Insert a random injective pattern at the first E1 seam and at W3 body 1, rejecting boundary repeats. Repeat both 999-packet nulls and full primary selection, retaining the primary eligibility distinction for restart. Break a single H tie in W3 and verify that the two-panel threshold then fails. Plain can only be positively tested off the no-double support and remains covered by the earlier controls. Use the same SHA seed convention with arm strings plant-MODE (case 0), N-MODE and cue-MODE. Verify both null tails by a second calculation using pair equality only. Call the assay sensitive to a perfect two-panel continuous plant if it clears the frozen gate for this statistical screen, with a matching restart diagnostic and the broken plants failing the panel threshold. This is a pipeline control, never a recovery gate. Also bound the number of compatible cue orders analytically on the actual eyes using the warning-only test.

## What was run

From the repository root, using the installed Python 3.9.6 standard library and Apple Clang 21. The shell lacked the unversioned Python command. The only build products were local temporary executables. No corpus regeneration, external source fetch or unknown-key solver was needed.

```sh
python3 -B scripts/work/W483/screen.py
python3 -B scripts/work/W483/blocks.py
python3 -B scripts/work/W483/words.py
sh scripts/work/W483/build.sh
python3 -B scripts/work/W483/replay.py
python3 -B scripts/work/W483/calibration.py
python3 -B scripts/work/W483/errors.py
python3 -B scripts/work/W483/sensitivity.py
```

Measured seconds in order excluding the build were 8.04, 4.61, 19.25, 29.11, 81.74, 6.02 and 29.40. The replay includes the ownership-first C++ scan (about 14 seconds). An initial independent restart plant check caught a replay comparison between first-position indices and raw residues. Comparing canonical partitions on both sides fixed it before accepting any cycle counts. The build uses the installed SDK explicitly. Files under `results/work/W483/` hold the corresponding summaries, all primary conflicts, all flexible hits and all calibration scores. Coordinates are zero-based body starts except conflict pairs, which are local to the 31-cell unit.

## Results

### Fixed placements

JSON physical triangles and CSV agree on all 1,036 cells. A separate base-5 reader of the rendered row stream reproduced the nine bodies and all 34 breaks. E2, E3, E4, W4 and E5 have only 14, 7, 15, 16 and 10 cells left after their last break. This leaves 38 complete placements and 114 pattern comparisons including restart. Neither half may wrap into another message.

| Rule | Classes | Equal pairs required | Warning cells determined by cue, relative to warning | Seam hits | Opening hits | Fewest missing required pairs |
|---|---:|---:|---|---:|---:|---:|
| Plain | 14 | 31 | 1,2,3,4,7,8,10,11,15,17 | 0/29 | 0/9 | 29 |
| Continuous | 22 | 10 | 1,4,10,15,17 | 0/29 | 0/9 | 9 |
| Restart | 19 | 15 | 1,2,3,7,8,10,11,15 | 0/29 | 0/9 | 14 |

The two continuous S predictions repeat the same cue class, so five positions give four distinct cue classes. Plain forces adjacent SS and EE. Under either parity convention the cue must tie (1,12) and (4,11), and the warning must tie (3,8), (4,17) and (5,13). The latter three checks are invariant to all incoming per-letter parity phases.

All three scores were (0,0). All 999 N maxima and 999 cue-order maxima were also (0,0), giving both raw and Holm tails 1. N took 34,469 panel draws including rejections. Pair-set comparisons agreed with the partition scorer on all 227,886 real and null decisions. The separate physical replay reproduced every missing and extra pair. Each of the three planted charts was accepted, repeated placements in a single panel counted once, and splitting any shared class on the warning side alone rejected the unit. No output was selected for reading. The supplied notebook words are test inputs.

### Follow-up results

1. **Intact blocks.** None of 910 cue or 865 warning placements satisfied even its required equalities. Among 32,050 ordered, nonoverlapping same-panel pairs, counts with 0, 1, 2 and 3 same-letter cross-bound warning cells were 26,883, 4,793, 356 and 18. None had four. Enforcing one owner per sign left 132, 25, 2 and 0 respectively. None used at most two signs per letter. This also handles offsets away from a physical break.
2. **Six intact words.** For payload length L, placing r words of total length d allows C(L−d+r,r) ordered starts. For parity the 1,657,891 Finnish triplets produced 143 equality-only hits including 106 exact (E3 47, W3 3, W4 56). The 1,431,636 English triplets yielded zero even with inequalities dropped. Each fixed rule therefore fails all 6,353,100,518 six-word placements. Extending charts word by word and joining allowed start pairs agreed, including short exhaustive checks and planted and damaged units.
3. **Changing sign counts.** Out of that same six-word menu, arbitrary choices with each sign owned by one letter gave 1,868 placements on nine panels with ≥4 ties (1,814 with four and 54 with five). The minimum total gap was 18 and minimum largest gap was six. Capacities 3, 4 and 5 accounted for 164, 1,556 and 148. Letter-specific continuous cycles left W2 2, E3 2, W3 34 and E4 2, all at exactly four ties. Of these 40, 38 need capacity four and two need five. None fits a common period or restarted cycles. The shortest continuous example starts its words at W3 (41,46,49,66,87,112), skipping 49 cells. Even the smallest maximum gap is 20. The cross-first replay grouped possible cue-word starts by which warning cells they predict, then checked ordering, sign ownership and residues. It reproduced every ownership-first tuple and grade. These witnesses are sparse selections of words, with no evidence about the intervening cells.
4. **Calibration.** The accelerated scan intersects pairwise word compatibility masks and verifies all distinct ties after pruning by an upper bound. It reproduced the full tuple list, synthetic controls and first E1 null in each arm against direct enumeration. Each of 1,998 packets repeats the entire gap search. Below are medians and inclusive raw tails. All 18 Holm values are 1. Restart had zero observed placements and the three corresponding tails equal 1 in each arm. TSV gap 999 denotes no qualifying placement.

| Metric | Eyes | N4 median | N4 p | cue4 median | cue4 p |
|---|---:|---:|---:|---:|---:|
| Free count | 1,868 | 1,521 | .288 | 1,746 | .421 |
| Free panels | 9 | 9 | .889 | 9 | .975 |
| Free minimum gap | 18 | 14 | .811 | 16 | .777 |
| Cyclic count | 40 | 39 | .492 | 33 | .424 |
| Cyclic panels | 4 | 5 | .829 | 4 | .722 |
| Cyclic minimum gap | 49 | 33 | .924 | 35 | .859 |

5. **Damage.** Conflict covers and independent disjoint-class matching agreed on every placement. At least 15 cells for plain, nine for continuous and 11 for restart must be ignored, even before requiring surviving cue links. The 798 distinct cue variants and 1,091 warning variants give 33,083,484 complete tests per mode on the 38 sites. No combination passed both local filters. Single-cell corruption controls and a small direct two-edit product check passed.
6. **Sensitivity.** The continuous plant scored (2,10) and the restart comparator (2,16), each correctly distinguished. All 999 maxima per null per plant were zero. Each raw tail was .001 and each adjusted tail .002. Damaging W3 left (1,5) and (1,8). Pairwise replay agreed throughout. On the actual panels, changing cue order cannot change internal warning ties. Thus zero of all 13!/(3!3!2!) = 86,486,400 distinct cue orders can work under the three fixed rules. The cue null's zero histogram follows exactly.

## Limits

These tests assume forward contiguous letters within words, one sign per letter occurrence, and the specified equivalence rules. The gap extension leaves each skipped sign ungraded and advances no clock for it. Stateful effects from intervening material, other language units and different reading directions remain unknown. Panel identities are distinct counting units, with shared openings and overlapping placements. The shuffled-packet comparison does not preserve the whole opening tree. No ciphertext was decrypted and no recovery gate was attempted.

## Next

None within W483. The warning-only contradiction covers every cue reordering and every between-word gap for the specified patterns. Relaxing to arbitrary letter-specific cycles already gives ordinary null counts. More variants would need independent evidence for a new encoder or wording. This is why the work stopped before the hour.

WORK_SUMMARY id=W483 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
