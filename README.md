# Noita Eye Messages

**The current decoder gives0/2 English and0/2 Finnish accepted outputs on83-card synthetic puzzles at75% known.** [DECK83](notes/DECK83_20261117.md) used the unchanged1298 solver and frozen1360 accept rule for six1440-second calls, including two clean shuffled controls. Both supplied-true-move naming beams recover1027/1027;83-card search runs at50.5% of29-card speed. This finite search failure supplies no family exclusion, fresh gate or Eye-input credit.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/deck83_1366_20261117/)

|Date / step|Solver / version|Known|Result|Budget per restart|
|---|---|---|---|---|
|2026-11-17 /1366|unchanged1298 plus frozen1360 rule; names unknown,83cards|75%,766/1027|EN0/2,FI0/2;null0/2accepted|1440s|
|2026-11-17 /1361|unchanged1298 long job,29cards|50%,511/1027|Fresh3/4pass;bothnullsclean|14worker-hours/case|
|2026-11-17 /1360|unchanged1298 plus frozen rule,29cards|7/16,449/1027|Fresh2/4accepted,undecided;null0/3accepted|1200s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes. Their fresh outcomes give no83-card or actual Eye-input recovery credit.

- [step1363](notes/IDEAS.md): Two-step banks cover all 26 EN_a rows and 23 FI0 rows at 25%, versus 26/26 on both at 3/8. Matched recombination certifies 0/3 tested plants versus 0/3 one-step controls, with EN1 unrun and no fresh handoff or Eye access.
- [step1365](notes/BLANKMAX_20261117.md): The exact refill recovered at least 98 percent of both development texts after blanking nineteen row IDs and all twenty-nine names, but larger blanks did not meet the required random-set success threshold. A completely blank Finnish key produced a valid but inaccurate text, and its unused letters alone admit more than four hundred million equivalent keys for that same text, making duplicate completion avoidance the best next test.
- [step1367](notes/FULLBLANK_20261117.md): Synthetic full-blank fi0 enumeration produced 24,574 distinct legal texts in 120 seconds, all rejected by the unchanged 1360 rule; its best accuracy was 984/1,027. The seven-card text set and unused-row family checks passed, but the full-blank replay missed 1365's specific saved wrong text, triggering the required stop before English or fresh trials.
- [step1369](notes/IDEAS.md): The bank-restricted refill did not reach its required EN1 true-plus-50 oracle solution: 152,767 certified texts in 300 seconds topped out at 994/1,027 correct, so the BANK2 pilot and every later stage were stopped. Ten texts below 98% passed the unchanged readability cutoff at 3/8 framing, but the multiple-accept rule abstained; only the singleton true-row control recovered exact readable synthetic text.

NEXT: Build an 83-card move initializer that enforces shared card-name consistency across known prefixes, starting with tiny exhaustive controls.
