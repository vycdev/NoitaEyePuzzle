# Independent P1 annealing and A4 root-order audit — step 1052

Start: 2026-11-05 04:57:55 UTC. Synthetic inputs only; no Eye input is read or hashed. Stage 0 pins and reservations are frozen before plant generation. Work is in progress.

Stage 1 controls PASS: 12 exhaustive reduced sets (74 legal nominal keys in total), three injected faults, and four supplied-key full-size controls per arm. A P1 output-schema KeyError was corrected by independently decoding its sealed key output; no search was repeated. The independent engine was written and committed before inspecting P1 file-open/input-initialization statements; no P1 annealing implementation was copied. Replay caps and search seeds are frozen before outcomes.

Stage 2 exposed replay COMPLETE: new annealer 5/8 exact at 300 seconds, P1 annealing alone 7/8 exact at 60 seconds. Both p3 cases are exact under both arms; the new arm first finds English p3 at 8.157980 seconds and Finnish p3 at 8.902367 seconds. Fresh settings and source pools are frozen; no fresh plants yet exist.

The first fresh construction is NOT ADMITTED: one independently drawn negative had the same crib as its positive. Six pairs were serialized and a seventh positive was drawn, with zero fresh search calls. All eight original books are retired from the fresh pool; the preserved construction receipt authenticates the abort. The corrected protocol uses eight unused books from the original reservation, new disjoint streams, and certified 1040 structural nulls, with an explicit bounded-construction-only reset-conflict fallback. The correction is frozen and pushed before any new plant.

Stage 3 COMPLETE: ANNEAL_REPLICATES under the frozen no-emitted-negative-key rule. Both arms recover all 4/4 English and 4/4 Finnish replacement texts exactly. Every P1 positive is solved in its annealing stage; the independent arm uses 18,599–3,027,119 evaluations. Each arm has four exhaustive-empty and four capped no-key negatives, with zero readable or legal-key emissions from all eight. The capped controls remain unresolved, not refutations. The conditional LDS diagnostic is unnecessary because the replication threshold is met.

Stage 4 COMPLETE: ROOT_ORDER_HOLDS. The four original A27 A4 pilot score vectors reproduce with minimum Spearman correlation 1.0 and maximum absolute score difference 6.821210263296962e-13. Both implementations rank 6/8 fresh true roots in the top 5%, with mean savings 5.405978775 bits. All 729 roots remain in the domain; two true roots lie outside the top 5%, so this is a scheduling prior, not a safe pruning rule.
