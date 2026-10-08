# Saved generated graph controls: independent review

The saved v3 controls passed an independent check. The exact 12-control menu is present: six positive seeds 2026100750–2026100755 with alphabet sizes 20, 20, 26, 26, 30, 30, and six `negative_iid_uniform` seeds 2026100760–2026100765. Every control has eight bodies of lengths 98, 102, 117, 101, 136, 123, 118, and 119, totaling 914 events per control.

For the six positive controls, all 48 bodies (5,484 events) re-encrypted literally from the saved deck and injective stationary rank key. Key sizes matched the declared alphabets. Independently reconstructed the repeated-rank affine rows for all 4,892 eligible events across positive and null tapes; the 2,391 positive rows also matched their saved literal event ranks using the post-first-event side assignment. Saved vertex rows and event memberships matched the independent construction.

Checked all 53,624 saved edge certificates by exact subset-sum DP, verified their coefficient differences and metadata, and confirmed the adjacency bitsets agree with the certificate edge sets. All 12 reported cliques have valid vertex IDs and every pair is an edge. Positive clique bounds are 10, 9, 9, 9, 8, 10, each no larger than its planted alphabet; null bounds are 11, 11, 13, 11, 12, 12. The report summaries and the stated Markdown ranges match these controls.

This verifies saved generated controls only. It does not rerun graph search, inspect actual data, or establish behavior beyond this finite menu. The independent run, input/source pins, and detailed per-control counts are in `attempt_06/`.
