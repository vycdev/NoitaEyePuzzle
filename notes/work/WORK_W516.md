# W516 — Try the wedding insults as linked Finnish cribs (Codex worker, GPT-6, 2026-12-12 07:29:42–07:44:00 UTC)

## Result
Neither Finnish continuation fits. All 751 registered placements fail on NALJASILM alone, before testing any surrounding words.
At most one of the seven required aligned signs agrees in any placement.
Every positive control worked, and a single broken prediction rejected each one. The two primary null comparisons both gave p = 1.
Even away from the atlas, each complete excerpt forces at least one sign to stand for different letters, including with optional word separators.
This rules out these literal cribs under the specified rules. It says nothing about a freer paraphrase or a state-dependent reading.

## Test as fixed before running

Use only Batch 25 E (`data/derived/messages.json`, `data/derived/trigrams.csv`, `scripts/corpus.py`), A (`results/eye_passage_context_atlas_20261029/ATLAS.json`) and Finnish K (`data/reference_texts/kalevala_finnish_pg7000.txt`), no key search or completion of unknown text. G2253 F2253-22 and CHECK_2253 support the epithet. Searches for naljasil, natoho, wedding and occurrence parity in notes/IDEAS.md and data/research-map.json found no linked test. The map’s HOMOPHONIC_KALEVALA_SCREEN concerns whole bodies. W258 used occurrence parity for different clauses. Adapt W487’s physical/CSV checks. All nine panels and the selection of isomorphic atlas passages are already public.

Finnish PG7000 lines 10152–53 versus **both** 11206–07 and 11214–15, each target line plus next verse, NFC uppercase letters only. Use body clocks including 66, ascending body ranks after dropping raw 0. For every registered different-panel pair, both assignments, every common offset 0 through length−1, start NALJASILM there on both legs. Only the start has to lie inside A. Require both excerpts in bounds. Also tabulate the subset with the whole stem in A. Count registered placements, report distinct positions too. Each letter gets its own alternating bit starting at zero separately per excerpt, continuing across the line break. A valid placement requires tag equality iff rank equality across the entire concatenation. Count outside-stem positions in either excerpt with a tag seen in either stem. Require at least five such predictions and both complete continuations for that pair.

Score lexicographically by number of qualifying exact placements then maximum predicted cells among them (zero when empty). Require at least one, independent replay and both inclusive plus-one upper tails passing Holm .05 over two contrasts. No placement closes only this compatibility test. A non-significant match is inconclusive. Use random.Random with big-endian SHA256(W516|arm|case), cases 0..998. N shuffles each panel after 66 in natural order, retrying that panel until no adjacent doubles including the seam. T shuffles all nonstem letters within each distinct excerpt independently in source order, sharing XXII across both comparisons. Recompute parity. Repeat all selections with A coordinates fixed. Test positive placements for both continuations and assignments and corrupt one repeated prediction to a fresh rank. Replay via equality matrices. No decoding or recovery-gate claim.

### Follow-up 1 — separate selection from the crib

The main test gives zero stem hits. Before further comparisons, split failures into these necessary conditions.

1. Ignoring the actual ranks, where both excerpts cover the same atlas offsets, their induced equivalence relations there must agree. Check this by all pairs. This is necessary even if all ranks can be renamed. Also ask whether each leg agrees with its own registered core signature where covered, then whether each complete individual excerpt matches its panel up to its own injection. Do not select any relaxed winner.
2. As a second matched control, independently rename the 82 non-head ranks uniformly within each panel, fixing the rank of 66. This preserves within-panel equality, hence A's registered isomorphisms, but not cross-panel rank identity or the full opening. Use 999 cases arm R, indices 0..998, random.Random shuffle of ascending ranks per panel. Same score as primary, diagnostic only, no promotion. Count exact hits, and bound what would be possible for *any* such renaming.
3. For each registered placement give a minimal two-cell contradiction from the stem when available, and count the maximum of the seven necessary direct agreements. Independently validate the full primary score including both shuffle arms by pairwise equality. No extra significance claims.

### Follow-up 2 — eliminate dependence on A and the alternating chart

The XXIII leg alone fails the registered signatures. Before testing unrestricted locations, keep the exact two verse pairs. Take **every** start in every body for each complete excerpt, requiring distinct panels in the joint test. In addition to occurrence parity, relax to arbitrary many signs per letter with the sole condition that one sign cannot denote different letters in the two excerpts (H). This subsumes arbitrary phases, resets, skips in occurrence counts and unrestricted rotation lengths with disjoint banks. Separately allow independent banks per leg. No inferred chart or output, only necessary equality tests.

Count standalone and joint survivors, including registered subsets. Compute the smallest number of positions one must ignore for H by summing, per sign, count minus largest letter multiplicity. For independent banks sum separate costs. For shared banks verify the minimum and distribution independently via the size of the largest compatible subset of cells (conflict graph components) or direct enumeration of erased positions within each rank. Cross-check through synthetic valid, repeated-sign-corrupted and small exhaustive cases. Also locate the shortest contiguous source substring impossible by itself anywhere for each rule, earliest ties, testing all substrings from scratch (parity equality is reset invariant within one leg). These are deterministic scope checks only. Zero rules out the stated compatibility, positive counts are possibilities only. No ranking by apparent language or p-value.

### Follow-up 3 — keep the printed word boundaries

Fix this before the separator scan. A space, line break or apostrophe may cost a cell and shift the rest of the crib. Keep the same complete words and both continuations. At each internal printed word boundary independently allow 0 or 1 unconstrained cell, even for the line join and TOIP’ ON. Also allow 2 at the line join (punctuation and newline) and at TOIP’ ON (apostrophe and space). Ignore boundary ranks entirely. Test both original occurrence parity and H. Test every in-bounds start pair on different panels and the subset retaining A stem starts, including duplicate registrations. No requirement of five predictions in this broader veto. Count exact survivors with independent and shared banks. A survivor is only potential compatibility. Zero closes the corresponding relaxation. Verify by a second iterator and explicit plants with separators. No inferential tails.

### Follow-up 4 — test the epithet without assuming either context

Discard every surrounding letter. Test NALJASILM alone at all ordered start pairs across different panels, including starts without space for the registered lines. Also count A separately, common offsets and both directions, requiring nine in bounds. Count joint parity with the original relative phase (A flipped), then with *any* relative per-letter phase from arbitrary earlier text. By globally naming each first-leg tag zero on its first appearance only 2^7 phase vectors remain. This is a union of equality tests, no partial key fitting. Report supports by the number of phase flips and separate placements where the two windows are identical. Test whether any survivor can extend through Ä and whether even the next **different** letters H in XXII and K or T in XXIII can be included with that phase (fresh free relative bits for new letters). The two fork letters in each contrast are different from one another and absent from the stem plus Ä. Also check the original immediately preceding VEIKONNAINEN requirement with the known phase, as a diagnostic only. Count survivors, never interpret short coincidences as support. Verify positive and deliberately broken phase plants and replay by literal enumeration or independent matrix conditions.

### Follow-up 5 — permit ambiguous signs instead of disjoint banks

H assumes one reading per sign. Test the opposite relaxation for the same excerpts and all three location menus (registered, anywhere, optional boundaries). Allow one rank to serve arbitrarily many letters and permit arbitrary choices within each letter’s bank at each occurrence, even ignoring parity. Enforce only a bound b on the number of different ranks used by each letter. A parity chart even with collisions has b ≤ 2. Compute the sharp minimum b among placements independently and jointly for each pair and menu. For an individual window this is the maximum per-letter distinct count, for two sharing banks use the union per letter. No bank construction or ranking for decryption. For shared minima, prune b by the separate lower bounds, then search for existence at successive integer b. Check each positive bound by recording witness coordinates and replaying, each lower bound by a separate subset or bitset count. Verify on controlled two-sign and three-sign examples. No evidence claim for any larger b. Stop when these necessary conditions have been tested, since allowing unlimited ambiguity in both directions removes all letter equality constraints.

## What was run

From repository root, Python 3.9.6 standard library, run in order with `python3 -B scripts/work/W516/<name>.py`. Compact receipts are in `results/work/W516/`. No bulk inputs, installs or downloads. The input hashes including scripts/corpus.py are in screen.json.

- `screen` (13.56 s) calls corpus.load and corpus.triangles without writing derived files. It checks every physical triangle against JSON and CSV, drops the nine raw frames, verifies 1,027 body values, 83 ranks and all 36 signatures. A pair of lookup tables tests equality in both directions. The positive controls plant only local windows with alternating unused background ranks, not whole simulated ciphers or new detections of A.
- `replay` (17.23 s) reconstructs physical coordinates from row pair and local triangle ordinal, decodes base five and uses a separate placement iterator. It counts earlier letters by slicing, represents equality matrices by bit masks and short-circuits on a mismatched entry. All main case counts, plant decisions and null histograms agree. Follow-up 1 writes contradictions.csv, one necessary equality violated per placement.
- `anywhere` and `check_anywhere` compare complete on-panel windows and audit the certificates.
- Then run `gaps`, `check_gaps`, `stem`, `check_stem`, `capacity`, `check_capacity`. Timings appear with each follow-up. Hashes and timings correspond to the runs in this checkout.

## Results

The quoted verse includes three source lines, two sharing the same wording. Exact inputs follow, with spaces below separating lines only.

| PG7000 | Full excerpt | Length |
|---|---|---:|
| XXII 10152–53 | NALJASILMÄHÄNNATOHON VAIHOITLIINAVUOTEHESI | 41 |
| XXIII 11206–07 (1) | VEIKONNAINENNALJASILMÄ KANTOIKAALIAKOASTA | 40 |
| XXIII 11214–15 (2) | VEIKONNAINENNALJASILMÄ TOIPONVETTÄVIERAHALLE | 43 |

The two stems together use nine tags. VEIKONNAINEN has four N, two I and one A, so the two A tags exchange places, and the other seven aligned positions must agree literally. The outside predictions divide into eight in XXII, four before the XXIII stem and eight or five after it. Thus the five-cell requirement is nonvacuous and met by the source design even considering only the right side of XXIII.

| XXIII | Registered | Unique by panel starts | Stem contained | Predicted | Stem hits | Full hits |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 383 | 335 | 349 | 20 | 0 | 0 |
| 2 | 368 | 320 | 336 | 17 | 0 | 0 |

All 18 rows were visited. P10 had no room in either assignment. The plant menu covers each continuation and orientation at the first and last eligible registration. All eight scored exactly one full hit and all eight corruptions scored zero. The actual score (0,0) tied all 999 N and all 999 T packets, both raw and Holm adjusted p = 1. No control packet even matched both stems jointly. There was no selected plaintext to read.

### Follow-up 1 results

| XXIII | Common covered patterns compatible ignoring actual ranks | XXII signature fits | XXIII signature fits | Both stems fit separately | Direct agreements 0 / 1 / ≥2 |
|---|---:|---:|---:|---:|---:|
| 1 | 53 | 54 | 0 | 235 | 373 / 10 / 0 |
| 2 | 61 | 49 | 0 | 229 | 358 / 10 / 0 |

For example, P01 forward at offset 0 pairs E1 clock 52 and E2 clock 64. Both need the even N tag but carry ranks 24 and 61. The full XXIII covered portion contradicts the registered pattern at every placement. Thus **every** independent renaming preserving that pattern fails, explaining the 999 R ties at zero (p = 1). The primary miss is an exact incompatibility. The null ties do not measure evidence against wedding imagery in general.

### Follow-up 2 results

`anywhere` took 183.18 s. `check_anywhere` took 20.33 s, verified all 751 stem witnesses and XXIII signature vetoes, and independently reproduced every H cost histogram by enumerating retained subsets per glyph. The main cost check exhausts 5,460 binary word/rank pairs of lengths 1–6, plus three excerpt plants with a forced repeated-rank conflict. Within one glyph class, agreement permits retaining only one letter type and retaining the largest such group is attainable. Thus this cost is exact for ignoring cells at **fixed** coordinates. It does not measure edit distance with shifts.

| Excerpt | All individual starts | Minimum H erasures | Earliest shortest impossible parity fragment | Earliest shortest impossible H fragment |
|---|---:|---:|---|---|
| XXII | 667 | 3 | IHOITLII | ALJASILMÄHÄNNATOHONVAIHOITLI |
| XXIII (1) | 676 | 3 | NAINENN | VEIKONNAINENNALJASILMÄKANTOI |
| XXIII (2) | 649 | 3 | NAINENN | VEIKONNAINENNALJASILMÄTOIPON |

| XXIII | Distinct-panel pairs | H min joint / independent | A only min joint / independent |
|---|---:|---:|---:|
| 1 | 399,608 | 13 / 6 | 18 / 9 |
| 2 | 383,600 | 15 / 6 | 22 / 11 |

All standalone and paired survivor counts are zero for parity and H. In particular, even if the two legs used unrelated encodings, a single excerpt cannot fit any contiguous window when each sign has one fixed letter reading.

### Follow-up 3 results

`gaps` (3.95 s) checks six planted pairs including the largest boundary settings and breaks a stem binding. `check_gaps` (2.15 s) recursively places words from the end of each panel, checking that every local window has an explicit same-rank/different-letter pair. All counts agree. `gaps.json` lists local layout count, windows, H passes and parity passes, then paired count and H independent/shared and parity independent/shared passes.

| Excerpt | Layouts | Local windows | Distinct-panel pairs with XXII | Registered pairs |
|---|---:|---:|---:|---:|
| XXII | 12 | 7,788 | — | — |
| XXIII (1) | 48 | 31,152 | 214,972,416 | 189,072 |
| XXIII (2) | 144 | 88,272 | 609,030,144 | 532,344 |

Zero local H passes. The large pair totals count Cartesian products pruned by these failures, not independent samples.

### Follow-up 4 results

`stem` took 4.79 s. All 128 phase plants and their broken counterparts behaved as required. `check_stem` took 3.77 s and independently verified the survivor set via cross-window equality matrices. Both occurrences each of A and L have to occupy the same respective two ranks on both sides. A letter appearing once per stem either repeats its aligned rank or uses a new rank.

The required A-only flip passes 0/809,504 ordered pairs even without the preceding VEIKONNAINEN. Allowing all 128 phases leaves 156 pairs (144 identical, 10 with one flip, two with two). All are synchronized at equal panel clocks, at starts 0–16 or 35. None of the 1,030 registered ordered placements works at **any** phase. Outside A, 132 survive through Ä (116 with identical Ä rank), 18 through the next different letters. These are counts of compatible short fragments under relaxed assumptions. None restores the required phase or either full text.

### Follow-up 5 results

The table gives the **smallest possible maximum number of distinct signs per letter**. Independent columns permit unrelated sets on the two panels. Shared columns use the union per letter. These bounds permit sign reuse across different letters, even when that would make decoding ambiguous.

| XXIII | A independent | A shared | Anywhere independent | Anywhere shared |
|---|---:|---:|---:|---:|
| 1 letters only | 6 | 10 | 6 | 9 |
| 2 letters only | 5 | 9 | 5 | 8 |
| 1 optional boundaries | 6 | 10 | 6 | 8 |
| 2 optional boundaries | 5 | 9 | 5 | 7 |

`capacity` (29.85 s) verifies two-, three- and four-sign unions, then intersects bitsets of possible partners. For left and right rank sets L and R for one letter, at least |L| + |R| − b shared ranks are necessary and sufficient for that letter. `check_capacity` (28.32 s) verifies all 16 bounds and witnesses. It enumerates registered pairs directly. Elsewhere it indexes explicit subsets of A ranks (continuation 1) or I ranks (2) to find every candidate at one below the claimed shared bound and checks other letters. The independent lower bounds follow from single-window minima and the witnesses attain them on distinct panels. Witnesses in `capacity.json` give zero-based layout ordinal, panel, excerpt start and stem start. Layouts enumerate boundary widths lexicographically in reading order. Even the most permissive independent menu exceeds two.

## Limits

The result concerns this edition, these two lines plus their immediate successors, forward one-sign-per-letter placement and the stated boundary variants. H requires disjoint letter banks. The capacity test instead limits signs per letter. Neither rules out a moving chart with many signs per letter and many readings per sign, transposition, different units, or other Finnish wording. The atlas and openings are known, the shuffles condition on the coordinates, and no new passage detection is claimed. No fitted recovery, gate, or decrypted text.

## Next

No further W516 run recommended. The finite placement menus, all relative stem phases, and both one-sided relaxations are exhausted. More null draws cannot change a zero count with inclusive tails. Extending to another source or adding a state-changing cipher would require a new prediction outside this item. This is why the work stopped before the hour.

WORK_SUMMARY id=W516 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
