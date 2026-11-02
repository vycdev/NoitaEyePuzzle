# Language as a hard beam filter — step883, November2,2026

The executor’s row-derived candidate label is **BLIND**, for planner review. No readable text appeared on anything other than the planted messages; no unknown plaintext was recovered. The no-search drift pilot failed its predeclared continuation gate, so BM, PIL, calibration, the main unlock curve, wrong-language runs and the fresh/null rung did not start. Their UNLOCK values are **not measured** for both GIBBS and PLAIN, not zero. This result does not measure whether a beam can move the four-unknown-action wall.

Start **2026-11-02T05:57:03+00:00**, deadline **2026-11-02T09:57:03Z**. The pilot checkpoint is **2026-11-02T06:05:25.076337+00:00**, charging **502.076s** from task start, within its40-minute cap. UTC elapsed is conservatively charged as awake on the never-sleeping Mac. All32 true-path child traces were serial, deterministic on replay, and peaked at **1,751,416,832 bytes (1670.28MiB)** resident memory. One controller plus one single-thread child at most; no helper remains running after closeout.

## What was measured

Eight fresh synthetic plants: two English and two Finnish of each source kind. GIBBS reuses880’s equality-conditioned generator. PLAIN uses consecutive literal public-book text, split into the nine body lengths, with no generated equality structure. Finnish ä/å→a and ö→o, alphabet a–z plus space, A27. Each plant’s source book is excluded from its order-three scoring model. These are procedurally separate generator/scorer roles, not an experimenter-blind pilot. Seeds, books, model provenance and hashes are in `PILOT_INPUTS.json`; all source/input files stayed read-only.

At k = 8/12/16/27 the unmodified PI propagation methods are instrumented to follow truth and emit actual decision queries, domains, prefix lengths and decode-event order. Branch bits are log2 of the local PI domain size, summed on that true path. They are not independent entropy or a joint key-space estimate. Per cell,200 nontrue (query,value) choices are sampled with replacement. The chosen action’s affected side is completed uniformly among full legal matchings consistent with the traced commitments and reciprocal domains; all other actions remain true. One wrong local decision can require several entries of its action to differ. This is an optimistic single-fault continuation probe, not an all-unknown solver or a forecast of beam survival. A local choice with no full matching is immediate legality death, without replacement.

The separately written full-deck decoder advances each complete counterfactual machine. Lag counts subsequent decoded characters, in round-robin body order from the traced prefixes, until the first illegal read or a floor failure. Language log probabilities reset their three-letter context at each body; first-three scores are uniform. Rolling windows run over the scored decode-event stream and may cross a body boundary without crossing language context. Each tested plant uses the lower 1% empirical window-score quantile from the other three same-language plants at the same k, each scored with its own excluded-book model. This is leave-one-plant-out calibration. The observed training tail is about 0.96–0.97%, not a population false-rejection guarantee. A true path must pass every window. The 1% criterion is per window, and does not imply 99% whole-message survival.

## Stage1 gate and lag

At k = 8 all eight plants meet both wrong-branch lag conditions for every window. The gate fails because the true text fails the floor too often: **1/8**, **3/8**, and **4/8** plants pass all conditions for windows 32/64/128; a common window needed **6/8**. No window was selected. Censored endings count as surviving; they never count toward dying within 200 characters.

|Plant|Source/language|Unknown letters occurring at k8|Window32: median lag / die≤200 / true pass|Window64|Window128|
|---|---|---:|---|---|---|
|pilot0|GIBBS/en|8|4 / 100.0% / no|5 / 100.0% / yes|8.5 / 100.0% / no|
|pilot1|GIBBS/fi|6|5 / 99.0% / no|5.5 / 100.0% / yes|10 / 98.5% / yes|
|pilot2|GIBBS/en|7|7 / 97.5% / no|7 / 97.5% / no|8 / 100.0% / no|
|pilot3|GIBBS/fi|4|1 / 100.0% / no|1 / 100.0% / no|2 / 100.0% / no|
|pilot4|PLAIN/en|7|13 / 100.0% / no|11 / 100.0% / no|18.5 / 100.0% / yes|
|pilot5|PLAIN/fi|7|11 / 100.0% / yes|11 / 100.0% / yes|13.5 / 100.0% / yes|
|pilot6|PLAIN/en|8|9 / 98.0% / no|14.5 / 97.0% / no|18 / 96.5% / yes|
|pilot7|PLAIN/fi|7|14 / 100.0% / no|7 / 100.0% / no|27 / 100.0% / no|

For every plant/k/window, `PILOT.json` records the exact floor, true-path minimum, number of true windows below it, censored count and separate language/legality deaths. Wrong-branch survival alone did not open the gate. Stage 2 build, stage 3 full-path beam fault controls, stage 4 calibration, stage 5 main/wrong-language and stage 6 rung/nulls are **NOT STARTED due to the explicit Stage1 gate**, not incomplete and not null rejections.

## Drift curves and occurring unknowns

**No tested k has a whole-prefix curve that stays positive**:0/8plants at each of8,12,16,27. The net curve is observed cumulative language margin minus cumulative PI branch bits. Values can change sign locally. The table below gives median net bits among plants with observable wrong replays at that position; parenthesized counts are supported plants out of four. No margin is imputed after legality death. Late samples are survival-conditioned, may be sparse, and start at different decisions. Thus these are descriptive supported curves, not a positive/negative entropy proof or an early-error search cost estimate. Full 1,028-position curves and live sample counts are in ignored `generated/curves/`; compact knots are committed in `DRIFT_KNOTS.csv`.

|k|Source|True-path branch-bit range|Net at64|Net at128|Net at256|Net at512|Net at768|Net at1027|
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|8|GIBBS|16.0–113.8|23.4 (2)|50.5 (3)|-14.9 (4)|—|103.2 (2)|-43.3 (2)|
|8|PLAIN|99.6–148.2|-2.0 (1)|-11.7 (4)|-56.2 (2)|—|—|-60.8 (1)|
|12|GIBBS|73.9–196.9|22.9 (3)|102.4 (4)|-69.3 (3)|—|21.9 (2)|-93.8 (2)|
|12|PLAIN|181.7–278.2|10.3 (2)|-80.8 (4)|-59.4 (4)|-79.3 (2)|—|-112.1 (1)|
|16|GIBBS|185.1–376.0|78.0 (2)|8.3 (4)|-117.1 (4)|-108.9 (2)|-196.3 (1)|-175.2 (2)|
|16|PLAIN|293.5–409.3|-19.2 (4)|-147.3 (4)|-231.0 (4)|-159.6 (1)|—|-312.1 (2)|
|27|GIBBS|522.9–712.1|26.8 (4)|-50.5 (4)|-461.3 (4)|-598.6 (1)|-598.1 (2)|-572.8 (2)|
|27|PLAIN|601.8–816.6|-80.4 (4)|-310.5 (4)|-520.9 (4)|-609.9 (2)|-745.9 (1)|-673.5 (2)|

|Plant/source/language|k|Unknown letters occurring|Decisions|Branch bits|Minimum supported net bits|Last supported position / net bits|
|---|---:|---:|---:|---:|---:|---:|
|pilot0/GIBBS/en|8|8|60|113.815|-105.538|851 / 126.638|
|pilot0/GIBBS/en|12|11|96|186.958|-160.002|971 / -41.071|
|pilot0/GIBBS/en|16|15|173|375.989|-360.895|937 / -286.122|
|pilot0/GIBBS/en|27|26|304|712.116|-692.437|992 / -550.594|
|pilot1/GIBBS/fi|8|6|42|79.674|-56.347|1027 / -21.377|
|pilot1/GIBBS/fi|12|8|66|126.126|-103.558|1027 / -18.131|
|pilot1/GIBBS/fi|16|11|111|251.361|-232.378|1027 / -92.435|
|pilot1/GIBBS/fi|27|19|219|522.901|-501.917|1027 / -467.132|
|pilot2/GIBBS/en|8|7|69|111.531|-89.846|1027 / -65.266|
|pilot2/GIBBS/en|12|11|114|196.936|-175.500|1027 / -169.473|
|pilot2/GIBBS/en|16|14|148|287.780|-265.357|1027 / -257.882|
|pilot2/GIBBS/en|27|25|307|706.393|-702.373|1027 / -678.524|
|pilot3/GIBBS/fi|8|4|15|16.000|-11.598|769 / 197.025|
|pilot3/GIBBS/fi|12|6|38|73.896|-69.494|769 / 139.129|
|pilot3/GIBBS/fi|16|9|88|185.107|-163.445|494 / -65.991|
|pilot3/GIBBS/fi|27|19|236|610.809|-566.670|499 / -386.622|
|pilot4/PLAIN/en|8|7|77|136.284|-81.480|406 / 23.801|
|pilot4/PLAIN/en|12|11|121|271.853|-270.268|366 / -191.612|
|pilot4/PLAIN/en|16|15|178|409.309|-380.289|1027 / -362.437|
|pilot4/PLAIN/en|27|25|332|816.598|-782.761|1027 / -768.854|
|pilot5/PLAIN/fi|8|7|66|148.232|-85.373|217 / 23.756|
|pilot5/PLAIN/fi|12|10|118|278.163|-274.578|383 / -223.505|
|pilot5/PLAIN/fi|16|13|148|367.505|-367.505|434 / -332.422|
|pilot5/PLAIN/fi|27|19|248|601.801|-594.319|985 / -426.511|
|pilot6/PLAIN/en|8|8|54|99.608|-85.870|1027 / -60.776|
|pilot6/PLAIN/en|12|11|83|181.651|-169.477|1027 / -112.075|
|pilot6/PLAIN/en|16|15|136|300.449|-286.023|1027 / -261.828|
|pilot6/PLAIN/en|27|26|279|655.787|-630.295|1027 / -578.231|
|pilot7/PLAIN/fi|8|7|71|127.247|-117.908|576 / -8.145|
|pilot7/PLAIN/fi|12|10|116|218.553|-218.022|1004 / -146.654|
|pilot7/PLAIN/fi|16|12|139|293.496|-287.680|995 / -262.722|
|pilot7/PLAIN/fi|27|20|253|610.241|-591.499|986 / -507.360|

The sum is **6,400 sampled wrong decisions** across32cells, plus8,216 planted characters. There is no first failing search k, deepest beam position, characters-right search tally, first/second witness time or true-path beam departure to report: no beam/search arm ran. Every true trace reaches1,027/1,027correct as a supplied-truth pilot check; it is not a recovery result. The wrong-language comparison did not run. All-action nullB runs did not run, and no rejection/readability conclusion is assigned to them.

The protocol also requested a paired post-decision view. `LOCAL_DRIFT_KNOTS.csv` aligns each replay by characters after its wrong decision, subtracting only the true-path branch costs from that decision onward. Across supported lags this local net stays positive in **5/8, 3/8, 1/8 and 0/8 plants at k = 8, 12, 16 and 27**, respectively. These are different from the whole-prefix curves above: earlier shared-prefix decisions carry no local cost, and support ends when the wrong machine dies. Neither view is extrapolated past legality death. The local curve is descriptive arithmetic completed after the pilot stop, as requested prospectively in `PROTOCOL.md`; it was never a gate input or a reason to relax the floor. One plant per k was independently recounted at seven lag knots in `LOCAL_DRIFT_RECOUNT.json`.

## Independent checks and label rebuild

`PHYSICAL_VERIFY.json` checks all eight true texts and their exact physical867re-encryption. A second, independently written decoder using card-position dictionaries, without importing the pilot decoder, replays one sampled wrong machine per plant/k (32cases), verifies every decoded prefix physically re-encrypts, and independently recounts its continuation and legality lag. `RECOUNT.json` rebuilds every pilot row: occurring-letter counts, true-path branch totals, floors via convolution rather than cumulative subtraction, and lag medians by sorting all 200 saved samples. It rebuilds BLIND once from the serialized rows. There are no BM/PIL cases for the requested per-k/per-arm output recount.

Nine saved label-function fixtures exercise all eight final-label branches plus the empty-required-fresh-stage branch. These are final-label function tests only, **not** the nine full scientific beam fault controls from stage3; those remain gated off. The current result is the executor’s candidate; the planner applies the rule after review. No family weights change. The owner98% plus proven-equivalence recovery gate is unchanged and was not run.

`REPAIRS.json` records two harmless launcher/import corrections before plants and a blocked ancillary `/usr/bin/time` clockrate read, replaced by `os.wait4` on the own child for memory accounting. All32 replay traces are identical except elapsed seconds. No wrong scientific value was repaired, so no replacement draws were needed.

## Choices, remaining distance and unbuilt follow-ups

The k ladder,98%and3-of4success standards, and pilot gate thresholds were written after874and880were exposed. The absent-letter tally is post hoc to880. This step’s window-stream convention, conditional wrong-action completion, cross-fit quantile,200draws with replacement and survivor-only margin reporting were explicit operational choices in `PROTOCOL.md` before pilot results; they do not provide a general search theorem. No thresholds were relaxed after grading.

**Labels, read bank and cyclic origin remain supplied:471.94nominal bits sit outside this test.** Any successful language filter would also assume ordinary language in a known alphabet, which the eyes do not establish. This synthetic-only pilot supplies no Eye key bits, actual-input run, readable Eye plaintext, cipher-family exclusion, SIGNAL/Tier2promotion or recovery credit. No Eye input was read, hashed or fitted; no private fixture,881/882artifacts,870generated, game/save/login/contact, external post, installation, unrelated-process intervention, power/settings/event logs were accessed. All writes are repository-local.

At least three unbuilt follow-ups; none started:

1. Construct and measure a public-source, finite literal key schedule that couples many per-letter actions and reduces independent unknown rules before any renewed solver campaign.
2. Derive a mechanically testable relation among action rows from the stated encoder law and check it on fresh synthetic plants, without a language beam.
3. Enumerate joint equivalence classes of several absent/rare-letter actions to distinguish interchangeable key entries from unknown text.
4. Calibrate whole-path versus per-window language rejection on separate public-book samples as a standalone source-model diagnostic; it does not authorize another solver arm.

Per owner direction the current solver line **rests until something shrinks the key**; no further beam/filter arm of this kind starts.

NEXT: Construct a finite public-source key schedule that couples per-letter shuffle rules, and measure how many independent unknown actions it removes on fresh synthetic plants.
