# Naming window separated from action delay — step 879, lane 3

No readable unknown text appeared or was sought. This synthetic study gives **UNPOWERED** for Part A and **ESCAPES** for Part B. Zero action delay with a three-letter naming window satisfies ESCAPES on both texts; this does not satisfy the joint Eye gap card. Part A stops at its pilot because W_NEEDED power is 0.64, below 0.80. No raw Eye read/hash, Eye fit, key recovery, recovery-gate credit, cipher SIGNAL or automatic weight update is claimed. The planner applies any family-weight changes after review.

Start **2026-11-02T04:31:59Z**; every UTC elapsed second is charged awake under the never-sleeping Mac contract. At most two serial numerical workers, with their controllers waiting for Node children. Part A main is stopped UNPOWERED; its 128-draw pilot is reported below. Grid 512 per cell; confirmation 1024 paired keys per selected cell/text and G33, plus report-only I_ARC own tapes. Own 759-channel nulls 512 per cell required by the labels. Cuts: [].

## Law and independent decoder

All 36 cells pass 128 full-size keys per alphabet, A27/A30, with exact separately decoded round trips and zero adjacent doubles. Full size means nine reset messages totaling 1027 characters. W has no internal bank edge under S or any letter action; all 512 W law keys pass this direct condition. It therefore stays legal for every tested delay/window/form, and the same condition gives legality for arbitrary naming shifts and nonnegative action delays. A failed construction is NOT_BUILT and never a zero; none occurred. [LAW.json](../results/naming_window_20261102/LAW.json).

Delay and naming history are separate. Emit at read[(a+shift) mod A], then apply S while the action FIFO is unset; after that apply the action of a at t-d, or the current a at d=0. SUM uses the most recent w *earlier* letters, adding a+1 and zero for unset slots. WSUM gives the most recent three weights 1,3,9; OLD uses only t-3; TABLE is a per-key seeded lazy table of the ordered triple, with missing slots encoded 0 and letters a+1. TABLE values are splitmix64(seed xor triple-index) mod A and are stable on repeated triples. They are pseudorandom table values, not an assertion of independent mathematical randomness.

The full G33/G11/G22 saved 877 pilot outputs replay exactly on 128 distinct trials, including both texts for G33 and SB3L for G11/G22. Two additional full 1027-character same-key controls match the original 870 key builder and the 877 codec at all three settings. [LEGACY_REPLAY.json](../results/naming_window_20261102/LEGACY_REPLAY.json).

Within each frame, K and W are built once per source/key draw. Their N0/N1 cells have byte-identical S, ordered bank, actions and swap tapes, with identity assertions in the actual main path and a separate saved-packet census. K-N1 uses route G, including its virtual guard. K-N0 fixed names can legitimately fire the historical K guard; W-N0 and W-N1 must have zero guards. The prescribed unexpected fixed-name guard fault is therefore tested on W-N0. Exact law-stage guard rates per cell/alphabet are in [LAW_GUARD_RATES.json](../results/naming_window_20261102/LAW_GUARD_RATES.json).

|Frame|A|K price bits|W price bits|K proposals|W proposals|
|---|---|---|---|---|---|
|0|27|1.42692|43.0228|3586|10452|
|0|30|1.72027|50.6357|3997|12416|
|1|27|1.2898|43.0084|3573|10462|
|1|30|1.58083|51.8633|3984|12761|


The fresh W A30 estimate reaches 51.86 bits in F1, slightly above the rough planner tally of 50–51; no prior assumption or rejected action is changed. Price is the empirical sum over letters log 2(proposed/accepted), with 128 accepted actions per letter/alphabet/cell. These are proposal-prior prices, not recovered bits or exact keyspace entropy. Per-key log-attempt statistics are separately retained and are not substituted for this aggregate price. [ACTION_PRIOR_PRICES.json](../results/naming_window_20261102/ACTION_PRIOR_PRICES.json).

## Controls and pilot

Every prescribed fault reaches FAILED_CONTROL through actual packet validation and the production finalizer: decoder window off by one, delay/window swapped, differing tapes in a naming pair, a bank edge causing doubles, unexpected fixed-W guard, capped exact closure count, selection reading confirmation, wrong-cell null ancestry, and an out-of-band S2 cell graded reaching. Every label branch is exercised on saved row fixtures. All grid/form parent and own-null controls additionally traverse source/key, encode, independent decode, observer, full recount and final label. [CONTROLS.json](../results/naming_window_20261102/CONTROLS.json), [CONTROLS_GRID.json](../results/naming_window_20261102/CONTROLS_GRID.json).

Pilot A128 per cell/text and grid 64 per cell are balanced by language. All anchor two-sided Fisher comparisons to 877 exceed 0.002; the minimum is 0.358632. Reachability is True; the criterion is at least 10% with S2 in 45.0.95 and bin 1<=6 for at least one d<=2,w>=1 cell. [ANCHOR_AGREEMENT.json](../results/naming_window_20261102/ANCHOR_AGREEMENT.json), [POWER.json](../results/naming_window_20261102/POWER.json).

Whole-rule conditional plug-in powers: A:K_SUFFICES=1, A:W_NEEDED=0.64, B:DELAY_NEEDED=1, B:ESCAPES=1. Each uses 2000 language-stratified paired resamples of measured whole event tuples, transferring high G33/W1 and low G00/K0/W0 donors while retaining first-match order, ratios and exact tests. This is power under those measured alternatives, not a guarantee near thresholds. The forecast counting only parts permitted to run was 1790.53s, including the ordered cuts if necessary. Part A fails required W_NEEDED power(0.64), so its main is forbidden by the fixed rule; the K_SUFFICES alternative has power 1.00. Both Part B power checks pass. Rules and labels were fixed before main. [PRE_MAIN.json](../results/naming_window_20261102/PRE_MAIN.json).

## Part A: identical tapes across naming

F0 is actual historical TC109; F1 is +1. B1 uses 877's exact conditional independent-bank sampler for F0, and 740's bank for F1. Every core retains 870 core-8 actions and per-cell K0P support; no action prior is silently replaced. SB3L and FSL sources and complete key draws are paired across all four naming/tape cells in each frame. Book selection is 759's alternating EN/FI and within-language rotation.

|Cell|Text|n|LATE5|CMm5|S2 median|bins1–5 median|E8 median|Omega median/placement|R/J/M|largest/passages|closures raw/merged|CMm|CM5F|LATE4|JOINT51|guards mean|selected guards mean|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|A0K0|SB3L|128|0|0|204.5|24,31,43.5,96,45|0.288707|0.365158/0.476562|407/115/12|10/17|28/7|0|0|13|0|27.9766|0.828125|
|A0K0|FSL|128|0|0|168|14,29,38,83,45|0.263924|0.375534/0.625|370/112/10.5|7/14|19/7|0|0|13|0|26.1094|0.757812|
|A0K1|SB3L|128|15|3|89|5,13,22,42,28|0.219414|0.393707/0.4375|383/114/11|5/16|27/7|7|1|73|0|28.5625|1.00781|
|A0K1|FSL|128|7|2|77|3,8,23,39,28|0.16046|0.383459/0.375|327/109.5/8|4/12|14.5/7|4|0|67|0|29.9453|1.21094|
|A0W0|SB3L|128|0|0|205|24,31,42,96,46.5|0.292409|0.339895/0.28125|407.5/115/12|10/17|29/7|0|0|10|0|0|0|
|A0W0|FSL|128|0|0|173.5|13,29,38.5,84,44|0.260994|0.353394/0.40625|374.5/112/11|7/15|21/7|0|0|13|0|0|0|
|A0W1|SB3L|128|18|4|89|5,13,24,43,28|0.22649|0.36496/0.359375|384/115/11|5/16|26.5/7|7|2|68|0|0|0|
|A0W1|FSL|128|6|0|78|3,8.5,23,39,28|0.165808|0.362143/0.34375|323.5/109/8|4/11.5|14/7|0|0|72|1|0|0|
|A1K0|SB3L|128|0|0|183|24,30,39,82.5,24|0.317914|0.398586/0.59375|410/113/13|10/19|41.5/8|0|0|10|0|26.7422|0.703125|
|A1K0|FSL|128|0|0|158|13,30,38.5,71,23|0.277768|0.40629/0.734375|361/109/10|7/15|28.5/7|0|0|17|0|27.1484|0.867188|
|A1K1|SB3L|128|28|11|82|5,13,24,38,19|0.226226|0.434058/0.75|382/115/12|5/16|24.5/7|18|3|63|0|26.7344|0.757812|
|A1K1|FSL|128|25|3|73|3,8,22,36,19|0.171385|0.42655/0.710938|326/109/9|4/12|16.5/7|6|1|73|0|28.5547|0.820312|
|A1W0|SB3L|128|0|0|184|24,30,39,83.5,23|0.312035|0.389566/0.601562|405/113/13|10/19|35.5/7|0|0|5|0|0|0|
|A1W0|FSL|128|0|0|155|13,30,38,69,25|0.282765|0.4/0.578125|372/110/11|8/15|21.5/7|0|0|13|0|0|0|
|A1W1|SB3L|128|31|5|84|5,13,24,37,19|0.232558|0.418257/0.804688|370/114/11|5/15|26.5/7|12|2|57|1|0|0|
|A1W1|FSL|128|18|2|75|3,8,23,36,19|0.165612|0.4079/0.609375|319/107.5/8|4/12|17.5/7|8|0|60|0|0|0|


The Part A table contains pilot counts(n 128), not a 1024-draw main replication. **Part A label: UNPOWERED.** Exact paired tests and conservative quarter-ratio endpoints: [VERDICT_A.json](../results/naming_window_20261102/VERDICT_A.json). First-match order is FAILED_CONTROL, INCOMPLETE, UNPOWERED, TAPE_ONLY, K_SUFFICES, W_NEEDED, TAPE_MIXED. TAPE_ONLY tests W-N0>=half W-N1 on any frame/text. K_SUFFICES requires K-N1 LATE5 and CMm5>=half W-N1 on any frame/text, paired LATE5 above K-N0 and its own null at p<0.002. W_NEEDED requires K-N1 below a quarter W-N1 at every frame/text, using 0.999/0.001 one-sided CP endpoints per ratio, as 877. Zero references are not repaired.

## Part B: delay/window grid

Each entry is LATE5 count/512 on SB3L. Rows are action delay; columns are earlier-letter naming-window length. No law was fitted to either slice.

|d \ w|0|1|2|3|5|
|---|---|---|---|---|---|
|0|0|2|36|154|63|
|1|0|5|37|145|51|
|2|0|1|40|142|65|
|3|0|0|22|151|54|
|4|0|0|26|112|68|


The d=3 row and w=3 column are report-only window/delay curves. Selection uses grid only: greatest LATE5, then CMm5, then smaller w among w>=1 for each d 0,1,2. Selected: G0W3, G1W3, G2W3. Confirmation source trials are fresh. [SELECTION.json](../results/naming_window_20261102/SELECTION.json).

|Cell|Text|n|LATE5|CMm5|S2 median|JOINT51|gap2 mean|gap4 mean|LATE5 own-null paired p|JOINT51 vs G33 paired p|
|---|---|---|---|---|---|---|---|---|---|---|
|G0W3|SB3L|1024|308|44|82|2|18.8789|13.4658|2.8026e-45|0.6875|
|G0W3|FSL|1024|167|14|73|1|18.999|13.3955|1.00974e-28|0.75|
|G0W3|IARC|1024|301|67|74|3|18.6338|13.5186|-|-|
|G1W3|SB3L|1024|304|41|82|1|18.9072|13.4785|5.60519e-45|0.875|
|G1W3|FSL|1024|166|9|73|1|18.9385|13.3896|2.47443e-23|0.75|
|G1W3|IARC|1024|287|46|74|2|18.8301|13.5107|-|-|
|G2W3|SB3L|1024|289|41|84|2|18.7236|13.5342|2.29589e-41|0.6875|
|G2W3|FSL|1024|162|11|73|2|18.9102|13.5752|1.45403e-25|0.5|
|G2W3|IARC|1024|281|49|75|5|18.7656|13.4609|-|-|
|G3W3|SB3L|1024|254|44|84|2|18.8906|13.2803|-|-|
|G3W3|FSL|1024|151|8|74|1|18.9268|13.374|-|-|
|G3W3|IARC|1024|283|47|75|1|18.5137|13.4932|-|-|


**Part B label: ESCAPES.** All label tests use confirmation SB3L/FSL only; IARC uses its own tapes and is report-only. ESCAPES requires LATE5 and CMm5 each>=half G33 on either text and LATE5 above own null at paired exact p<0.002. ESCAPES_JOINT additionally requires JOINT51>=four times G33 with paired exact p<0.002. DELAY_NEEDED requires all three selected cells below a quarter G33 on both texts with the same conservative CP rule. [VERDICT_B.json](../results/naming_window_20261102/VERDICT_B.json).

Report-only forms at d 3,w 3:

|Form|n|LATE5|CMm5|S2 median|JOINT51|gap2 mean|gap4 mean|
|---|---|---|---|---|---|---|---|
|WSUM|512|105|14|89.5|1|18.6836|13.7285|
|TABLE|512|134|27|85|1|19.0293|13.6445|
|OLD|512|0|0|104|0|18.8711|13.7051|


Confirmation corners satisfying the ESCAPES criteria: G0W3_SB3L, G0W3_FSL, G1W3_SB3L, G1W3_FSL, G2W3_SB3L, G2W3_FSL. This list makes the zero-delay question explicit; the overall part label can also be supplied by delay 1 or 2.

### Part A gap and first-failure diagnostics

|Cell/text|gap2<=5|gap4>=26|gap box|JOINT51|only S2-high miss|first LATE5 failure counts|2gap2+gap3 EN|2gap2+gap3 FI|outside869 FIFO>=3|
|---|---|---|---|---|---|---|---|---|---|
|A0K0_FSL|7|14|4|0|1|{"S2_high":128}|52.1406|48.5938|False|
|A0K0_SB3L|8|14|4|0|0|{"S2_high":128}|50.1094|48.25|False|
|A0K1_FSL|1|5|1|0|0|{"PASS":7,"S2_high":19,"S2_low":1,"bin1_high":21,"bin2_low":40,"bin3_high":14,"bin4_low":4,"bin5_high":22}|43.3594|49.2188|False|
|A0K1_SB3L|2|5|2|0|3|{"PASS":15,"S2_high":39,"bin1_high":24,"bin2_low":5,"bin3_high":20,"bin4_low":1,"bin5_high":24}|48.3438|49.3438|False|
|A0W0_FSL|2|15|2|0|0|{"S2_high":128}|54.0781|51.8594|False|
|A0W0_SB3L|4|19|2|0|0|{"S2_high":128}|53.3125|50.75|False|
|A0W1_FSL|1|8|3|1|0|{"PASS":6,"S2_high":17,"bin1_high":20,"bin2_low":41,"bin3_high":19,"bin4_low":2,"bin5_high":23}|47.2188|47.7812|False|
|A0W1_SB3L|1|12|0|0|1|{"PASS":18,"S2_high":37,"bin1_high":27,"bin2_low":5,"bin3_high":22,"bin4_low":2,"bin5_high":17}|48.2344|49.8438|False|
|A1K0_FSL|8|6|4|0|0|{"S2_high":126,"bin1_high":2}|50.8906|45.3594|False|
|A1K0_SB3L|7|13|1|0|0|{"S2_high":127,"bin1_high":1}|53.5469|45.6094|False|
|A1K1_FSL|0|4|0|0|1|{"PASS":25,"S2_high":10,"S2_low":1,"bin1_high":20,"bin2_low":46,"bin3_high":18,"bin4_low":3,"bin5_high":5}|43.5469|46.3125|False|
|A1K1_SB3L|1|5|1|0|1|{"PASS":28,"S2_high":31,"bin1_high":24,"bin2_low":6,"bin3_high":31,"bin4_low":2,"bin5_high":6}|41.9531|46.0625|False|
|A1W0_FSL|7|7|7|0|1|{"S2_high":127,"bin1_high":1}|50.0781|46.8281|False|
|A1W0_SB3L|7|12|1|0|0|{"S2_high":128}|52.7969|45.4531|False|
|A1W1_FSL|2|3|1|0|0|{"PASS":18,"S2_high":10,"S2_low":1,"bin1_high":18,"bin2_low":45,"bin3_high":26,"bin4_low":6,"bin5_high":4}|44.1562|44.5|False|
|A1W1_SB3L|1|2|3|1|2|{"PASS":31,"S2_high":26,"bin1_high":29,"bin2_low":1,"bin3_high":31,"bin4_low":8,"bin5_high":2}|43.6094|46.5938|False|


### Grid/forms gap and first-failure diagnostics

|Cell/text|gap2<=5|gap4>=26|gap box|JOINT51|only S2-high miss|first LATE5 failure counts|2gap2+gap3 EN|2gap2+gap3 FI|outside869 FIFO>=3|
|---|---|---|---|---|---|---|---|---|---|
|G0W0_SB3L|50|29|12|0|0|{"S2_high":511,"bin1_high":1}|47.3477|48.2656|True|
|G0W1_SB3L|7|23|5|0|5|{"PASS":2,"S2_high":484,"bin1_high":24,"bin3_high":2}|44.332|45.0703|True|
|G0W2_SB3L|8|19|7|0|21|{"PASS":36,"S2_high":364,"bin1_high":63,"bin3_high":40,"bin4_low":5,"bin5_high":4}|46.9805|43.0742|True|
|G0W3_SB3L|4|19|4|2|11|{"PASS":154,"S2_high":98,"bin1_high":83,"bin2_low":32,"bin3_high":104,"bin4_low":20,"bin5_high":21}|46.1211|46.9062|True|
|G0W5_SB3L|6|13|3|0|0|{"PASS":63,"S2_high":3,"S2_low":63,"bin1_high":88,"bin2_low":211,"bin3_high":19,"bin4_low":55,"bin5_high":10}|45.8438|45.8906|True|
|G1W0_SB3L|34|29|11|0|0|{"S2_high":511,"bin1_high":1}|47.7344|47.0898|True|
|G1W1_SB3L|10|26|10|0|5|{"PASS":5,"S2_high":479,"bin1_high":25,"bin3_high":3}|43.7891|44.9492|True|
|G1W2_SB3L|10|33|9|1|18|{"PASS":37,"S2_high":369,"bin1_high":58,"bin2_low":2,"bin3_high":39,"bin4_low":1,"bin5_high":6}|47.3359|44.0586|True|
|G1W3_SB3L|7|26|5|2|7|{"PASS":145,"S2_high":108,"S2_low":2,"bin1_high":87,"bin2_low":24,"bin3_high":99,"bin4_low":18,"bin5_high":29}|46.1367|47.4688|True|
|G1W5_SB3L|4|20|2|0|0|{"PASS":51,"S2_high":3,"S2_low":63,"bin1_high":93,"bin2_low":206,"bin3_high":15,"bin4_low":67,"bin5_high":14}|45.7383|46.6641|True|
|G2W0_SB3L|37|33|11|0|0|{"S2_high":512}|48.3594|48.4102|True|
|G2W1_SB3L|6|26|5|0|1|{"PASS":1,"S2_high":492,"bin1_high":19}|45.9062|46.0859|True|
|G2W2_SB3L|11|26|3|0|22|{"PASS":40,"S2_high":373,"bin1_high":55,"bin3_high":37,"bin4_low":2,"bin5_high":5}|46.5938|43.4531|True|
|G2W3_SB3L|10|19|9|4|8|{"PASS":142,"S2_high":103,"S2_low":1,"bin1_high":98,"bin2_low":24,"bin3_high":107,"bin4_low":15,"bin5_high":22}|45.0312|47.1992|True|
|G2W5_SB3L|2|33|6|1|0|{"PASS":65,"S2_high":7,"S2_low":65,"bin1_high":97,"bin2_low":193,"bin3_high":17,"bin4_low":61,"bin5_high":7}|45.4609|46.3477|True|
|G3W0_SB3L|32|22|15|0|0|{"S2_high":511,"bin1_high":1}|48.3164|47.3867|False|
|G3W1_SB3L|6|32|8|0|0|{"S2_high":501,"bin1_high":11}|44.4766|46.0547|False|
|G3W2_SB3L|8|29|6|0|15|{"PASS":22,"S2_high":391,"bin1_high":72,"bin3_high":24,"bin4_low":1,"bin5_high":2}|46.4609|43.3828|False|
|G3W3_SB3L|9|27|3|1|9|{"PASS":151,"S2_high":111,"bin1_high":94,"bin2_low":28,"bin3_high":97,"bin4_low":17,"bin5_high":14}|45.793|46.5625|False|
|G3W5_SB3L|8|23|3|0|0|{"PASS":54,"S2_high":8,"S2_low":58,"bin1_high":100,"bin2_low":198,"bin3_high":17,"bin4_low":64,"bin5_high":13}|45.8398|46.9336|False|
|G4W0_SB3L|19|24|7|0|0|{"S2_high":512}|48.9102|48.918|False|
|G4W1_SB3L|7|22|3|0|0|{"S2_high":506,"bin1_high":6}|44.7773|45.8516|False|
|G4W2_SB3L|7|23|6|0|8|{"PASS":26,"S2_high":412,"bin1_high":64,"bin3_high":8,"bin5_high":2}|46.3906|43.5352|False|
|G4W3_SB3L|3|21|3|1|12|{"PASS":112,"S2_high":127,"bin1_high":110,"bin2_low":20,"bin3_high":104,"bin4_low":13,"bin5_high":26}|46.1602|47.1602|False|
|G4W5_SB3L|9|24|2|1|0|{"PASS":68,"S2_high":8,"S2_low":54,"bin1_high":101,"bin2_low":184,"bin3_high":23,"bin4_low":61,"bin5_high":13}|45.7344|47.1953|False|
|OLD_SB3L|8|21|3|0|0|{"S2_high":347,"bin1_high":165}|47.1328|46.8242|False|
|TABLE_SB3L|5|28|1|1|4|{"PASS":134,"S2_high":133,"bin1_high":85,"bin2_low":22,"bin3_high":104,"bin4_low":17,"bin5_high":17}|46.4609|46.3945|False|
|WSUM_SB3L|4|22|7|1|9|{"PASS":105,"S2_high":185,"S2_low":1,"bin1_high":109,"bin2_low":12,"bin3_high":80,"bin4_low":9,"bin5_high":11}|45.2148|46.6367|False|


### Confirmation gap and first-failure diagnostics

|Cell/text|gap2<=5|gap4>=26|gap box|JOINT51|only S2-high miss|first LATE5 failure counts|2gap2+gap3 EN|2gap2+gap3 FI|outside869 FIFO>=3|
|---|---|---|---|---|---|---|---|---|---|
|G0W3_FSL|13|31|8|1|5|{"PASS":167,"S2_high":89,"S2_low":19,"bin1_high":145,"bin2_low":378,"bin3_high":166,"bin4_low":38,"bin5_high":22}|44.4395|49.8672|True|
|G0W3_IARC|14|48|12|3|5|{"PASS":301,"S2_high":100,"S2_low":4,"bin1_high":234,"bin2_low":68,"bin3_high":181,"bin4_low":118,"bin5_high":18}|44.5996|47.4062|True|
|G0W3_SB3L|12|47|10|2|14|{"PASS":308,"S2_high":209,"S2_low":3,"bin1_high":164,"bin2_low":46,"bin3_high":211,"bin4_low":41,"bin5_high":42}|45.3711|47.9023|True|
|G1W3_FSL|13|40|8|1|3|{"PASS":166,"S2_high":100,"S2_low":14,"bin1_high":145,"bin2_low":371,"bin3_high":171,"bin4_low":42,"bin5_high":15}|44.7598|48.8633|True|
|G1W3_IARC|8|48|6|2|6|{"PASS":287,"S2_high":107,"S2_low":10,"bin1_high":250,"bin2_low":72,"bin3_high":176,"bin4_low":104,"bin5_high":18}|45.123|47.959|True|
|G1W3_SB3L|13|42|8|1|12|{"PASS":304,"S2_high":224,"bin1_high":171,"bin2_low":49,"bin3_high":192,"bin4_low":43,"bin5_high":41}|44.8535|48.4141|True|
|G2W3_FSL|5|40|15|2|4|{"PASS":162,"S2_high":107,"S2_low":12,"bin1_high":148,"bin2_low":365,"bin3_high":166,"bin4_low":47,"bin5_high":17}|44.5137|49.1836|True|
|G2W3_IARC|12|40|11|5|12|{"PASS":281,"S2_high":117,"S2_low":3,"bin1_high":265,"bin2_low":57,"bin3_high":179,"bin4_low":100,"bin5_high":22}|44.4805|48.5742|True|
|G2W3_SB3L|14|44|11|2|14|{"PASS":289,"S2_high":241,"S2_low":1,"bin1_high":193,"bin2_low":44,"bin3_high":180,"bin4_low":30,"bin5_high":46}|45.4082|47.3828|True|
|G3W3_FSL|14|35|11|1|2|{"PASS":151,"S2_high":113,"S2_low":8,"bin1_high":157,"bin2_low":353,"bin3_high":177,"bin4_low":42,"bin5_high":23}|44.8789|48.8711|False|
|G3W3_IARC|18|49|8|1|7|{"PASS":283,"S2_high":108,"S2_low":1,"bin1_high":244,"bin2_low":69,"bin3_high":183,"bin4_low":114,"bin5_high":22}|43.9434|47.6895|False|
|G3W3_SB3L|12|34|6|2|13|{"PASS":254,"S2_high":242,"S2_low":1,"bin1_high":179,"bin2_low":39,"bin3_high":207,"bin4_low":35,"bin5_high":67}|45.3574|48.082|False|


The gap box is gap 2 in 2.0.8, gap 3 in 3.0.15 and gap 4 in 18.0.34. JOINT51 additionally requires LATE5/S2 band. The comparison values for 2 × gap2 + gap3 are 34.29(A27) and 41.11(A30); all d<3 cells are flagged outside 869's bound. Gap statistics alone move no family weights. First-failure counts preserve the frozen clause order S2-low, S2-high, bin 1-high, bin 2-low, bin 3-high, bin 4-low, bin 5-high. The first bin is not the sole separator: across all fixed-name pilot cells only 4/1024 packets have S2 in band and only 3/1024 fail solely on the first bin. Rotating naming cures both the first-bin excess and S2 excess; the paired counts and other failures remain explicit in [FIRST_BIN_DIAGNOSTIC.json](../results/naming_window_20261102/FIRST_BIN_DIAGNOSTIC.json).

## Complete tables, recount and limits

All scalar distributions, raw bins, gaps 2–12, exact closures, event shares with exact 95% intervals, inclusive <=Eye and >=Eye single-packet shares, language splits, component histograms, Omega placement, first failing LATE5 clauses and own-null diagnostics are in the generated full tables authenticated by [PILOTA_TABLES.json](../results/naming_window_20261102/PILOTA_TABLES.json), [GRID_TABLES.json](../results/naming_window_20261102/GRID_TABLES.json), [CONFIRMATION_TABLES.json](../results/naming_window_20261102/CONFIRMATION_TABLES.json). Compact summaries are [PILOTA_COMPACT.json](../results/naming_window_20261102/PILOTA_COMPACT.json), [GRID_COMPACT.json](../results/naming_window_20261102/GRID_COMPACT.json), [CONFIRMATION_COMPACT.json](../results/naming_window_20261102/CONFIRMATION_COMPACT.json). Inclusive passage and size 5 tails and all event shares are additionally authenticated by [SINGLE_PACKET_SHARES.json](../results/naming_window_20261102/SINGLE_PACKET_SHARES.json), using only the same committed metadata as 877. Synthetic CMm5 is reported; Eye map-algebra is not recomputed from metadata.

Sixteen balanced blocks per cell (eight per language, spaced through the cohort) and every fresh CMm5 corner are separately recounted using previous-occurrence windows, BFS components, oriented cycles and literal gap counts. Every packet already passed independent inverse-location decoding. An all-nine-body cycle audit checks all 35,616 pilot/grid/confirmation packets and finds zero differences from the inherited eight-edge counter, with an explicit nine-cycle fixture proving the definitions are distinguished ([ALL_NINE_CYCLE_AUDIT.json](../results/naming_window_20261102/ALL_NINE_CYCLE_AUDIT.json)). Thus every saved raw/merged closure count also equals the unrestricted simple-body-cycle count on these packets. Saved rows rebuild the verdict tables exactly once, and a separately written count-to-label implementation agrees ([DECISION_REBUILD.json](../results/naming_window_20261102/DECISION_REBUILD.json)). This is one author with separate implementations and shared pinned definitions; no blind-author claim. [VALIDATION_PILOTA.json](../results/naming_window_20261102/VALIDATION_PILOTA.json), [VALIDATION_PILOTB.json](../results/naming_window_20261102/VALIDATION_PILOTB.json), [VALIDATION_GRID.json](../results/naming_window_20261102/VALIDATION_GRID.json), [VALIDATION_CONFIRMATION.json](../results/naming_window_20261102/VALIDATION_CONFIRMATION.json).

**Post hoc/exposed choices:** half and quarter thresholds, window/delay menus and labels were written with 877 cells and Eye targets exposed. In 877,101 missed half 111 by a small margin; this study does not re-test that threshold. Everything here rests on texts carrying Eye-derived sites, which 878 examines concurrently. These conditional generator labels cannot identify an Eye cipher or plaintext.

The first-bin diagnostic is in [FIRST_BIN_DIAGNOSTIC.json](../results/naming_window_20261102/FIRST_BIN_DIAGNOSTIC.json); timing, including the 45-minute combined-main check, is in [TIMING.json](../results/naming_window_20261102/TIMING.json). Bookkeeping/value-preserving repairs are logged in [REPAIRS.json](../results/naming_window_20261102/REPAIRS.json). No wrong-valued scientific draw was reused. Historical 877 and other shared scripts, ledgers and receipts remain unchanged. Public corpus/generated dependencies in other clones were read-only. All task/temp/cache/bulk writes stay repository-local; no private fixture, historical Eye answer, game, saves, login, install, contact, external research post, unrelated-process intervention, machine/power-setting change or event-log audit occurred. The requested Git push publishes only task-owned code and compact receipts.

Unbuilt follow-ups; none started:

1. Replicate identical-tape naming and any zero-delay escape on sources built without Eye-derived sites.
2. Replicate selected cells on untouched public books and opening roots with the same frozen rules.
3. Predict the joint gap/return card from action tapes and naming-window overlap before generating text.
4. Compare a minimal letter-dependent naming law with SUM on the same accepted tapes, using a fresh predeclared menu.
5. Design a fresh Part A sample allocation that powers both its positive and negative labels before drawing another main cohort.

NEXT: Replicate identical-tape naming and any zero-delay escape on sources built without Eye-derived sites.
