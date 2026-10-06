# Scope clarification: fixed cycle versus shuffled refill

The size-78 / 3,003-pair certificate belongs to the earlier fixed cyclic-order model (checkpoint `a20b466`). This screen tests the broader model where each exhausted pool may be reshuffled. The broader model has fewer necessary pair constraints, so its independently matched certificate is size 33 / 528 pair witnesses (`comparison_v4/result.json`). These figures describe different model assumptions and are not conflicting results for one model.

The independent screen's first saved certificate field had the wrong graph orientation; the preserved correction is `corrected_certificate.json`, and the audit is `INDEPENDENT_REVIEW_v2.json`. No frozen source or result was modified.
