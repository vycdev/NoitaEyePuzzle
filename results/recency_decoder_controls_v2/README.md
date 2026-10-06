# Corrected depth-one recency gate controls (v2)

This directory corrects two defects in recency_decoder_controls_v1: v1 omitted adjacent A,A returns because it only kept gaps of length at least one, and its literal comparator repeated the same clause formula instead of simulating class projections. The v1 source and receipts remain unchanged and should be treated as invalid as physical validation.

The v2 extractor records every consecutive same-label return, including an empty-interior adjacent A,A gap, which is unsatisfiable. Its independent oracle groups each body's ciphertext events by mapped class and rejects any equal adjacent ciphertext labels within a projection. The exhaustive controls cover every length 1–7 word over three labels, all eight binary maps on those labels, and every single-label reassignment, comparing the incremental clause evaluator with that projection oracle. Explicit controls reject [A,A] in one body for both assignments and accept [A] followed by [A] in separate bodies.

The deterministic 914-event/83-label plant now initializes its per-pool cursors inside the body loop, giving each body a fresh phase. The physical planted key passes, and a deterministic scrambled key fails; every intermediate single-label edit is compared to the independent oracle. result.json records exact counts and the SHA-256 of the executed source file.

All results are synthetic-only. Passing controls validate evaluator consistency, not the model against actual ciphertext or a language decoding.
