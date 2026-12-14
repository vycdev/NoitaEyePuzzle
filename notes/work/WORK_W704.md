# W704 — Give each letter its own Park–Miller cursor (Codex worker, GPT-6, 2026-12-14 10:40:36–11:45:37 UTC)

## Result

All 144 requested partition tests failed. Every eligible pool in the original rule contains just one card.
Two independent proofs exclude even arbitrary sizes, orders and reset draw streams when the visit number and removed card determine the output.
Even letting each pool carry its cursor or choose any specified Park–Miller restart at each panel admits at most pairs. That requires at least 42 pools.
These are structural exclusions. They give no plaintext and leave other ways of updating the generators open.

## Test as fixed before running

Use the W701–706 batch conventions. Compare messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order with a reconstruction from the individual digits in trigrams.csv, including every earlier frame field. Check W671/deck.json by independent arithmetic and inverse swaps. Start at 234899046, advance by 16807 modulo p=2147483647 before each draw, and use R(n)=floor(((n−1)s+floor(p/2))/p). Swap identity slots i with R(i+1) descending from i=82. Use D9 after nine draws, D after 82 and the same D after 83 (i=0), expecting 1465118639, 278659395 and 1914101305. Check slots 74..82 against c0. Leave c0 outside. Copy c<c_start verbatim and use c1 with no previous card or c3 with previous 5.

Each nonempty pool, in increasing zero-based slot order, starts each panel at that state or advanced by its minimum slot, the same policy for all pools. On a visit delete the actual preceding wire label when present, fail on empty, choose by R and restore. Advance only this pool. Either always consume or skip when one survivor remains. Every occurrence of a member is a visit and only those occurrences are visits. Test the actual all-panel projection without choosing any letter names. Compare all 3×2×2×2 = 24 cells. Count eligible intervals among all 3,486, and separately eligible subsets of sizes 1..4. For each family and 27, 30 and 37 groups decide feasibility, 144 decisions. Use boundary DP for the former and minimum-column exact cover with a 2,000,000 node limit per cell for the latter. Record counts by size, first contradiction diagnostics and decisions only, no Eye assignments, letters or paths. Independently re-enumerate with a different visit algorithm and arithmetic. Confirm negative partitions by reverse boundary recursion or independent cover certificate (including checking for uncovered slots). A completed contradiction excludes exactly that law. A yes is feasibility alone. Caps, inconsistent implementations and unverified negatives are UNKNOWN. No statistical selection, language search, fitted recovery or gate.

Controls before Eye decisions use Python Random(704), the two batch Kalevala books uppercased and collapsed to A–Z with optional ÅÄÖ, space last. Generate nine-panel interleaved full-size bilingual plants across settings and layouts, including consecutive repeated letters and different intervening pools. Check every planted projection against the actual forward encoder. Compare both partition decisions and projections with tiny exhaustive partitions by direct encoding, including skip/consume, singleton and empty choices, frame exclusions, unused cards and changed observations. Exercise nontrivial exact covers and forced caps. Reuse W672/replay.py for independent draws. The targeted ledger and map check found per-letter RNG deck actions (IDEAS line 23956), cyclic, depleted and recency pools, but no such local draw test. W672 G fixes a book, W676 follow-ups 6–7 use synchronized draws or previous-face restrictions, W683 G tests successor ranks on known schedules, and W688 distinguishes generator lifetimes. Here the visit number depends on the candidate membership. The single shared cursor belongs to a different queue item.

### Follow-up A — remove the size, order, sampler and seed assumptions

Fixed after the two primary passes found only singletons. For every fixed subset of **any** size ≥2, require at local visit t that identical deletion inputs produce identical labels across panels. The input is the previous wire label if in the pool, otherwise a single common null symbol. This allows an unrelated arbitrary function of (t, input) for each pool, even changing the output for every different deletion, without any restriction on order or quantization. It contains every always-consume W704 law and every skip-singleton law for size ≥3. Separately test all pairs with singleton skips by requiring identical outputs on the jth non-deletion visit and the sole alternative on deletion. Check c1 and c3 separately and keep the original resets. Count only candidates, no assignments. A savings bound below 83−A excludes A pools. Any surviving subsets alone imply no feasibility.

Exhaust the powerset by branching on membership and pruning only on a conflict in fully determined prefixes. Include the frame label in the decision if needed. Keep a count of the full subsets represented by pruned branches. Compare with direct powersets on tiny packets, all positive plants, deliberate conflicting panels and an independent search using different splits or conflict certificates. Limit each traversal to 50 million nodes per frame, treating any cap as UNKNOWN. If the relaxation is loose, refine only under a separately fixed rule.

### Follow-up B — independent conflict proof with no constraint on deleted draws

Fixed after A returned zero nontrivial pools. Now compare **only** visits that do not delete any card. For such visits at the same local index the labels must agree. Disregard deletion outputs completely, even when the deleted input is identical. If two visits disagree for a partial subset, adding labels can only help if one of the added labels has unequal counts before the two visits or is one of their predecessors. Branch on the first such addition or prove a contradiction, using disjoint branches and exact powerset accounting. This does not rely on A's prefix frontier. Count surviving sizes and the implied savings bound. If a candidate survives, check A's deletion condition directly. Recheck skip pairs separately. Same frames, cap and UNKNOWN rule as A. Validate against complete small powersets and planted projections.

### Follow-up C — direct check of A's stronger conflicts

While B runs, fix a second count-difference pass retaining equal deleted inputs as in A, independently of whether B finishes. If both events have the same predecessor, adding that predecessor cannot change their equality of inputs. Use only unequal prefix coefficients as possible repairs in this case. All other conflicts still have both predecessors outside the current subset. Branch in order of earliest appearance across panels and check all surviving counts, with the same cap, small and planted controls as above. Count the subsets proved impossible by equal-deletion contradictions too. A and C must agree on every size for C to independently confirm A.

### Follow-up D — evaluate conflicts as soon as every coefficient is known

Fixed after C's first frame hit its cap. B's Python traversal was interrupted in favor of the compiled implementation and gets no credit. Retain all caps and report earlier incomplete traversals separately. Independently form one forbidden equality per cross-panel event pair of distinct outputs. Its variables are the two emissions, any relevant predecessors and labels whose preceding multiplicities differ. Order bits by earliest occurrence, grouping the constraints by the last bit needed. Enumerate both values of each bit and prune immediately on an activated equality. Test both A and B. Use a second order if needed, growing the set of assigned bits by taking the shortest unresolved panel prefixes by number of selected labels, with ties in reverse panel order. Compute an exact powerset mass and compare with finite exhaustive controls, positive packets and A. Limit 50 million nodes per frame, order and law, UNKNOWN on cap.

### Follow-up E — carry each local cursor through the nine panels

Fixed after D confirmed A but capped on B. The strongest direct counterexample to synchronization would be no cursor reset. Keep all 24 W704 settings, now initialize each local cursor once at the start of E1 and retain it across all eight boundaries in panel order. Still reset the previous wire to none or 5 at each payload, without consuming frame draws. Test **every** subset of size 2..57 (83−27+1), the entire possible nonsingleton range for any requested partition. Each observed draw at a slot forces its ordinal in the full pool, equal to the selected survivor ordinal plus one exactly when a smaller slot was deleted. Branch on membership at first encounter, maintaining rank consistency, ordered gap capacities, count and minimum. Cap each (size, stop, start, offset, singleton) at 20 million nodes across minima. Skip and consume are identical for sizes ≥3. Compare to exhaustive tiny projections (including unseen slots), bilingual plants with continuous generators and complete enumeration at sizes ≤4 and on intervals. Independently validate larger negative decisions with a different traversal or recheckable proof. Report counts and decisions only. If any size caps, the corresponding claim stays UNKNOWN unless a separate proof suffices. Exclude a partition if even the sum of all possible savings is too small. Positive subsets alone give no credit.

### Follow-up F — allow an arbitrary reset schedule per pool

Fixed after E's forward pass, before any mixed schedule tests. Keep E's panel order, allow independent restart or continuation for every pool at each of the eight boundaries (256 schedules per pool). Test all sizes 2..83 for both E and this extension. At a boundary, given the already fixed earlier visits, either resume the PM state or restart it. Group all incoming states selecting the same current survivor, keeping their full set for later visits. A skip at a forced visit still has no effect on future draws except in a pair. Count a viable subset once even if many schedules work. The original size limit 57 for a needed pool stays unchanged. Confirm by independent whole-pool enumeration on small sizes and intervals, exhaustive schedules on tiny packets, continuous and mixed-schedule bilingual positives and a separate large-size calculation. Retain the 20 million node cap per size and cell per traversal. Full support for k=1 is immediate on a no-double packet. Use total savings over the union of viable nontrivial subsets for negatives, and an independent count of incompatible versus compatible subsets by cardinality. A cap, an unverified negative or a bound too weak to decide remains UNKNOWN.

### Follow-up G — two independent reset states, chosen afresh per pool and panel

Fixed after F. The reset rule might have two origins, for example by side or by retaining the singleton draw. In A's arbitrary-table relaxation, grant two unrelated (visit, deleted card) tables per pool and allow every panel to choose either one at reset. Different pools can split panels differently. Test all 256 unordered splits (one panel fixed to group zero, other eight bits free) at c1 and c3, with always-consume and the separate skip-pair check. Count the union of viable subsets, never the number of schedules as a substitute for pool count. Enumerate via A's prefix traversal with split-specific constraints. Independently enumerate candidates on five-panel groups, since at least five of nine panels use one table. Check full conflicts on those candidates by bipartiteness, comparing skip pairs too. Test tiny powersets and two-origin bilingual plants. Cap each traversal at 50 million nodes per split or five-panel group. Complete coverage requires a full check on each split, or a separately covering certificate. Use the bound from all nonsingleton subsets combined (or a disjoint packing upper bound if necessary), keeping unconfirmed negatives UNKNOWN. No search for actual assignments or phases.

### Follow-up H — can deletion visits be completely uninformative in a requested partition?

Fixed after the caps on B and while G runs. Return to B's weaker rule, with no deletion-output check beyond the observed absence of adjacent repeats. Consider only sizes through 57, since a larger pool cannot occur in any partition into 27 or more. Exploit the next *nondeletion* output at a visit number. For each panel whose classified prefix ends outside the pool and which has a known member remaining, that output must be a possible first member in the suffix, up through its first already selected slot. Intersect these domains for equal visit numbers and with known outputs, forcing exclusions or detecting clashes. If the frontier follows a member, a clash on omitting the next card forces that card in. Count candidates, validate by subset enumeration on small packets and test controls at the exact size boundary. Budget one billion binary decisions per frame and 600 seconds per traversal. Keep caps UNKNOWN. Separately test the two original menus exhaustively even if the all-size search caps. Verify any complete negative by a second traversal or independently validated contradiction partition. This is a new size-bounded test. Prior caps do not change.

### Follow-up I — simultaneous check of the panel splits if G needs it

Fixed while both G searches are on their first frame. If either hits a cap or cannot finish within the time budget, test G directly by tracking all 256 possible splits simultaneously. At an unequal projected output with the same visit and deletion input, keep only splits separating the two panels. A subtree with no live split cannot contain any compatible subset. Recheck with parity constraints between panels, independently of bitset intersection, if neither of G's traversals covers the frame. Count both viable subsets and the full powerset represented, check against finite truth and all pairs directly. Allow 2 billion nodes or 600 seconds per new traversal and frame. No inference from a cap. Use the same savings criterion.

After G's c1 five-panel caps, before I, also require a direct two-table census for both original menus. Check via enumerated projections and the same simultaneous traversal restricted to size four. Verify intervals by direct pairwise comparison of projected events. Regardless of any larger cap, test whether the number of eligible pools larger than pairs could permit 37 groups. Pairs alone require at least 42. For each k-card pool above size two, even allowing all eligible pools to contribute, the total possible excess over two per group is bounded by the sum of k−2.

### Follow-up J — let every panel choose any of the specified origins

Fixed after I capped on the arbitrary two-table extension, while H and G run. Retain the fully specified PM and R operations. Remove the common-policy restriction completely, for the actual W704 origin choices. For each pool separately, at each panel, start at D9's stop or advance by its minimum slot on D9. On D include those two options at either stop. Also allow continuation from the preceding panel. No carry into the first panel. Keep one deck and one payload frame and test both singleton conventions. Test all sizes by the F state-set algorithm and a separate raw-state, binomial-weighted traversal. Compare with direct whole-subset checks on tiny packets, pairs and mixed bilingual plants. Cap each traversal at 20 million nodes per size, deck, frame and singleton convention, with the same UNKNOWN rule. Since pairs alone cannot suffice, reject a target A if even the sum of k−2 over all surviving subsets larger than pairs is below 83−2A. A surviving bound alone is inconclusive.

### Follow-up K — large positive controls only

Fixed after J, without further Eye decisions. For each k=1..83 generate a nine-panel positive packet in which the first pool has size k, scattered or contiguous. Give the complement its own stream when nonempty. Use run patterns from both Kalevala texts, mapping to two groups by vowel membership, preventing repeated singleton requests and handling the full deck as one group. Include c1 and c3, skips, offsets, carry and mixed resets, with Python Random(704). Require direct positive projection and a positive count at the planted size by the relevant search. Cross-check whole counts over all subsets by independent implementations at each tested size. Check the original interval DP on contiguous reset plants. Any discrepancy must be resolved before crediting the larger searches. No recovery or new target test.

## What was run

Run from the repository root with Python 3.9.6, standard library, and the available C++17 compiler. All scripts are under `scripts/work/W704/`. The Python drivers compile their helper with `c++ -std=c++17 -O3 -Wall -Wextra` under `generated/work_W704/local704/`. Compact records are under [results/work/W704](../../results/work/W704/). Use `python3 -B scripts/work/W704/<driver>.py` in the order below, appending each indicated argument in a separate invocation. Durations are elapsed seconds in the drivers, excluding initial compilation. Some runs overlapped.

| Test | Driver | Seconds |
|---|---|---:|
| Interleaving and tiny partitions | controls | 2.40 |
| Primary | main, recheck | 15.74, 1.01 |
| A | relax | 0.67 |
| B/C, first-repair search | coeff | 388.96 |
| D, static equations then dynamic prefixes | clauses, dynamic | 66.92, 16.74 |
| E | carry | 0.96 |
| F, also E through size 83 | mixed, weights, exhaust | 1.23, 9.77, 1.23 |
| G | phases with arguments `controls`, `split`, `majority` | 0.47, 2,642.94, 1,293.47 |
| H | menus, starts | 2.79, 434.27 |
| I | colors, two with arguments `live`, `parity` | 5.00, 99.09, 116.64 |
| J | origins | 17.16 |
| K | wide | 23.81 |

`core.py` handles inputs and the primary decisions. The first Python prototype in `differences.py` completed its finite checks and was interrupted during c1. Its direct predicate remains in use by the later controls. Use the compiled `coeff` driver for the recorded count-difference runs. Run `audit.py` last to check the receipts. No bulk result file is needed. A final replay of 13 drivers (controls, main, recheck, relax, dynamic, carry, mixed, weights, exhaust, menus, colors, origins and wide) reproduced all saved fields other than timing. The 22 result files total 82,181 bytes.

## Results

### Primary decision

The CSV digits and the JSON values agree at all 1,036 positions. Both decks reproduce the external nine-card deal. Forward swaps, inverse destinations, all 82 W671 draw and swap indices, the alternative inclusive draws, and the three continuation states agree. The c1 and c3 payloads have 1,027 and 1,009 events respectively. No consecutive wire labels coincide within a payload or across the included c3 frame edge.

**Why individual rejections suffice.** In a disjoint cover the label at each event identifies its unique pool. Intervening visits to other pools can change the preceding wire label but cannot advance this pool's state. Thus the local replay sees exactly the right sequence of removals and draws. Conversely, for a cover by passing pools, induction in wire order reproduces every event when requesting its containing pool. That proves equivalence for feasibility without assigning names or claiming prose.

| Pool menu | Checked per cell | Eligible by size in every cell | Uncovered slots | 27 | 30 | 37 |
|---|---:|---|---:|---|---|---|
| All intervals | 3,486 | 83 of size one, none larger | 0 | No | No | No |
| All subsets through size four | 1,932,987 | 83 of size one, none larger | 0 | No | No | No |

Each row holds for **all 24 settings**. There are 144 negative decisions. The cover search stopped at the root in each of 72 bounded cases because all 83 singletons were forced. Forward boundary bitsets and reverse recursion agreed for every interval count through 83. The separate C++ pass merged sorted visit lists by card, physically deleted the prior wire, and used Schrage updates and remainder rounding. It checked every slot's incidence and matched all 48 first-failure histograms over 46,475,352 comparisons, including overlap between the menus. The only possible group count is 83. No solver cap was needed for these decisions.

The first payload position alone rejects 1,098–1,661 intervals and 51,918–71,088 small subsets per setting. The last first-failure indices across settings were 829 and 994 respectively, zero-based in the concatenated payloads while retaining panel boundaries. [primary.json](../../results/work/W704/primary.json) gives the per-cell first and last bins and histogram digests. Skipping and consuming must agree on every singleton and every pool of size at least three. In a pair a deletion can force a singleton and affect a later non-deletion draw. There were 18 distinct interval rejection histograms and 24 distinct small-subset histograms. Identical counts alone do not make rules equivalent.

### Controls

* The interleaved encoder uses the actual previous wire label across pool visits. The reset plants span both languages × 24 cells × contiguous and scattered layouts, with 864 panels, 97,728 characters and 2,736 planted pools. All passed. There were 3,252 deletions on repeats and seven at the frame. Skipping was exercised 662 times and consuming a singleton 654 times. Changing the convention broke at least one planted projection in 82 of 96 packets. The bounded positive cover checks used the planted pools plus 80,276 additional candidates across the packets. Forced caps returned UNKNOWN.
* For 384 tiny packets of two to seven slots, direct re-encoding checked 73,856 complete partitions. All 3,456 decisions agreed, including 639 yes and 2,817 no. Tests included 48 changed packets, unseen cards, empty choices, alternating singleton visits and explicit missing-slot and overlapping-cover failures.

### Follow-ups A–D

A is stronger than the finite PM menu. With at least three members a visit always consumes exactly one draw. Its number fixes the draw even if the seed, pool order and sampler are arbitrary but fixed across panels. Given the identity of the removed card or no removal at all, the emitted label is then fixed. For two members with skipping, omit the forced visits when indexing the common sequence. All 3,403 pairs fail separately in each frame under each convention.

| Start | A prefix nodes | D forbidden equations | D binary tree nodes | Eligible sizes ≥2 |
|---|---:|---:|---:|---:|
| c1 | 254,357 | 450,008 | 11,612,573 | 0 |
| c3 | 223,361 | 434,544 | 11,070,913 | 0 |

Both completed traversals account for exactly 2⁸³ subsets per start, including the empty set and 83 singletons. A stops a branch on a conflict before the first undecided membership in each relevant panel. D uses an independent linear equation. For two different selected labels at events i,j with equal deletion input, the dot product of the membership vector with the difference of the two preceding label-count vectors cannot be zero. Otherwise the visit indices coincide. D tests each equation as soon as all nonzero coefficients, emissions and required predecessor bits are decided. Small direct controls checked 111,516 subsets for A and 225,608 subset/law comparisons for D.

The alternate B/C procedure branches on the first possible repair to a violating equation. Both frames and both laws hit 50 million nodes each. C's partial counts have no exclusion credit. D supplied the independent proof for A instead. B also capped under both orders in D. These are **UNKNOWN** for the unrestricted version that discards every deletion comparison. Large candidate pools can avoid almost all of those comparisons.

### Follow-ups E–F

On continuous local streams all 24 settings still admit **only singletons**. The first 684 size and policy combinations cover 2..57. Rechecking up to 83 gives 996 combinations per law (12 × 82 consuming checks plus the 12 distinct skip-pair checks). The second pass took 13,298,957 nodes for carry and 16,198,054 for mixed resets. Neither reached the cap for any size. At a first visit, knowing the observed slot and the deleted card fixes its rank among all pool members. Between consecutive fixed ranks the number of required intermediate slots must fit between the included and possible counts. Unseen slots are completed by binomial counts.

Allowing all 256 restart patterns independently per pool changes the **arbitrary subset** counts as follows. Each entry counts eligible pairs and holds at both starts. There were 83 singletons per cell, zero larger subsets beyond pairs and no eligible intervals beyond singletons.

| Stop | Common, consume | Common, skip | Minimum offset, consume | Minimum offset, skip |
|---|---:|---:|---:|---:|
| D9 | 1 | 1 | 1 | 2 |
| D | 1 | 1 | 0 | 0 |
| D plus singleton | 1 | 1 | 0 | 0 |

Even two disjoint pairs would leave at least 81 groups. Thus this added flexibility cannot give any of the three requested counts. The independent pass split schedules explicitly and charged each first failure by the number of remaining slot combinations times the unmade boundary choices. Its 17,021,236 nodes accounted for all 256 × binomial(83,k) combinations per cell and size. Across the 24 settings just 86 pair/schedule combinations survived, collapsing to 18 eligible pairs summed with multiplicity across cells. Segment DP confirmed those counts. A separate direct enumeration covered 92,950,704 carry and mixed comparisons on the original menus.

The continuous controls matched 138,192 tiny subset checks. All 96 bilingual continuous packets passed and all 96 broke under forced resets. The mixed controls included 21,312 subset checks with explicit schedules and 134,668 weighted subset/schedule trials. All 96 mixed bilingual packets exercised behavior beyond both pure endpoints.

### Follow-ups G and I — two arbitrary reset tables

In either frame the direct size 1..4 census gives 83 singletons, 173 consuming pairs and no larger pools. With singleton skips 164 pairs work, including 162 shared with consumption, for 175 distinct pairs in the union. The interval census admits only four pairs on D9 and three on D beyond the singletons, with identical pairs under both conventions. No triple or larger interval passes. This suffices to rule out 27, 30 and 37 groups for both original menus even under two arbitrary tables per pool. Two cards per group would cover at most 74 slots.

The [direct census](../../results/work/W704/colors.json) tests whether the panel conflict graph is bipartite. An unequal output at a shared visit with the same removal puts the panels on opposite sides. Any valid two-coloring defines consistent tables on all observed inputs. An independent binary-split filter agreed on the size-four menu, explicit split comparisons agreed on all intervals, and forced visits were checked separately for pairs. Tiny controls compared 6,177 subsets with both G routes and 9,292 with each I route. The two-origin plants passed all 2,736 pool checks, of which 1,961 fail the single-table condition.

**Arbitrary subsets larger than four remain UNKNOWN for two arbitrary reset tables.** Under G, 139 splits out of 256 hit the individual caps at each start. The five-panel method capped on 96 of the 126 groups at each start. The partial counts in [split.json](../../results/work/W704/split.json) and [majority.json](../../results/work/W704/majority.json) are incomplete. For example, the c1 split search saw only 172 of the independently verified 173 consuming pairs. Simultaneous filtering of all panel splits and a reversed-panel parity search each reached two billion nodes per frame. Only the completed menu checks carry exclusion credit here.

### Follow-up H — ignore the outputs of deletion visits

Even this weaker condition gives only 83 singletons among subsets through size four. Besides those singletons, the interval menu at both starts gives one size-82 interval on D9, two on D and the whole size-83 deck on either. None can participate in a 27-, 30- or 37-pool cover. Direct enumeration and the separate interval and small-subset checks agree. Skipping forced visits in pairs was already covered by A. The less restricted search up to size 57 hit one billion nodes at each start after 202,633 finite subset checks and six exact cardinality controls with 75 unseen slots. That extension stays UNKNOWN.

### Follow-up J — panel-specific choices among the actual starts

| Deck | c1 consume | c1 skip | c3 consume | c3 skip |
|---|---:|---:|---:|---:|
| D9 | 16 | 17 | 16 | 18 |
| D | 57 | 59 | 57 | 59 |

Entries count eligible **pairs**. In each case all 83 singletons work and **no subset of size 3..83 works**, so even arbitrary-size partitions cannot use fewer than 42 pools. The bound does not assert a 42-pool cover. The minimum-offset and unadvanced origins can coincide. A pool is counted once across all choices, even if a panel never visits it.

The indexed-stream and raw-state traversals agreed after 26,358,329 and 27,336,617 nodes respectively. The largest single run took 740,734 nodes, below its 20 million cap. Both use a forced ordinal for each observed member. The raw-state calculation independently counts possible combinations between fixed ranks and charges rejected completions against binomial(83,k). Segment checks confirmed every pair count. The controls covered 17,776 tiny subsets and 2,736 planted pools in 96 bilingual packets. See [origins.json](../../results/work/W704/origins.json).

### Follow-up K — large positive controls

For each of 83 sizes, each language and each of four laws (reset, carry, mixed resets and variable origins), the known group passed direct projection and the two counts over the entire size class agreed. These 664 synthetic nine-panel packets contained 675,952 events, with 4,966 unseen cards summed across packets. The 83 contiguous reset packets also passed the full interval decision. The controls use a binary projection of the two texts, with requests adjusted to avoid illegal singleton repeats. They exercise large and scarce pools, without assuming these group sizes are typical of prose.

## Limits

These tests require fixed disjoint pools, one output per visit, stable order and no other source of state changes. The seed-free result A requires the same output for the same visit and removal across panels. The more flexible J keeps only the specified PM origins, actual preceding wire exclusion and natural panel order. Neither proof covers overlapping pools, hidden draws within a panel, a shared stream advanced by other letters or changing the pool contents. No probability claim, held-out test, letter assignment, fitted key, readable output or recovery gate is involved.

## Next

One direct way to break synchronization is to redraw on a forbidden output, consuming a variable number of steps. A separate 30–60 minute test could project that retry rule on the same two menus with exact skip accounting and independent replay.

WORK_SUMMARY id=W704 verdict=NOTHING readable=no gate=none eye_data=yes minutes=65
