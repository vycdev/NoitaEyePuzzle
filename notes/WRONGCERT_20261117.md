# WRONGCERT — step 1364, lane 3

**Unresolved: neither full-size pilot produced a certified alternative or a proof of none. The frozen accept rule therefore has zero certified inaccurate negatives to test; rejection of wrong text remains unvalidated. No new readable recovery appeared.**

The exact CP-SAT model shares 29 unknown card names and 27 action rows across nine reset messages, with suffix letters and deck states explicit. Supplied readers are floor(29x/27); timing is emit → advance → action. Two swaps represent exactly identity/3-cycle/disjoint swaps; first-row identity and reader prohibition are enforced. All 449 prefix cells are fixed; 578 suffix cells are unknown. The planted witness is only a hint. Distance ≥21 fails 98% accuracy.

Stage 0 **PASS**: 4/4 planted round trips and fixed-key/text CP witnesses certify (4,108 characters). An illegal single-swap row and wrong prefix under the planted key are INFEASIBLE. Exhausting 120 five-card permutations confirms exactly 36 legal rows. An initial control capped during presolve; supplying the known key's internal swap coordinates resolved this, and controls were repeated before freezing the pilot. Preliminary statuses remain recorded.

The 1298 binary hash is `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`. Rule, certifier dependencies and FREEZE match `a2b702ed6`; PINS.json records full hashes. Unmodified `assess()` uses pinned tables and threshold **−2.46 nats/letter**.

Times are **solver / whole child seconds**. All 360 cells at size 40 are known: NONE is trivial. Size 80 has 720 cells; full size has 1,027. CAPPED implies no uniqueness result.

|Plant|40/message|80/message|Full size|
|---|---|---|---|
| en0 | NONE 2.09s / 28.26s | CAPPED 210.05s / 235.08s | CAPPED 603.65s / 642.64s |
| fi0 | NONE 0.75s / 15.16s | CAPPED 240.20s / 255.65s | CAPPED 600.72s / 622.23s |

Full size has 193,634 variables and 437,753 constraints. Both pilots remain undecided, triggering Stage 1 STOP. **en1/fi1 full searches: not run, 0s**, blocked by that rule. Five-state collection and readable decoys were not attempted; largest satisfiable decoy match is **unmeasured**.

Stage 3 rechecks source/table hashes and runs the unchanged rule: **4/4 positives accepted; false accepts 0/0 certified negatives; closest negative margin unavailable.** Margin = suffix mean +2.46.

|Planted positive|Suffix mean|Margin|Decision|
|---|---:|---:|---|
| en0 | -2.166102 | +0.293898 | accept |
| en1 | -2.092522 | +0.367478 | accept |
| fi0 | -2.377487 | +0.082513 | accept |
| fi1 | -1.962652 | +0.497348 | accept |

Definition conflict: the existing certifier calls any two legal same-ciphertext witnesses equivalent, including distance ≥21. Excluding every equivalent state excludes the entire challenge class. Accuracy is a separate requirement. This distance-21 search establishes neither uniqueness nor accept-rule robustness.

Tracked-number note: **unchanged**, 449/1,027 known on the 29-card practice deck; no Eye/83-card or owner-gate credit.

Constraint for solver lanes: challenge certification plus **distance ≥21**; ciphertext equivalence alone does not establish 98% accuracy.

Start **2026-11-17T08:53:41Z**; CLOCK/CHILDREN.jsonl record awake time and reaping. One worker/thread; all children reaped. Only four open development answers were read. No live sealed/Eye access, other-clone writes, installation or shared-ledger edit. Receipts: `results/wrongcert_1364_20261117/`; ignored bulk: `generated/wc1364/`. BULK_MANIFEST.json records versions, hashes, sizes and original commands (fresh task storage required for replay).

NEXT: Table-encode the legal L1249 action rows and repeat the full-size 21-difference pilot on en0 and fi0.
