# W465 — Try authored formulae immediately after the common lead (Codex worker, GPT-6, 2026-12-11 22:35:33–22:45:24 UTC)

## Result

None of the three quotations fits at 66 or immediately after it under either local rule. Both training panels reject every setting before any held-out forecast.
The reason extends beyond these words. E4 and E5 repeat label 2 at body positions 5 and 9, where E1 and E2 show two different labels.
That conflict limits any common sequence under local bijections to nine symbols including 66 or eight after it. The shortest quote needs twenty.
Even allowing arbitrary internal padding gives no advantage over shuffled wording. The comparison cannot decide whether 66 is an inscription mark.

## Test as fixed before running

I2305-2 and I2272-3 in notes/IDEAS.md are unrun. Targeted searches of the ledger and data/research-map.json for the quotations, local bijection, predecessor digraph and opening cribs found no identical test. Shared-opening naming and deck repair use different machinery. The shared first 66, branching openings and absence of adjacent doubles are public. This is a prospective comparison of two offsets for three fixed quotes on known panels, with no claim of fresh data.

Use data/derived/messages.json values and cross-check data/derived/trigrams.csv and the physical rows. Q1 YOU HAVE ANGERED THE GODS (F2218-18 in notes/gather/GATHER_2218.md), Q2 KNOWLEDGE THROUGH PAIN and Q3 WISDOM THROUGH SACRIFICE (F2265-37 in notes/gather/GATHER_2265.md). Uppercase ASCII, strip all spaces or keep each as a symbol. Start 0 includes the first glyph, start 1 skips exactly that glyph. Map characters or ordered (previous,current) pairs with a fresh nonletter sentinel at the quote start, including spaces in context when kept. These are local one-to-one maps on observed types. Menu 3 × 2 × 2 × 2 = 24.

Train independently on E1→E2 and E4→E5. Require a consistent forward and reverse map throughout training, then forecast each previously bound position in the recipient, extending injectively for unseen types. With identical text all types are bound. Count forecast positions including repeated occurrences, report distinct types too. Failed training earns no forecasts. Record first conflicts, even when the recipient can only be checked internally. Score a setting by total forecasts if both pairs pass completely with ≥6 combined, else zero. Menu maximum against 999 independent menus (Python Random 465, independently shuffle each printed quote including spaces once per menu and derive both formats, same shuffle across panels, rules and offsets). Use (1 + number of null maxima at least as large as observed)/1000. Require positive score and p ≤ .05, with start 1 strictly beating 0 for inscription support, converse for in-body support, ties undecided. No positive setting means failure in scope even if a partial prefix looks good.

Exercise all settings with separate random injective labels per pair, reserving 66 for the lead (bind first type to it at 0). Insert a distinct spare label before the recipient quote and separately exchange the recipient quote for the next cyclic Q under the same extended injection, checking at the original start. Check physical triangles independently and replay equality constraints by position pairs. No decoding beyond the crib, fitted key recovery or gate.

Implementation correction before the body run. The first run used raw indices 0 and 1, inadvertently including a distinct header (50,36,27,33 respectively) before 66. It returned zero throughout and is preserved as invalid_header.json, excluded from inference. Raw 1 was thus already exposed as were the raw prefixes checked to diagnose this. Apply the original body rule at raw 1 and 2, assert the common 66 and replay from physical rows. No change to menu, seed or criterion.

### Follow-up 1 — Can the comparison work for any formula?

After the primary zero, test whether even a different common sequence of arbitrary token types can pass. At each allowed start, compute the maximal common length permitted by equal-position transfer within each pair, and separately by equality-pattern agreement across all four panels even with four independent maps. Take the smaller length for the original joint model. Certify the boundary by a contradictory pair or position and a constructive prefix witness. Independently check all 24 settings and 999 null menus via physical digits and positional equality. As a positive control construct legal openings reaching the boundary. This tests logical feasibility, with no new significance claim.

### Follow-up 2 — Exact robustness and one-way maps

For the same 24 settings find the fewest aligned quote positions that must be ignored across all four panels to avoid any conflict. Keep original context and indexing, no closing up holes. Compare (i) full bijection, (ii) deterministic emission with different source types allowed to share labels, (iii) uniquely decodable homophones with each label identifying one source type but many possible labels per type, and (iv) bijection with separate panel maps. For (iii) compare all occurrences across both members of each pair. A distance of zero is compatibility only. Report whether one erasure suffices, and also the source-independent minimum with arbitrary common tokens and paired bijections. Verify minima by a second exact algorithm and legal witnesses. These are relaxed diagnostics only.

### Follow-up 3 — Does an exact plant actually identify the start?

Use 24 full-menu positive controls, one per setting, and the same 999 quote menus. Make the first label 66 at start 0 and add it before the quote at 1. Complete through body index 25 with distinct unused labels, different between recipients and donors (and reserve 66 outside the injection at start 1). Compute exact passing settings, maximum, offset ties and original p criterion for each. Second null preserves word lengths and spaces, permuting only letters across the printed slots (999 menus, Random 46503). Also test these on the eyes. Report recovery of the planted offset by strict score win and p ≤ .05, flag any wrong offset, and count the number of cases that would identify a unique setting. These controls probe power and specificity only. No gate.

### Follow-up 4 — Could internal padding hide the formula?

A single aligned erasure failed, but an insertion shifts every subsequent comparison. Keep the 24 settings, require the first symbol at the exact specified start, then permit arbitrary independent skipped glyphs inside each of the four readings. No substitutions, reordering, restarts or change to quote context. For each pair find the smallest maximum skip count (later end measured from start minus n) permitting identical retained labels with exactly the source equality pattern. Minimize over the whole available bodies. The joint cost is the larger of the pair minima. A failure even at full length excludes this relaxation. A finite path is only a compatibility witness. Verify positive paths against physical rows and prove optimality with a separate search or upper bound. Compare to 999 printed-quote null menus by minimum cost across the entire menu (smaller better, tie inclusive plus one, no solution costs infinity). A lower bound above .05 suffices to dismiss significance, by counting null menus with a witnessed path of equal or smaller cost. If needed, obtain exact counts by full search. With skipped positions selected using both panels there is no held-out credit. Test on independent internal gap plants and tiny exhaustive cases. This is a feasibility test on literal equality patterns only, no uncribbed text or key search.

### Follow-up 5 — Shared padding and shorter quotations

The best padding witnesses use different physical positions between E4 and E5. Test the sharper hypothesis of one common skip schedule across all four, still anchored at 0 or 1. Restrict to body indices where both pairs agree. Compute the longest subsequence with the same equality pattern in both donors, allowing any token sequence. Verify the optimum independently by weighted bipartite matching and conflict-graph deletion. If it reaches 20, check the exact 24 shapes on those indices, otherwise the bound suffices. For a schedule shared only within each pair, count eligible indices per pair and test each quote by exact subsequence search on those projected tracks. Report compatibility only.

Also scan every contiguous prefix length ≥3 of the original 24 settings, including mid-word truncations, under the original two exact rules. Maximum full joint length, compared to the same 999 printed permutations with ties, is a diagnostic only. Check which complete-word prefixes fit, and whether any passed prefix actually uses a repeated type. This tests whether the common text could end before the damaging repeat. A fit without a repeated type cannot identify word content. Verify by the capacity certificate and by direct map checks.

### Follow-up 6 — Harder controls and replay

The original gap and exchange controls immediately change the first predicted label and can break the lead. On each power plant perturb just one recipient, preserve the lead and all earlier symbols and insert a fresh label at every possible interior boundary before a quote symbol. Separately transpose the labels of each pair of noninitial source types throughout one recipient. This preserves its entire internal equality pattern. Require the exact planted setting to reject every such case, with the other recipient passing, and identify the first changed position. Independently audit all 24 plant winners and both 999-menu null histograms by pairwise repeat edges and transfer lengths. Recheck pair-shared padding results by a second embedding algorithm and save physical addresses for the primary obstruction and the best internal-padding witnesses.

## What was run

From the repository root, run each file below in order with `python3 -B scripts/work/W465/<file>`. Python 3.9.6 standard library, single process, serial. Times are approximate elapsed seconds on completed runs. JSON receipts are under `results/work/W465/` in menu order (Q, spaces, body start, digraph), last factor fastest. Q is 1-based in screen and robustness rows and zero-based in the power menu tuples. Menu indices and all positions are zero-based.

| File | Work | Seconds |
|---|---|---:|
| screen.py | 24 settings, 23,976 shuffled settings, 72 control packets, plant seed 46501 | 1.17 |
| replay.py | reconstruct 446 body labels plus 4 headers, verify all 96 first conflicts and all menu maxima | 0.57 |
| robust.py | 24 × 5 minimum erasures, two algorithms | 1.24 |
| power.py | 24 plants (seed 465030 + menu index) and eyes, 2 × 999 null menus each | 1.29 |
| padding.py | 48 pair searches, 500 tiny controls (seed 46504), 24 gap plants | 45.85 |
| check_padding.py | 48 optimality checks, 999 null menus at observed bound | 14.70 |
| schedule.py | shared schedules and 488 prefixes × 1,000 menus | 6.37 |
| audit.py | 8,316 harder controls, plant histograms, schedule and carrier checks | 4.63 |

The initial unoptimized gap search was stopped after 71 s and got no credit. Caching equivalent states completed the same test. The first physical comparison reported a different witness at a simultaneous split and merge (Q2 stripped, start 1, letter rule, E4). Both were true. Replay now breaks ties as the primary code does, checking splits first. The invalid header receipt predates the indexing fix and is not regenerated by the corrected commands.

## Results

### Primary comparison

Score 0 at each start, 0/24 passes, no training map and thus zero eligible forecasts. All 999 shuffled maxima were also zero (p = 1). The space-preserving null likewise gave 999 zeros. These are structural ties. No uncribbed output was produced or selected for reading.

First failing **quote index** by panel, with S for a repeated source type split across different labels and M for different types merged into one label. Each numeric pair gives start 0 / start 1. The recipient columns here are independent internal checks only. All digraph formats have the same first failure.

| Quote and rule | Length | Distinct types | E1 | E2 | E4 | E5 |
|---|---:|---:|---|---|---|---|
| Q1 stripped letters |21|13|S7/S7|S7/S7|S7/S7|S7/S7|
| Q1 spaced letters |25|14|S8/S8|S8/S8|S8/S8|S8/S8|
| Q2 stripped letters |20|15|S8/S8|S8/S8|S8/S8|S8/S8|
| Q2 spaced letters |22|16|S8/S8|S8/S8|S8/S8|S8/S8|
| Q3 stripped letters |22|15|S9/S9|S9/S9|S9/M8|S9/M8|
| Q3 spaced letters |24|16|S10/S10|S10/S10|M9/M8|M9/M8|
| All six digraph texts |20–25|length except Q1 spaced has 24|M11/M11|M11/M11|M9/M8|M9/M8|

For example, Q1 stripped repeats A at quote indices 4 and 7. After 66 the corresponding labels are 75 and 61 in E1/E2, 2 and 40 in E4/E5. The full conflict tuples are in screen.json.

### Follow-up 1 results

A bijection requires equality of source types **if and only if** ciphertext labels agree. The two pairs can have completely different maps and still must agree on every such equality. E1/E2 have 75 and 42 at body indices 5 and 9, E4/E5 have 2 and 2. At start 1 the same witness is at quote indices 4 and 8. Every earlier prefix through body index 8 has all distinct symbols in each panel. Assign distinct tokens in order and each donor predicts its recipient exactly there, proving the 9/8 bounds are sharp. Even dispensing with transfer and letting each panel choose its own bijection cannot improve them. Transfer alone allows 24/23 positions for E1→E2 and 20/19 for E4→E5 (capacity.json).

Physical replay assigns every row cell to a triangle by row parity and column residue, reads base five and checks CSV digits, directions, row pairs and values plus JSON values. The obstruction is at raw indices 6 and 10. audit.json records body index, physical coordinates, digits and label for the witnesses. Thus no other printed wording, punctuation, common tokenization or longer common context giving one token per glyph can fix the contradiction within this model.

### Follow-up 2 results

Minimum aligned erasures over the 24 settings were 4 for paired bijections, 4 with separate panel bijections, 4 with unique inverse only and 4 even with arbitrary common tokens and paired bijections. For the original rules letters needed 6–14 and digraphs 4–9. Both starts of stripped Q2 digraphs reach 4. Each single-position transfer violation must be removed and each incompatible pair must lose at least one endpoint. Exact minimum vertex covers agreed with independently enumerated maximum compatible cliques for all 120 cases (robust.json).

Dropping inverse uniqueness gives one zero, Q2 stripped digraphs at 0. Its 20 types are distinct and the two pairs each share at least 20 positions. Any 20 distinct inputs can be assigned those outputs if collisions are allowed. This cannot identify the quotation.

### Follow-ups 3 and 6 results

All 24 planted settings passed at their planted locations, all 24 leading insertions and all 24 exchanged phrases failed there. At start 0 these negative controls can move or replace 66. With 66 preserved, every one of 1,024 single-recipient interior insertions and 7,292 whole-type label transpositions failed at exactly its first altered forecast. The unaffected recipient passed. Every transposed recipient still passed its own internal pattern check.

Searching the full menu on each legal plant gave 19 correct strict offset wins, 2 wrong and 3 tied before significance filtering. Eighteen had a unique top setting. Under either null only 14/24 passed the complete criterion, all unique and correct (all 12 letters and both spaced Q1 digraphs). Both wrong raw wins failed the null test. Five of six digraph texts have all distinct types. Only spaced Q1 repeats a digraph, E followed by space at indices 8 and 20. Shuffled texts frequently duplicate the all-distinct pattern. These are deterministic examples with distinct filler, not population accuracy estimates. See power.json and audit.json.

### Follow-up 4 results

No letter reading survives even unrestricted internal skips in either pair. Minimum skips on the worst panel for digraphs follow. Each entry gives start 0 / 1.

| Text | E1/E2 | E4/E5 | Joint |
|---|---:|---:|---:|
| Q1 stripped |10/9|6/7|10/9|
| Q1 spaced |54/53|42/41|54/53|
| Q2 stripped |4/3|6/6|6/6|
| Q2 spaced |13/12|7/8|13/12|
| Q3 stripped |13/12|7/8|13/12|
| Q3 spaced |18/17|12/13|18/17|

For a chosen next label its earliest occurrence on each track leaves every later option available. Search branches over those labels, remembers used labels and future repeat obligations, and bounds remaining length by ordinary longest common subsequence. All 500 tiny brute-force comparisons and 24 interior padding controls passed. A second search considers every matching coordinate pair as a vertex and requires increasing paths respecting all type equalities. It verified impossibility at one fewer skip for each witness and over full bodies for failures. All winning paths were checked physically. Exactly 903/999 shuffled menus fit with at most six skips (p = .904), already explained by identical winning equality patterns. See padding.json, padding_check.json and audit.json.

### Follow-up 5 results

For one common schedule the only positions where both pairs agree internally are body 0–19. At either start at most 16 can share one equality pattern. Weighting each E1/E4 label pair by its multiplicity and maximizing a matching containing the starting edge agrees with deleting the fewest conflict vertices. Allowing a different schedule per pair leaves 27/26 eligible positions in E1/E2 and 31/30 in E4/E5. Only stripped Q1 and Q2 digraphs pass both pairs at both starts, again entirely distinct types. A second path search verified all 48 pair decisions.

Of 488 prefix settings the maximum length was nine at 0 and eight at 1. Every passed prefix is repeat-free, and all 999 shuffled menus attain nine (p = 1). Whole words can reach YOU HAVE for Q1, KNOWLEDGE only for Q2 digraphs at 0, and WISDOM for Q3. These are supplied strings with no evidence of reading. See schedule.json.

## Limits

The fixed comparison fails before it can discriminate starts. It does not settle the meaning of 66 or exclude other encoders, differing panel text, or state-dependent emissions that change equality patterns. No fitted recovery, gate, or plaintext claim. The two starts, exact rules and all possible common token sequences under their equality requirement are exhausted. The gap, shorter-text and one-way checks address the immediate alternatives. Further permutations cannot rescue the structural zero, and changing the opening, panel assignment or cipher would be a different item. This is why work stopped before the hour.

## Next

None within W465.

WORK_SUMMARY id=W465 verdict=NOTHING readable=no gate=none eye_data=yes minutes=10
