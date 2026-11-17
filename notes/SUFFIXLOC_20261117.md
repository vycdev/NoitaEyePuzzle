# SUFFIXLOC — step 1357, November 17, 2026

**No: suffix-language localization does not pass the selection test. All three frozen selectors contain every wrong move and name in 0/8 development states, versus v2’s 2/8.** LNS and fresh validation stopped under the explicit rule. No new readable text appeared; only the Stage 0 replay of a saved 1350 certificate produced readable synthetic English. The Eye input was untouched.

Stage 0 **PASS**: 1298 `a90c4657…4540fba` and refill `11babad3…697a` match byte for byte. A saved 1356 development state reproduces its key, projected text and score under zero-search 1298. The saved 1026/1027 certificate reproduces key/text/LM and all-nine independent physical re-encryption. The 7-card/3-letter known-key round trip checks 13 characters. All four 1356 fresh plants and their null retain their seals; fresh answer bytes were hashed for integrity but never parsed.

Family: L1249, 29 cards, 27 letters including space, supplied readers floor(29x/27), reset per message; emit, cyclic advance, then identity/3-cycle/two disjoint swaps. All nine supplied prefixes total **449/1027**. Names and moves remain unknown. Freeze commit `e768f201f`; every first and second block was sealed in `77df244cc` before development-answer grading. No fresh answers or other run families entered selection.

Selectors all choose **16 rows/13 names**. **S-LOC** uses the solver’s projected suffix, locating the first two consecutive 8-character windows with mean surprisal >4.5 nats; scores count emissions in the preceding 12 positions through onset, distance-weighted and normalized by square-root total usage. **S-CF** exhausts legal different single-row replacements and all name-pair swaps, ranking each entry by its best change in `20 × prefix matches + re-decoded suffix LM`. **S-HYB** prioritizes prefix-absent rows q/v/x/z over S-LOC, with the 1350 name closure trimmed by onset score. Lower IDs break ties. Invalid-reader language continuations are proposals only.

|Selector / control|Wrong-row recall|Wrong-name recall|Combined recall|Complete first blocks|Two-block ceiling|
|---|---:|---:|---:|---:|---:|
|S-LOC|41.63%|55.89%|48.76%|0/8|8/8|
|S-CF|86.79%|63.17%|74.98%|0/8|7/8|
|S-HYB|69.12%|55.89%|62.50%|0/8|8/8|
|v2|79.95%|93.75%|86.85%|2/8|—|
|1356|81.17%|63.09%|72.13%|0/8|—|
|random|61.44%|44.77%|53.10%|8/8192 draws|—|

v2 retains its historical **12-row, 27–29-name** allowance; it is not size-matched. The 1356 control and 1,024 random blocks per state use 16/13. The GO rule required ≥3 complete blocks, including an en0/prior-fresh EN case, plus combined recall above v2. Every selector fails. Two-block counts assume perfect repairs inside each block under the frozen nonadaptive next-rank schedule: the union includes all 26 nonfixed rows and 26/29 names. These permissive coverage ceilings do not demonstrate refill success or bound adaptive re-ranking.

Fractions below give selected wrong rows / selected wrong names; denominators are the state’s total errors. Misses are for the strongest selector, S-CF; all other misses and support values are in STAGE1.json.

|State: wrong rows/names|S-LOC selected|S-CF selected|S-HYB selected|S-CF hidden moves; name origins|
|---|---|---|---|---|
|en0_s0: 13/13|8/13; 8/13|10/13; 9/13|11/13; 8/13|h,t,SPACE; 0,4,18,27|
|en0_s1: 12/12|6/12; 7/12|9/12; 8/12|9/12; 7/12|h,s,SPACE; 4,17,22,28|
|en0_s2: 16/9|8/16; 5/9|13/16; 7/9|9/16; 5/9|h,i,SPACE; 19,20|
|en1_s0: 5/4|2/5; 3/4|5/5; 3/4|3/5; 3/4|none; 3|
|en1_s1: 8/4|2/8; 2/4|7/8; 1/4|5/8; 2/4|w; 3,5,12|
|en1_s2: 5/4|1/5; 3/4|5/5; 2/4|4/5; 3/4|none; 5,12|
|fresh0_en: 19/15|11/19; 7/15|14/19; 10/15|12/19; 7/15|c,g,l,s,w; 1,6,9,16,20|
|fresh1_en: 7/4|2/7; 1/4|7/7; 3/4|5/7; 1/4|none; 17|

**Where prefix support failed:** the en1 w move has 13 prefix uses and supports 388–424 current matched constraints; its best different prefix row loses 34–35 matches. Adding suffix LM still makes its best single change lose 938–1559 joint-score units. S-CF includes w in two en1 states but still misses wrong names; en1_s1 retains w plus three wrong names. Wrong name origins 3/5/6/12 retain 17/15/11/15 direct prefix matches, and their best swaps all lose joint score. Errors still protect one another. S-LOC finds 64 onsets across 72 message-state pairs, but 45 are exactly at the known-prefix boundary and 51 within three characters; these windows mostly identify the supplied/unknown transition. The absent-letter safeguard raises row recall but displaces other errors. Prior fresh0’s 19 wrong rows/15 wrong names cannot fit a single 16/13 block at all.

Correctness: seven-card exhaustive independent scoring matches both legal-row maxima (130 alternative rows each) and all 21 name swaps. Full-size evaluation exhausts **697,840 different legal rows + 3,248 name swaps**, 10.81–11.40 seconds/state, without caps. Independent Python replay checks all 208 selected row maxima and all 3,248 pair scores, plus every sealed block. Every native child is timed, launched above 6 GiB free and reaped; at most two single-thread native workers.

|Date|Step|Solver|Family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|---|
|2026-11-17|1357|Suffix localization / single-change counterfactuals + planned exact refill|L1249 p29,A27, supplied readers; names/moves unknown|449/1027; no new qualifying recovery row|180s selector cap/state; all eight complete; 0/8 complete blocks per selector; 900s/arm LNS unlaunched|

Start **2026-11-17T05:36:02Z**; documentation checkpoint **663.9/14400 measured awake seconds**. Stage 2 certifications **0/0 attempts**, control **0/0**, and no new null run; Stage 3 fresh gate **not run**, all answers remain sealed. There is no fresh handoff authorization after Stage 1 STOP. Bulk/cache/temp stays under generated/sl1357/; historical pins and the 98% plus proven-equivalence owner gate are unchanged. Compact freeze, seals, recall/support, audit, child and regeneration receipts: results/suffixloc_1357_20261117/.

NEXT: Test coupled legal move-and-name counterfactuals with suffix language on the eight development states, starting with the strongly supported w move.
