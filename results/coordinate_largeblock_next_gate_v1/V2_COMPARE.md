# Comparison with corrected domain packing

For a fixed output digit pair, each distinct pair value produces a domain of all labels matching those two digits, a five-label set. Domains for distinct pair values under the same projection are disjoint. The pair-projection lower bound is therefore a particular packing lower bound inside the corrected allowed-domain formulation. An exact maximum disjoint-domain packing would dominate it because these pair domains are included among the unresolved output domains.

The v2 implementation uses greedy packing sorted by domain size, not exact maximum packing. Greedy can be weaker: a five-label domain from a different coordinate-pair projection can intersect several members of one fixed-projection family, so tie ordering may select a smaller packing. The pair rule is not a new mathematical relaxation; it is a structured packing heuristic that could outperform a particular greedy ordering in some states.

The separately pinned one-state comparison replays the B=7 toy gain prefix under both formulas. Both return 7 (mandatory support 4 plus three additional classes). Pair projection gives no gain over corrected v2 on its own displayed strict-gain fixture. No broader comparison was run, and no practical gate is promoted from this evidence.
