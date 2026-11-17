# Noita Eye Messages

**At 83 cards and 75% known, the decoder accepted 0/2 English and 0/2 Finnish runs.** [DECK83](notes/DECK83_20261117.md) used unchanged 1298 search and the frozen 1360 rule for six 1,440-second calls, including two rejected shuffled controls. Both true-move naming beams recovered 1,027/1,027 characters; 83-card search ran at 50.5% of the 29-card rate. The true-move name search also recovered both texts in under one second. The selected move tables contradict the known prefixes regardless of naming. This finite failure gives no family exclusion or recovery-gate credit; the Eye input remains untouched.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/deck83_1366_20261117/)

|Date / step|Solver / version|Known|Result|Budget per restart|
|---|---|---|---|---|
|2026-11-17 /1366|unchanged 1298 plus frozen 1360 rule; names unknown, 83 cards|75%, 766/1027|EN 0/2, FI 0/2; null 0/2 accepted|1,440s|
|2026-11-17 /1361|unchanged 1298 long job, 29 cards|50%, 511/1027|Fresh 3/4 pass; both nulls clean|14 worker-hours/case|
|2026-11-17 /1360|unchanged 1298 plus frozen rule, 29 cards|7/16, 449/1027|Fresh 2/4 accepted, undecided; null 0/3 accepted|1,200s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes. Their fresh outcomes give no 83-card or actual Eye-input recovery credit.

- [step1363](notes/IDEAS.md): Two-step banks cover all 26 EN_a rows and 23 FI0 rows at 25%, versus 26/26 on both at 3/8. Matched recombination certifies 0/3 tested plants versus 0/3 one-step controls, with EN1 unrun and no fresh handoff or Eye access.
- [step1365](notes/BLANKMAX_20261117.md): The exact refill recovered at least 98 percent of both development texts after blanking nineteen row IDs and all twenty-nine names, but larger blanks did not meet the required random-set success threshold. A completely blank Finnish key produced a valid but inaccurate text, and its unused letters alone admit more than four hundred million equivalent keys for that same text, making duplicate completion avoidance the best next test.
- [step1367](notes/FULLBLANK_20261117.md): Synthetic full-blank fi0 enumeration produced 24,574 distinct legal texts in 120 seconds, all rejected by the unchanged 1360 rule; its best accuracy was 984/1,027. The seven-card text set and unused-row family checks passed, but the full-blank replay missed 1365's specific saved wrong text, triggering the required stop before English or fresh trials.
- [step1369](notes/IDEAS.md): The bank-restricted refill did not reach its required EN1 true-plus-50 oracle solution: 152,767 certified texts in 300 seconds topped out at 994/1,027 correct, so the BANK2 pilot and every later stage were stopped. Ten texts below 98% passed the unchanged readability cutoff at 3/8 framing, but the multiple-accept rule abstained; only the singleton true-row control recovered exact readable synthetic text.

NEXT: Build an 83-card move initializer that enforces shared card-name consistency across known prefixes, starting with tiny exhaustive controls.
