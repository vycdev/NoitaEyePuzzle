# Insertion joint gate v1

**Falsifiable rule.** For a fixed 83-card insertion depth `k=41`, one shared side-sign vector `x∈{-1,+1}^82` must satisfy `Σx=2k−82=0`. Every eligible repeated-output event has centered rank `r=(82+b·x)/2`. Since the plaintext-to-rank key is injective and an inventory of size `m` has only `m` ranks, all eligible events together can use at most `m` distinct affine ranks. A complete sign assignment producing more than `m` ranks rejects that stream at inventory `m`; only exhaustive completion proves exclusion.

**Coloring ceiling.** Greedy DSATUR supplies complete valid colorings for every saved graph. Color counts are 9, 9, 9, 9, 8, 10 for plants and 11, 11, 13, 11, 13, 12 for nulls. Thus every graph admits at most 13 colors, below all target inventories 20, 26, and 30; graph-only coloring does not reject these controls or establish a useful inventory ceiling.

**Joint-control result.** The new common-sign/cardinality search used a deterministic variable order, an interval-stabbing lower bound, and a 25-node cap. All six planted cases and all eighteen null/inventory cases returned `UNKNOWN` at the cap. No joint exclusion or witness was established. The rule adds a genuinely joint necessary condition, but this run buys no null rejection; it demonstrates that this bounded search is too weak to settle the saved menu.

The run used only the saved synthetic controls in `fixed_insertion_rank_graph_v3/controls.json`. The frozen source, menu, execution receipt, and per-control certificates are retained beside this report. No actual/source ciphertext data was opened.
