# W565 — Check hidden-rule sentences at a shared IS pivot (Codex worker, GPT-6, 2026-12-12 20:33:45–20:42:48 UTC)

## Result
None of 2,920 distinct placements matched, including both readings of WALL and both spacing conventions.
The proposed alignment is impossible on any pair of spans with the atlas's equality property and lengths. TILE and HIDE repeat the pivot I where WALL's sentence has A and E.
Even away from the atlas, TEXT ON TILE IS HIDE fails at all 1,730 starts under a fixed local alphabet.
This closes the stated crib test. It gives no evidence against other instructions or a cipher that can encode repeated letters differently.

## Test as fixed before running

Batch 27 conditional crib protocol, fixed before scoring. G2259 and CHECK_2259 F2259-5 confirm the nested reading, F2259-6 supports the rule wording only for our purposes. T2259-2 in notes/IDEAS.md concerns whether Baba has a constructed script. Targeted searches there and in data/research-map.json for the phrases, hidden rules, double flag and shared pivot found no joint placement test. This tests a proposed English pattern, without assuming shared authorship implies reuse.

* E as defined in the queue. Reconstruct physical triangles independently, reconcile scripts/corpus.py and CSV, sort body values to ranks after dropping raw index 0. Keep body 0 = value 66 outside payload. A = all 18 ATLAS.json pairs, half-open body clocks. Verify both legs against stored patterns. Align the I of IS at every paired clock including endpoints (last included clock is end minus one). The restriction applies to I. Both full phrases must fit payloads. Also tabulate the stricter both-inside-legs subset. Deduplicate by bodies and pivot clocks before scoring, retaining all supporting legs.
* Both assignments × both common spacings (delete spaces or keep single spaces) × WALL IS MELT or WALL IS ME against TEXT ON TILE IS HIDE. Tokenize separately at each start, flag a letter iff equal to its immediate predecessor, use ordinary space. Require at least two distinct shared unflagged alphabetic identities outside the pivot (excluding I,S). Require equal tokens iff equal ranks throughout the concatenation, including all cross pairs. Shared letters can occur at different displacements. Count each setting once per unique placement, split shorter hits into inherited and new. Report outside literal head (neither interval touches the pair's common prefix) and outside first 24.
* Primary statistic is total full setting hits including inherited short readings. Repeat entire menu on 999 N1 packets, independently shuffle each body payload uniformly with rejection of any adjacent equal ranks including the join to 0. Separately 999 text packets, independently shuffle alphabetic slots left and right of IS within each rule keeping spaces fixed, retokenize, share each draw over spacing, assignment and clocks. Draw MELT, ME and HIDE independently in that order, left then right, before stripping. No rejection of impossible text patterns. Seed Python Random via big-endian SHA256(W565|arm|case), arms N1 and text, cases 0–998, natural panel order. Inclusive plus-one upper tails, Holm .05 over both, require both and a full hit for SIGNAL. A hit alone is conditional compatibility. Zero excludes these placements only. Incomplete checks give UNCLEAR.
* Compare first-occurrence codes to independent pair equality matrices using offsets from opposite ends. Record first contradictions. Require 24 legal injected successes covering all eight settings including boundaries and 24 forced binding failures. This is a fixed crib screen, no key fit or decoding.

## Follow-up 1 — Separate alphabets and unrestricted pivots (fixed before extension)

The shared two-cell pivot alone blocks all eight settings. Distinguish a bad alignment from a bad local spelling. Keep the six literal strings and flag convention. Drop all cross-bindings and allow an independent injective alphabet per leg. Count local hits in A, then at every legal start in each of nine payloads. Count ordered WALL/HIDE pairs across distinct panels at any relative offset, common spacing, with and without a single joint alphabet. No ranking or offset selection. Require exact partitions as before. Also check the weaker necessary condition of repeated letters agreeing even if distinct letters can merge. In each spacing find smallest sets of required equalities sufficient to block HIDE across the entire corpus if possible. No inference from post hoc subsets. Replay independently by enumerating the actual equal-glyph gaps, reconstruct all pivot witnesses and verify the conflict CSV. Test 24 synthetic pairs with legal disjoint alphabets that should pass separately and fail jointly. For calibration repeat the full expanded scan on the same 999 N1 and 999 text packets. Descriptive only, no promotion or revision to the primary rule.

## Follow-up 2 — Interrupted HIDE rule (fixed before running)

Since HIDE fails even separately, bound robustness to missing separators and extra glyphs without choosing their locations. Drop WALL, cross-bindings, atlas, spacing constraints and inequalities, keep the 16 letters of TEXTONTILEISHIDE in order in one payload. Require only that the three T positions, three E positions and three I positions each carry equal glyphs. Enumerate ordered triples of equal ranks and join on word offsets with at least the required distances (including before and after the repeated positions). Independently replay by left-to-right enumeration of the nine required positions. Count supporting sets of nine positions, not ways of filling gaps. Also count those allowing each of the five words to remain intact by testing starts with unconstrained interword gaps, and verify via direct word enumeration. Record minimum extra cells for any support. Zero rules out even arbitrary insertions under these necessary conditions. Nonzero gives a limit of the certificate only. Test 24 inserted controls and 24 negatives with only two triply occurring ranks and no rank occurring six times. This deterministic relaxation makes no statistical claim.

## Follow-up 3 — Binding errors and pivot conditioning (fixed before running)

1. Intersect the interrupted supports with A by requiring I of IS at the paired clock and the same glyph on WALL's I. Also tabulate single-leg exact rates on the oriented A sites and full-corpus inherited WALL prefixes for context.
2. Keep the original contiguous strings. Find the minimum number of cell observations that have to be ignored for equality consistency, for all 2,920 joint placements and HIDE alone at all starts. This is a deterministic robustness bound, without changing flags, shifting clocks or fitting a key. For each token, count occurrences outside its largest glyph class, sum for a lower bound (distinct tokens may merge). Then additionally forbid merging by solving minimum vertex cover of the matrix of pair contradictions. Replay the exact number via the maximum number of cells retainable with no repeated class on either axis of the token-by-glyph contingency table, with a separate recurrence. Verify on exact plants and forced single errors. Report histograms and minima, no promotion for near matches.
3. N1 rarely even supplies IS. For a stronger diagnostic, at each oriented placement relabel the second panel to make its two pivot ranks match the first, preserving both within-leg partitions and hence atlas isomorphism. Test whether any letter-only constraints survive within each leg before other cross-links. Independently of this diagnostic, verify end-to-end enumeration on 24 full-size packets injected at actual atlas endpoints and 24 matched errors keeping IS unchanged. Count recovery at the specified setting and rejection of the forced error, not absence of inherited ME. No main-rule changes or additional inferential tests.

## Follow-up 4 — Could an atlas pair carry these strings? (fixed before running)

The scanner injections verify the implementation but can break the pattern that led to selecting A. Before attributing the miss to an Eye-specific feature, separate two selection effects. First require only that the two legs agree up to renaming. On the common part covered by both phrases within a leg, the two token equality matrices must then agree. This condition is also sufficient for an isolated pair with unspecified leg pattern — extend the induced partial bijection on labels and fill unused paired clocks with fresh labels. Second freeze the actual within-leg signature and check each phrase's overlap with that signature. Score every raw clock and the union of constraints on duplicate sites (all supporting rows must pass). Also inspect HIDE alone. Report necessary-condition counts, distinguishing raw pair and deduplicated units. Independently replay with first-occurrence codes and equality pairs. Construct synthetic no-double pairs for each raw survivor of the first test, verify exact joint placement and isomorphic legs. For the second test, build positive controls on the constructed signatures. If no frozen-pattern survivor, the corresponding conditional null is degenerate. No statistical promotion.

## Follow-up 5 — Sharp length certificate (fixed before running)

The generic count in Follow-up 4 is zero, so its construction branch has no positive examples on A. For each of the eight settings enumerate every left/right margin through saturation at the end of the longer phrase on each side. Find the smallest leg length that rules out every pivot irrespective of glyphs. Prove it by two pivot-relative repeated-I comparisons. Check necessity with explicit synthetic isomorphic counterexamples at the preceding length, including both assignments. Verify every constructed positive both by the normal signature test and by the second implementation. This distinguishes an impossible design from a failed detector.

## What was run

From repository root, Python 3.9.6, standard library only. Run `python3 -B scripts/work/W565/<name>.py` in the order below. Corresponding JSON receipts and conflicts.csv are in results/work/W565/. Timings are elapsed seconds measured inside each run. CSV line endings normalized to LF after scoring and the audit replayed.

| Name | Scope | Seconds |
|---|---|---:|
| screen | E and A reconciliation, primary, injections and two 999-packet nulls | 6.01 |
| extension | Independent conflict audit, full payload index, both 999-packet nulls | 74.67 |
| interrupted | Triple joins, ordered search and intact-word scan | 2.02 |
| bounds | Two exact recurrences, conditional checks and second injections | 3.39 |
| selection | Raw and unique atlas feasibility | 1.04 |
| certificate | Saturated length sweep and tight constructions | 0.13 |

No downloads, decoder, key recovery or gate. Only W565 paths were written. All nine panels agreed across the stored triangles, corpus routine, independent alternating triangle walk from the rendered rows, and 1,036 CSV records. The 1,027 body clocks include nine 66s at clock zero, leaving 1,018 payload cells. All 18 pairs matched both stored signatures and forward maps.

## Results

### Decisive contradiction

Take the I in IS as offset 0. These are unflagged letters in both readings.

| Spacing | Distance d | WALL at −d, 0, +d | TEXT at −d, 0, +d |
|---|---:|---|---|
| stripped | 3 | A I E | I I I |
| single spaces | 4 | A I E | I I I |

Every atlas pair preserves equality in both directions. If the pivot has at least d earlier cells in its leg, comparing −d to 0 requires the same glyph on the TEXT side and different glyphs on the WALL side. If it has at least d later cells, 0 and +d give the same contradiction. To avoid both, a leg can have at most (d−1) + 1 + (d−1) cells. Thus **length 6 stripped or 8 spaced suffices to rule out every pivot**, even for separate injective alphabets. The atlas lengths are 25–34. This proof includes phrases extending past leg ends.

Follow-ups 4–5 verified zero generic survivors on all 4,120 raw setting placements. Even HIDE alone disagreed with the observed signature on the portion inside each leg. Among 656 margin cases through saturation, exactly 100 passed, all with both margins below d. All 100 constructed positives passed joint and leg checks, including centered pivots at lengths 5 and 7. A longer margin exposes no new phrase cells past saturation. The ordinary scanner controls can alter the registered pattern. The sharp-length controls show why injecting both exact phrases into an intact long isomorphic pair cannot work.

### Primary counts and controls

515 aligned clock pairs collapse to 365. Multiplicities 1, 2, 3 and 4 occur 286, 26, 35 and 18 times. All 365 fit each of eight settings. In the receipts the first bit denotes spaces, the second WALL on the second leg. Counts below are per reading of WALL. Every hit column is zero, including inherited ME and ME-only.

| Spaces | WALL leg | Both entirely in A | Outside literal prefix | Outside first 24 | Hits |
|---|---|---:|---:|---:|---:|
| no | first | 185 | 364 | 362 | 0 |
| no | second | 185 | 356 | 355 | 0 |
| yes | first | 137 | 359 | 355 | 0 |
| yes | second | 137 | 350 | 346 | 0 |

Totals are 1,288 fully internal, 2,858 outside the pair's literal prefix, 2,836 outside first 24. The unflagged shared letters beyond IS are L,E,T for MELT and L,E for ME. Only E1[63] and E2[75] share I's rank (30). Only pivots E1[62]/E2[74] and W1[85]/E2[60] share S's rank one clock later (30 and 10 respectively). No common two-cell pivot. Both-end replay and all 2,920 first conflicts agreed. In conflicts.csv g,h are zero-based in the first leg's phrase followed by the second's, h earliest then g earliest. Token columns use first-occurrence codes.

All 999 N1 and 999 text packets scored zero. Both inclusive p values and both Holm-adjusted values are 1. N1 supplied zero, one or two shared IS sites in 938, 58 and 3 packets. Text shuffling cannot alter the failed pivot. No statistical deficit is claimed. N1 breaks atlas structure, and conditioning on that structure instead forces the observed zero by the proof above.

All 24 boundary/interior plants passed and all 24 broken I bindings failed. The independent panel alphabet controls passed separately and failed jointly in 24/24. Another 24 full packets at registered first, last and middle clocks recovered all 12 MELT plants with their ME prefixes and all 12 ME plants alone. Changing the first E in TEXT while keeping IS intact eliminated every hit. No output was selected for reading.

### Follow-up results beyond the atlas restriction

| Local rule | Exact / starts | Repeats only / starts | Exact oriented A sites / 730 |
|---|---:|---:|---:|
| WALLISMELT | 11/937 | 12/937 | 9 |
| WALL IS MELT | 0/919 | 0/919 | 0 |
| WALLISME | 737/955 | 955/955 | 520 |
| WALL IS ME | 1/937 | 8/937 | 0 |
| TEXTONTILEISHIDE | 0/883 | 0/883 | 0 |
| TEXT ON TILE IS HIDE | 0/847 | 0/847 | 0 |

Follow-up 1. The short stripped WALL string has eight distinct tokens, explaining the weak constraint. Eleven of its exact local hits are MELT prefixes, leaving 726 others. The one spaced local ME hit is W2[91:101]. None of these local coincidences is a joint reading. The oriented column counts paired sites, which can reuse a single local start. Across 2,877,632 ordered distinct-panel start combinations, no HIDE leg survived even the repeats-only filter. No HIDE survived either expanded null in any packet. In both spellings the T at 0 agrees with 3 in seven windows and with the third T (6 or 8) in eleven, never both at once. Each single required equality occurs somewhere, so two constraints are minimal.

Follow-up 2. With arbitrary gaps between intact words, zero supports. With arbitrary gaps between letters, 283 nine-position supports (E2 4, E3 165, E4 108, E5 6), minimum 28 extra cells in E3. These satisfy only the necessary repeats. Of 730 oriented atlas sites, 18 put the pivot at a supported HIDE I, zero also match the WALL I glyph. The 24 inserted controls and 24 errors behaved as predicted, including 12 intact-word positives.

Follow-up 3. Minimum ignored observations, taking the better assignment, agreed across conflict covers and independent class-count dynamic programming.

| Scope | Stripped | Spaced |
|---|---:|---:|
| HIDE alone anywhere | 4/16 | 7/20 |
| MELT with HIDE at A | 10/26 | 13/32 |
| ME with HIDE at A | 8/24 | 13/30 |

Allowing distinct letters to merge gave the same minima. Each ignored observation removes a cell from comparisons with all other cells. These are lower bounds on fixed-position glyph corrections, with no claim about shifts. Even forcing IS agreement by a local permutation preserving both partitions left zero HIDE legs passing the letter-only comparisons in either spacing.

## Limits

This is a finite conditional crib exclusion. The atlas was selected for equal repeat patterns. Its length contradiction is independent of glyph frequencies, so deeper null sampling cannot make the joint test informative. The unrestricted HIDE deficit is also common under the controls. A different wording, different order, or changing encipherment state remains open. No recovered plaintext, readability claim or owner gate credit.

## Next

None within W565. The two exact cutoffs, unrestricted starts, and interrupted-word bound exhaust the useful placement questions for the named sentences. More shuffles cannot overcome the deterministic contradiction. Testing other sentences would change the menu.

WORK_SUMMARY id=W565 verdict=NOTHING readable=no gate=none eye_data=yes minutes=9
