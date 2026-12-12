# W556 — Test the Red Dragon guide as a continuous inscription (Codex worker, GPT-6, 2026-12-12 15:24:24–15:57:26 UTC)

## Result
Neither encoding matched the quoted sentence or heading plus sentence in any of 194 trials.
The first and third THE in the sentence must repeat the same three glyphs. No such repeat occurs anywhere at the required distances.
After dropping all other text, 14 loose heading arrangements span all nine panels. All depend on shared openings and none preserves the quote’s parity.
This rules out the tested continuous English inscription. The puzzle remains unsolved.

## Test as fixed before running

Frozen 2026-12-12 15:25:18 UTC, before loading E. Batch 27 conditional crib rules. Source is the pair in notes/gather/GATHER_2259.md F2259-9, S2259-11, limited by notes/check/CHECK_2259.md to the attested English joke, with no inference about authorship of the Eyes. Use exactly

    LESSON TEN DEFEATING THE DRAGON
    THIS IS A STRATEGY GUIDE TO HELP YOU DEFEAT THE RED DRAGON THE SECRET SUPERBOSS YOU CAN FIND AT THE FIRE PEAKS AT THE END OF DISC FOUR

After uppercasing, spelling 10 and 4, and dropping punctuation, either keep one space at each break or remove all spaces. Scan the sentence S and heading plus sentence HS in every window starting at body clock ≥1 and fully inside a single payload. Also take H flush right, S flush left across each successive payload pair, no wrap. At the split the physical boundary supplies the word break. To cover the literal one-space reading as well, include one encoded separating space on either bank for spaced splits, counted in the same menu. No other gaps. Use ordinary character and (character, occurrence number mod 2), counting spaces like letters from excerpt start through joins. Compare partitions only. No fitted key, answer, naming or decode.

Use scripts/corpus.py via W483/screen.py inputs on data/derived/messages.json and trigrams.csv, check rendered rows independently, remove raw index 0, keep 66 at clock 0 outside payload, rank in ascending order. Natural E1,W1,E2,W2,E3,W3,E4,W4,E5. Recompute placements and tokens separately, compare first-occurrence codes and pair equality matrices. Record first contradiction by earliest later then earliest earlier index. Count independent repeat cells, all equal pairs and specifically aligned DEFEAT, THE (each occurrence), DRAGON pairs separately, including inequalities forced by parity.

Test 24 legal injected placements including ends and joins and 24 single broken bindings. Use alternating plants because SS makes the literal ordinary version illegal on a no-double wire. Check ordinary comparator separately on abstract partitions. Run total exact placements across the full menu against 999 N1 packets (uniform independent per-body payload permutations conditional on no doubles including the fixed head edge) and 999 whole-word controls (shuffle H then S independently, reuse both across menu, recompute parity). Use Python Random with big-endian SHA256(W556|arm|case), zero-based cases, N1 in E order. Inclusive plus-one upper tails, Holm .05 on the two, both required with ≥1 exact placement for SIGNAL. A hit alone means compatibility. Zero closes only the enumerated placements, infeasibility by length reported separately. Failed checks or unfinished cells mean UNCLEAR.

Targeted Red Dragon, defeating, F2259-9, mock guide, alternating homophone and occurrence parity searches of notes/IDEAS.md and data/research-map.json found no earlier guide test. W258 and W278 used other formulas, W483 used different bilingual cue and warning spans. Here the exact long sentence, cross-panel heading seam and repeated-stem constraints are the test.

### Follow-up 1 — loosen both the glyph rule and spacing

Fixed 2026-12-12 15:28:31 UTC after the primary and pair replay. This is a deterministic necessary-condition audit, no new statistical claim. For each of the 97 original placements, require only that equal ranks never occupy unlike characters. This relaxes every fixed disjoint homophone assignment regardless of frequency, phase or schedule. Record the number of disjoint conflicting pairs attainable (a lower bound on damaged cells), the first pair and the exact minimum cells erased to remove all such contradictions. Check via independent subset enumeration per rank. Also count same-token equalities missed even if different tokens may collide, and test the stem-only predictions ignoring every nonaligned pair.

Then take S alone (necessary in all primary framings), allow a free unconstrained glyph or no glyph at each of 27 breaks independently, all starts, same equal-rank implication on letters only. Check both spelled FOUR and a free one-cell numeral, also permit the SS of SUPERBOSS to be contracted. This covers extra renderings without fixing any numeral glyph. Count all feasible alignments and the complete unpruned denominator. Verify by reverse traversal, tiny brute force and legal plants with broken repeated-rank controls. A zero proves incompatibility in this relaxation, a survivor only limits the bound, no credit as a hit. No ranking or fitting keys.

### Follow-up 2 — what if the panel edge is inside the sentence?

Fixed 2026-12-12 15:31:14 UTC. Keep the four S variants and free word separators of Follow-up 1. Concatenate the nine payloads in the stated forward order, with no wrap. Permit starts anywhere, every possible seam including mid-word, and independent disjoint homophone alphabets by panel (check the equal-rank implication only inside a panel). This includes any single shared alphabet, and makes the heading unnecessary for a rejection. Count surviving masks with offsets, and separately those also consistent across panels. No statistical interpretation. Check forward and reverse enumerations, brute-force small cases and explicit boundary controls. Zero would reject the uninterrupted forward reading under even these freedoms, subject to the same letter order. Survivors would be checked against the original parity and ordinary partitions with literal separators, as diagnostics only.

### Follow-up 3 — arbitrary interspersed null glyphs within a payload

Fixed 2026-12-12 15:32:24 UTC. Drop the numeral entirely and contract SUPERBOSS to SUPERBOS. The resulting 102 ordered letters are a necessary subsequence of all four normalizations, even if a null glyph may occur anywhere, with any content and multiplicity. For each of nine payloads check existence of any increasing 102 indices with no equal-rank pair on different letters, irrespective of spacing or schedule. Reject only on complete exhaustion. Test the original 107 letters as well if a shorter embedding survives. This does not allow crossing panels. No keys inferred. Independent searches in opposite directions, short brute force, positive and negative plants. Budget 500 million visited nodes per direction and panel, with any cap UNKNOWN for that search. This is a feasibility bound only, no positive claim.

### Follow-up 4 — independent block certificate for hard subsequences

Fixed 2026-12-12 15:36:13 UTC while the two searches of Follow-up 3 were still running on E3. Use the same exact subsequence question, no relaxation of the final decision. For any direction that caps, partition the remaining wire into consecutive blocks of 15, ignoring cross-block equalities only in the pruning bound. Consume the longest possible text prefix in each block subject to earlier selected pairs and internal constraints. This upper-bounds attainable progress because a shorter prefix cannot improve the greatest index attainable after a block (delete the initial part of any feasible subsequence). Replay from the opposite end with a different block length of 13 if both directions capped. Check small brute force and the same controls. Cap each at 100 million outer nodes, UNKNOWN on exhaustion of budget. No inference from mere failure of a lower-powered search.

### Follow-up 5 — how often would the bindings have to reset?

Fixed 2026-12-12 15:37:29 UTC. Keep all original fixed placements. Allow a completely new partition per contiguous segment, either cutting freely between any two characters, or cutting only between words (on either side of an encoded space). Count minimum internal cuts required for ordinary and alternating partitions and for the relaxed implication from equal ranks to equal characters. Include the heading seam as an available cut at a cost of one like any other cut. If an internal word contradiction prevents word-only changes from ever working, report infeasibility. No significance claim. Verify by disjoint conflict intervals against independent shortest-path segmentation with fresh parity counts and by tiny exhaustive cut masks. This separates failure of one chart across components from local failures that remain even with independent charts.

### Follow-up 6 — minimum contradictions under flexible spacing and panel changes

Fixed 2026-12-12 15:39:54 UTC. Use the actual 28 words S and 33 words HS. Keep every forward placement crossing any payload edges as in Follow-up 2, allow 0 or 1 unconstrained glyph independently at every word break. Take the more permissive independent-panel version. Compute the global minimum erased letter cells (no shifting) needed to make every remaining same-panel equal-rank pair have the same letter. A positive minimum proves a tolerance bound, zero contradicts Follow-up 2. Minimize over starts and masks by branch and bound with a lower bound from disjoint remaining groups of words. Replay reversed with a different cost update and independent lower bounds. Check tiny brute force and legal plants. Count ties as alignments, no scoring, no decoding and no statistical claim. At 2 billion outer nodes per search mark any unresolved optimum UNKNOWN.

### Follow-up 7 — can the repeated words alone carry the inscription?

Fixed 2026-12-12 15:42:14 UTC. Retain only the ordered unbroken stems DEFEAT, THE, DRAGON, DEFEAT, THE, DRAGON, THE, THE, THE of HS, and the final six of these for S. Arbitrary intervening glyphs, including none, no guessed lengths or heading seam. Search the entire 1,018-cell forward stream with one shared chart, allowing stems to cross panels. This deliberately discards even ING, RED and other fixed letters. For ordinary and alternating separately, demand within-stem equality partitions and that the same letter occupies at most one or two distinct ranks respectively across all retained stems. No rank may serve unlike letters. This one-way filter frees all inter-stem phases, which is conservative. Count ordered nonoverlapping placements through each stage, including the first stage impossible if any. Stop at a zero. Also check the THE-only necessary condition by itself within individual payloads and pairs of consecutive payloads. Validate by independently intersecting positions of E (the two in DEFEAT must exhaust both parities), checking all pair constraints, tiny exhaustive enumeration and broken controls. Work cap 100 million attempted extensions per arm, UNKNOWN on cap, no statistical or positive interpretation of loose hits.

For Follow-up 7 the stage order for counting is both DEFEATs (one in S), then all THEs in reading order, then DRAGONs, with only the order/nonoverlap of already placed stems enforced at each stage. The first implementation adds stems and tests rank sets, the replay uses the E pair for candidate generation. In THE-only checks count four and five as well as shorter prefix totals. Broken synthetic controls are scored at the intended coordinates.

### Follow-up 8 — diagnose any loose stem survivors

Fixed 2026-12-12 15:44:26 UTC before inspecting any coordinates. Follow-up 7's HS alternating counts give 14 loose skeletons. For every surviving HS and S skeleton measure shortest covered span, involved panels, containment in one or two consecutive payloads, and compatibility with the actual excerpt's full occurrence parity restricted to the retained stems (space handling cannot affect letter phases). Separately check all inter-stem gaps against the original letter counts with zero to one space per break. Even in the free-text version bound the number of unobserved occurrences needed to explain successive parity flips by the actual gap length. Check survivors by independent coordinate generation and direct equality matrices. As a context control for the loose skeleton only, generate 999 additional N1 packets using arm skeleton, total HS and S skeleton counts for both ordinary and alternating, also with actual phase restrictions, with complete selection repeated. Record distributions, no new lead rule. No positive conclusion from a small count or an exposed relaxation.

### Follow-up 9 — certify the flexible HS minimum independently

Fixed 2026-12-12 15:47:08 UTC. Follow-up 6 gave a complete forward result but its reverse HS traversal hit the node cap and remains UNKNOWN. Recheck the forward optimum and all ties by exploiting panel independence. Factor every embedding at the payload edges into suffix, possibly a whole intermediate payload, and prefix. Split even inside words, accounting separately for a consumed separator on each side. Minimize each piece separately using pair frequencies and reassemble with additive costs and multiplicative tie counts, pruning any sum already over 19 (the forward upper bound). Verify the factoring on tiny panels against exhaustive masks, with legal planted checks. Budget 2 billion branch nodes across local piece searches, UNKNOWN on cap, no near-match interpretation.

### Follow-up 10 — are skeleton counts explained by familiar copying?

Fixed after the extra N1 control and the shortest coordinates, before these diagnostics. Loose alternating counts exceeded every head-only control, yet zero exact parity hits survived. Several THE coordinates suggest same-clock opening copies. Check all surviving skeletons for coincident THE triples (same three ranks, also record same body clock) and for use of any [0,24) cell. Separately count after excluding all stem uses of that region and after requiring distinct THE triples. Compare the unfiltered four counts and four actual-phase counts against 999 additional no-double within-panel shuffles fixing [0,24), then 999 fixing [0,24) plus all cells of every exact repeated three-rank window inside payloads anywhere (including within-panel repeats). Uniformly permute the remainder independently per panel with rejection. Report preservation and empirical ranges as diagnostics, not a new success rule. No SIGNAL without the primary exact hit.

### Follow-up 11 — shortest directly checkable obstruction

Fixed 2026-12-12 15:50:51 UTC before doing this reduction. For S, the first and third whole-word THE have matching T,H,E parity component by component (Follow-up 1). Test just those three required equalities, no inequality or other binding. Count every exact repeated triple at a separation allowed by the actual intervening text, including optional spaces at every break and unrestricted offsets on the entire 1,018-cell stream, with and without room for the rest. Check by direct windows versus triple index. For original placements also test individual aligned cells and find the smallest subset of the eight required THE-to-THE equalities under parity sufficient to reject all 97 placements in both encodings. Replay against physical ranks.

Finally find the shortest self-contained whole-word segment(s) of S that cannot occur anywhere under the independent-panel, 0/1 unconstrained separator and unrestricted disjoint homophone rule of Follow-up 2, without requiring any trailing or leading space for omitted text. Rank by mandatory letters then word count. Check all 406 nonempty word intervals, not a significance scan. Independently validate the minimal infeasible intervals in reverse and the surviving maximal neighbors by witnesses. This isolates an obstruction independent of framing and endpoints. Stop here if the conditional question has been answered across the stated and relaxed rules.

Follow-up 4 implementation check, 2026-12-12 15:53:08 UTC. The first block program assigned width 13 unconditionally to the reverse direction, even though only that direction capped. Keep that completed receipt and run the specified 15 on the same capped subproblem with the same 100 million cap. Both widths are exact pruning bounds. No reinterpretation of either original cap.

## What was run

Run from the root with the installed Python 3.9.6 standard library and Apple Clang 21 for the optional larger checks. The short certificate reads only F2259-9 and the CSV, converting the base-5 digits independently.

```sh
python3 -B scripts/work/W556/certificate.py
for task in guide replay relax edges resets short
do
    python3 -B scripts/work/W556/"$task".py
done
sh scripts/work/W556/build.sh
```

All new scripts are in scripts/work/W556/. The 14 result files total 360,811 bytes, largest 91,232 bytes. JSON receipts with matching base names are in results/work/W556/, except guide → primary and replay → pairs. The build script uses the local macOS Command Line Tools paths, compiles into generated/work_W556/ and runs subseq, bands, spacing, stems, skeleton, panels, copies and the width-15 check. Runtimes below are measured seconds per job, excluding compilation. Some jobs overlapped, at most two at once. Random arms for primary injections, glyph controls and word controls are respectively plant, N1 and words. Each control uses an independent seed, with shuffling in place on rejection. W483/screen.py supplies the validated inputs and first-position codes. W483/blocks.py reconstructs base-5 values from rendered digit rows. The new replay independently addresses triangle corners by CSV row pair and ordinal, enumerates windows by end index and compares explicit equal-pair sets. All 1,036 triangles agreed, leaving 1,027 body cells and 1,018 payload cells.

## Results

### Short certificate

Between the start of THE RED and the start of THE FIRE there are 4 T, 2 H and 6 E occurrences, counting the first THE and excluding the second endpoint. All three increments are even. Any heading changes the initial phases equally at both endpoints. Thus the same three consecutive ranks must recur in both encodings, even without the reverse implication from equal glyphs to equal tokens.

There are 42 intervening steps without spaces and 52 with spaces. Across the concatenated forward payloads the scan found **zero equal triples in 10,659 comparisons at distances 42 through 52**, even allowing triples to straddle panel edges. This includes every possible choice of which intervening word breaks consume a cell. It assumes the same token-to-glyph rule across both triples. Inside each primary placement both triples are in the sentence panel.

### Full partition check

S has 107 letters in 28 words. H adds 27 letters in 5 words. The longest single payload is E3 with 135 cells. The table counts positions before applying the two tokenizations. Each paired entry gives ordinary then alternating. A repeat cell is any cell with an earlier equal token, counted once. Cross pairs are equal-token pairs from opposite sides of the heading seam. The maximum found column counts all required equal pairs actually present at the best placement in that row, regardless of forbidden equalities.

| Frame | Cells | Positions | Repeat cells | Required equal pairs | Cross pairs | Maximum found |
|---|---:|---:|---:|---:|---:|---:|
| S letters | 107 | 84 | 88 / 72 | 381 / 167 | 0 / 0 | 8 / 6 |
| S spaces | 134 | 2 | 114 / 97 | 732 / 336 | 0 / 0 | 8 / 3 |
| HS letters | 134 | 2 | 115 / 98 | 630 / 285 | 225 / 111 | 11 / 5 |
| HS spaces | 166 | 0 | — | — | — | — |
| Split letters | 27 + 107 | 6 | 115 / 98 | 630 / 285 | 225 / 111 | 10 / 7 |
| Split spaces, boundary alone | 31 + 134 | 1 | 145 / 127 | 1,095 / 510 | 333 / 165 | 13 / 4 |
| Split spaces, left space | 32 + 134 | 1 | 146 / 128 | 1,126 / 525 | 360 / 178 | 13 / 5 |
| Split spaces, right space | 31 + 135 | 1 | 146 / 128 | 1,126 / 525 | 337 / 167 | 6 / 5 |

The six receiving panels for letters were E2, E3, W3, E4, W4, E5. Only W2 → E3 worked by length with spaces. Of 97 ordinary trials, 91 first failed a required equality and 6 a required inequality. Alternating gave 69 and 28. All failed by excerpt index 11 inclusive. For example, S starting at E2 clock 1 first breaks the repeated I at clocks 3 and 5 ordinarily and the repeated S token at clocks 4 and 8 under parity. The log in primary.json gives each half-open placement and the first conflicting excerpt indices plus the expected equality flag. pairs.json verifies every certificate.

Primary and replay took 18.16 and 40.93 s. Both accepted 24/24 designated legal alternating placements, rejected 24/24 single broken bindings and returned the same **0/194** on the Eyes. The ordinary comparator passed abstract pattern checks. Ordinary SS in SUPERBOSS alone precludes a legal literal plant. The first development assertion required exactly one menu hit per injection, which is incorrect because an embedded S can match as well. The corrected assertion grades the injected site and the full statistic still counts every hit. No Eye result had been graded at the correction. Each of 999 N1 and 999 whole-word controls returned zero after all 194 trials (387,612 total control trials), with both inclusive tails and Holm-adjusted values 1. The tied controls provide no evidence for a lead. The negative follows from exact contradictions. There was no selected plaintext to read or re-encrypt.

### Repeated stems separately

In all 11 HS placements compare corresponding letters of the heading and sentence. For the verb only the first six letters of DEFEATING count.

| Aligned cells | Ordinary equal / unequal required | Parity equal / unequal required | Observed equalities |
|---|---:|---:|---:|
| DEFEAT | 6 / 0 | 4 / 2 | 0 in every placement |
| DRAGON | 6 / 0 | 2 / 4 | 0 in every placement |
| Heading THE vs four sentence THEs | 12 / 0 | 8 / 4 | 0 in every placement |
| Four sentence THEs with one another | 18 / 0 | 8 / 10 | at most 2 in any of 97 placements |

The verb requires E, E, A, T to recur under parity, while DRAGON requires D and A. Across just the four sentence THEs, word starts are 35,47,77,91 or 44,59,96,114 relative to S. In order of THE pair 12, 13, 14, 23, 24, 34 the required parity equalities are E, THE, T, E, H, T. Respective observed pass counts per letter are 0, (2,2,2), 0, 4, 3, 1 out of 97. **Either the first E tie or the first-to-fourth T tie alone rejects all placements.** These are overlapping constraints, not independent samples.

### Follow-ups 1, 2, 5, 6, 9 and 11 — stability of the rejection

- **One-way rule.** Allow any number of glyphs per letter, requiring only that one glyph cannot represent different letters. Each original placement has at least 29 disjoint conflicting pairs. For each rank, subtract its largest single-letter count from its frequency and sum. This is the exact minimum number of positions to ignore with alignment fixed. Independent subset checks agree. The ranges are 35–46 for S letters, 60–64 for S spaces, 57–60 for HS letters, 59–61 for split letters and 83–89 for spaced splits. The minimum occurs at W4 [8,115). Conversely, even when allowing different tokens to collide, at least 161 required equal pairs are missing under parity and 373 ordinarily.
- **Free separators.** With every break independently absent or an ignored glyph, the original S gives 0/2,549,628,749 in single payloads. Also allowing contracted SS and/or one unconstrained numeral gives 0/13,519,568,830 across the four variants. On the full forward stream, S gives 0/120,594,628,608, all four 0/483,452,256,256, both with shared and panel-local rank constraints. Denominators count starts and masks before pruning. For each allowed number of blanks multiply the number of masks by the number of fitting starts. Forward alignment and backward forbidden-position searches agree. relax.py and edges.py took 2.42 and 21.80 s, including 240 and 120 small exhaustive checks, respectively, and 24 positive/broken pairs each. Development controls were corrected to isolate the intended seam conflict and to keep doubles out of test wires.
- **How many independent charts?** Greedily cut at the latest allowed position in each earliest-ending unbroken conflict interval. A cut outside that interval cannot help. A new parity origin only exchanges the two labels of a given letter, leaving pair equality inside a segment unchanged. Shortest-path segmentation with fresh counters and 1,200 tiny comparisons agreed (resets.py, 2.52 s). Allowing cuts anywhere, the best S needs 22 ordinary, 9 alternating or 6 one-way cuts. HS needs at least 27, 13 or 9. With cuts only at word boundaries, neither exact token rule survives anywhere. Under the one-way rule 22 letter-only S and 2 letter-only split placements can pass with sufficiently many resets.
- **Flexible spacing plus errors.** Across the stream with independent panel rules, unrestricted optional breaks and fixed words, one must ignore at least 9 of 107 S letters (6 tied alignments) or 19 of 134 HS letters (12 ties among 3,732,326,580,224 alignments). spacing.cpp took 324.36 s including the reverse pass. It minimizes rank conflicts with bounds from separate blocks of words. Both directions finished S. Forward HS finished in 942,655,563 nodes. The reverse HS run capped at 2 billion and remains UNKNOWN. Its partial incumbent and counts earn no credit. panels.cpp independently confirmed 19 and 12 in 144,924,736 nodes and 25.88 s. It combines panel-local costs at exact text cuts, retaining only the minimum and its multiplicity for each cut, assigning omitted boundary spaces to the right. Tests included 240 tiny spacing problems, 600 tiny panel problems at and below the true bound, and 24 legal/broken pairs for each program.
- **Smallest local obstruction.** Of 406 whole-word subintervals of S, 270 have at least one placement with arbitrary disjoint homophones, independent panels and optional ignored separators. Four minimal impossible intervals, with neither endpoint removable, are zero-based [6,15), [8,18), [3,14), [11,25). The shortest is **HELP YOU DEFEAT THE RED DRAGON THE SECRET SUPERBOSS** (43 letters). Dropping HELP gives 68 placements, dropping SUPERBOSS gives 486. short.py verified all nonzero witnesses and checked all four minimal zeros by reverse enumeration in 5.40 s. This result needs neither prescribed heading placement nor a particular numeral.

### Follow-ups 3 and 4 — even arbitrary inserted glyphs within one payload

Take the 102-letter core without the numeral or final S of SUPERBOSS. Every spelling tested contains it as a subsequence. There is no increasing placement in any single payload satisfying the equal-rank implication. Three payloads are too short. For the other six, the forward search retains only restrictions from previously aligned pairs and bounds the rest by earliest available matches. The reverse search uses reachable prefix lengths as a bit set. Both can take an eligible cell immediately if it adds no restrictions, since skipping it cannot leave more room. Both allowed arbitrary ignored cells, including inside words.

subseq.cpp (289.40 s) checked 1,600 small problems and 24 positive/broken pairs. E3 alone offers over 3.22 × 10³¹ core subsequences. Forward exhausted E3 at 211,401,266 calls. Reverse E3 capped at 500 million and is UNKNOWN for that run. The controller also ran all nine original 107-letter cases because of that cap, with zero survivors and no caps either way. The independent reverse block checks for the core both exhausted E3. Width 13 took 90,582,993 outer calls (70.29 s), width 15 took 41,703,028 (39.17 s). This evidence is separate from the cross-panel optional-space result. Arbitrary internal insertions combined with arbitrary panel crossings were not tested.

### Follow-ups 7, 8 and 10 — why isolated repeats can mislead

Keeping only the ordered stems with unlimited gaps, both ordinary readings fail. The loose alternating HS counts after each stage were 898, 229 (DEFEATs), 383, 244, 69, 5, 1 (THEs), 23, 14 (DRAGONs). Counts can rise when a partial placement has several extensions. S gave 898, 9,779, 4,213, 1,463, 761, 59,700. Independent pair tests and E-position indexing agreed (stems.py, 180.13 s, 72 tiny cases at both periods and 24 planted skeletons). No single payload even supports four THEs with these relaxed phases. Five THEs alone can occur six ways in E1+W1 and once in W4+E5.

All 14 full HS skeletons span nine panels, at least 890 cells. The 59,700 S skeletons span three to nine panels, at least 193 cells. Only 11 and 59,694 respectively leave enough unobserved positions for the minimum hidden parity flips. This is a necessary condition only. **Zero** have the actual parity of the quoted text and **zero** have its gap lengths. Every one uses a repeated THE triple at matching clocks in [0,24). Excluding that region or requiring distinct THE triples leaves zero in both searches.

The following diagnostic compares the loose alternating counts on the same complete stream to 999 shuffles per row. Values give median and number of controls at least as large as observed. The arms are skeleton, head24, copies, drawing in E order. All fix the head and reject doubles. The last fixes the first 24 body cells plus every cell in a repeated contiguous triple wholly inside a payload. That leaves 57,61,93,77,112,99,85,95,80 cells movable respectively. Each draw repeats HS and S, both token rules, with and without actual phases. These post-primary comparisons cannot qualify a hit.

| Preserved | HS, observed 14 | S, observed 59,700 |
|---|---:|---:|
| Clock 0 | 0, 0/999 | 0, 0/999 |
| [0,24) | 0, 45/999 | 44,875, 221/999 |
| [0,24) and repeated triples | 12, 362/999 | 46,419, 245/999 |

skeleton.cpp with Python pair verification took 32.18 s and copies.py took 55.26 s. The first control destroys known opening structure. The last conditions on some of the very repetitions under study, so it only shows how sensitive the loose excess is to preserving copies. There is no independent evidence of this guide. A supplementary ordinary synthetic check initially used the doubled letters in unscored filler. Its final version removes those doubles and breaks a nonadjacent tie. All 12 revised skeleton controls passed with no change to the Eye comparisons.

## Limits

This is a conditional, all-nine crib screen. No key was fitted and there is no recovery-gate credit. Exact failures apply to the stated reading order, token partitions, spacing and framing. The separate relaxations cannot all be combined. Context-dependent glyph meanings, rearranged letters, paraphrases, translations, other guide pages and a different source remain open. No property of the maker's other writing follows.

## Next

None recommended within W556. The repeated three-cell certificate already rejects every requested rendering, independent replays cover the harder relaxations, and the only loose excess relies on copies. I stopped before an hour because further shuffles cannot alter the deterministic contradiction and changing the source or cipher would leave this item.

WORK_SUMMARY id=W556 verdict=NOTHING readable=no gate=none eye_data=yes minutes=33
