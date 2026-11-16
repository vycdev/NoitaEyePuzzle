# Noita Eye Messages

**No readable Eye text appeared.** [LAZYROWS](notes/LAZYROWS_20261116.md) passes exact completion and small-puzzle checks, but misses the required eight-move recovery win at43 cards with75% supplied text. Readable partial synthetic English appeared at k3, but no complete decode certified. Larger development and fresh tests stop under the rule; the recovery frontier is unchanged.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-10/1283|Physical-key annealing,L1249,p29,names unknown|75% EN/FI pass;50% fresh2/4,FI only;25% fails|1200s/case|
|2026-11-11/1315,1319|Same solver,L1249,p43,names unknown|75%:FI exact;EN plateau;reused development only|1200–2400s/seed|
|2026-11-11/1321|1283 smoother/exact W4 rounding/annealer,p29,names unknown|75% (766/1027),fresh4/4 certified;null legal but unreadable|1200s/case|
|2026-11-16/1327|Exact prefix conflicts /legal-row repair /beam256,p43|75%:basin directed0/6,uniform0/6,annealer0/4|300s/arm|
|2026-11-16/1332|Exact first-use prefix DFS,p43|75%:correct oracle;k8 EN/FI estimated power stop;basin0/0|300s basin unlaunched|
|2026-11-16/1333|Exact lazy move-entry DFS,p43|75%:correct oracle;lazy basin0/6;no qualifying k8 win;fresh0/0|300s/arm|

[TCCOLLECT](notes/TCCOLLECT_20261116.md) records three terminal29-card plants passing98% plus equivalence; fourth plant and both nulls remain ungraded. [ASSIGNROUND](notes/ASSIGNROUND_20261116.md), [SHORTGAP](notes/SHORTGAP_20261116.md) and [LAWPLACE](notes/LAWPLACE_20261116.md) missed their continuation requirements. Physical validity alone does not establish readability or permit an Eye run.

[EXACTMOVES1330](notes/EXACTMOVES_20261116.md) passed its exact tiny and supplied-key checks but solved0/4 whole-text W8/free plants with names supplied; later stages stopped.

[LAWPLACE2](notes/LAWPLACE2_20261116.md) failed its fresh coverage/separation gate (116/120 own-law acceptances), closing the return-count line without an Eye scan.

NEXT: Add exact constraints between two unresolved move entries on the same read path, starting with the Finnish three-row stall and the seven-card oracle.
