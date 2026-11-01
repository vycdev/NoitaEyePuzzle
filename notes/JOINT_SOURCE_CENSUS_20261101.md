# Joint source census with prospective throughput budget — step798, lane3

**PILOT_TOO_SLOW. No readable Eye text was sought or produced.** The corrected, prospectively frozen complete allocation is **13513.764 seconds**, versus **12003.511 seconds** available before the reserved30-minute delivery period. It exceeds that allowance by **1510.253 seconds**. The required gate forbids production, so coverage is **0/9,652 proposals (0/28,956 law/source objects)** and **0/4,096 accepted-source attributions**. No convenient subset is a census estimate. This is an honest failure of this conservative allocation to fit; it is not a measured full-census duration, cipher failure or family exclusion.

Start **2026-11-01T05:05:54Z**; hard four-hour UTC-as-awake deadline **09:05:54Z** on the supplied never-sleeping Mac. Before/after stage checks are in [CHECKPOINTS.jsonl](../results/joint_source_census_20261101/CHECKPOINTS.jsonl). The final pilot froze at05:15:50.490Z,596.490 seconds after start. Relocation originally sealed at224.053 seconds; the corrected extraction/full-fixture replay finished within the same35-minute stage cap. Pilot work, including its single retired model correction, stayed within20 minutes. Independent validation and delivery stay inside the original four-hour cap. No stage was blocked by missing implementation or public input: the explicit prospective budget rule forbids stages2/3.

## Corrected budget and actual architecture

The two796 defects are repaired in this new namespace: cold book/import/lex setup is charged once per actual process, and immutable named counts keep the **15 historical law/source objects** distinct from the **24 rows per acceptance fixture**. [ALLOCATION_MODEL.json](../results/joint_source_census_20261101/ALLOCATION_MODEL.json) version2 was frozen before two fresh timings. [ALLOCATION_PIN.json](../results/joint_source_census_20261101/ALLOCATION_PIN.json) pins its implementation. Counts are9,652 proposals×3 laws=28,956 source objects;2,048 accepted sources×2 laws=4,096; two attribution shifts;4,096 independent source validations;24 balanced main checks; four final schemas with a600-row bound and two render passes. No reused mutable collection controls an allocation count.

The tested architecture is persistent batch processing: two planned production Node starts, one for main replay and one for accepted replay, with book/lex caches across every job; nine planned Python process starts (main-job planning, accepted-job planning, main observation, attribution, independent validation, control replay, report delivery, artifact check and final metadata audit). Book indexing is charged once in each of the three phases needing it. The task-local wrappers implement those loops and caches and test them on the fixed batch. No per-source cold launch is assumed. Python and Node run serially, through unchanged754 -I -S -B and the task-local watcher; one-thread libraries, non-login pipes, marker/faulthandler, task-local temp/cache/compiler TMPDIR, single-threaded Node and cleared inherited alarms are used. Own-child interruption and wait4 collection passed before source work. No startup stalls occurred; every own child was collected, including the retired failed timing child.

All timings below are seconds. Node generation/observation/serialization columns cover the same15 historical objects. Python book setup is a one-time nine-book index, not a per-source cost. The large fixture column covers both s0 and s3 for one fixed supplied source.

|storage|Node import/book fixed|within it: book/lex|warm generation15|warm no24 observation15|Node serialization15|Python import fixed|Python book setup|large attribution pair|large independent validation pair|
|---|---|---|---|---|---|---|---|---|---|
|empty|1.258001|0.911464|0.104144|0.015351|0.002665|0.298664|1.810780|0.711258|1.676035|
|warm storage|1.200431|0.857750|0.122053|0.016235|0.003131|0.284821|1.973652|0.676160|1.744206|

The empty repeat took **13.357460s** end to end. Before the warm-storage repeat, [REPEAT_PREDICTION.json](../results/joint_source_census_20261101/REPEAT_PREDICTION.json) froze an **18.696825s** upper bound (first measured total×1.25 plus an explicit2s orchestration allowance); actual warm total was **13.470350s**, so the repeat bound passes. The second storage starts populated; new consumer output goes to separate substorage. Both repeats regenerate the identical15 historical sources and independently reproduce all10 selected-law suffix plans and normalized donor coordinates. No extra historical proposal seed or outcome-selected fixture was used.

The prospectively fixed long/large fixture has two supplied degree-three donors sharing a90-column periodic passage, with clipping. It gives three components of largest164 at s0 and158 at s3. Its cost is charged conservatively to **every** accepted source, not weighted by an estimated frequency. Independent validation costs up to **1.744206s per source pair**, compared with about0.410973s on the historical fixture average. The stress fixture is an observer/provenance control, not empirical evidence that natural781 sources have such components, and not a universal worst-case runtime theorem. This conservative fixed charge dominates the failed allocation; no post-timing weaker fixture or average-only refit is substituted.

|measured variable phase, scaled to complete fixed counts|seconds before25% margin|
|---|---|
|attribution|2913.312256|
|attribution_serialization|27.149652|
|balanced|4.129906|
|donor_aggregation|3.352542|
|node|311.612140|
|observation|305.582884|
|proposal_join|24.838780|
|renderer_json|0.024657|
|serialization|30.088243|
|suffix|25.279138|
|validation|7144.268800|

Variable sum **10789.638999s**, margin1.25, plus real fixed overhead **26.715238s**, gives **13513.763986s**. Node observation/serialization are distinct from Python observation/output; their two actual consumers are both charged. Cold setup is excluded from warm per-object rates. Joins, donor aggregation, JSON and rendered-table work receive the variable margin. Twelve planted count/startup mutations are rejected. [PILOT.json](../results/joint_source_census_20261101/PILOT.json) retains all phase timings, immutable counts and the frozen stop; independent arithmetic reproduces every term.

## Rehearsal, correction and control order

Exact-path discovery checked IDEAS/map for overlap; this is the authorized796 budget/census reissue.795/797 science was not consulted. Source extraction copies only the named primitives and observers; no historical main, clock, output, cipher/key/packet/detector/solver wrapper is executed. [INPUT_ALLOWLIST.json](../results/joint_source_census_20261101/INPUT_ALLOWLIST.json) and [EXTRACTION.json](../results/joint_source_census_20261101/EXTRACTION.json) bind the complete chain through796/793 and the exact781 ledgers/bulk. All source bodies, jobs and five proposal identities match796's15 fixed objects exactly. Independent Python rebuilds10 suffixes, original RNG order, passage coordinates and plans. Rejected main source hashes were never saved: deterministic reconstruction would not be historical byte authentication.

Actual extraction/regeneration/observation/proposal join/finalizer/JSON/all four rendered-table parsers and independent validation passed before any production. Missing identities remain UNKNOWN; duplicates error; local illegals, locally legal companion discards and joint passes survive the same consumers. The supplied finite acceptance controls give:

|control|local A0/A3|companion-discard A0/A3|joint A0/A3|joint/local A-rate ratio|
|---|---|---|---|---|
|companion dependent|4/8,4/8|0/4,0/4|4/4,4/4|2,2|
|independent acceptance|4/8,4/8|2/4,2/4|2/4,2/4|1,1|

The dependent companion acceptances are coupled: their conjunction is1/2, while multiplying the two1/2 marginals gives1/4 and is rejected. This is exact finite-sample consumer detection, not population power or significance. All79 prior faulty consumers are rejected again:68 identity/numeric table mutations and11 acceptance/missing/duplicate/eligibility/donor-degree mistakes. The actual serialized finalizer rehearses all six labels with first-match precedence: FAILED_CONTROL; CONTROL_ORDER_MISSED; INPUT_LIMITED/INCOMPLETE; INSTRUMENT_WEAK/PILOT_TOO_SLOW; ATTRIBUTION_COMPLETE. No required check was postponed until after production.

The23/24 and26/27 boundaries pass: s3 length26 gives no forced class; length27 gives24. Zero-offset edges are excluded, while local no24 starts strictly after the first differing clock. The supplied same-book-coordinate control makes **32 size-six literal classes** from two degree-three donors while the forced graph's largest class is3. Periodicity, other-literal joins, context-admitted donor edges, clipping and last writes are kept separate. Degree<=5 bounds only the forced graph. Fixed-order cumulative R/J/M differences are bookkeeping, not unique causal allocations; mixed categories remain visible.

The exact residual involution has two enumerated states, eight disjoint within-body transpositions, no-move probability1/2, T(T(x))=x, and preserves donor blocks, openings, lengths and each body's residual histogram. Its planted residual effect changes present→absent. No full-packet uniformity or mixing is claimed.

One initial timing attempt stopped on a missing import before emitting a budget result. Its collected failure and partial storage are retained. The arithmetic audit then identified one value-changing pilot fault: join/aggregation/render cost was misclassified outside the25% margin. The single allowed correction retired version1 in generated/retired_budget_v1, moved all those costs under the margin and explicitly added large-graph JSON serialization. A fresh complete control replay and extraction preceded version2 and both fresh timings. No source/RNG/count/threshold changed, and no second model correction/refit occurred. [REPAIRS.json](../results/joint_source_census_20261101/REPAIRS.json) records both events. The correction does not turn the final too-slow allocation into a pass.

## Production coverage, bounds and absent attributions

A0/A3 remain exactly793's: s0/s3, M>=12, largest<=5,327<=R+shiftR<=399,100<=J+shiftJ<=122, shifts(20,5)/(22,7). Literal matches need original24+s characters before trimming s. Every zero offset is excluded from the shifted graph. R counts positions in nontrivial classes, J counts classes, and M counts strict-positive-overlap merged pair/offset intervals; M is not R−J. There is no arbitrary source-failure cutoff or independence assumption.

The following are **original ledger denominators only**, checked by identity reconstruction and original pins. They are not new source observations. For every listed population, both A0 and A3 have deterministic bounds **[0,n]**, with0 known source observations, n UNKNOWN, and all real rate ratios NA. No full-source observation, bad-law witness replay or attribution beyond fixed fixtures is credited.

|law|stratum|all proposals|locally legal|local illegals|legal companion discards|joint retained|
|---|---|---|---|---|---|---|
|CIRCULATION_URN|all|9652|7985|1667|4913|3072|
|CIRCULATION_URN|en|5117|4160|957|2624|1536|
|CIRCULATION_URN|fi|4535|3825|710|2289|1536|
|CIRCULATION_URN|book1400|1740|1421|319|909|512|
|CIRCULATION_URN|book1342|1733|1417|316|905|512|
|CIRCULATION_URN|book5186|1644|1322|322|810|512|
|CIRCULATION_URN|book11940|738|628|110|372|256|
|CIRCULATION_URN|book13691|785|665|120|409|256|
|CIRCULATION_URN|book13920|752|642|110|386|256|
|CIRCULATION_URN|book36190|737|609|128|353|256|
|CIRCULATION_URN|book7000|823|695|128|439|256|
|CIRCULATION_URN|book45046|700|586|114|330|256|
|RECORD_LEMMA_FIELDS|all|9652|7026|2626|3954|3072|
|RECORD_LEMMA_FIELDS|en|5117|3603|1514|2067|1536|
|RECORD_LEMMA_FIELDS|fi|4535|3423|1112|1887|1536|
|RECORD_LEMMA_FIELDS|book1400|1740|1211|529|699|512|
|RECORD_LEMMA_FIELDS|book1342|1733|1234|499|722|512|
|RECORD_LEMMA_FIELDS|book5186|1644|1158|486|646|512|
|RECORD_LEMMA_FIELDS|book11940|738|567|171|311|256|
|RECORD_LEMMA_FIELDS|book13691|785|590|195|334|256|
|RECORD_LEMMA_FIELDS|book13920|752|561|191|305|256|
|RECORD_LEMMA_FIELDS|book36190|737|543|194|287|256|
|RECORD_LEMMA_FIELDS|book7000|823|630|193|374|256|
|RECORD_LEMMA_FIELDS|book45046|700|532|168|276|256|

The historical all-proposal patterns, in BASELINE/circulation/record order, are **{"000":229,"001":608,"010":1021,"011":2752,"100":236,"101":594,"110":1140,"111":3072}**. These are saved flags only; new observation patterns are UNKNOWN. The anchors remain circulation7,985 local/4,913 companion rejects; record7,026/3,954; joint3,072 of9,652. Complete per-book/language missing bounds and exact partitions are in [HISTORICAL_DENOMINATOR_BOUNDS.json](../results/joint_source_census_20261101/HISTORICAL_DENOMINATOR_BOUNDS.json) and [MISSING_BOUNDS_TABLE.md](../results/joint_source_census_20261101/MISSING_BOUNDS_TABLE.md); zeros in A lower-bound columns are not observed zero counts.

Real companion-bias direction/magnitude, local/joint A numerators, above-five class counts, mixed-category donor attribution, R/J/M changes and any unresolved real witnesses all remain **UNKNOWN**. Accepted-source coverage is0/2,048 for circulation and0/2,048 for record fields. The provided provenance machinery and finite controls establish why donor degree alone is insufficient; they do not establish how often shared book coordinates, periodicity, context or other literal joins matter in the accepted census. There is no supported empirical source premise from this unrun census and no new source promotion.

## Independent validation, preservation and limits

[VALIDATION.json](../results/joint_source_census_20261101/VALIDATION.json) independently rebuilds all allocation terms, the original9,652 trial identities, denominator partitions and all eight historical flag patterns in empty storage. It rechecks30 repeated historical objects (15 distinct),20 suffix reconstructions (10 distinct), four large-fixture graphs, all original input pins and absence of production files/FREEZE. Final control replay rebuilds24 tables and all79 faulty consumers in separate empty storage. Missing bounds/tables are rebuilt using both aggregators. [PRESERVATION.json](../results/joint_source_census_20261101/PRESERVATION.json) confirms every allowlisted historical byte unchanged. These are fixture/stop validations, not a late census or restored historical credit.

781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED and796 FAILED_CONTROL remain unchanged. No raw Eye read/hash/reconstruction, private fixture/historical answer, game, save, login, new download/install, contact, external research post, other-process intervention or system/power setting change occurred. All writes/temp/cache are task-local. Shared ledgers, README, AGENTS, maps and other pending files are untouched. All own workers finish and are collected before delivery; no process inventory/lookup was used. **Family/card/key-bit/recovery-gate credit is zero.** Reproduction commands and ignored bulk hashes: [REPRODUCE.md](../results/joint_source_census_20261101/REPRODUCE.md), [GENERATED_MANIFEST.json](../results/joint_source_census_20261101/GENERATED_MANIFEST.json).

## Ranked unbuilt ideas

This substantive reissue again fails its prospective budget. Recommend a different question, not a third unchanged census attempt. These ideas are unbuilt and none was started; scores are60×subjective plausibility/estimated minutes, not evidence weights.

1. Characterize when literal context admits a donor edge that the donor-only24+s rule rejects; prove a minimal small-instance theorem or counterexample with exact interval certificates.15min,0.85,score3.40.
2. Derive an interval-incidence bound for unions of degree-limited donor blocks with shared normalized-book coordinates, retaining distinct clocks and clipping.25min,0.70,score1.68.
3. Enumerate an entire larger tiny residual-swap component with openings, donor blocks and per-body histograms fixed; distinguish component uniformity from full-packet mixing.30min,0.70,score1.40.
4. Classify the minimal mixed edge-category patterns needed to join more than five forced components, using supplied finite constructions rather than new natural-source draws.30min,0.65,score1.30.
5. Prove which R/J/M differences are invariant under category ordering and which are only cumulative bookkeeping, on an exhaustive tiny interval-graph catalogue.35min,0.60,score1.03.
6. Design an output-sensitive interval certificate validator with a proved operation bound, then benchmark only supplied geometry; do not automatically authorize another census.45min,0.60,score0.80.

NEXT: Characterize context-admitted donor edges with an exact small-instance theorem/counterexample audit, without another census.
