# Independent review: coordinate-prefix DFS

**Result:** PASS for source-level invariants and the synthetic checks below. The review imported the pinned search implementation only to run newly generated synthetic bodies; its minimum-support oracle was a separate literal enumeration of every body order and axis assignment, decoding each complete global block directly.

The pinned source creates coordinate triples in global-block/column order. Since each triple's `q2` is its largest index, `q2 < prefix_length` means the triple is fully available; the cursor consumes it once. Support grows monotonically, so pruning only above the cap is sound. The body-index and six-axis loops preserve the full ordered search tree. A completed empty tree is `EXCLUDED_UNDER_CAP`; node/time interruption maps to `CAPPED_UNKNOWN`. The output-block guard omits only the incomplete final global block.

For generated bodies of 5, 4, and 6 tokens (each digit in 0..4), independent literal enumeration covered 1,296 assignments at each width 1–5. At each exact minimum, search retained a full witness; one below minimum, it completely excluded. A separate uncapped search reached all 1,296 terminals. Widths 2 and 4 exercised trailing incomplete global blocks. A node-cap-one case returned `CAPPED_UNKNOWN`, never exclusion. Exact minima and counts are in `REVIEW_RESULT.json`.

Frozen full-size controls also show why a capped result must stay unknown: planted positives at B=457 and B=914 have separately verified planted witnesses, while the bounded DFS itself returns `CAPPED_UNKNOWN`. This review does not run the actual-data script, establish a plaintext mapping, or make any actual-data rejection claim.
