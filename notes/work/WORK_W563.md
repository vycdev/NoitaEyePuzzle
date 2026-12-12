# W563 — Decide dedicated space aliases for continuous verse (Codex worker, GPT-6, 2026-12-12T20:13:32Z–2026-12-12T21:14:26Z UTC)

## Result

Neither edition of the Kalevala can supply all nine full payloads with dedicated space signs and one space per word break.
Of 10,961,891 placements, only ten work, all Finnish and confined to E1, W1 and W2. Three surviving panels were ordinary under both controls.
None works with two alternating signs. Three E3 windows alone rule out strict alternation for any text with at most 20 consecutive letters.
Allowing individual omissions can rescue binary purity. This result leaves changed spacing, other texts and changing sign roles open. No plaintext was produced.

## Test as fixed before running

Recorded 2026-12-12T20:14:39Z before opening E or scoring. Only W563's note, scripts, results and generated directory are owned here. Use Batch 27 E and K. Reuse W117 screen.read_eyes to reconcile JSON triangles with independent CSV digits and order, remove raw 0, keep clock 0 (66) fixed and outside the scanned payload. Natural body lengths 98,102,117,101,136,123,118,119,113. Rank globally ascending. K is the two data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt verse sources, 50 runos each, W372 boundaries (omit Crawford titles and EPILOGUE, stop Finnish at Gutenberg end). NFC uppercase, maximal alphabetic runs joined by single spaces including at line joins. Split even at apostrophes and hyphens. Every character start with a full payload inside a runo counts, including spaces and partial words at either end.

W117's off-bank card can change identity. The research map's kalevala-single requires repeated signs to agree on individual letters. The ledger's fixed SPACE slot (109) follows a particular swap. I2250-2 motivates a weaker binary question independent of those mechanisms. With arbitrary panel-local dedicated signs, the space bit must agree on every pair of equal signs. Conversely this suffices for binary purity. For each panel and edition report surviving starts and minimum minority cells summed over sign classes (also minimum number of impure classes and total cells in them, minimized separately). For the nested alternating rule, additionally require equal signs exactly for spaces of like ordinal parity, with two distinct signs and either starting phase. No alias enumeration, key search, language reading or recovery gate. Compute offset bitsets, independently replay by explicit equality constraints. One empty panel excludes the edition under that rule. A full pass is compatibility only.

Use SHA256 of ASCII W563|arm|case as big-endian seed per Batch 27, zero-based cases and natural panel order. Generate 24 nine-panel verse packets, alternating EN and FI, random legal windows and disjoint letter signs with two alternating space signs. Pair each with a single forced space/letter collision per panel. Preserve fixed head and no doubles throughout. Require correct classification against every planted mask and independent replay. Compare number of panels with at least one survivor (0–9) in each of four edition × rule cells to 199 N1 packets (uniform multiset shuffles conditioned on no doubles including head join) and 199 whole-word shuffles within each runo of each edition. Share each draw across applicable panels and rules. Repeat full scans. Use inclusive upper plus-one tails, take the larger of the two p values per cell and Holm .05 over four. Require all nine and both contrasts for a lead. Calibrate also on the 24 pairs in their own edition with 199 surrogates of each kind per packet, same nine-panel rule and conservative .05/4 threshold. Require ≥18 positive and ≤2 negative calls per rule before statistical interpretation. A failed implementation check or incomplete scan gives UNCLEAR. Report deterministic contradictions separately from statistical power. No lead with calibrated controls gives NOTHING.

### Follow-up 1 — Variable word divisions

Fixed after observing the main zeroes, before varying any spacing. The PG spelling of contractions and compounds and the treatment of line breaks could change alignments. Keep the same runos. At each gap between consecutive letter runs, classify the gap by precedence as containing a newline, containing no whitespace (internal punctuation), or other. Starting with the primary mask, permit deletion of the one space independently at each internal punctuation gap (P), each line join (L), or either (PL). Count all paths by retained first and last character and interior decisions, ignoring choices outside the window. Include all retained endpoints, no extra deletions before the first or after the last. For each family and the undeleted baseline, tally pure paths, alternating paths, distinct original starts, minimum deletions and number of passing panels. Even inconsistent editorial choices are admitted, so failure excludes any consistent subset. A complete cover in this relaxation would demonstrate sensitivity only. No added significance test. Replay by traversing from the opposite end with explicit pair checks, compare canonical path fingerprints, verify against literal tiny deletion subsets, and recover the original counts with zero deletions.

### Follow-up 2 — Is the flexible Finnish cover consistent?

Fixed after PL gave one Finnish E3 path and a full panel cover. Test whether any single deterministic spacing rule explains all panels. First test all four uniform choices for deleting P and/or L everywhere. Then allow an arbitrary function on the exact intervening raw nonletter string (preserve indentation and punctuation, LF newlines) at P and L, holding all other gaps at one space. Broaden once more to every gap except a literal single ASCII space, which stays mandatory. Each optional gap emits zero or one space. Keep the primary boundaries. For each of these last two systems, count paths with consistent local decisions, maximum simultaneous panel coverage with one function, and minimum exceptional gap occurrences needed for a nine-panel cover if possible. Count retained gap endpoints as decisions too. A panel lacking paths ends that family. Use per-path required and forbidden decisions and an independent truth-table or recursive replay on the relevant variables. Validate witnesses against explicit masks. Summarize the retained space count of alternating paths to distinguish genuine repeats from two-space accidents. These are deterministic stress tests, with no statistical promotion.

### Follow-up 3 — How many missing separators would suffice?

Fixed after the punctuation analysis. Drop every editorial restriction and measure the minimum number of individual interior spaces one must delete from a continuous K excerpt to fit a full payload. This differs from minority cells because deleting a space shifts every later alignment. Allow independent omissions anywhere between retained endpoints. Require at least four spaces left, so both aliases must actually recur under alternation. For purity, exhaust increasing budgets from zero until the first success in each panel and edition. Count all minimum paths and report one reproducible witness. For alternation, exhaust through those same panel-specific budgets and give a lower bound if necessary. Replay in reverse and compare full path lists, check literal masks on all optimal witnesses. This quantifies robustness to missed spaces only, without scoring a lead. If resources become limiting, report only the last exhausted radius and mark the remaining minimum UNKNOWN.

### Follow-up 4 — Exhaust the alternating case under arbitrary omissions

Fixed after sparse PL alternating hits and no alternating match at the completed purity minima. For each panel and edition exhaust the same interior-deletion paths without a budget, requiring at least four retained spaces. Check the binary purity constraint and the two-step equality and one-step inequality among successive retained spaces. Walk from each actual source start over keep/drop choices with early contradiction checks. No trial alias pairs. Replay from the opposite end using a letter-count coordinate and interval constraints between source boundaries. Compare the joint histogram of deletions, retained spaces and longest letter run (including partial edges) plus per-start or path fingerprints. Cross-check on small exhaustive examples. Report exact minimum deletions, maximum retained boundaries and shortest possible longest letter run independently. A zero is an exclusion only with two occurrences of each alternating sign required. Nonzero counts show how far the stronger variant can be stretched by arbitrary omissions.

### Follow-up 5 — Power under many space signs

Fixed because two alternating signs in the original positive controls are a narrow, conspicuous case of binary purity. Test the original unrestricted call on 24 further nine-panel packets matching each observed payload's entire multiplicity spectrum, with identities randomized and no Eye key or alias search. Alternate editions. Draw uniform source starts. Shuffle the anonymous positive multiplicities, accept a prefix sum equal to the true space count and require a repeated space class. Assign random distinct ranks to the classes. Draw each side's multiset order uniformly conditional on no doubles and a legal join. For a paired negative swap a repeated space occurrence with a singleton letter occurrence, preserving counts, verifying legality and exactly one mixed class on the true mask. Check planted masks, then rerun the full nine-panel rule against 199 N1 and 199 word surrogates per packet with the same conservative threshold. Require ≥18/24 positives and ≤2/24 negatives for power under this additional prior. No new Eye comparison or change to primary decision.

### Follow-up 6 — A source-independent obstruction for alternation

Fixed after the long runs in the omission test. For a putative maximum letter stretch B, including partial edges, every B+1 consecutive cells must contain a space. Every 2(B+1) consecutive cells must then contain both distinct alternating signs. Intersect the sign sets of all such double windows. At least two signs must remain, and every single window must meet the intersection. No pair selection. Compute the first B passing these necessary conditions, with explicit violating intervals at B−1 and both observed K maxima (15 EN, 20 FI). Independently replay from maximum absence runs per sign and per remaining union. Exhaust masks with two alternating signs and arbitrary letter signs on small alphabets and check all 24 original planted packets at their realized longest stretches. A contradiction excludes all spacings with that maximum under strict alternation, including other texts. Passing this relaxation is not sufficient.

### Follow-up 7 — How much framing could rescue continuous verse?

Fixed after the source-independent bound. Keep the primary K spaces and seek the exact frontier of viable contiguous payload intervals, including every possible header and trailer trim, allowing the two starting phases independently as before. Report each panel's least left trim, right trim and total trim, and the least common trim across panels for each edition and rule, leaving at least one cell. Include the known clock-24 cut (remove 23 payload cells on the left). Because both properties are hereditary on contiguous subintervals, the maximal passing end at each start determines the entire frontier. Accumulate conflict boundaries along diagonals. Independently verify by scanning the reversed alignment or by bitsets, and compare all intervals on tiny examples. Only a framing robustness bound, no selection for significance.

### Follow-up 8 — Context for the framing relaxation

Fixed after clock 24 retained eight Finnish panels but missed E3. Give descriptive reference counts for the complete framing scan using the same 199 N1 and 199 K draws per edition. Repeat the full trim selection in each draw. Count how often the minimum common total trim is at most as small as observed and how often the clock-24 count is at least as large. Add 199 fixed-opening controls for clock 24, shuffling only the suffix multiset conditional on the actual prefix and rejecting doubles including the join. Check that full-width counts from every sweep recover the original null pass indicators. These post-hoc counts measure how easily trimming manufactures compatibility. They cannot change the primary decision or earn significance.

## What was run

Run from the root with the installed Python 3.9.6 standard library and Apple command-line C++ compiler. The unversioned Python command and NumPy were unavailable. The scripts use neither. No downloads. [Scripts](../../scripts/work/W563/) and [receipts](../../results/work/W563/) are local to W563. For a standalone replay of the main exclusions use `python3 -B scripts/work/W563/verify.py` after generating the receipts or directly with those checked in.

```sh
d=scripts/work/W563
sh "$d/build.sh" scan replay gaps alternation trim
python3 -B "$d/calibrate.py"
python3 -B "$d/main.py"
python3 -B "$d/gaps.py"
python3 -B "$d/rules.py"
python3 -B "$d/omit.py" EN
python3 -B "$d/omit.py" FI
python3 -B "$d/alternation.py"
python3 -B "$d/many.py"
python3 -B "$d/density.py"
python3 -B "$d/trim.py"
python3 -B "$d/trim_null.py" 0 100
python3 -B "$d/trim_null.py" 100 199
python3 -B "$d/trim_null.py"
python3 -B "$d/verify.py"
```

Measured wall seconds per invocation, with up to two concurrent processes, include calibration 275.51, main 174.14 (15.01 to finish exact counts), gaps 14.61, rules 36.36, omission EN 143.13 and FI 29.60, unlimited alternation 71.55, many-sign calibration 201.77, density 1.81 and trimming 25.41. Scripts record monotonic durations. W117's reader checked all 1,036 physical triangles, 1,027 body values and 1,018 payload values. Input hashes are in `exact.json`. The two verse streams contain 710,313 and 518,886 cells, including 129,211 and 68,139 spaces respectively. There is no separator between runos because windows cannot cross that boundary.

Random draws use Python Random with the full hash integer, except for word permutations, which seed C++ mt19937 via seed_seq with eight big-endian 32-bit words. Fisher–Yates uses rejection before reduction. Permuting word indices and retaining just their lengths preserves exactly the required space mask. Main arms are `N1` and `words-EN`, `words-FI` at draws 0–198. Control arms `plant` and `spectrum` use cases 0–23. Each generates nine windows in panel order, with panel-local inventories and random letter draws avoiding adjacent repeats in the original plants. The primary collision changes one space occurrence to a used letter sign without a double. Per-case surrogates use `N1-` or `words-` followed by optional `many-`, then `pos-` or `neg-` and decimal case. The opening-preserving arm uses `clock24`. Seeds for tiny checks use the script's named arm with index zero.

## Results

### Complete payloads

Each set bit denotes one source start. For every repeated sign, intersect with the complement of the XOR between its first space row and each later row. The scalar replay instead checks the equality constraints directly and compares every pair of space ordinals on survivors. All 18 sets of hit positions and every null panel count agreed. For each sign with s spaces and t letters, its unavoidable disagreements number min(s,t). A separate bitset count by class multiplicity and binary addition reproduced all minima.

| Panel | Width | EN starts | EN pure | EN min | FI starts | FI pure | FI min |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 97 | 705513 | 0 | 1 | 514086 | 1 | 0 |
| W1 | 101 | 705313 | 0 | 2 | 513886 | 1 | 0 |
| E2 | 116 | 704563 | 0 | 3 | 513136 | 0 | 2 |
| W2 | 100 | 705363 | 0 | 1 | 513936 | 8 | 0 |
| E3 | 135 | 703613 | 0 | 5 | 512186 | 0 | 2 |
| W3 | 122 | 704263 | 0 | 4 | 512836 | 0 | 2 |
| E4 | 117 | 704513 | 0 | 4 | 513086 | 0 | 1 |
| W4 | 118 | 704463 | 0 | 2 | 513036 | 0 | 1 |
| E5 | 112 | 704763 | 0 | 3 | 513336 | 0 | 2 |

Min denotes the fewest minority cells at any start. The minimum number of impure classes happens to equal it in every row. If instead counting **all** cells belonging to impure classes, minima in table order are EN 4,4,6,2,13,10,9,6,7 and FI 0,0,6,0,6,4,4,3,4. These are independent minima. A minority cell is a binary role conflict, with no assurance that flipping it makes a legal word division.

Finnish hits as (one-based runo, zero-based normalized offset) are E1 (28,6229), W1 (25,10873) and W2 (5,3374), (8,571), (10,633), (20,11696), (25,651), (35,1839), (41,4612), (46,372). Each has 9–13 spaces on 7–12 distinct signs. **Every alternating count is zero.** A space mask carries no letter plaintext. There was no decoder output to read.

### Controls

| Rule | Panels | N1 panels 0/1/2/3/4 | Word-shuffled panels 0/1/2/3/4 | Inclusive tails N1 and words | Holm |
|---|---:|---|---|---|---:|
| EN pure | 0 | 166/32/1/0/0 | 153/46/0/0/0 | 1 and 1 | 1 |
| FI pure | 3 | 1/38/106/49/5 | 4/65/99/29/2 | 55/200 and 32/200 | 1 |
| EN alternating | 0 | 199/0/0/0/0 | 199/0/0/0/0 | 1 and 1 | 1 |
| FI alternating | 0 | 199/0/0/0/0 | 199/0/0/0/0 | 1 and 1 | 1 |

No null exceeded four panels. For the original 24 planted and 24 corrupted packets, all 216 true panel masks per side classified correctly. Each rule called 24/24 positives and 0/24 negatives after rescanning the entire respective edition. A corrupted packet could still fit as many as four panels elsewhere. The exact failures for the Eyes follow from the complete enumeration independently of these empirical reference rates.

### Follow-ups 1 and 2 — Spelling and verse lines

Forward and backward traversals matched all path records including deletion coordinates. A literal subset oracle checked 7,651 tiny candidate paths. The two independent tokenizations agreed character for character. The table gives paths per panel in natural order. Distinct start counts and deletion histograms are in `gaps.json`. The wide arm also makes punctuation adjacent to whitespace optional, preserving only literal single-space gaps.

| Optional gaps | EN pure paths | FI pure paths |
|---|---|---|
| P | 0,0,0,0,0,0,0,0,0 | 3,1,0,10,0,0,0,0,0 |
| L | 0,0,0,2,0,0,0,0,0 | 250,93,6,938,0,29,23,41,58 |
| PL | 1,0,0,18,0,0,0,0,0 | 343,150,13,1299,1,48,42,65,97 |
| Wide | 5,2,0,72,0,0,0,4,4 | 1818,911,128,5451,40,259,319,546,738 |

Applying a uniform choice everywhere (keep both, drop P, drop L, drop both) covers 0,0,1,1 English panels and 3,3,8,8 Finnish panels. All alternating PL hits have at most two spaces. Even the wide hits have at most three. No alternating panel set covers all nine.

The sole Finnish PL path for E3 is runo 32, [4910,5053), dropping eight spaces and retaining four. It treats the same raw gap differently within the excerpt. All 40 wide E3 paths also require an exception. A consistent function of raw gap strings therefore fits at most eight Finnish panels. The witnesses in `rules.json` attain eight and extend to all nine with exactly one exceptional gap occurrence in E3, both for PL and wide. The proof minimizes mistakes independently for each gap string on each path, then checks the lower bound is simultaneously attainable by compatible majority decisions. In English only W2 can fit a consistent rule in either system, and some panels lack any path even with arbitrary exceptions.

### Follow-ups 3 and 4 — Arbitrary interior space omissions

Require at least four surviving spaces. Each purity entry below gives minimum deletions and number of paths attaining it. Each alternating entry gives minimum deletions, maximum retained spaces and smallest attainable longest letter stretch, independently optimized. The minima for different columns need not occur together.

| Panel | EN pure | FI pure | EN alternating | FI alternating |
|---|---|---|---|---|
| E1 | 2 / 12 | 0 / 1 | 9,7,25 | 5,7,25 |
| W1 | 2 / 2 | 0 / 1 | 9,5,28 | 5,5,28 |
| E2 | 3 / 3 | 2 / 5 | 13,6,28 | 7,6,28 |
| W2 | 1 / 3 | 0 / 8 | 9,7,24 | 6,6,25 |
| E3 | 6 / 4 | 4 / 20 | 15,7,31 | 9,6,31 |
| W3 | 3 / 1 | 2 / 10 | 13,6,30 | 8,6,30 |
| E4 | 4 / 6 | 2 / 10 | 12,7,26 | 7,6,26 |
| W4 | 2 / 1 | 1 / 4 | 13,8,34 | 7,7,34 |
| E5 | 2 / 1 | 1 / 2 | 12,6,28 | 6,5,28 |

No minimum-purity path alternates. Unlimited interior omissions give 791,371 English and 118,645 Finnish alternating paths. The two implementations agreed on every retained boundary mask and both endpoints. In reverse letter coordinates the first two retained verse boundaries force each following one at the next equal sign two boundaries back. This checks availability without guessing a key. The tiny cross-check found 1,358 qualifying paths among 5,135 pure paths. All these alternating repairs require letter stretches longer than the longest original token in that edition.

### Follow-ups 5 and 6 — Control realism and a short contradiction

The 24 multiplicity-matched positives used 4–17 distinct space signs per panel. Every planted mask passed and every paired swap failed there. The full unrestricted test called 24 positives and zero negatives. The unchanged histogram includes all observed class sizes, with random identities.

A useful check can be read directly from the CSV. In E3 payload coordinates, the sign sets of [0,42), [38,80) and [88,130) have sizes 29, 36 and 29. **Their intersection contains only canonical trigram value 22.** If the longest run of letters is 20, each half of each window must contain a space. Each window then contains two successive spaces, so it must contain both alternating signs. The singleton intersection contradicts this, even if those signs could also denote letters. Add two to payload coordinates for raw CSV indices.

The first B passing the necessary density conditions in panel order is 21,22,23,18,25,26,21,22,22. At B=20 only W2 survives. At B=15 none survives. Longest normalized tokens are 15 EN and 20 FI. An independent maximum-absence calculation agreed throughout, with no false rejection on 29,523 tiny wires or 216 planted panels.

### Follow-ups 7 and 8 — Framing

For every diagonal alignment, the last conflicting pair of equal signs bounds how far left a passing interval can extend. The alternating rule adds conflicts at equal consecutive space signs and unequal signs two boundaries apart. Propagating the best ends to later starts gives the full frontier. Independent offset bitsets checked each frontier and its first failing extension, plus 13,484 tiny interval/rule checks by direct enumeration.

| Edition and rule | Least left alone | Least right alone | Least total | Optimal common (left,right) | Passing at clock 24 |
|---|---:|---:|---:|---|---:|
| EN pure | 42 | 34 | 34 | (0,34) | 4 |
| FI pure | 30 | 32 | 25 | (15,10) | 8 |
| EN alternating | impossible | impossible | 89 | (52,37) | 0 |
| FI alternating | 81 | 90 | 81 | (23,58) or (81,0) | 0 |

All cuts are relative to the primary payload and leave at least one cell per panel. Short intervals can pass alternation vacuously. For the individual minimum total trims, EN purity gives 9,6,24,8,28,26,22,11,15 and FI gives 0,0,15,0,25,12,13,8,3. EN alternating gives 57,61,74,50,89,80,75,76,71 and FI gives 42,44,66,51,81,69,59,58,58. Individual left/right minima and all maximal endpoints are in `trim.json`. E3 is the sole Finnish purity failure at clock 24.

Out of 199 draws per arm, these are raw numbers meeting or beating the observed common cut or clock-24 count. Every full-width comparison agreed with the original references.

| Edition and rule | Trim ≤ observed, N1 / words | Clock-24 count ≥ observed, N1 / words / fixed opening |
|---|---|---|
| EN pure | 37 / 94 | 176 / 175 / 157 |
| FI pure | 122 / 123 | 129 / 145 / 141 |
| EN alternating | 44 / 77 | 199 / 199 / 199 |
| FI alternating | 147 / 195 | 199 / 199 / 199 |

The two concurrent framing batches took 2,546.74 and 2,521.39 seconds. With openings held fixed, even all nine Finnish panels passed purity in 11/199 suffix shuffles. The eight-panel result is readily reproduced by shuffling.

### Final independent check

The standard-library replay took 22.64 seconds. It used the CSV digits and grouped equalities by lag, recovering exactly the same ten positions and both window totals. It also checked the E3 intersection, replayed the joint editorial witnesses, regenerated the 40 wide E3 paths and exhausted their local gap truth tables. In the only PL E3 path, the separator at 4919 stays while those at 4940, 4964, 4986, 5009 and 5032 disappear. Each is a comma, newline and two spaces. This is the concrete obstruction to making that spacing deterministic from the gap alone.

## Limits

The full-payload exclusion assumes one cell per normalized letter or space, forward order, independent panel windows entirely inside one runo and stable roles within a panel. It even allows one sign to stand for different letters. It leaves other editions, source edits, other units, changing roles and alternate framing open. The density contradiction applies only to strict alternation with a bound on consecutive nonspaces. The statistical controls concern the stated priors and four primary cells. Flexible spacing and trimming were exploratory. No key fitting, recovery gate, candidate decryption or independent cipher signal resulted.

## Next

If a particular different edition is independently motivated, repeat the full fixed-space test on its verse with the same controls (about 10 minutes after parsing). No further trim search is needed for these two texts.

WORK_SUMMARY id=W563 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
