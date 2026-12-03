# W139 — Test separator transports shared across two exchanging banks (Codex worker, GPT-6.2 Sol, 2026-12-03T17:09:21Z–2026-12-03T17:41:00Z UTC)

## Result

The shared transport test retained the actual matrix in all 24 fixed-permutation packets and rejected 0 of 288 wrong masks.
All 24 controls with independently changing separator permutations also admitted a common matrix.
For every W117-feasible mask with ordinary runs of at most 40 reads, a central matrix works at every separator. Both local Kalevala editions fall inside that bound.
A common reset and the same physical separator permutation add constraints on specific glyphs. Many reset-matched wrong masks still had physical witnesses under flexible ordinary exchanges.
These results concern synthetic spacing and bank assignments. The Eye plaintext and key remain unknown.

## Test as fixed before running

Recorded 2026-12-03T17:11:22Z before generating or scoring packets. Work is synthetic only. The widths in W117 are 98, 102, 117, 101, 136, 123, 118, 119 and 113, in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Use the two local Kalevala editions, W117's exact normalization and uniform within-runo starts. Draw 12 nine-body packets per edition, with no overlapping windows within an edition. Seed 2026120313901 selects windows. Seed 2026120313902 draws the keys. Each packet has its own uniform initial deck and distinct A readers sampled for the sorted normalized edition alphabet. Ordinary permutations are fixed per letter, independently exchange the two 41-site banks, and fix J. Emit before each update and reset all nine bodies to the same deck. Draw the separator permutation uniformly conditional on Q(J) being in B. For each of the 24 matched controls keep windows, initial deck, ordinary key and both banks of the J route. Draw an independent separator permutation at each occurrence, conditional on that same route, with seed 2026120313903. Compare the candidate counts on these controls descriptively.

For each packet form the W117 fixed-A/B-to-J and J-to-B spacing DAGs, with both possible incoming banks and arbitrary occurrence-dependent exchanges. Hold the true within-body counts fixed, with endpoint and adjacent separators allowed. Count the exact distinct packet mask population as the product of body counts in each route, summed over routes and corrected by the product of body counts in their intersection. Draw 12 distinct wrong packet masks uniformly from this union, conditional on availability. Choose a route in proportion to its product count, draw an exact count path uniformly in every body, and accept a draw valid in both routes with probability one half. Exclude the answer and already chosen masks. Use seed 2026120313904 and cap at 10,000 proposals per packet. Record baseline routes on every candidate and independently replay them by literal run constraints. A shortage or cap makes the packet ineligible for the rejection target. Use seed 2026120313905 to shuffle the true mask among its decoys. The scoring program receives only the public synthetic packet text lengths, glyphs and anonymous candidate masks. Keep key, source locations and answer index with the producer, commit their SHA-256, and seal the scores before the evaluator joins those labels. This is a staged separation of files and programs within one checkout.

At every boundary infer pre- and post-update bank domains for all 83 individual card labels from its adjacent runs. Even/odd offsets specify A/B at each run's start; the number of ordinary steps determines the left-side parity immediately before the separator. It reads J before the move and goes to B. The next separator card, if present, is J throughout the right run. Allow an unknown J occupant in the terminal run, subject to all observations and margins. Enumerate the legal 3×3 matrices with margins (41,41,1), route J→B and either A→J or B→J. A matrix is supported exactly when every card can be assigned to an allowed origin/destination category and fill the nine capacities. Use capacitated bipartite matching via Hall inequalities on category subsets, sharing the work across matrices. Intersect all per-boundary supports across the nine bodies. Allow separate bank assignments on the two sides of each tested boundary. A survivor is only a projection, since the same assignments across adjoining boundaries, card-level moves, stationary letter actions and the common reset deck are additional constraints.

Replay all physical emissions independently by tracking the site of each card, with supplied-key reverse reads and the exact boundary counts. Exhaust tiny capacitated assignments for 1+1+1 and 2+2+1 banks and compare both the matcher and inferred domains to brute force. Repeat all full-size supports using an independently implemented capacitated matching route or an independent exact reduction, and for every matrix absent from a globally empty intersection verify a specific contradictory boundary. Independently validate the path counter at tiny widths and the fixed-J invariant on explicit synthetic cases. The computational budget is 1,200 aggregate CPU seconds, with a cap or unfinished check reported as UNKNOWN. Follow-ups within this item draw on the same budget.

The transport screen qualifies if all 24 fixed-permutation true masks retain their actual matrix and at least 10 of 12 baseline-feasible decoys are eliminated in at least 18 of 24 fixed-permutation packets. Outcome TOOL on qualification, NOTHING if a complete clean run misses the separation criterion, UNCLEAR for incomplete or inconsistent validation. This is a mask-filter criterion. The repository's plaintext recovery gate is outside this test.

W117 and I2133-2 already cover odd-return spacing, off-bank reading, the fixed-J obstruction and the fixed incoming/outgoing bank pair. Step 735's one-defect rotation, step 2037's different separator rule, and the research map's stationary homophonic Kalevala screen use different constraints. The targeted ledger and map searches found no test of intersecting complete transport counts. Reuse W117 book and run-graph code without modifying it. Inputs are the named research notes and scripts, the two local books and W139's own synthetic files. Owned outputs are this note, `scripts/work/W139/`, `results/work/W139/` and temporary files under `generated/work_W139/`. [W117](WORK_W117.md) · [I2133-2 check](../check/CHECK_2133.md) · [Research map](../../data/research-map.json)

### Follow-up 1 — Prove the short-run limit and test where it breaks

Recorded 2026-12-03T17:21:25Z after the main scores were sealed and graded, before executing this follow-up. The main test rejected zero decoys, so distinguish slack in this sample from a structural limit. For each fixed incoming route, reserve the two edges incident on J, and bound the simultaneous A/B membership pins on each side using only run length and the neighboring separator cards. Prove a common matrix works for all W117-passing boundaries with both runs at most 40 ordinary reads, and give the guaranteed central ranges for maximum runs 20 and 23. Verify the bounds by explicit interval arithmetic and the independent allocator. Recheck every sealed candidate within scope against its route-specific guaranteed matrices. To test sharpness, use two 84-glyph bodies with separator mask (0,42), 41 distinct ordinary reads on either side of the second separator, and respectively 21 forced A→A and B→A matches there. Require both bodies to pass both W117 incoming routes and retain a matrix individually. Joint rejection requires separate replay of a contradictory boundary for every catalog matrix. Report a counterexample to the length bound separately if found. This is a finite construction and a sufficient-condition proof, with no significance claim.

### Follow-up 2 — Couple the assignments and enforce the common reset

Recorded 2026-12-03T17:21:25Z before generating this follow-up's candidate sets. A run now has one bank assignment shared by both adjoining transitions, and all first runs share the reset deck. If a run ends at the earlier of two known separators, pin the later separator card to the required preimage bank at the earlier one, undoing the run parity. Use a fixed bank exchange for ordinary steps and construct occurrence-dependent physical separator moves with the same central count matrix. A terminal run may take any compatible J card from the known incoming bank. Prove that for maximum run 38, once these pins and common reset fit, the central matrix can be realized along the whole packet. Independently decode and replay each constructive witness.

Audit the original sealed menu descriptively using the common-reset criterion and both incoming routes. Then draw 12 more distinct wrong masks per fixed or varying packet, keeping its first two separator positions in every body and its published true counts, and bounding runs to 20 for English or 23 for Finnish. The published lengths and source texts stay fixed. Sample uniformly from the union of the two restricted W117 routes using the same weighted route mixture with half acceptance at an overlap. Seeds 2026120313911 and 2026120313912 govern sampling and candidate order. Count exact availability by restricted DAG products, cap at 10,000 proposals per packet, and seal the results before joining the mask labels. Require both incoming-route compatibility and independently replayed full physical witness before crediting a projected survivor. A rejection caused by reset pins is reported separately from a count constraint. A single loss beyond the registered pin checks refutes the constructive claim; a clean complete test supplies a scoped negative for shared counts even on reset-matched candidates. No change to the primary qualification rule or aggregate CPU cap.

### Follow-up 3 — Require the same physical separator permutation

Recorded 2026-12-03T17:26:12Z after the short-run proof and before executing this follow-up. Test the stronger separator requirement while retaining occurrence-dependent ordinary exchanges and A-only reads. Use the same packets, the same count and first-two-separator matching as Follow-up 2, the same edition run caps, and exclude adjacent separators in this new decoy menu. Use seeds 2026120313921 and 2026120313922, the same uniform union and 10,000-proposal cap, and seal before revealing the candidate labels. A leading separator acts on the common physical reset deck, so all leading bodies must share the bank pins immediately after it, including the glyph at J. Intersect these pins with the common reset via the same transport catalog. For masks with no leading separator, only the shared reset pins apply at that stage.

When every ordinary cell of a candidate matrix can hold the maximum right-run parity pins plus one extra lookahead pin, construct one physical Q with those counts. Choose the shared reset by exact matching to its sites. Use the last ordinary exchange before each subsequent separator to arrange cards among equal-origin sites according to the required destination. Every separator thereafter must use the same physical Q. Independently replay the result in full. A candidate is rejected only if both incoming routes have an exact reset or leading-separator contradiction, including all matrices when a joint match fails. If a legal route only has matrices outside the constructive envelope, report UNKNOWN unless a witness was built. A known positive and a two-body control differing only in the second separator glyph after a leading separator check that the filter distinguishes fixed Q from merely fixed counts. Exhaust tiny reset pairings against literal deck permutations. Report mask results and rejection reasons descriptively. Preserve the main criterion and CPU cap.

### Independent sampling audit

Recorded 2026-12-03T17:30:07Z before the audit. Independently recount the A, B and common-route populations for EN01 and FI01 in both control arms, for each of the three packet menus. Use literal run sets and a forward integer dynamic program, rather than the packed suffix sampler. Check all nine body counts through their products and compare with the stored exact route populations. Exhaust restricted paths and ranks on ternary sequences through width five, with both adjacency rules and all first-two prefixes. A disagreement invalidates the affected availability and sampling claim.

### Follow-up 4 — Rank by the prior mass of supported matrices

Recorded 2026-12-03T17:32:12Z after the binary test missed and before these fresh plants. Use eight new packets per language and their matched changing-permutation controls, excluding source windows that overlap the main cohort or one another within an edition. Use the same plant law, with window, key, varying-move, mask and anonymization seeds 2026120313931 through 2026120313935 in that order. Supply the actual incoming route in both arms. Draw 12 distinct wrong packet masks by independently permuting each body's complete interior run lengths while holding the first two runs and last run fixed. Accept only masks passing W117 in the supplied route. This preserves first two separator positions, endpoint status, the complete word-length multiset, and the reset pin compatibility of the true mask. Draw with replacement per body and deduplicate only complete packet masks. Stop after 10,000 proposals per body per packet or 1,000 whole-packet proposals. Record incomplete sets as UNKNOWN for the ranking target.

Test one score. Sum the exact uniform-Q prior mass of the supported matrices in the supplied route. Conditional on the two J routes, a matrix with A→A count k has integer weight choose(41,k) × choose(40,n−k), where n is 40 if A sends into J and 41 if B does. The intended comparison is the same within each packet. Verify the weights by enumerating all tiny physical permutations, and score all masks with both local matchers before joining labels. Credit the ranking only if 8 of 16 fixed-permutation truths are strict unique winners, at most 2 of 16 varying-permutation truths are strict winners, every fixed plant retains its true matrix, and every packet has all 12 decoys. Treat smaller differences and ties descriptively. Support mass measures the matrix projection under the chosen key prior. The original qualification and 1,200 CPU-second cap remain in force.

### Audit of the capped rank draw

Recorded 2026-12-03T17:36:05Z after the rank menu was sealed and the single proposal cap identified. Exactly recount distinct interior-length arrangements and W117-feasible ones for the capped synthetic body and its paired control. Keep the same counts, actual incoming route and first two and last runs. Use a memoized path count indexed by remaining copies of each run length and the preceding run length. Compare it to explicit multiset enumeration on tiny bodies. Report the exact availability fraction and the expected acceptances in 10,000 uniform draws. The original packet stays capped and no additional masks are scored.

### W117 implementation replay

Recorded 2026-12-03T17:38:04Z before the replay. Use W117's published book triple table and literal path replay to independently validate the baseline incoming routes on every mask in the three reused-cohort menus. Build each table only to the largest run used by those masks in its body. A discrepancy invalidates the affected projected baseline.

## What was run

All trials used Python 3.9.6 and its standard library. The packet body is the 1,027 synthetic character slots at the nine published widths, with no framing glyph. Independent physical replay followed the card locations through every step in the main and rank cohorts. Every emission in the producer occurs at A or J and the emitted card moves into B, which proves the no-double property within each body.

Each row below ran from the repository root with `python3 -B scripts/work/W139/<entry>`. For entries with stages, create `generated/work_W139/` and an empty `results/work/W139/` in a separate checkout, then run `prepare`, `score` and `grade` in order. The compact receipts retain UTC phase times, commitments and exact settings. The public packet, answer and scoring files are reproducible from the named books, code and seeds.

| Entry | Stages | Count and purpose | Receipt |
|---|---|---|---|
| `experiment.py` | `prepare`, `score`, `grade` | 48 packets and 624 anonymous masks, with 99,138 boundary evaluations and 97,586 distinct boundary contexts | [Main](../../results/work/W139/main.json) |
| `short_runs.py` | single invocation | Check the length proof against 624 scored masks and a two-body saturation witness | [Short runs](../../results/work/W139/short_runs.json) |
| `reset_experiment.py` | `prepare`, `score`, `grade` | Check the shared reset on the main menu and on another 624 prefix-matched masks | [Shared reset](../../results/work/W139/coupled_reset.json) |
| `stationary_separator.py` | `prepare`, `score`, `grade` | 624 prefix-matched masks without adjacent separators, require one physical Q | [Fixed separator](../../results/work/W139/stationary_separator.json) |
| `prior_rank.py` | `prepare`, `score`, `grade` | 32 fresh packets and 375 word-length-matched wrong masks | [Ranking](../../results/work/W139/prior_rank.json) |
| `sampling_audit.py`, then `layout_audit.py` | single invocation each | Independent path recount and exact study of the capped layout | [Sampler audit](../../results/work/W139/sampling_audit.json) · [Cap audit](../../results/work/W139/rank_cap_audit.json) |

The measured phases used 729.31 CPU seconds in aggregate, below the 1,200-second cap. The compact results total 300,435 bytes and the largest file is 121,969 bytes. The temporary synthetic files were removed after their checksums and sizes were recorded. [UTC phase log and artifact manifest](../../results/work/W139/timing_manifest.json)

## Results

### Main transport test

| Arm | True masks with a common matrix | Wrong masks passing W117 | Wrong masks rejected | Matrices per surviving wrong mask, min/median/max |
|---|---:|---:|---:|---:|
| Fixed physical separator | 24/24 | 288 | 0 | 34 / 37 / 39 |
| Changing physical separator | 24/24 | 288 | 0 | 35 / 37 / 39 |

All 24 fixed truths retained their actual matrix. The changing controls used 10–15 distinct actual matrices per packet, yet each had a common projected support of 37–39 matrices. All 48 packets supplied the full 12 distinct decoys in 12 proposals. The exact available wrong-mask populations range from 138 to 192 decimal digits, and the sampled masks pass exactly one incoming route each. Zero of 24 fixed packets reached the registered 10-of-12 target. The main rule therefore gives **NOTHING**.

The two physical cohorts independently replayed 49,296 emissions and 7,626 true boundaries. The two bank-domain methods and exact matching methods agreed on all 97,586 distinct full-size contexts. Tiny validation covered 11,789 exhaustive boundary contexts, 9,331 W117 path partitions, and two fixed-J controls. The solver saw masks mixed in anonymous order. After the scores were sealed, the evaluator could assign their roles using the separately committed file. All packet glyphs used in these trials were generated from the two named books.

### Follow-up 1 — The short-run guarantee

There are 41 possible matrices for each incoming route. Rows and columns are A, B and J. Let `a` be 1 when A supplies the new J card and 0 otherwise, with `b = 1 − a`. The table has rows `(k, 41−a−k, a)`, `(41−k, k−b, b)` and `(0, 1, 0)`. Its legal k range is 0–40 for incoming A and 1–41 for incoming B.

Reserve the outgoing J card and a W117-compatible preimage for the new J card. The remaining assignment has four categories. A left run of length at most 40 pins at most 21 cards in either origin bank, counting the preceding separator. A right run of length at most 40 pins at most 20 in either destination bank after reserving the outgoing J card. Choose k=20 for incoming A and k=21 for incoming B. Every ordinary cell then has capacity at least 20. Cards confined to one cell fit by the destination bound. Cards confined to a row or column fit by its margin, and an opposite-corner pair is covered by its two separate cell bounds. Cards whose domains lie in three cells are pinned to the opposite row or opposite column of the omitted cell, so their count is at most 41 against a capacity of at least 60. These are all the Hall cases. The same choice of k therefore works at every boundary of every mask satisfying the bound in that incoming route.

| Maximal ordinary run | Guaranteed k for incoming A | Guaranteed k for incoming B |
|---|---|---|
| 20, Crawford English | 10–30 | 11–31 |
| 23, Finnish PG7000 | 12–29 | 12–29 |
| 40 | 20 | 21 |

For the first two rows, the same inequalities with their shorter runs guarantee at least 21 or 18 matrices per compatible route, respectively. All 622 original candidate masks in the ≤40 scope retained the guaranteed matrix. The 226 edition-bounded masks retained all 4,449 guaranteed matrices counted across those masks. Two original decoys had longer runs, reaching 44. Both survived the full matcher.

The two 84-glyph witnesses establish sharpness of the uniform 40-run bound. With 41 ordinary reads on each side of the second separator, one body forces at least 21 A→A cards and the other forces at least 21 B→A. Either body is individually W117-feasible in both incoming routes and has a nonempty matrix support. Together they would require 42 places in destination A, which has capacity 41. The independent allocator reproduced one contradiction for each of the 82 matrices. [Witnesses and ranges](../../results/work/W139/short_runs.json)

### Follow-ups 2 and 3 — Shared reset and identical physical moves

Every original wrong mask was rejected when the initial bank assignment had to agree across the nine bodies. In the first-two-separators-matched menu, the reset pins are fixed given the incoming route. The remaining reset rejections mean the mask passed W117 only in a route that conflicts with those pins.

| Stricter menu and arm | Wrong masks | Reset conflicts | Additional conflicts at a shared leading separator | Wrong masks replayed |
|---|---:|---:|---:|---:|
| Coupled counts, fixed physical plant | 288 | 97 | n/a | 191 |
| Coupled counts, changing physical control | 288 | 91 | n/a | 197 |
| Fixed physical Q, fixed physical plant | 288 | 97 | 6 | 185 |
| Fixed physical Q, changing physical control | 288 | 86 | 76 | 126 |

The coupled witnesses give each run one assignment across both adjacent separators. With an ordinary run of length at most 38, the parity pins plus the next-separator preimage pin use at most 20 slots in either destination bank after reserving the outgoing J card. Every ordinary cell of the central matrix holds at least 20. Thus any already assigned origin partition can extend to the next run. For a terminal run, at most 38 ordinary sightings leave an eligible J preimage in the 41-card incoming bank. This constructs a complete path starting from any feasible shared reset. The original and restricted coupled menus replayed 497,068 physical emissions, including both copies of the true masks.

The fixed-Q witnesses use the same physical separator permutation throughout a packet. For a separator preceded by an ordinary read, that ordinary exchange can arrange the cards within their prescribed banks so that Q sends them where the next run requires. A leading separator lacks that freedom because it acts directly on the common physical reset. If multiple bodies start with a separator, they also share the post-separator deck and must emit the same J card at their second separator. The joint leading check additionally tests all pins around those leading transitions.

The fixed-Q test replayed all 24 fixed truths and 15 of 24 changing-control truths. The other nine varying truths each had at least two leading bodies with different second-separator glyphs. The six additional fixed-plant decoy conflicts all pinned one glyph to both A and B in the shared post-separator deck. These nine controls still pass the shared-count test. Across the whole fixed-Q menu, no rejection required a matrix-capacity contradiction at the leading check, and there were zero unresolved cases. The successful witnesses replayed 359,450 emissions. Exact site matching agreed with 10,240 tiny exhaustive comparisons. The marker of fixed reuse here is the shared physical reset and post-separator card identity. [Detailed outcomes](../../results/work/W139/stationary_separator.json)

### Follow-up 4 — Prior-mass ranking

| Arm | Complete menus | Strict winners among complete menus | Wrong masks scoring below the true mask | Wrong masks tied |
|---|---:|---:|---:|---:|
| Fixed physical separator | 15/16 | 0 | 81/183 | 61/183 |
| Changing physical separator | 16/16 | 0 | 70/192 | 57/192 |

The ranking retained the actual matrix in all 16 fixed truths, but met neither the strict-winner requirement nor the complete-menu requirement. FI08 fixed capped on its E3 body after 10,000 attempts, with three complete wrong masks available in the sampled set. Its rank is UNKNOWN. Even a strict win in the capped packet would leave the cohort below the eight-win criterion. The matched physical packets replayed 32,864 source characters. Exact prior weights agreed with exhaustive physical separator permutations for all tested bank sizes from 1 to 3. [Ranking and cap](../../results/work/W139/prior_rank.json)

The cap audit found 795,733 feasible E3 arrangements among 1,210,809,600 distinct layouts for FI08 fixed. The paired changing control admits 35,510,003 among the same layout population. At 10,000 uniform proposals these fractions give expected acceptance counts of 6.57 and 293.27, respectively. The count agreed with 9,384 exhaustive tiny route checks. The capped packet was left ungraded. [Exact cap audit](../../results/work/W139/rank_cap_audit.json)

W117's own triple-table replay agreed on all 16,848 body-level baseline checks and 1,872 packet masks across the three reused-cohort menus. [W117 baseline replay](../../results/work/W139/legacy_replay.json)

The forward count recovered all A, B and common-route populations for EN01 and FI01 in both physical arms across each of the three packet menus. The restricted unranking audit also matched 29,304 tiny partitions and 136,188 prefix-and-route checks. [Independent sampler audit](../../results/work/W139/sampling_audit.json)

## Limits

The 40-run theorem concerns the intersection of exact local transport-count sets with fixed banks, emit-before-update, compulsory ordinary exchanges and Q(J) in B. It directly covers the published run-length maxima of both normalized books. The 41-run witness shows the filter can reject masks outside that scope. The matched controls establish how the filter behaves under changing separators with the same route, source and ordinary key.

The constructive controls fix a reset, and the strongest ones fix Q, while permitting ordinary action permutations to depend on occurrence. They establish membership and emission feasibility in that relaxation. Stationary letter-dependent exchanges, the actual plaintext, and the actual key remain unknown. Synthetic texts were supplied for physical replay. The Eye corpus stayed unopened.

## Next

On supplied-plaintext synthetic packets, require one shared A/B exchange permutation for each letter across all its occurrences and keep Q fixed. Repeated letters between separators give the simplest first test of the remaining stationarity assumption. Estimated cost 60–90 minutes.

W139 closed before the hour after the complete primary menu, the sharp short-run bound, two physical witness constructions, the fresh rank comparison and independent audits. Additional masks within the short-run envelope cannot change the count-feasibility result.

WORK_SUMMARY id=W139 verdict=NOTHING readable=no gate=none eye_data=no minutes=32
