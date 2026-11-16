# Noita Eye Messages

**No readable Eye text appeared.** [BEAMPOLISH](notes/BEAMPOLISH_20261116.md) shows that the saved43-card English plateau moves contradict the supplied text regardless of card names. The beam reads1027/1027 in both languages with true moves, but polishing gives0/2 English certificates and preserves the Finnish pass. Fresh43-card validation was not admitted; the83-card number is unchanged.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-10/1283|Physical-key annealing,L1249,p29,names unknown|75% EN/FI pass;50% fresh2/4,FI only;25% fails|1200s/case|
|2026-11-11/1315,1319|Same solver,L1249,p43,names unknown|75%:FI exact;EN plateau;reused development only|1200–2400s/seed|
|2026-11-11/1321|1283 smoother/exact W4 rounding/annealer,p29,names unknown|75% (766/1027),fresh4/4 certified;shuffled-text null legal but unreadable|1200s/case,≤2 workers|
|2026-11-16/1324|Beam256 naming +exact L1249 alternation,p43|75%:EN0/2 saved-key polish certificates;FI1/1 retained;fresh0/0;frontier unchanged|≤600s polish +equal-time control|

[HEAVYMOVE](notes/HEAVYMOVE_20261111.md) supplies the wider-move29-card result. [READERSTEP](notes/READERSTEP_20261111.md) failed its power check, so its Eye spacing scan was not run. [MOVESFIRST](notes/MOVESFIRST_20261111.md) failed the damaged-move basin test. Physical replay alone does not establish readable text or permit an Eye recovery run.

NEXT: Build exact constraints linking card names across the known 43-card prefixes to repair incompatible moves before annealing, starting with tiny exhaustive puzzles.
