# Lazy-chain audit v2

The frozen `lazy_solver.py` copy was SHA256 `25cc7bf2e6578d3ddca5c55c9962d7f0264600e590b3465cd7233045a74a5549`; `original_solver.py` was `58f1807963ba41ac1cba4cdc03300bca439484421cFF02CCEE23289F90FACC60` (case-insensitive hex). The independent audit script is `audit_chain.py`.

`chain_possible` was compared against (1) independent recursive literal chain enumeration with memoization, (2) `chain_possible_full`, and (3) the lazy function with `force_fallback=True`, over 11,400 tiny parameter cases. All answers agreed. The generated cases span repeated-label index sets, candidate starts, unit widths, inter-label gaps, and source/body end constraints. A separate adversarial 60-occurrence input crossed the 2,048-state ceiling; lazy DFS fell back once, and its answer agreed with the full DP. The explicit fallback keyword was present in the frozen source.

Read-only saved-control review: the 180-control fixture summary is PASS (112 matched and 68 excluded); every returned match passed literal verification. The three planted full-size replay summaries all reproduce exact key, plaintext, and offsets. The natural fixture summaries report 65 EN labels and 49 FI labels, exact key/plaintexts, with normalized offsets matching; their producer's raw offset equality flag is false due to tuple/list representation. The natural fixtures omit raw source windows, so these are summary checks, not a fresh solver replay.

Exactness looks sound for the audited chain predicate. The synthetic audit does not establish a cipher interpretation or actual-source solution.

Audit execution note: source copies preceded test execution, but I did not create a pre-run STARTED marker; this report records the frozen source hashes and completed scope transparently.

