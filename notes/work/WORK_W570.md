# W570 — Read a triangular route keyed by the word games (Codex worker, GPT-6, 2026-12-12T21:37:53Z–2026-12-12T21:57:33Z UTC)

## Result

None of the four titles produced coherent English or Finnish on any of the four triangular routes.
The longest run of letters and spaces was 14 characters. Both shuffled payloads and shuffled titles often matched or exceeded it.
Even allowing a separate direction for each group, one shared rule could sustain at most 16 such characters on three panels.
The test can miss real short passages, particularly when shuffled titles tie. This closes the literal menu only.

## Test as fixed before running

Fixed 2026-12-12 21:38:33 UTC. Batch 27 E/L. GATHER_2259 and CHECK_2259 F2259-20 establish the titles only. Searches in notes/IDEAS.md and data/research-map.json for Word Pyramid, SMWord, triangular routes/fills/transpositions and ragged diagonals found no exact prior. WORD_PRISMword is unrelated. W558 used a changing deck. Reuse its trial.py packet, legality, perturbation and verse helpers, scripts/corpus.py and W060 solver.py ALPHABET per W004. Inputs are data/derived/messages.json and trigrams.csv plus data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt (first runo, NFC uppercase letters). Owned paths are this note and scripts/work/W570 and results/work/W570. No fitted key, gate or holdout.

Reconcile physical triangles, JSON and CSV for E1,W1,E2,W2,E3,W3,E4,W4,E5. Rank the 83 distinct body values ascending, preserve raw index 0 and clock 0 = 66, restart at raw index 2 on each panel. In order GRAMMARNAZI, SMWORD, WORDSOLITAIRE, WORDPYRAMID, add repeating zero-based letter ranks mod 83 at payload indices t starting at zero. Fill left-aligned rows of lengths 1,2,... stopping at the last character. Emit by increasing column C or increasing row minus column D, each top down, either straight or reversing groups 2,4,... (C,C~,D,D~). No padding. Check against independent triangular-number inverse for every length 1 through 136. Check all ranks and both K samples with legal wires per setting and detect single-cell damage against known text. Independently re-encrypt all raw panels. Discrepancy gives UNCLEAR.

Maximize consecutive alphabetic characters (including lowercase) or spaces inside one payload over 16 settings and nine panels. Ties by setting, panel, start, case. Read every distinct actual output and both strongest nine-panel null outputs in full. Python Random seeded by big-endian SHA256(W570|arm|case), case 0..198. N1 independently shuffles fresh copies of each payload in panel order rejecting adjacent doubles including the join to 66. Title independently shuffles each listed spelling once per case, retaining multiplicities and using the same shuffled keys across routes and panels. Repeat the whole selection in each arm. Require both inclusive plus-one upper tails passing Holm .05 over two, coherent English or Finnish clauses on two panels continuing on a third under one setting across groups, exact replay and no comparably readable null. A completed miss gives NOTHING for this menu only.

### Follow-up 1 — Replay, shared openings and sensitivity

Fixed 2026-12-12 21:39:52 UTC after the primary miss. Reconstruct ranks from CSV alone, use the inverse formula for decryption, a character-by-character run counter and manual Fisher–Yates. Verify all real texts and every null maximum including ties and both winning packets. Add 199 Chart cases, a common random permutation of ranks other than 66, preserving the equality structure and the opening tree. Diagnostic only, same statistic and read of the strongest. Report Holm over three as a sensitivity check only.

For each of 16 settings and each K language, use the first successive disjoint legal windows of the nine payload lengths from runo one. Confirm true decryption, record ties and compare the true menu maximum with both original 199-case reference distributions regenerated for each packet, same seeds to pair comparisons. Count Holm passes, not readability, since K is already known. Include no-fit wrong-route and wrong-title maxima to separate the two effects. No revision to the primary rule.

### Follow-up 2 — Exact title specificity

Fixed 2026-12-12 21:41:15 UTC. Replace Monte Carlo uncertainty for the Title contrast by exact counting at the observed 14, without selecting a new spelling. Each 14-cell window requires membership in the L alphabet at every cell. Intersect allowed letters by phase, across repeated visits. Count distinct multiset orders admitting **any** window across nine panels and four routes per title, then combine the four independent probabilities by complement. Use a memoized prefix count tracking live windows. Independently count by splitting the phases into two halves and checking compatibility in batches, with tiny direct enumeration and the recorded Title decisions as controls. This is a replay of the same tail, never a new promotion criterion.

### Follow-up 3 — How many exceptions survive changing the route?

Fixed after the 14-character miss. Test three explicit alphabets U (W004 0..29), P (U plus period, comma, apostrophe, question mark, exclamation mark, colon, double quote and hyphen) and L (all letters and space). For each title and panel, with its original repeated shift counts, allow **every permutation of positions**. Bound exceptions by the number of wire ranks that cannot be reached by any allowed plaintext letter plus any title shift. Sharpen by capacity using maximum bipartite matching between wire occurrences and cyclic shift slots. Verify by the Hall deficiency over every subset of title letter types. Report only costs, no output, key or route search. Repeat for the opposite sign, plus the same unreachable-rank bound with any A..Z shift independently at every cell and either globally fixed sign. A positive bound rules out an all-in-alphabet panel only under the stated assumptions. As controls require zero for correct-sign K plants and exhaustive agreement on tiny cases. Also report actual exceptions and longest runs for the original settings under U, P, L by two methods.

Implementation correction at 2026-12-12 21:43:38 UTC. The queue's 1,027 body cells include nine 66s. Raw JSON lengths are 99,103,118,102,137,124,119,120,114 and tested payload lengths are 97,101,116,100,135,122,117,118,112 (1,018). The real and null decoders have always used raw[2:]. A bounds assertion caught the distinction before any real bound. An early sensitivity run used body lengths as synthetic payload lengths after an initial length assertion tripped. Discard that pilot and use body lengths minus one throughout K packet checks. The original 135-cell single-panel controls were already correct.

### Follow-up 4 — Could different directions hide long clauses?

Fixed 2026-12-12 21:44:25 UTC. The transposition bounds are global. Test local alphabet compatibility without decoding new texts. Extend L to Q by adding the eight P marks, thus allowing every W004 letter in either available case plus space and common punctuation. For L and Q, count forced exceptions on all windows of widths 24, 40, 64 and full panel, and longest possible zero-exception span. Branches are original four titles separately, each cyclic start and either key reading direction, either sign, C or D with groups increasing or decreasing, **any independent reversal per group**. For comparison retain the original printed 16 choices as a subset. Take optimistic minima per panel and window width, permitting different branches across panels. No naming, key fitting or plaintext search. A positive minimum certifies that even one such uninterrupted span is impossible on that panel, not that any shorter span is readable. Compare with full-length legal K plants, exhaustive short direction masks and a second independent bitset implementation. This diagnostic can only delimit scope, never qualify as a lead.

### Follow-up 5 — Why might a correct title fail?

The discarded length pilot suggested that even a complete K packet could tie many shuffled SMWORD spellings. Fixed before reading corrected packet scores. On the 32 corrected known-key packets, compute exact probabilities for shuffled-title menus to reach the planted ceiling. Compare the L single-longest-panel ceiling with requiring the same setting to cover every cell of all nine panels, and repeat both with U. Cross-check phase intersections by forward image sets, enumerate all 720 SMWORD orders directly, and verify decisions against the 199 Title draws. Separate identified and shuffled spellings by subtracting the one original order from each title's count where applicable. These are sensitivity checks, no alternative criterion on Eye data.

### Follow-up 6 — One direction sequence across the panels

Fixed after seeing the separate L maxima. The prediction needs the **same** orientation on three panels. Keep all Follow-up 4 branches but share title, phase, step, sign, group family, group order and the direction at each emitted group ordinal across panels. Compute the largest width allowing uninterrupted L or Q on at least 1, 2, 3 and 9 panels (independent window starts), and at least three by title. Count the number of branches admitting a triple at 24 and 40, not the number of keys. Use forced forward/backward bits for each window and test intersection by a bitset over direction sequences. Replay threshold decisions via compatible mask tuples or a separate exhaustive scan. Include a control on known legal K packets for a shared nonalternating pattern with reversed group order and a shifted reversed title. This is a feasibility ceiling, not decoding, a new lead threshold or a change to L.

### Follow-up 7 — Does spelling order explain the lack of continuation?

Fixed 2026-12-12 21:49:19 UTC. Keep positive payload addition and the four original routes. Treat every multiset permutation in the shuffled-title null symmetrically. Ask for the greatest possible **minimum** uninterrupted length on any three panels, separately for L and Q, without emitting orders or plaintexts. For each width form the phase restrictions of every within-panel window. Intersect across a triple under one route and check feasibility by perfect matching with the title multiplicities. Use monotonicity to find the last feasible width and certify the next width infeasible. Independently validate the boundary by assigning letters to phases recursively with live panel windows, and exhaust SMWORD. Require printed orders to satisfy the bound and legal K plants to attain the third-longest panel. This is a finite null-support calculation, no attempt to recover an unknown key. No inferential credit.

### Follow-up 8 — Partial continuation controls

Fixed 2026-12-12 21:51:06 UTC. Full-panel positives may overstate sensitivity to the queue's two clauses and continuation. For each of 16 settings and each language, embed consecutive 14-, 24- or 40-letter strips in the middle of E1,W1,E2, with a second 40-character arm retaining spaces and ordinary punctuation. In each arm use three successive strips from the same first-runo text, starting at the first offset compatible with legal wires across all three. Fill other wire cells uniformly, rejecting adjacent doubles including the join to 66. For each of these 128 synthetic packets compare the full original menu maximum against 199 N1 and 199 Title draws using the same seeds and Holm rule. Verify by a second run counter and true setting replay. Also inspect whether the true setting strictly wins the score, ties or loses. Report which tail limits detection and how many known-positive packets pass the numerical requirement alone. This is a sensitivity experiment, not evidence that the short planted snippets by themselves meet L readability or that a miss proves absence of text.

### Follow-up 9 — Exchange fill and read axes or move the addition

Fixed 2026-12-12 21:52:11 UTC. Final geometry countercheck. On the same occupied ragged triangle use all six ordered pairs of distinct axes R (row), C and D for fill and read. Traverse each by increasing or decreasing group index, with either inner direction and either straight or alternating groups in traversal order. Base within-group order is increasing column on a row and increasing row otherwise. Keep the four printed titles at phase zero. Test shift indexed by input or output ordinal and both signs. Deduplicate identical ordered input-to-output maps across the nine lengths, record counts. Bound three-panel L and Q widths and the least total exceptions by Boolean compatibility only. Check both by explicit coordinate sorting and triangular group construction with forward allowed-rank images. Confirm the original 16 as a subset and use legal first-runo strip controls across geometric conventions. This addresses inverse traversal and the clock ambiguity directly. No additional candidate texts, fit, score promotion or second Eye decision.

## What was run

Run from the root with Python 3.9.6, standard library only. Each entry below means `python3 -B scripts/work/W570/<file>.py` (put 0 or 1 after partial.py), in dependency order, writing JSON under `results/work/W570/`. Elapsed seconds are individual successful runs, some overlapping. The two partial parts split case IDs by parity. L as a character set means A–Z, ÅÄÖ, space and a–o, all the alphabetic characters and space available in W004. No bulk inputs, downloads or installs.

| File | Output | Seconds | Work |
|---|---|---:|---|
| trial570 | screen | 11.91 | controls, 16 real settings, 398 × 16 null settings |
| replay | replay | 14.07 | CSV replay plus 199 × 16 common relabellings |
| power | plants | 286.13 | 32 legal packets × 398 comparisons |
| count | exact | 48.85 | exact title tail by two methods |
| bounds | bounds | 13.95 | reachability, matching, Hall witnesses |
| directions | directions | 96.88 | 656 branches per panel per alphabet |
| ceiling | ceiling | 12.21 | exact synthetic title ties, then verify against plants |
| shared | shared | 18.48 | shared direction ordinals, both alphabets |
| triples | triples | 65.27 | shuffled-title three-panel support |
| partial 0 and partial 1 | partial0, partial1 | 188.54 and 190.22 | 128 short positives × 398 comparisons |
| axes | axes | 29.31 | fill/read axis and shift-clock comparison |
| audit | console | included in elapsed time | consistency, receipt sizes, 768 independently generated null decisions |

Development stops were local checks. The CSV replay initially used the short panel names instead of east/west and compared a list to a tuple. A one-cell direction test exposed a sentinel equal to a real bit, corrected to one beyond the word. The first ceiling computation finished before plants.json was available. Its separate verify() subsequently matched all 32 × 199 Title decisions. The oversized pilot (288.96 s) is retained separately as discarded_body_lengths.json and excluded. To reproduce it only, use the untrimmed old.LENS in power.py with 136 replacing the 135 ceiling checks, keeping its single-strip check at 135, and a separate output filename. No decoding conventions or rejection rules changed.

## Results

### Literal readings

For payload position i, let h be the number of full rows of a length-n panel, s the leftover cells, r the largest row index with r(r+1)/2 ≤ i and c = i − r(r+1)/2. A group g = c or r−c has h−g full-row members. The last row contributes one if g < s for C or g ≥ h+1−s for D. The start of group g is gh−g(g−1)/2 plus min(g,s) for C or max(0,g−(h+1−s)) for D. Add r−g or reflect that offset inside the actual group. This agrees with physical row filling on 544 length/route pairs. The opposite edges of a truncated row matter.

All 48 primary rank or verse vectors round-tripped. Each of 5,648 single-wire changes altered exactly the predicted cell. All 144 actual panel texts were distinct, read in full, and independently re-encrypted including both head cells. No setting gave sustained clauses. These are longest L runs over the nine panels.

| Title | C | C~ | D | D~ |
|---|---:|---:|---:|---:|
| GRAMMARNAZI | 13 | 14 | 13 | 10 |
| SMWORD | 9 | 9 | 9 | 12 |
| WORDSOLITAIRE | 7 | 8 | 7 | 10 |
| WORDPYRAMID | 8 | 9 | 8 | 13 |

The maximum was `DFJLhZGSYaXDNP`, W3 payload [43,57), GRAMMARNAZI C~. I also read all nine panels of each winning null below. None contained a coherent continuation.

| Control | ≥14 / 199 | Plus-one p | Strongest case, setting, panel and length |
|---|---:|---:|---|
| N1 | 113 | .570 | 32, SMWORD C, E2, 20 |
| Title | 154 | .775 | 24, PDIWOAYRDMR D~, E1, 18 |
| Chart diagnostic | 116 | .585 | 167, GRAMMARNAZI D~, W3, 24 |

Both original Holm-adjusted values are 1, as are all three together. The replay matched all real texts and all winners. The exact Title calculation admits 336,207/1,663,200 GRAMMARNAZI orders, 175/720 SMWORD, 233,057,564/778,377,600 WORDSOLITAIRE and 3,644,705/9,979,200 WORDPYRAMID. At least one succeeds with probability **.7314250165**. Counting prefixes that retain at least one possible window agrees with combining two half-order histograms by shared windows, direct SMWORD enumeration and all 199 draw indicators. Neither independence of overlapping windows nor independence of panels is assumed.

### Sensitivity and specificity

Every correct setting recovered all nine K strips in its full packet. All had maximum 135, with one wrong-route tie (English SMWORD D plant). Other-title maxima with the correct route were 39–99, and wrong-title/wrong-route maxima 46–101. Only E3 can tie 135, so the null computation tests that panel for all settings until a hit, checking the full menu on each tie and the first case. N1 tied 0–4 times per packet. Both Holm comparisons passed in 11/16 English and 16/16 Finnish packets. The five misses were English SMWORD in all four routes and WORDSOLITAIRE D~. Exact probabilities above .05 picked out the same five.

This weakness follows partly from the alphabet. L accepts the contiguous cyclic interval −15..29 because the lowercase tail is a through o. Many negative shift errors remain inside it. In English SMWORD D, 170/720 orders reach the single-panel ceiling, 169 of them different from the original. Even requiring all nine panels leaves 72/720. In English WORDSOLITAIRE D~, 48/720 SMWORD permutations can tie, in addition to 9,421,920 WORDSOLITAIRE orders. Across the 32 packets, the largest exact shuffled-menu tie rate falls from .2361 to .1000 when requiring all nine. Restricting to U reduces those respective maxima to .00556 and .00139. These checks do not substitute a different Eye score.

### Bounds for other arrangements

Each cyclic shift instance can serve one wire occurrence. For a chosen allowed alphabet, draw an edge if their difference belongs to it. The minimum forced exceptions over arbitrary transpositions equal the unmatched count because remaining pairs can be completed arbitrarily. Hall's deficiency can be maximized over subsets of shift **types** by including all copies of each selected type without enlarging its neighborhood. The two methods agreed, including 120 tiny brute-force checks. All 288 correct-sign K panels had zero deficiency under U.

| Shift title | U (+ / −) | P (+ / −) | L (+ / −) |
|---|---:|---:|---:|
| GRAMMARNAZI | 367 / 364 | 172 / 126 | 199 / 169 |
| SMWORD | 413 / 398 | 171 / 214 | 243 / 205 |
| WORDSOLITAIRE | 377 / 375 | 79 / 81 | 208 / 182 |
| WORDPYRAMID | 365 / 340 | 97 / 118 | 197 / 159 |

These are minima out of 1,018 cells allowing arbitrary panel-specific transpositions, with the printed shift frequencies. Even allowing any A–Z shift per cell leaves 343 / 332 forced U exceptions and 175 / 144 for L. That last relaxation forces none for P. For the actual 16 settings the U, P and L exception ranges were 633–677, 522–589 and 454–499 respectively.

For a fixed span and group, take the smaller of forward and backward exception counts. Sum over groups. A span fails zero cost once it contains a bad position for both directions of any group. A sliding calculation and independent bit masks agreed across 81,952,768 panel/branch/direction choices per alphabet represented by 5,904 branches, plus 140 exhaustive small cases and 288 K panels. Summing separate panel minima still forces 321 L or 206 Q exceptions. The longest possible L spans by panel were 22,20,23,21,28,24,21,23,21. Only E3 and W3 permit 24, even when all other panels can use different rules. Every 40-cell window in this extension has at least one Q exception.

Sharing the direction bits by emission ordinal narrows the limits further. Each window forces some bits and leaves others free. Counting panels simultaneously satisfied over the 65,536 bit assignments agrees at the boundaries with recursive compatibility checks. Both EN and FI supplied controls with a nonalternating pattern attained all expected panel counts.

| Title | L on ≥1 / 2 / 3 / 9 panels | Q on ≥1 / 2 / 3 / 9 panels |
|---|---|---|
| GRAMMARNAZI | 26 / 18 / 15 / 9 | 34 / 26 / 19 / 11 |
| SMWORD | 23 / 17 / 15 / 8 | 34 / 23 / 18 / 10 |
| WORDSOLITAIRE | 24 / 17 / 15 / 8 | 34 / 28 / 19 / 10 |
| WORDPYRAMID | 28 / 17 / 16 / 8 | 34 / 25 / 18 / 10 |

No branch permits 24 Q cells on three panels. Separately, with the four original routes and the entire shuffled-title support, the three-panel maxima over routes in title order are 14,11,14,14 for L and 22,16,26,21 for Q. The 26 is a compatibility ceiling for WORDSOLITAIRE permutations on C~, with no language interpretation. Both boundary widths agreed by matching and the independent phase recursion. The positive controls reached the third-longest panel (118).

Across the six fill/read axis pairs, all 384 nine-panel index maps were distinct. Each of the four shift sign/clock combinations has 1,536 tests. The three-panel ceilings in input+, output+, input−, output− order were 12,11,12,11 for L and 15,15,17,14 for Q. Least total Q exceptions were 334,342,307,347 respectively. All 6,144 legal opening-strip checks passed. These Boolean bounds do not assert anything about which shorter strings form words.

### Short continuation sensitivity

Use Partial case indices 0..127 in nested width, language (EN, FI), title, route order. P retains ordinary punctuation and collapsed spaces, normalizing curly apostrophes and em dashes. All 128 packets replayed. A second counter checked actual scores, every tail hit and every twentieth draw. The audit regenerated cases 3, 67, 198 in both arms for every packet with the independent shuffler and checked the decision against the full regex menu. A true win below means a strictly higher score than every other printed setting. Last two columns count individual unadjusted misses.

| Strip per panel | True win / tie / loss | Both pass Holm | N1 p > .05 | Title p > .05 |
|---|---:|---:|---:|---:|
| 14 letters | 14 / 5 / 13 | 2/32 | 19 | 30 |
| 24 letters | 19 / 7 / 6 | 0/32 | 0 | 32 |
| 40 letters | 32 / 0 / 0 | 7/32 | 0 | 25 |
| 40 with punctuation | 24 / 3 / 5 | 12/32 | 2 | 19 |

For 24 letters all N1 hit counts were 0–8 and Title counts 17–165. Even for 40 letters the title comparison often failed when the real setting uniquely won. The four cohorts have different surrounding noise and text. Differences between rows are descriptive, not estimates of a punctuation effect.

## Limits

The game names motivate a finite recipe. There is no maker evidence for this arithmetic, route or alphabet. I used the known nine-panel structure, no held-out panel. The statistical comparisons concern one maximum across all settings, not natural-language probability. No-doubles rejection conditions the plants and the two books are not representative samples. A forced exception may be a digit, separator or formatting. No alphabet ceiling proves that shorter fragments cannot be meaningful. The separate relaxations do not cover combining every freedom at once. There was no fitted recovery, plaintext claim or gate.

## Next

No further W570 run recommended. The fixed menu, both required tails, exact title support, common-direction constraint, inverse routes, alternative clock and partial-positive sensitivity are covered. More random shuffles cannot repair the direct readings. Changing the alphabet or inventing a different key schedule would need a new motivation. This is why the screen ended before the hour.

WORK_SUMMARY id=W570 verdict=NOTHING readable=no gate=none eye_data=yes minutes=20
