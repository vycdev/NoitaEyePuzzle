# Independent P1 annealing and A4 root-order audit — step 1052

Start: 2026-11-05 04:57:55 UTC. Synthetic inputs only; no Eye input is read or hashed. Stage 0 pins and reservations are frozen before plant generation. Work is in progress.

Stage 1 controls PASS: 12 exhaustive reduced sets (74 legal nominal keys in total), three injected faults, and four supplied-key full-size controls per arm. A P1 output-schema KeyError was corrected by independently decoding its sealed key output; no search was repeated. The independent engine was written and committed before inspecting P1 file-open/input-initialization statements; no P1 annealing implementation was copied. Replay caps and search seeds are frozen before outcomes.

Stage 2 exposed replay COMPLETE: new annealer 5/8 exact at 300 seconds, P1 annealing alone 7/8 exact at 60 seconds. Both p3 cases are exact under both arms; the new arm first finds English p3 at 8.157980 seconds and Finnish p3 at 8.902367 seconds. Fresh settings and source pools are frozen; no fresh plants yet exist.

The first fresh construction is NOT ADMITTED: one independently drawn negative had the same crib as its positive. Six pairs were serialized and a seventh positive was drawn, with zero fresh search calls. All eight original books are retired from the fresh pool; the preserved construction receipt authenticates the abort. The corrected protocol uses eight unused books from the original reservation, new disjoint streams, and certified 1040 structural nulls, with an explicit bounded-construction-only reset-conflict fallback. The correction is frozen and pushed before any new plant.
