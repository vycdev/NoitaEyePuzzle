# W500 — Try the Finnish banishment spell with consonant spelling (Codex worker, GPT-6, 2026-12-12T04:49:20Z–2026-12-12T05:01:28Z UTC)

## Result

The runo 17 banishment spell fails both consonant spellings. Every placement long enough for the second command already gives two different glyphs for the first two S letters.
Only E3 has room for the continuation. Neither shuffled panels nor reordered words show an unusually close match.
Even choosing vowels individually requires at least 18 independently mapped pieces across the full passage.
This rules out the proposed continuous substitution for this verse. It leaves the language and cipher unresolved.

## Test as fixed before running

Frozen 2026-12-12T04:50:24Z.
Use Batch 24 E, K Finnish and N. GATHER_2253 F2253-13 and CHECK_2253 confirm the curse. CHECK_2263 calls I2263-20 vague about vowel restoration. Targeted searches of IDEAS and research-map for the commands, consonant skeletons, vowel deletion and Kalevala found no identical screen. HOMOPHONIC_KALEVALA_SCREEN considers one-character mappings, W045 tests double-triggered resets on five other quotes. Here the two specified projections and the held-out command make a concrete test without guessing vowels.

Scan all runos of PG7000, matching whole verse lines by NFC uppercase letters alone, first ISÄNNÄLTÄ SILMÄ KAIVA through SILMÄT KÄÄNNÄ KELLELLEHEN within 16 lines inclusive. Freeze file lines 7269–7281 inclusive and 7282 as the continuation (verify exhaustive). Tokenize maximal letter sequences, drop AEIOUYÄÖ either everywhere or except at word starts. Join without separators, squash adjacent equal letters globally, assigning any merged position to its earliest line. Train on all lines preceding the second command. Require complete equality and inequality agreement through both held-out lines, at least five positions of command two fixed by training, and at least one such prediction in the continuation. Permit consistent new bindings. Test literal partitions only, no fitted decoding. Plant each by distinct ranks, break one predicted command tie to a fresh rank and separately one continuation tie. Independently reconstruct words, boundaries and equality witnesses.

Use forward CSV values reconciled with corpus.py, JSON physical rows and LAYOUT. Body drops raw 0. Take union of payload clock 1 and native pair starts (include clipped clock 0 as an additional conservative test), no wrapping. Tabulate room through command and through continuation separately. Primary statistic is minimum unordered position-pair equality XOR count through command two across all fitting starts and both projections. Empty minimum is infinity. Also report full continuation distances wherever possible. Compare to 999 N packets and 999 shuffles of the individual intervening words only (same permutation for both projections, recollapse and retest fit). Keep commands and continuation fixed. Seed Python Random by big-endian SHA256 of W500|N|i or W500|words|i for i=0..998. N shuffles original payload until double-free including join in natural order. Inclusive lower tails with plus one and Holm .05 over two. If either menu has no usable observed comparison report its limitation. Exact acceptance plus both tails required for a lead. No fitting exact match closes only this placement/spelling claim. Missing source or failed controls leave uncertainty.

### Follow-up 1 — independent replay and placement sensitivity
Frozen 2026-12-12T04:51:49Z after primary scores.
Replay the actual and both complete simulated menus by direct repeat-edge symmetric differences, using physical orientations, tokenizing by hand-marked spaces and a second run-collapse implementation. Verify both positive controls and each broken tie by online bindings. Then allow every contiguous body start, both directions, for each fixed projection (no panel joins). Test through command two and with continuation. Count conflicts under injection and under a weaker stationary homophonic decoder (each label means one letter, any number of labels per letter). For the latter the exact minimum cells requiring exception is the sum of nonmodal counts per glyph. Cross-check via direct enumeration per glyph. Include a positive using multiple glyphs per letter and a negative reusing a label on two letters. Zero exact survivors closes the corresponding relaxation. These are deterministic necessary conditions, no new statistical claim.

### Follow-up 2 — any vowel policy, arbitrary interleaving
Frozen 2026-12-12T04:53:21Z.
For the whole passage including continuation, permit arbitrary retained vowels, separators, and any extra cells anywhere, still one label per retained letter under a stationary homophonic decoder. Deleting all vowels and separators and collapsing again must leave the 129-letter skeleton as a subsequence. Thus even when every extra cell has unconstrained meaning we need an embedding into E3 in one direction, skipping exactly seven cells including margins. Test by splitting the carrier into successive blocks of 17 and permitting a fresh decoder in each. Enumerate every local skip subset up to the available budget and minimize total nonmodal errors by DP over cumulative skips. Independently lower-bound errors using disjoint equal-label pairs within blocks and source conflicts, with exhaustive local skip combinations. If this latter bound fails to exclude, verify the modal DP via separate enumeration. Test positive embeddings with seven insertions and an adversarial all-one-label negative. A positive lower bound in both directions excludes even that relaxation. Zero leaves the corresponding inference unresolved. No fit or recovery.

### Follow-up 3 — spread the spell across panels
Frozen 2026-12-12T04:54:33Z.
Remove the one-panel constraint. Split the already projected text into contiguous pieces at arbitrary letter boundaries. Place each separately at any body position in either direction, overlap allowed, giving every piece a fresh injection or fresh homophonic decoder. Find exact minimum pieces for both projections, with and without restricting splits to line boundaries, by shortest path on prefix lengths. Verify via independent maximal-prefix computation and replay concrete witnesses. If no path exists at verse boundaries, identify impossible standalone lines. More than nine pieces rules out one piece per panel even with independent resets. Also test every isolated verse line at all starts either direction with arbitrary subset of vowels retained, locally recollapsed. A line with no injective match rules out that entire intact-line arrangement. Check independent literal partitions for all unique variants. Controls include the original uninterrupted synthetic plants and a broken tie. Results are bounds on fragmentation only, no significance or lead from any surviving short piece.

### Follow-up 4 — arbitrary vowels and cuts together
Frozen 2026-12-12T04:55:36Z.
For any choice of vowels retained by occurrence, allow independent injections, either direction and arbitrary offsets for different pieces, including cuts inside words. Use the consonant occurrences in the unprojected 14 lines as anchors. For each left anchor, extend right until no vowel variant between and including the anchors matches any body substring. Such an interval demands a piece boundary strictly between its emitted endpoint cells. Intervals can share one endpoint and still demand different cuts. Greedily pack earliest-ending intervals, independently verify each by enumerating all local vowel masks and repeat edges and verify the packing count by DP. Check that the obstruction disappears on planted carriers. Nine or more disjoint required cuts rules out even nine independent pieces. A smaller bound alone is inconclusive. This is a deterministic certificate, no adjustment or score selection.

### Follow-up 5 — tight fragmentation certificate
Frozen 2026-12-12T04:56:24Z.
Resolve whether the lower bound is attainable. Enumerate projected suffixes incrementally over the 282 source letters, skipping or retaining vowels, globally collapsing and either extending the current matching piece or starting a new one. Keep minimum piece count per last-piece string. Verify by the reversed problem and check each witness by direct pair comparison. Report the exact minimum for the 13 lines and for all 14, and the least number of additional vowels (emitted vowel cells) needed at each feasible piece budget up to the pure consonant count of pieces. Cross-check fixed-policy limits and uninterrupted synthetic projections. This bounds spelling sensitivity, without interpreting a fragment as plaintext.

### Follow-up 6 — preserve bindings across scattered lines
Frozen 2026-12-12T04:58:07Z.
Five pieces with independent homophonic decoders leave a loophole. For each fixed spelling, allow cuts at any verse boundary. Each piece begins at any registered start in the primary forward menu and continues without gaps to the next cut. Permit panel reuse and overlap. Require identical glyphs anywhere in the 14 lines to correspond to identical projected letters, without requiring the converse. Check this necessary condition only by pairwise window incompatibilities, no key estimation. Encode a line's allowed starts as all positions reachable by continuing from any earlier line start. Consecutive lines must either continue on the same panel or restart at a registered position. Seek one compatible window per line via exhaustive finite search with fewest choices first. Verify by a separate chronological piece search or direct witness. Check one consistent and one contradictory small-menu plant per projection. Limit each search to 2 million nodes. Exhaustion excludes this relaxation, survival gives only compatibility, cap means UNKNOWN.

### Follow-up 7 — condition the word null on available room
Frozen 2026-12-12T04:59:08Z.
Only 280 of the original 999 word shuffles retained both command-end lengths. Generate 999 fresh word permutations by rejection (arm length, same case numbering, redraw from original order until the two projected command ends and full lengths equal observed). Compare (a) the primary minimum and (b) the minimum including continuation over placements with enough room. For (b) also use the 999 original N packets. Independently recompute the three tails by edge sets. Correct this secondary family of three by Holm .05. This sensitivity check cannot overturn the exact contradictions.

### Follow-up 8 — finite algorithm checks
Frozen 2026-12-12T05:00:10Z.
For 200 synthetic cases, compare the spelling frontier to all vowel masks and cuts, the block DP to all global skip positions and the scattered-line tests to all legal tuples of starts. Require exact agreement. Use arm tiny, cases 0–199. This checks implementation only.

## What was run

From the repository root, run the following in order. Python 3.9.6 standard library only. Each script writes its namesake JSON in results/work/W500/. No external fetch or bulk artifacts.

```sh
for job in screen replay interleave pieces anchors frontier lower scatter length tiny
do
  python3 -B "scripts/work/W500/$job.py" || exit 1
done
```

Measured successful script times in that order were 14.79, 12.28, 20.12, 6.82, 1.34, 6.97, 1.34, 7.15, 26.57 and 2.00 seconds. The source hash is in screen.json. The two corpus readers checked all 1,036 raw values. One follows corpus.triangles and the other slices base-five strings from the rendered rows. Physical pair intervals match results/rowlayout_1824_20261126/LAYOUT.json. Values are used directly because ascending reranking preserves every equality.

Implementation corrections during verification included moving a synthetic homophone split from a singleton initial I to repeated S, merging competing paths at duplicate consonants in frontier.py, and supplying a missing starts argument in length.py. All affected scripts passed on rerun. No selection, rule or seed changed.

## Results

The sole span in 50 runos is in runo 17. The source has 32 intervening words. The continuation is “niskat ruttohon rutaise!” The following counts are emitted cells. Both held-out lines have all ten positions forced by the preceding twelve lines of training.

| Spelling | Opening | Train | Through command | Full | Distinct letters |
|---|---|---:|---:|---:|---:|
| Drop vowels | SNLTSLMKV | 109 | 119 | 129 | 11 |
| Keep initials | ISNLTSLMKV | 111 | 121 | 131 | 13 |

In both cases the command projects to SLMTKNKLHN and the continuation to SKTRTHNRTS. Both injected plants passed. Each of four separate single-cell disruptions broke 16 pair relations and was rejected. The independent transcription, run compression, first conflicting pairs, all actual distances and both 999-score series agree. The primary calculation counted equal pairs in each sequence minus twice the shared count. The replay used the symmetric difference of explicit pair sets.

There were 43 native starts including nine clipped starts at 0, plus nine payload starts, giving 104 spelling/placement combinations. Of these 26 fit training, nine fit the second command and four fit both held-out lines. No later native pair had room for the second command. Every eligible opening contradicts the repeated S at relative offsets (0,4) or (1,5), before the second word has finished. The table gives unordered pair disagreements and the actual two glyph values at that S. A dash means insufficient room.

| Spelling | Body start | S glyphs | Train | Through command | Full |
|---|---|---|---:|---:|---:|
| Drop | E3 0 | 66,54 | 713 | 853 | 1017 |
| Drop | E3 1 | 5,2 | 706 | 845 | 1006 |
| Drop | W3 0 | 66,54 | 705 | 840 | — |
| Drop | W3 1 | 5,23 | 707 | 843 | — |
| Drop | W4 0 | 66,54 | 699 | 840 | — |
| Keep | E3 0 | 5,2 | 715 | 857 | 1023 |
| Keep | E3 1 | 49,60 | 712 | 851 | 1007 |
| Keep | W3 0 | 5,23 | 718 | 854 | — |
| Keep | W3 1 | 49,74 | 713 | 853 | — |

The exact rule fails even if the clipped starts are omitted. No eligible training partition survived to make actual predictions. No text was decoded or selected for readability.

| Comparison | Observed minimum | Null minima ≤ observed / 999 | Inclusive p | Holm p |
|---|---:|---:|---:|---:|
| Primary N | 840 | 944 | .945 | 1 |
| Primary words | 840 | 536 | .537 | 1 |
| Follow-up 7 length-matched words | 840 | 559 | .560 | 1 |
| Follow-up 7 full, length-matched words | 1006 | 268 | .269 | .807 |
| Follow-up 7 full, N | 1006 | 702 | .703 | 1 |

N had median 835 and range 818–845. The word null had median 838 and range 753–888. The length-matched arm required 3,178 draws for 999 accepted permutations. The varying number of fitting starts in the primary word null does not explain the negative.

### Follow-up findings

1. **Every start, both directions.** Through the command the two spellings have 48 and 38 directed windows. With the next line they have 16 and 12. None passes either equality rule. Even giving a glyph its most frequent corresponding letter independently, the numbers of cells contradicting those choices range from 44–52 and 44–54 through the command, 49–56 and 50–59 with continuation. Each modal count agrees with direct per-label enumeration. Both multiple-label plants and cross-letter damage checks pass.
2. **Arbitrary extra cells.** Only E3 reaches 129. Every retained-vowel rendering contains the full collapsed consonant skeleton in order, since removing vowels can only coalesce further runs. Over all seven skipped positions together, even restarting glyph meanings in each of eight 17-cell blocks leaves at least two errors in either direction. A reverse pass counting only disjoint contradictory pairs gives bounds of one forward and two backward, sufficient independently. Inserted plant costs zero under both checks. Constant-label control costs 98 by the block calculation and at least 57 by pairing.
3. **Freely placed pieces.** Both fixed spellings require 21 pieces under independent injections. Line-only cuts are impossible because only line 9 fits alone in that projected sequence. Homophonic readings with fresh bindings need five pieces for either spelling, even with line cuts only. Longest-prefix greedy agrees with shortest paths because any suffix of a matching piece also matches. Locally projecting each line under all vowel choices gives 5,120 line variants and 9,320,704 directed comparisons. Only lines 1, 4, 5 and 9 have any matches. Of 842 window hits, 807 belong to line 9. The second command alone gives zero over 256 variants and 463,616 comparisons. The uninterrupted plants need one piece and corruptions need more.
4. **Necessary cuts.** Of 282 raw letters, 158 are consonant anchors. There are 17 ordered intervals whose 3,088 local variants in total all fail, with endpoints and letter strings in anchors.json. Each interval must straddle a cut. Where intervals share an endpoint, a single cut cannot separate both pairs of endpoints. Collapsing with an outside neighbour still leaves the endpoint cell present. Both synthetic carriers allow all the intervals.
5. **Exact cost of varying the spelling.** The table shows minimum emitted vowels by allowed pieces. Fewer pieces are impossible. Costs are for independently placed windows, allowing overlap. The lower bound from projecting separately after raw cuts agrees with the forward and reverse global searches. Each saved arrangement replays by explicit pair sets and is reachable by vowel deletion and global collapse.

| Span | 17 pieces | 18 | 19 | 20 | 21 |
|---|---:|---:|---:|---:|---:|
| Through second command | 7 | 4 | 1 | 0 | 0 |
| Plus continuation | impossible | 8 | 4 | 1 | 0 |

6. **Scattered lines with common glyph meanings.** No compatible set. The pairwise searches exhausted 1,024 and 494 nodes. Independent chronological searches exhausted 3,114 and 1,522. All four positive/negative plant outcomes were correct in both methods. This closes the five-piece loophole only with shared meanings, forward registered starts and whole lines.
7. **Conditional comparison.** See the tail table above.
8. **Finite controls.** All three checks agree with brute force on all 200 cases each, including 114 feasible and 86 infeasible scattering cases, 34 positive block costs and 79 cases requiring multiple pieces.

## Limits

Only this edition, passage and specified letter-to-cell relationships are tested. The result cannot decide vowel restoration, a different source, stateful encryption, multi-letter codes or whether the Eyes contain Finnish. The fragmented witnesses are permissive lower-bound constructions. They reuse windows and supply no reading. No fitted Eye key recovery, recovery gate or cipher-family inference was attempted.

## Next

None within W500. The complete placement menu fails on its opening. Even free vowel retention and cuts have a tight bound beyond nine panels with one independent piece each. Further shuffles cannot repair a deterministic contradiction. I stopped before the hour because changing the passage, consonants or unit of encoding would ask a different question.

WORK_SUMMARY id=W500 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
