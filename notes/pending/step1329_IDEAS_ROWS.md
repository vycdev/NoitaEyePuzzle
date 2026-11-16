# Step1329 — LAWPLACE, lane3

LAWPLACE calibrated 3,600 synthetic packets and tested 120 fresh packets, but own-law coverage failed in L1249/fi 8/10, GEN-W4/en 7/10. The required stop left Eye placement and A/B/C unmeasured, with zero Eye reads and no readable Eye text.

|Tier1 row|Hypothesis|Test / numerical line|Result|
|---|---|---|---|
|LAWPLACE1329-correctness|The fixed forbidden-gap counter and supplied-key samplers preserve reset histories and glyph invariance.|ArchivedF57; committedEyeF138 receipt-only;12 sampler round trips,4 pure-rotationF0,16,432 physical chars.|PASS; no Eye decode.|
|LAWPLACE1329-calibration|A four-count rectangle transfers between disjoint books before Eye placement.|3,600 dev +120 fresh; own EN/FI /10: L1249 10/8, W4 9/10, W8 10/9, GEN-N 10/9, GEN-W4 7/10, C0nd 10/9; C0nd accepted by L1249: EN 1/10, FI 0/10 (limit 1/10; pass); L1249 accepted by GEN-N: EN 0/10, FI 0/10 (limit 3/10; pass).|UNCLEAR / FAIL_OWN_LAW_COVERAGE; L1249/fi 8/10, GEN-W4/en 7/10; zero Eye reads.|
|LAWPLACE1329-hand-off|Compatible practice priors guide synthetic solver tests.|This failed calibration does not establish that any 3j law, random-reader law or free-move prior fits or fails the Eyes. Lanes 1–2 retain their existing laws only as practice baselines; no replacement plant law, layout/width cut or frozen Eye recovery permission follows.|No family exclusion, spacing identification, Tier2 or recovery-gate credit.|

[Report](../LAWPLACE_20261116.md); [pilot](../../results/lawplace_1329_20261116/STAGE1.json); [audit](../../results/lawplace_1329_20261116/AUDIT.json). Shared ledgers/maps untouched.

NEXT: Diagnose cross-book own-law coverage of the failed return-count calibration on fresh synthetic plants before any Eye placement rerun.
