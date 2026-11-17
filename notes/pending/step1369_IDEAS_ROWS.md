The bank-restricted refill did not reach its required EN1 true-plus-50 oracle solution: 152,767 certified texts in 300 seconds topped out at 994/1,027 correct, so the BANK2 pilot and every later stage were stopped. Ten texts below 98% passed the unchanged readability cutoff at 3/8 framing, but the multiple-accept rule abstained; only the singleton true-row control recovered exact readable synthetic text.

|Tier|Step|Idea / scope|Result|Evidence|
|---|---|---|---|---|
|1|1369 BANKFILL|Exact text-distinct refill with per-letter legal row banks; names unknown, readers supplied, 29 cards, L1249, 385/1,027 known|Stage 0(c) FAIL: singleton EN1 exact in 0.426 s; true+50: 152,767 certified alternatives / 300 s, best 994, planted key/text absent, 0 at 98%; 10 wrong cutoff accepts, abstain|notes/BANKFILL_20261117.md; results/bankfill_1369_20261117/ORACLES.json; DIAGNOSIS.json|
|1|1369 controls / boundary|Seven-card allow-list equivalence, four known-key adapters, frozen1360 score replay|PASS: no/full list same 1 text; dropped true row 0; 36 messages/4,108 characters; saved score reproduced exactly. EN1/FI_a BANK2 arms, 25% cases, null and fresh handoff NOT RUN under explicit Stage0 STOP; no Eye or fresh-gate credit|results/bankfill_1369_20261117/TOY.json; ROUNDTRIPS.json; ACCEPT_REPLAY.json; STAGE0.json|

NEXT: Develop input-only language ordering for the bank-restricted refill, beginning with the EN1 true-plus-50 oracle and checking false accepts at 3/8.
