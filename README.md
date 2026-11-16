# Noita Eye Messages

**No readable Eye text appeared.** [PREFIXDFS](notes/PREFIXDFS_20261116.md) passes its exact small-puzzle and supplied-key checks, but early letter moves retain thousands of choices before a conflict can be detected. Both eight-row work estimates trigger the power stop; basin and fresh searches were not run. The recovery frontier is unchanged.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-10/1283|Physical-key annealing,L1249,p29,names unknown|75% EN/FI pass;50% fresh2/4,FI only;25% fails|1200s/case|
|2026-11-11/1315,1319|Same solver,L1249,p43,names unknown|75%:FI exact;EN plateau;reused development only|1200–2400s/seed|
|2026-11-11/1321|1283 smoother/exact W4 rounding/annealer,p29,names unknown|75% (766/1027),fresh4/4 certified;shuffled-text null legal but unreadable|1200s/case,≤2 workers|
|2026-11-16/1324|Beam256 naming +exact L1249 alternation,p43|75%:EN0/2 saved-key polish certificates;FI1/1 retained;fresh0/0;frontier unchanged|≤600s polish +equal-time control|
|2026-11-16/1327|Exact prefix conflicts / legal-row repair / beam256,p43|75%:basin directed0/6,uniform0/6,annealer0/4;no qualifying win;frontier unchanged|300s/arm|
|2026-11-16/1332|Exact first-use prefix DFS,p43,names unknown|75%:Stage0 correct;k8 EN/FI power stop;basin/fresh0/0;frontier unchanged|300s basin unlaunched|

[HEAVYMOVE](notes/HEAVYMOVE_20261111.md) supplies the wider-move29-card result. [READERSTEP](notes/READERSTEP_20261111.md) failed its power check, so its Eye spacing scan was not run. [MOVESFIRST](notes/MOVESFIRST_20261111.md) failed the damaged-move basin test. Physical replay alone does not establish readable text or permit an Eye recovery run.

[TCCOLLECT](notes/TCCOLLECT_20261116.md) records three terminal29-card plants passing98% plus equivalence (3079/3081 characters); the fourth plant and both nulls remain ungraded. This earns no83-card or owner-gate credit.

[ASSIGNROUND](notes/ASSIGNROUND_20261116.md) certified 0/4 wider-move whole-text plants, so its 75% stage stopped. [SHORTGAP](notes/SHORTGAP_20261116.md) and [LAWPLACE](notes/LAWPLACE_20261116.md) failed their reader-test calibration requirements; neither ran its Eye scan.

NEXT: Build exact propagation across two unresolved letter moves before branching, starting with the English eight-row first-use bottleneck and a tiny exhaustive oracle.
