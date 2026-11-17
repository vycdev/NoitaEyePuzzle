# Noita Eye Messages

**No readable Eye text appeared.** [SUFFIXLOC](notes/SUFFIXLOC_20261117.md) tested three suffix-language selectors on the 29-card practice deck with 449/1027 supplied characters. Each contained every wrong move and name in 0/8 development states, versus 2/8 for the earlier v2 rule. The strongest selector recalled 86.79% of wrong moves and 63.17% of wrong names. The required stop rule kept LNS and fresh validation unrun; four fresh plants and their null remain sealed. Only a saved synthetic certificate replay produced readable text.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-11/1321|Physical-key annealing, L1249 p29, names unknown|75% (766/1027), fresh4/4 certified; null legal but unreadable|1200s/case|
|2026-11-17/1350|Exact refill +1298 full-budget v2, same practice family|449/1027; saved EN2/6 vs control0/6; fresh1/3 partial|900s/arm; fresh up to1200+1200s|
|2026-11-17/1356|Exact prefix-support selection, same practice family|449/1027;0/8 complete blocks; later stages stopped|240s confidence cap/state|
|2026-11-17/1357|Suffix localization / single-change counterfactuals|449/1027; all selectors0/8 complete blocks; no new recovery row|180s cap/state, actual10.81–11.40s|

Wrong moves and names can jointly support a misleading prefix fit. Suffix evidence improved move selection but still missed the names needed for an exact refill. These practice results leave the recovery frontier unchanged and do not authorize an Eye run.

NEXT: Test coupled legal move-and-name counterfactuals with suffix language on the eight development states, starting with the strongly supported w move.
