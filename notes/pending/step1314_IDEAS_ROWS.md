# Step1314 lane3 Tier1 hand-off

Endpoint trimming improves development reliability but fails the declared added-value tradeoff because it discards too many Eye ties. The new 120-plant paired calibration releases 60 weighted copy ties in 7 retractable windows, with 841 free classes, while the hard-tie bar failed and no readable Eye text appeared.

|Step/Tier|Question|Result|Receipt|
|---|---|---|---|
|1314/Tier1/paired|Does endpoint trim add value over identical richness/support?|NO by declared tradeoff: off22/37/45 vs on46/52/55 of60; Eye ties84/81/81 vs60/60/60. Richness is reused814/1085, exact pairing new.|notes/COPYVAL_20261111.md; results/copyval_1314_20261111/DEV_GRID.csv|
|1314/Tier1/fresh|Fresh richness5 paired error incidence and window weights?|On113/120 Wilson95 88.4–97.1%; off92/120 68.3–83.3%; difference+21, McNemar p=9.53674e-07; one populated frozen bin per rule: trimmed10/2052 wrong direct ties,10/161 any-error windows; smoothed.511%/6.481%, cost2.736221; stopped1312 prefix excluded.|results/copyval_1314_20261111/STAGE2.json; FROZEN.json|
|1314/Tier1/solver|Can copy preferences be handed off with fresh retraction weights?|60 copy ties/841 classes,7 whole-window groups; hard bar failed; no Eye fit or recovery-gate credit. COPY-TIE CALIBRATION CLOSED.|results/copyval_1314_20261111/COPY_TIES_WEIGHTED.json; scripts/cv1314_load.py|
|1314/Tier1/replay|Do historical and sealed fresh results replay?|PASS940 Eye repairs724/641; historical52/60 and46/60;366 graph partitions;120 supplied-key round trips;240 independent pair scores; all-window loader/retraction replay.|results/copyval_1314_20261111/VERIFICATION.json|

NEXT: Benchmark lane1’s retractable-window solver on fresh synthetic plants using the frozen COPYVAL groups and costs.
