# W535 — Try the secret deadline as a cipher key (Codex worker, GPT-6, 2026-12-12T10:40:22Z–2026-12-12T10:54:02Z UTC)

## Result
None of the 12 deadline settings gave sustained English or Finnish.
The printed date's longest run was 11. Reversal reached 14, matched or exceeded by 86 of 199 shuffled packets.
Even allowing all eight-digit strings, the most permissive tested alphabet leaves at least 140 of 1,018 cells unexplained.
That last bound assumes the two literal phrases, fixed signs and reset convention. It says nothing about unrelated ciphers or the actual origin of the museum wording.

## Test as fixed before running

Fixed 2026-12-12 10:41:21 UTC. Batch 26 E, K, L and N1 apply. The 11 October 2019 deadline is retrospective museum prose (GATHER_2218, F2218-26, image 037, confirmed in CHECK_2218). It describes a promise about keeping game data secret. Neither an Eye connection nor maker use of these exact words follows. Targeted searches of notes/IDEAS.md and data/research-map.json for the two phrases, packed date, museum keys and deadline found no identical trial. I2244-1 suggests a driver test by opening collisions. Here the queue specifies literal keys and a run statistic instead. Known lengths, rank range, shared first 66, related openings and no doubles are public. No held-out claim.

Rebuild triangles from rows and check JSON and CSV against them in natural order. Rank ascending across the nine bodies. Preserve raw index 0 and body clock 0 (66), reset both counters at clock 1. Use W060 solver.py's W004 alphabet and zero-based ranks. In listed order take SALAINENDEADLINEHAKKEREILLE and TIEDOTPIILOTETAANSALAUKSENTAAKSE, encoding signs + then −, digits 11102019, 91020111, 10112019. For each of 12 settings encrypt c = p + sign × phrase[j] mod 83 then advance j by 1+c+digit cyclically. Invert directly, replay by exclusive cumulative wire and digit sums, check all frames and payloads. Test all ranks and both K first-runo verse samples (NFC uppercase letters only, first legal no-double window per length including join to 66), and require known-text detection of one changed wire rank. Check the statistic by two implementations.

Score each setting by longest contiguous run of alphabetic characters (including lowercase filler) or literal spaces within one payload. Compare maximum across 12 to 199 N1 maxima, inclusive plus-one upper tail, one test at .05. For replicate i=1..199 seed Python Random by big-endian SHA256(W535|N1|i), shuffle each original payload in panel order until no adjacent equality including the 66 join. Read all distinct actual outputs and the strongest null winner in full, first tied draw and listed setting. L requires significant maximum, coherent EN or FI clauses on two panels continuing on a third under a winning setting, exact replay, no comparably readable null. For attribution require the printed schedule strictly above both decoys for its phrase and sign and above the other dates' pooled maxima. Report individual comparisons even on failure. No L hit means NOTHING for this menu, failed checks or unfinished cells UNCLEAR. No fitted key or gate.

### Follow-up A — Is the date comparison capable of distinguishing dates?

Fixed 2026-12-12 10:43:21 UTC after primary inspection. Independently rebuild all 12 texts via CSV and closed-form cycle sums. Check rank-by-rank and recompute N1 maxima from fresh copies of the input with identical seeds. Measure how often each decoy actually changes a phrase index, key letter and run eligibility relative to printed. As a sensitivity check keep the first 24 body symbols (shared openings), shuffling the remainder with the same rejection and SHA scheme, arm N24, i=1..199. Compare the same 12-way maximum. This diagnostic can only challenge robustness, never upgrade a miss. Read its strongest winner. Also tabulate W004 HEAD-only maxima under both nulls as a sensitivity check with no new decision.

Test whether long clean text is sufficient for strict attribution using 6 legal nine-panel K packets per language per generating setting (144 packets). Within runo I choose uniform starts rejecting doubles including joins, no start reused within packet, Python Random with W535|K-<zero-based menu index>-<EN or FI>|i for i=1..6. Up to 10000 attempts per panel, no redraw of failed packets. Compare all 12 settings per packet, require exact truth round trip and score 135. Count unique generating setting wins, strict true-date wins pooled over signs and phrases, and wrong-date ties. Do not treat overlapping verse draws as independent estimates. This tests the discriminator, no Eye fit or gate.

### Follow-up B — Can any decimal date remove the nontext symbols?

Fixed 2026-12-12 10:44:54 UTC. A necessary alphabet test only. Do not select, retain or decode any new key. For each phrase and sign, count schedules by how many of 1,018 payload cells must be outside (i) HEAD, (ii) L letters and spaces, (iii) L plus the punctuation in `.,:;?!'"-()`. First take the union of possible emitted ranks over all phrase letters, even granting independent unrestricted letter choice at every cell. Tabulate forced failures per panel and longest possible unbroken spans under this relaxation. Then allow every 8-digit schedule including leading zeros and invalid calendar dates, fixed reset as in primary. Count the population of 10^8 by total outside-set cells via polynomial dynamic programming over digit prefix sums conditioned on the final sum. Cross-check by independently splitting at four digits and convolving half histograms, brute force on smaller digit sets and checking each supplied K plant's actual outside count is supported. A positive lower endpoint excludes fully in-set text for that family. Report endpoints and fraction with at most 10% exceptions, no readability test, extra Eye decoding, fitted key, or significance claim. This distinguishes an alphabet limitation from choosing the wrong date.

### Follow-up C — Does the failure depend on all nine panels using one date?

Fixed 2026-12-12 10:46:36 UTC. Aggregate counts could conceal a clean panel. Test each payload separately under an enlarged class containing every period-eight increment schedule, arbitrary starting phrase position, arbitrary date phase and independent choices on every panel. With t=8q+r, strip t plus prior wire sum from the index. The remainder is qD+B[r] modulo phrase length. Grant all residues D and independent B[r], ignoring decimal restrictions. For each D sum the eight per-residue minimum forced misses, then take the lower envelope over D. Independently check by partitioning cells on each residue into sets of allowed B and counting maximum overlap. Also bound the longest possible entirely in-set interval at any position via running intersections per residue and replay via sliding windows. Use B's three banks plus its punctuated bank with digits 0–9 added. Report forced misses, complete-panel feasibility and span bounds, no schedule or plaintext selection. Verify genuine K wires, deliberately illegal examples and small exhaustive residue models. Separately drop periodicity completely while keeping the additive clock common across panels. Then each t can have an arbitrary shared residual. Sum minimum violations at each t, independently verify via the same overlap counts. These are deterministic necessary conditions, no new positive decision.

### Follow-up D — Resolve the digit-allowing cases

Fixed 2026-12-12 10:48:16 UTC. C left eight full panels individually possible only after including decimal plaintext digits and granting unconstrained residuals. For those eight cases count all paths through eight successive decimal increments including the final wrap, once from phase 0 and once from all starts. Preserve C's bank including digits and allow any eight-digit string. Check every positive count by splitting paths into a forward and a backward four-step half with matching middle phase. Check joined constraints on every pair of individually feasible panels under the same phrase and sign, allowing a constant phase difference. Check known K controls, exhaustive small radix and negative controls. Count only, no selection, key, text or change to L. Zero paths excludes a complete panel for this bank and rule. Separately complete B's all-panel histogram for this bank as the direct measure of how much the digits help.

## What was run

From the repository root, run `python3 -B scripts/work/W535/<name>.py` in the order below with Python 3.9.6 and the standard library. The scripts use the existing W060 constants. Files under `results/work/W535/` give the data behind the tables. No installations or downloads.

| Name | Receipt | Seconds |
|---|---|---:|
| deadline | screen.json, read.txt | 21.86 |
| contrast | contrast.json, conditional.txt | 25.85 |
| support | support.json | 32.86 |
| bounds | bounds.json | 36.61 |
| digitwalk | decimal.json | 253.30 |

The first two timings are initial runs. A repeat with output delimiters and cached JSON reads took 21.66 and 30.38 seconds respectively. All text payloads and both receipts apart from timings matched. The E reader checked 1,036 physical triangles including framing against both derived files. Sorted body values were exactly 0–82. The preserved frames were 50,80,36,76,63,34,27,77,33 followed by 66. The nine payloads contained 97,101,116,100,135,122,117,118,112 cells. EN and FI K samples start from the verse beginning “In primeval times” and “Mieleni minun” in the queue's two Gutenberg files, offsets measured in letters. All 24 directional rank sweeps, 216 legal verse round trips and 216 middle-cell corruptions passed. Corruption was detected against known text, with the first mismatch at the altered cell. This reversible cipher cannot authenticate a wire by itself.

## Results

### Literal trial

Each cell gives the longest run across nine panels. Signs refer to encryption. S and T stand for the first and second phrases in the protocol.

| Phrase and sign | Printed | Reversed | Month first |
|---|---:|---:|---:|
| S + | 9 | 10 | 9 |
| S − | 10 | 10 | 9 |
| T + | 11 | 11 | 9 |
| T − | 10 | 14 | 8 |

No strict printed win even within a row. The strongest printed run was `KÄÅNgfÖOkbK` on W4 at payload offset 32. The overall winner was `XWWaVOdNFJehoE` on E3 at offset 56. Of 199 N1 maxima, 86 reached 14 or more (36 ties), giving **87/200 = .435** for the sole primary test. There were 7,086 panel shuffle attempts for 1,791 accepted panels. Each rejection starts from the original payload. A uniform permutation of labelled copies is uniform over distinct orderings because every multiset ordering has the same number of labellings.

I read all 108 distinct actual panel strings and the nine strings from the strongest N1 winner (draw 17, T + month first, run 18 on W3, `ÖPKZXgPEALFSghbnLC`). None had sustained English or Finnish. In read.txt groups 0–11 follow menu order, 12 is this null, and outer bars delimit each payload. All settings re-encrypted all nine raw panels exactly. This is a check on the inverse, not evidence for the date.

### Follow-up A results

At zero-based payload index t the independent implementation used the sum of earlier wire ranks plus t plus 15 times the number of complete eight-digit cycles plus the remaining digit prefix sum, modulo phrase length. It reproduced every actual character, all 2,388 N1 setting maxima and the selected null. The printed and month-first schedules differ in cumulative displacement only at t mod 8 equal to 2 or 3. Their indices differ in 258 cells, changing 243 S and 240 T letters. Reversal changes 887 indices and 800 S or 820 T letters. These are counts across positions, including repeated openings.

Preserving the first 24 body cells gave 58/199 maxima at least 14, inclusive tail 59/200. I read draw 97's winning T + month-first output in full (22 on E2), also gibberish. Restricting to uppercase plus space gave an actual maximum of 7, with inclusive tails 196/200 and 189/200 for N1 and N24 respectively. Neither sensitivity check affects the decision.

All 144 generated packets attained 135 under their true setting. Counts below are unique wins out of 24 per date and language. The counts for strict date wins were identical.

| K | Printed | Reversed | Month first |
|---|---:|---:|---:|
| EN | 20 | 22 | 18 |
| FI | 23 | 22 | 22 |

Thus 17 packets tied a different date. In all 144 the true setting alone reached 135 under HEAD. The generous run rule accepts lowercase filler in a wrong decode. These controls check numerical discrimination, with overlapping verse windows and no claim of independent samples or human readability for every window.

### Follow-up B results

Let H be the 29 uppercase letters and space, L add lowercase a–o, P add the eleven punctuation marks above and D add decimal digits to P. Even before using the clock, S + can never emit ranks 48–67 from L. For example, an uppercase or space rank is at most 29 and S's largest key rank is 18. Lowercase starts at 68 and wrapping only returns low values. Analogous impossible intervals for S −, T + and T − are 30–49, 50–67 and 30–47. Respectively 262, 249, 225 and 212 wire cells fall in those four forbidden intervals. Even allowing any phrase letter at every step, the longest unbroken L spans are at most 17, 23, 20 and 23.

The table reports the range of counts **outside** each bank among all 100,000,000 decimal schedules per row, retaining fixed resets. D was added in follow-up D.

| Arm | H | L | P | D |
|---|---:|---:|---:|---:|
| S + | 611–702 | 425–524 | 262–393 | 149–266 |
| S − | 597–691 | 407–514 | 262–392 | 144–278 |
| T + | 598–712 | 409–530 | 265–409 | 140–276 |
| T − | 595–706 | 394–528 | 272–401 | 142–287 |

Zero schedules get down to 10% exceptions in H, L or P. To count without recovering keys, fix the total digit sum s from 0 to 72. At t=8q+r the digit contribution is qs plus the sum of the first r digits. For each r and prefix sum, accumulate the number of misses over all panels and cycles. Starting with polynomial 1 at prefix sum zero, multiply by x raised to this miss count and add to each reachable next sum after one digit. Keep the final polynomial at s and add over s. A coefficient counts schedules with exactly that many misses. Packing coefficients into 32-bit fields is safe because even the total is below 2³². Independent verification grouped four-digit halves by sum modulo phrase length, using suffix sums from the right and convolving the two cost histograms. All coefficients matched. There were 12 short synthetic comparisons against direct enumeration of 3⁸ strings each. All 144 K generating paths had zero H misses and so also zero L and P misses.

### Follow-up C results

After removing the known wire contribution and t, each allowed plaintext cell induces a set of possible offsets. For common unrestricted offsets take the most overlaps at each clock. For a period-eight schedule with digit sum residue d, subtract qd from each offset set, then count overlaps by r within each panel. In both cases the difference between group size and maximum overlap is the minimum number of exceptions. The latter calculation ignores adjacent-residue restrictions. Intersecting sets on successive windows and separately tracking each offset's most recent failure gave identical span maxima.

| Arm | Shared arbitrary clock misses H/L/P/D | Independent period-eight relaxed misses summed H/L/P/D | Smallest single-panel P misses | Longest possible P span |
|---|---|---|---:|---:|
| S + | 495/311/91/17 | 501/326/124/17 | 10 | 68 |
| S − | 485/289/91/10 | 493/301/124/20 | 9 | 58 |
| T + | 442/269/79/8 | 456/286/103/10 | 7 | 65 |
| T − | 451/256/80/10 | 460/268/111/14 | 9 | 72 |

Thus no panel can be entirely P even allowing independent dates and phases. A shorter clause is not excluded by this argument. All 108 tiny exhaustive checks, 24 legal K controls and 24 damaged controls behaved as required. The damage put a rank outside the H support of every phrase position.

### Follow-up D results

The eight relaxed D cases were S + E1/W2, S − W1, T + E1/W1/W2/E5 and T − W1. For a fixed total residue d, let each of eight phase sets contain the offsets passing all cells at that residue. Between successive offsets the modular difference must be 0–9. The last step must reach the initial offset plus d. Both phrase lengths (27 and 32) exceed 9, so each admitted step specifies exactly one digit.

All eight cases had **zero** paths from phase zero and **zero** from any phase. All seven same-arm panel pairs also had zero, including arbitrary relative phase. The forward counts agreed with joining four-step counts from each end. Four binary-digit enumerations over all starting phases, unrestricted and impossible mask controls, and 24 positive K panel pairs passed. Both full histogram methods also agreed for D. Every fixed-reset schedule leaves at least 140 cells outside D. This is a count of symbols outside a chosen alphabet, not an estimate of wrong plaintext characters.

## Limits

L's 199 shuffles measure a within-job comparison given the panel counts, head and no doubles. They do not model all cross-panel relationships or correct for retrospective choice of the museum wording. The date describes a historical promise, with no established link to the Eyes. The extra bounds assume additive or subtractive W004 ranks, one of the specified phrases, and the respective clock restrictions. Longer readable texts may contain characters outside D. A full-panel alphabet failure alone does not disprove a short embedded clause. Only the original 12 settings were judged for readability. No key was fitted, no gate was attempted, and no search was capped.

## Next

No further W535 run proposed. The named settings, every decimal date including non-calendar strings, and independent starting phases for the complete-panel check are exhausted. More date permutations cannot repair those violations. Changing the alphabet or how the key acts would require a separate hypothesis.

WORK_SUMMARY id=W535 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
