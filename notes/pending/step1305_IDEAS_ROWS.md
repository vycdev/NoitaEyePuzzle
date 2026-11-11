The exact solver finished none of the six practice puzzles from verified partial card names, and two controls also failed with every name supplied, so its search power remains the main limitation. No new readable text appeared, the clock consensus rule made 164 wrong guesses, and the tracked result at 83 cards did not advance.

|Step|Tier|Hypothesis / expected observation|Test|Result|Evidence|
|---|---|---|---|---|---|
|1305a|Tier1|Correct partial names may unlock a whole puzzle key|Six dev plants; oracle, blind, two random-count controls,3wrong pins,A|UNCLEAR: oracle0/6; caps remain UNKNOWN|notes/TCPARTIAL_20261111.md;results/tcpartial_1305_20261111/STAGE1.json|
|1305b|Tier1|Maximum consistent clocks may identify untouched names|Frozen all-different optimum, forced edges with support≥2|NOTHING:93correct/164wrong pins; blind completion0/6|results/tcpartial_1305_20261111/STAGE0.json|
|1305c|Tier1|One-crossing equations may add correct names|Exact global L1249 CP and excluded-value proofs; same completion cap|UNCLEAR: oracle0/6, sound blind0/6; no fresh condition|results/tcpartial_1305_20261111/STAGE2.json;results/tcpartial_1305_20261111/STAGE2_RERUN.json|
|1305d|Tier1|Full names should isolate move-completion power|First dev plant per size; same 360 s cold exact solver, no moves supplied|UNCLEAR:0/2; partial-name sufficiency remains UNKNOWN|results/tcpartial_1305_20261111/FULL_NAMES.json;results/tcpartial_1305_20261111/FULL_NAME_FREEZE.json|
