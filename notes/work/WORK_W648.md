# W648 — Test the recitation formula in adjacent verse lines (Codex worker, GPT-6, 2026-12-14 01:48:38–02:10:25 UTC)

## Result

Neither three-line passage matched at any of 2,371 starts across the four forms. All four failed inside line one.
No other runo VIII triple matched either, so there is no phrase to attribute.
Even with arbitrary gaps between words and any interior deletions, the repeated word endpoints cannot fit within the printed word lengths.
For the anchor-first passage just the order of the L and M initials suffices if each word occupies at least two cells.
This rules out these local substitution readings, leaving other encodings and the meaning of the eyes open.

## Test as fixed before running

Batch 31 C, E and Finnish K. G2253 F2253-23 is qualified by CHECK_2253, which identifies recitation immediately after spell casting in VIII. The wording is a candidate, with no inference about the broader history of writing. Targeted searches of notes/IDEAS.md and data/research-map.json for Luki synnyt, syitä myöten, recitation formula, runo VIII, internal consonants and Kalevala found dictionary ambiguity (I2228-2) and related book-wide one-character and wheel screens (including notes/HOMOPHONIC_KALEVALA_SCREEN.md), no prior exact three-line two-form test.

Use PG7000 Finnish verse within W372 boundaries (scripts/work/W372/samples.py), NFC uppercase alphabetic runs. Locate LUKI SYNNYT SYITÄ MYÖTEN (file line 2985). Use lines [2985,2987] and [2984,2986] inclusive in verse order. Join letters or retain each word's endpoints and internal non-AEIOUYÄÖÅ positions, no duplicated indices. Flag even copies of each consecutive run on the joined stream, including across boundaries. Count distinct later cells bearing tokens already in line one, require ≥4. Record distinct reused token count also.

Rebuild triangles physically and check scripts/corpus.py, messages.json and trigrams.csv. Rank by ascending body value after discarding raw 0, keep head rank 66 outside search. Test every forward start from body 1 through last whole placement separately in E1,W1,E2,W2,E3,W3,E4,W4,E5. Same token iff same rank over the entire span. Compare first-occurrence codes and direct pair constraints at every start. Report maximal prefixes, ties and conflicting pairs. Repeat for every other consecutive VIII triple under both forms. Count rivals at the same start (even if different length), also exact-span rivals. Require no other source triple at that start for attribution. Plant 24 synthetic matching spans (all four forms × six, left/interior/right balanced), and break a repeated binding with an unused rank in each. Check both procedures.

Zero qualifying hits excludes precisely these templates, both upper tails then 1 by definition. Otherwise count all target hits over the four arms vs 999 N (uniform independent panel payload permutations rejecting adjacent equals including head join) and 999 consistent per-distinct-word letter permutations rebuilding both projections and flags. Recheck eligibility and full menu per replicate. Seed Python Random by big-endian SHA256(W648|arm|replicate), arm N or words, 0-based replicates, natural panels or sorted words. Inclusive plus-one, Holm .05 over both tails, require both and unique attribution for a lead. Compatibility alone gives no reading. No fitted recovery.

### Follow-up 1 — partial vowel retention, fixed before running

Because the first line already fails, test the whole interval between forms. For the two target triples independently keep or drop each internal vowel occurrence, including independent decisions within a word or repeated word. Keep every other position and rebuild flags. Test all starts that can fit even the shortest span. Enforce C and ≥4 predictions as before. Prune only on an irreversible pair contradiction or impossible remaining length. Count paths including distinct masks that emit identical text. Cross-check by independent enumeration of line variants and direct pair tests for surviving prefixes, with a matching and corrupted positive example for each target. Zero closes the enlarged family. Any survivor would be exploratory compatibility only. Separately replay the original complete menu from CSV and a new source parser with forward/reverse label checks.

### Follow-up 2 — error and line-boundary sensitivity, fixed before running

Use only the original four strings. Obtain a lower bound on transcription errors without choosing any key. For each token, count occurrences minus the largest multiplicity of a single rank at its positions. Sum across tokens. This is the exact minimum number of cells to ignore for the necessary equal-token ⇒ equal-rank rule alone. Distinct tokens can share a rank here. Minimize over starts, recording all minimizers, and independently check via a disjoint partition of each token's positions into groups of mutually different ranks (each group costs size minus one). Repeat with each line independent anywhere, even across panels, flags reset and no ordering constraint, so that arbitrary inter-line gaps or changes of alphabet are allowed. Also allow one isolated insertion or deletion after tokenization anywhere within each triple (ignore an extra glyph or skip one token), recalculate the same bound at every legal placement and independently verify each. A positive bound rules out that relaxation. Zero only means this necessary condition passes. Controls use ideal repeated patterns and injected errors including both insertion directions, checking all group costs on exhaustive short inputs.

### Follow-up 3 — how far could abbreviation go? Fixed before running

For the two target triples keep every word's first and final position and make every interior position optional, even consonants. Keep C flags and the four later positions rule. Count the unconstrained mask menu exactly with lengths, plus the number passing prefix and complete checks. This is a conservative superset of every word-dependent endpoint-preserving abbreviation without expansion, reordering or separators. Use two independent procedures. One branches with pair contradictions, one enumerates possible word subsequences and tests word extensions by last occurrence distances. Validate on injected examples and exhaustive small cases. Zero closes this superset. Any match gives only a limit on exclusion because free omissions were chosen after the primary failure, no attribution or inferred spelling.

### Follow-up 4 — arbitrary gaps between words, fixed before running

Both triples require the same seven words of VIII 179–180. Test these alone with any nonnegative gaps between words in one payload. Allow independent internal vowel retention. Ignore the content of all gaps and every interior letter. The endpoint pairs LI ST SÄ MN LT LA MN are unflagged for these words even under maximum vowel removal, and the adjacent word endpoints differ. Assume gaps are separators or omitted cells which do not extend letter runs. Widths range independently from compressed to full inclusive. Count all ordered disjoint window tuples before constraints, then require only equality for repeated endpoints (L, S, T, M, N). Check independently from the opposite direction and plant a legal separated core. If necessary endpoint constraints survive, check actual permitted words and full C on those placements, flagging across joined words, keeping ≥4 forecasts for the anchor-first reading but reporting all exact matches. Zero even without the forecast rule excludes both triples with such gaps. Any survivor is diagnostic only.

### Follow-up 5 — joint limit of the two relaxations, fixed before running

Combine arbitrary word gaps with arbitrary interior deletions. Require the shared seven words as an ordered subsequence of disjoint word spans in one payload, still preserving each word's endpoints. The final T of LUOTTEHET may now be flagged. No other word endpoint can change flag, including the other T at the end of SYNNYT. Search the relaxed core before the flanks, without imposing a forecast minimum on the core. First test just endpoint C, permitting either final T status at LT where feasible, then enforce whole-word C. Independently check from word candidates with the local pattern already exact. For core survivors only, add the appropriate third line before or after and enforce ≥4 forecasts, allowing arbitrary gaps also at the line boundary. Stop at existence for each triple if there are many solutions, verify any witness directly. Check positive separated and negative contradictory fixtures. A surviving endpoint mask or complete match in this exploratory space carries no attribution. A zero excludes only this order, segmentation and token rule.

## What was run

Run from the root with `python3 -B scripts/work/W648/<name>.py`, using the standard library. The main screen reuses `physical()` from W625, including scripts/corpus.py and a separate row reconstruction, and checks all CSV records. The independent replay uses only CSV digits for glyphs and literal heading boundaries with character-by-character word extraction. Body lengths including the fixed head sum to 1,027. Payload lengths in order are 97, 101, 116, 100, 135, 122, 117, 118, 112 (1,018). The initial setup stopped before any placement comparison on unavailable `python`, then unavailable itertools.pairwise, then a size assertion counting the nine heads as payload. Used python3, zip and the correct payload size. No test criterion changed.

| Script in run order | Scope | Elapsed seconds |
|---|---|---:|
| screen | All VIII triples in both projections, plus fixtures | 3.70 |
| variants | Follow-up 1 | 0.21 |
| replay | Independent main and first-line mask audit | 2.43 |
| errors | Follow-up 2 | 13.88 |
| endpoints | Follow-up 3 | 26.39 |
| gaps | Follow-up 4 | 33.16 |
| joint | Follow-up 5, shared words | 140.10 |
| flanks | Follow-up 5, both outside lines | 4.46 |
| order | Follow-up 6 | 4.12 |
| explain | Follow-up 7 | 19.95 |
| certificate | Follow-up 8 | 0.03 |

Receipts are in `results/work/W648/`. The main receipt includes input hashes, chart, target texts, forecast positions, fixture positions, prefix histograms, all tied longest misses with conflicts, and all 556 rival rows. In its token strings lowercase means a flagged copy. All searches are deterministic. No fitted decoder, linguistic scoring or gate.

## Results

The runo contains 282 verse lines. The fragment at PG7000 lines 2984–2987 (VIII 178–181, normalized words) is

    SAI ITSE SANELEMAHAN
    LUKI SYNNYT SYITÄ MYÖTEN
    LUOTTEHET LOMIA MYÖTEN
    MUTT EI MUISTA MUUTAMIA

Each row below passed the source-side prediction requirement. Forecasts count later positions, with distinct bound token types in parentheses. The longest prefix is measured over starts that can fit the whole triple. A witness gives the panel and **body** start, then the two conflicting **zero-based relative offsets** and ranks.

| First verse | Form | Length | Forecasts | Starts | Best prefix (ties) | Example conflict |
|---|---|---:|---:|---:|---:|---|
| 179 | full | 61 | 30 (10) | 478 | 10 (3) | E1 at 36, I/S at 3/10 both rank 47 |
| 179 | short | 37 | 17 (6) | 694 | 8 (15) | W1 at 17, T/T at 6/8 rank 1/11 |
| 178 | full | 59 | 26 (9) | 496 | 7 (5) | E2 at 56, S/S at 0/7 rank 10/81 |
| 178 | short | 36 | 19 (7) | 703 | 6 (19) | E1 at 43, S/S at 0/6 rank 19/72 |

Zero matches in 2,371 target placements. Every conflict precedes the first line break, so no later prediction was reached. Each of the 278 rival triples qualified in both forms. Zero rival matches in 137,411 full and 189,251 compressed placements, longest rival prefixes 13 and 14. There is no hit at which to count rivals or assign a phrase. Both inclusive upper tails equal 1 since every null count is nonnegative, so no draws were needed. All 24 planted spans passed and 24 corrupted bindings failed. The first-occurrence, pair and independent two-direction checks agree across 329,033 placements. No output was selected for reading.

### Follow-up 1

At 178 and 179 respectively, 23 and 24 optional vowels give 5,028,970,496 and 9,831,448,576 in-bounds mask/start combinations, including duplicate emissions. Prefix pruning covers these counts without enumerating every suffix. Neither first line can match even when reserving only the shortest continuation. The longest prefixes remain 7 and 10. Separate first-line mask enumeration confirms this, and polynomial length counts agree with the binomial counts. Both hybrids pass injection and reject a broken final binding.

### Follow-up 2

Minimum further ignored cells required even allowing distinct tokens to share a rank, across all offsets. The last two columns allow one free alignment slip before counting the remaining conflicts.

| First verse | Form | No slip | Extra glyph | Missing glyph |
|---|---|---:|---:|---:|
| 179 | full | 37 | 37 | 36 |
| 179 | short | 20 | 20 | 19 |
| 178 | full | 36 | 35 | 34 |
| 178 | short | 18 | 17 | 17 |

The extra and missing scans include both edges, counting 221,151 slip placements in total. Individual lines 178 through 181 placed independently still need at least 6, 6, 5, 8 ignored cells in full or 2, 3, 3, 4 compressed. These are fixed token positions, not edit distances on the original words. The disjoint conflict groups certify the bounds at each start. On 9,330 tiny cases, exhaustive enumeration confirms the costs. See errors.json for histograms and ties.

### Follow-up 3

Each triple has 39 optional interior positions. At 178 and 179 respectively, 369,161,029,025,792 and 359,265,424,375,808 mask/start combinations reduce to 1,526 and 468 compatible first-line mask/start pairs with space left for the shortest continuation. Zero complete triples, even before requiring forecasts. Last-occurrence replay agrees on first-line counts and empty complete sets, with both injected cases and 256 tiny exhaustive checks passing.

### Follow-up 6 — can endpoint order alone certify the miss? Fixed before running

Remove even the word width ceilings. Read endpoints as a subsequence with arbitrary amounts of material between any two, including within words. Require only repeated ranks for the always-unflagged recurring endpoints and ignore every inequality. Thus the shared seven words require L I S · S · M N L · L · M N. Prefix S I · · S N or suffix M · · I M A M A. Treat the second I in SAI ITSE and the final T of LUOTTEHET as unconstrained, covering flag resets at the join and optional internal consonants. For the suffix retain the A endpoint of LOMIA where repeated. Test existence on both full endpoint strings in every panel by enumerating the ranks at recurring positions only, with greedily earliest legal placements, and check independently in reverse. Validate both directions against direct combinations on small cases and remove one indispensable binding from positive examples. A failure certifies a stronger exclusion. If a necessary subsequence survives, report the witness and retain the width-bounded result. No language interpretation.

Pre-run correction from enumerating endpoint flags by hand: MUUTAMIA can shorten to MAA with a flagged last A. Use M · · I M A M · for the universal suffix, with the last position free. In the fixed vowel-only compression M remains, but Follow-up 5 allowed it to drop. Audit every marked endpoint over all interior masks.
SANELEMAHAN can likewise shorten to SNN. Use S I · · S · for the universal prefix. These two cases also affect the auxiliary endpoint-only check of Follow-up 5. Its full word enumeration already includes both and uses no pruning from that check. Correct and repeat the auxiliary check, allowing both flags, and test either boundary convention for ITSE.

### Follow-up 7 — shortest explanation, fixed before running

For VIII 178–180 in the four surviving panels, keep Follow-up 6's one-way endpoint conditions, bounding each word by its printed letter count plus the same integer slack. Find the smallest feasible nonnegative slack (arbitrary gaps still allowed) by forward bounded search and independent reverse replay. For VIII 179–181, enumerate all subsets of the six repeated endpoint letters S,I,M,N,L,A, ignoring every occurrence of omitted letters but reserving their positions. Identify all inclusion-minimal impossible sets over the nine panels. Check in both directions, pruning supersets of a failed subset only by monotonicity. These are deterministic explanations, with no tail or attribution. Check the slack search on short brute-force cases. If zero slack works, the endpoint-only relaxation is insufficient for the first passage, and the complete-word screen still stands.

### Follow-up 8 — explicit index certificate, fixed before running

Audit the two-letter obstruction without any search over source strings. List every tuple of five equal glyphs and intersect with independently enumerated triples of equal glyphs at L. Use first-word indices 0,4,5 for L and 3,6,7,9,10 for M (zero-based in the eleven words of 179–181). Compare minimum word lengths two and one. The one-cell relaxation applies only if initials still bind unflagged. Recount by enumerating the interleaved pattern as a subsequence. For 178–180, give an independent bounded proof at zero slack by listing four S occurrences, testing I between S pairs, and joining remaining repeated positions. Verify against forward search and injected witnesses. This check is for an inspectable certificate of the original result, with no new attribution test.

### Follow-up 4

The seven shared words have widths 3–4, 4–6, 3–5, 3–6, 5–9, 3–5 and 3–6. The synthetic replay caught mistaken hand widths for LUKI and SYNNYT before panel checks. Counting by dynamic programming and separately by distributing unused length among eight gaps gives 348,935,975,285,137 layouts. Forward and backward joins agree on 580 passing endpoint equalities alone, by panel 0, 36, 168, 0, 36, 0, 216, 0, 124. None survives full word checks. Both separated fixtures and corresponding broken endpoint checks pass.

### Follow-up 5

With interior consonants optional too, 538,519 layouts pass the endpoint bijection, now permitting a flagged final T. Enforcing the full words leaves 2,654 distinct tuples of emitted strings and coordinates on 636 layouts. Different deletion masks yielding identical strings at identical positions count once. Counts in panel order are 104, 4, 309, 0, 165, 136, 1,718, 92, 126. The endpoint-first method and independent word joins agree exactly. In gaps.json and joint.json word paths are inclusive **payload** pairs, add one to both for body indices. All shared-core matches are compatibility checks on an exploratory menu.

Neither outside line fits any core, even checking only the outside endpoints. No candidate reached the four-forecast filter. After the flag audit below, both same-stream and reset I in ITSE give zero. Positive and broken fixtures pass. The original unindexed gap and uncached joint runs took 517.00 and 446.67 seconds in overlapping processes. Comparing every field except elapsed time verified the faster versions in the table. The corrected flank check supersedes the first 1.34-second auxiliary check.

### Follow-ups 6 and 7

Using one dot per free endpoint, the necessary order for 178–180 is `SI..S.LIS.S.MNL.L.MN`. For 179–181 it is `LIS.S.MNL.LAMNM..IMAM.`. Only repeats of the same capital are constrained. These are much weaker than C. Auditing all interior word masks verified the marked endpoints. An early auxiliary treatment of the last N in SANELEMAHAN and last A in MUUTAMIA as always unflagged missed SNn and MAa. Those final positions are free here. The full word check had included those forms throughout.

Forward earliest-copy and reverse position searches agree, with 10,935 exhaustive toy cases plus injected and broken controls. The 20-position order survives only in E2, E3, W3, E5. The 22-position order never survives. The respective unrestricted subsequence spaces have 479,734,498,269,869,506,791,157 and 12,847,740,932,142,191,775,683,637 choices. Counts are sums of binomial coefficients, not independent trials. See order.json for body witnesses.

* For 178–180 the minimum common allowance beyond each printed word length is 12, 1, 16, 5 cells in E2, E3, W3, E5 respectively. No panel permits zero. Forward and backward bounded tests agree, including 3,072 exhaustive small cases. An earlier slow replay was stopped after the replacement with remaining-frequency pruning finished. Only the completed search is credited.
* For 179–181, two inclusion-minimal impossible sets are {L,M} and {A,I,M}. All 64 subsets are covered by 46 direct checks and 18 strict supersets. M alone works only in E3, W3 and W4. A with M needs W3 or W4, while I with M needs E3. These are separate necessary constraints, so their intersection is empty.

### Follow-up 8

A short certificate for 179–181 uses only the initials of LUKI, LUOTTEHET, LOMIA and the five words starting with M. Number the eleven words from zero. Equal L ranks must occupy initials 0, 4, 5 and equal M ranks initials 3, 6, 7, 9, 10. For words at indices i < j the initial positions must be at least 2(j−i) apart, with enough room at both ends. This allows unbounded gaps, arbitrary word expansion and even L and M sharing a rank.

There are only 19 equal-rank five-tuples in all panels combined. Five leave room for the word lengths and boundaries. In body coordinates they are

| Panel | Possible M positions |
|---|---|
| E3 | 16, 35, 40, 61, 77 |
| W3 | 7, 23, 87, 93, 95 |
| W3 | 7, 23, 87, 93, 107 |
| W3 | 7, 23, 87, 95, 107 |
| W4 | 21, 66, 92, 96, 102 |

No equal-rank triple can supply L around any of the five. At a minimum width of one, W3 admits nine joint tuples, so the two-cell premise matters. This checks only unflagged initials.

For 178–180 the direct join begins with 92 four-S tuples. Applying spacing and joining I gives 49 S/I tuples, adding L leaves only two, both E3, and neither permits the M and N pairs within the word widths. The synthetic test caught an off-by-one in the required remaining length after the last S, corrected from ten to nine before the panel join. Both controls and both independent order checks agree. See certificate.json.

## Limits

One panel, forward order, this edition and its alphabetic word boundaries. C assumes repeat identity under a common local substitution. The endpoint proofs retain only necessary equalities and require distinct physical positions for the two endpoints of every word. They do not address dropped words, reordered words, other spellings with changed endpoints, contextual mappings or a different poem. The zero controls do not establish unusual behavior or historical intent. No readable text or cipher identification.

## Next

No further W648 run proposed. The endpoint certificates cover all choices of interior deletions and separators within the stated word lengths, and the original specificity menu exhausted VIII. More such variants cannot overturn the contradictions. Dropping required endpoints or changing the binding rule would test a different claim. This is why the work stops before an hour.

WORK_SUMMARY id=W648 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
