# Large-block search design outcome

## Two-ended assignment

The fixed L/R schedule assigns bodies to the left and right ends of the global scalar digit stream. For any body order, each L step takes its next leftmost unused body and each R step its next rightmost unused body. Therefore every order is represented by exactly one path; each path also chooses one of six axes for each body. A triple is decoded once all three scalar positions lie outside the single unassigned middle interval. The only search prune is a monotone output-support union greater than 30. Node/time caps are unknown; only exhaustive empty search excludes. A found terminal is a full coordinate order/axis/support witness, not plaintext.

The frozen tiny brute-force controls checked 31,104 full assignments per width (all 4! orders and 6^4 axes) at B=2, 5, and 7. Literal minimum supports were 13, 11, and 10; the DFS enumerated the same exact terminal count and minimum. This validates the two-ended traversal and complete-block decoding on the tiny fixture.

Large-size L/R-only controls reused prior synthetic positive seeds (B=301, 350, 457, 600, 914) and the same five iid null seeds. All 30 cases hit the 100,000-node cap; none reached a terminal. Between 91.9% and 96.0% of candidate extensions were pruned, but the remaining search still did not finish. This variant did not improve usable discrimination under the fixed budget.

## Domain-packing refinement

For each unresolved output triple, fixed digits define a superset of possible output labels by allowing every missing digit to range independently over 0..4. Let M be mandatory support from completed triples. Discard any unresolved domain intersecting M because it is already hit. For remaining domains, remove M (which has no intersection after that filter), deduplicate, then greedily pack pairwise disjoint domains in ascending cardinality order. Each packed domain requires a distinct label outside M; thus `|M| + packed_count` is a sound lower bound. It can be weak because greedy packing is not maximum and digit correlations are ignored.

The first frozen v1 implementation missed the required whole-domain discard when a domain intersected M. Its source/menu/results are preserved under `domain_bound_v1`, with the defect documented in `ERRATA.md`. All its full-size statuses were capped unknown; no exclusion from it is relied upon.

The corrected v2 source passed an exhaustive tiny-prefix audit. For each B=2, 5, and 7, the audit checked all 36,745 reachable prefixes, comparing the bound with the exact minimum support over every completion. No overestimate occurred. Across widths, 5,567–5,641 prefixes had a strictly lower bound than their exact completion minimum; maximum slack was 9–12 labels.

The corrected endpoint pilot reused only existing synthetic seeds: positive witnesses at B=301 and 914, and matched iid null seed 69101 at each width. All four searches remained `CAPPED_UNKNOWN` at 100,000 nodes, with no terminal. At B=301 the domain bound pruned 5,549 positive and 6,413 null extensions; at B=914 it pruned none. This is no demonstrated capability gain at the large-block endpoints, so the remaining full control suite was intentionally left unrun after root narrowed the diagnostic pilot.

The v2 full-suite process was explicitly interrupted before it produced results; see `domain_bound_v2/INTERRUPTED_ATTEMPT_01.md`. The only completed corrected-domain result is the separately frozen narrow pilot in `domain_bound_v2/pilot_v1/PILOT_RESULTS.json`. The original L/R-only controls are in the parent directory's `CONTROL_RESULTS.json`.

## Metadata caveat and scope

In both frozen search sources, the returned boolean `exhaustive` means only that no node/time cap interrupted traversal. It remains true when non-enumerating search stops at its first witness, so it must not be read as “the entire tree was exhausted.” Status is authoritative: only `EXCLUDED_UNDER_CAP` means exhausted empty search; `FULL_COORDINATE_WITNESS` means a witness was found; `CAPPED_UNKNOWN` means budget exhaustion. No actual ciphertext, representation, raw/private/ninth data, or corpus was read. No actual run is authorized or performed here.
