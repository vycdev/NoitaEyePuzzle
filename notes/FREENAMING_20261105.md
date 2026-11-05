# Free-naming deleted-symbol charts — step1074, lane1

No readable Eye text appeared. Every unrestricted naming pilot fails (0/4 per chart), so none receives an Eye fit. Affine RANK7 and WEAVE3 pass fresh owner gates; five deferred numeric recipes also pass. Their **seven** single-use Eye censuses cover **7,599,538,930 nominal settings**, with **zero legal keys**, and all **28 Eye-parent nulls** emit zero. No NULL_LOOSE, cipher SIGNAL, Tier 2 promotion or solve claim occurs.

Start **2026-11-05T13:58:27+00:00**; report snapshot **44.683 minutes** later. Every UTC second is charged as awake time on this nonsleeping Mac, under the 210-minute hard cap. CLOCK1074 records every stage and call. Pins finish at 4.668 minutes, model freeze at 10.471 minutes, free pilots at 11.111 minutes, affine Eye stage at 19.133 minutes, and deferred Eye stage at 34.162 minutes. One serial numerical worker and one library thread; no agents or parallel numerical jobs. All children are awaited and terminate. The supplied Python path was absent from the shell PATH; all actual commands use the supplied virtual environment executable explicitly.

## Model, derivation and forecast

[PINS1074](../results/free_naming_1074_20261105/PINS1074.json) pins the 933 packet SHA 92163ee3 and public fork/mask metadata, 1073 encrypters/enumerators/null builder, and A27 v3 rule SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 through SCORER1073. Packet contents are first read only after passed affine gates. [MODEL1074](../results/free_naming_1074_20261105/MODEL1074.json) is pushed before any pilot generation. **Only glyph names are free: source ranks remain fixed alphabetical a..z, SPACE=26.** No guessed opening, plaintext-copy premise or passage score enters legality.

FN-X uses an unknown bijection L from chart ranks 0..82 to observed labels. Write x_y=L^-1(y). For RANK7/FOLD11/WEAVE3, with previous rank p=x_previous, r=x_y−1[x_y>p]; undo the fixed chart order P_X, then require a=(P_X^-1(r)−u*t−v*floor(t/d_X))mod82 in 0..26, with d=7/11/3. For ROTATE7, o=(u*t+v*floor(t/7))mod83, z=(x_y−o)mod83,h=(p−o)mod83, and a=z−1[z>h] must lie in 0..26. A repeated previous output is illegal. Each body resets t=0,p=q; every clock and q field is unknown. q is a rank outside the label all-different constraint.

The necessary per-occurrence rank domain is the union over possible previous ranks of the 27 legal outputs. Intersect those domains for each repeated label, then propagate chronological binary relations, singleton all-different constraints and exact Hall matching. Enumerate u,v and use deterministic minimum-domain backtracking, ascending rank choices and q. The frozen budget is 120 seconds and 4096 returned keys per call. A storage cap is explicitly a failure, never an exhausted-domain claim.

Four supplied-key synthetic engineering packets prospectively measure the lead's claimed 1.6 bits/letter:

|Chart|Mean allowed fraction|Marginal bits/letter|Intersected unary domain sizes|log2 product of rank-domain sizes|
|---|---:|---:|---|---:|
|RANK7|0.341186|1.551565|1–18|158.308|
|ROTATE7|0.337349|1.567685|1–21|212.177|
|FOLD11|0.345010|1.535495|1–16|197.555|
|WEAVE3|0.650602|0.620152|1–43|239.455|

The naming prior has 413.899301 bits (83!). The naive independent-letter calculation predicts log2 surviving namings=-1196.113, far below one. **That forecast fails.** These letters repeatedly constrain the same 83 variables; prose source ranks are nonuniform, and the global assignment relations are dependent. In particular, WEAVE3 spreads the window over 54 possible ranks and supplies only 0.620 bits per letter. The row-domain product is a certified upper bound before matching/binary constraints, not an expected count; the alternative row-marginal naming heuristic is also not calibrated. [FORECAST1074](../results/free_naming_1074_20261105/FORECAST1074.json) preserves the prospective values and [ANATOMY1074](../results/free_naming_1074_20261105/ANATOMY1074.json) reports measured witnesses without changing selection or grading.

The exact solver enumerates every observed-label naming and q, unless capped. Labels never emitted are quotiented by assigning their unused ranks in ascending label order: those labels never occur as a previous body output, and q is independent. For a fixed naming/clock, q changes only body-first letters. Different legal decoded texts remain alternatives in the ciphertext-equivalence class; they are never treated as the planted text merely because they re-encrypt. No language model chooses among them.

## Controls and sealed recovery

Four 7-label exhaustive independent oracles examine all 5040 namings and every tiny clock/reset key; complete solution sets agree. The affine solver agrees with the affine subset of each oracle. Sixteen further complete tiny forward/inverse comparisons cover the eight deferred recipes. Twelve full-size supplied-key controls replay 12,324 characters, and all 36 declared faults miss. Wrong-opening/framing faults are key-independent structural rejects; wrong-clock faults are supplied complete-key tests, not universal rejection of every other naming with that clock. There are no FAILED_CONTROL charts.

The unrestricted pilot gives 0/4 owner passes for each chart. 15/16 cases hit the 4096-key storage cap, generally within a second; one WEAVE3 case exhausts 292 keys with 4 distinct observed namings and 4 certified plaintexts. Its selected text has 980/1027 correct characters, below 98%. Across saved outputs there are 4–152 distinct namings per case; independently replayed plaintext-witness counts are 4–65 (sampled lower bounds on capped cases). Selected correct-character counts are RANK7 [749,723,542,476], ROTATE7 [962,793,790,930], FOLD11 [913,911,840,826], WEAVE3 [168,855,929,980]. Every selected legal output independently re-encrypts all nine bodies; none qualifies. All 16 pilot nulls emit 0 keys. **FN_WALL refers mainly to the frozen output cap and ambiguity, not a 120-second timeout or a family exclusion.** No free-naming owner gate or Eye queue request is authorized.

The affine fallback uses L(n)=a*n+b mod83,a=1..82,b=0..82: exactly 6806 maps. It enumerates map/clock pairs and tests all t>=1 first, which prunes whole 83-q subtrees exactly; q is enumerated only for legal suffixes. Full-size serial prices are about 3–4 seconds per packet against the same 120-second cap. Nominal key counts include pruned q subtrees, rather than claiming every q was physically tried. Identity naming overlaps 1073 and earns no new prior coverage.

|Chart|Free pilot|Affine pilot|Fresh affine gate|Affine nominal domain|Eye keys; emitting nulls|
|---|---|---|---|---:|---|
|RANK7|0/4 FN_WALL|4/4|4/4|3,798,374,152|0;0/4|
|ROTATE7|0/4 FN_WALL|2/4|not run (pilot fail)|3,891,582,322|not run|
|FOLD11|0/4 FN_WALL|4/4|2/4|3,798,374,152|not run|
|WEAVE3|0/4 FN_WALL|3/4|3/4|3,798,374,152|0;0/4|

Affine RANK7 gate correct counts are [1018,1027,1018,1027]; WEAVE3 has [1027,1027,1027,1027] but one retained plant fails the frozen support/flatness facts. FOLD11 recovers at least 98% in all 4 but only 2 meet the frozen input facts. ROTATE7 pilot includes a selected legal alternative with only 46 correct characters plus a separate fact failure, and stops at 2/4. No failed recipe is redrawn or given an Eye fit.

Each cohort's model, source allocation, seeds, budget, nulls, selector and success rule is frozen before generation. A separate solve process reads ciphertext only; complete output seals are committed and pushed before a later grading process opens answer files. This is procedural same-executor separation, not OS-enforced secrecy or independent-human review. Both selected and planted complete legal keys must independently re-encrypt all nine full bodies identically; unique plaintext classes require exact recovery. The known q ambiguity may change 9 first characters; TWOHOLE/CARRY13 can leave 18 equivalent differences, still 1009/1027=98.247%. The scorer remains report-only.

## Deferred fallback and single-use Eye runs

All eight 1073 deferred proposals are built and tested in their frozen stage/rank order. They keep canonical numeric glyph names, fixed A27 source ranks and the exact 1073 recipe; no affine extension is silently added. Failed source/mask/support facts are retained as failed plants.

|Deferred recipe|Pilot|Fresh owner gate|Complete finite domain|Eye keys; emitting nulls|
|---|---:|---|---:|---|
|BITRANK|3/4|2/4|558,092|not run|
|BEATTY|3/4|3/4|571,787|0;0/4|
|RUNFLIP|2/4|not run|558,092|not run|
|TWOHOLE|4/4|3/4|544,563|0;0/4|
|ODDSKIP|4/4|3/4|558,092|0;0/4|
|GRAYCLOCK|3/4|4/4|558,092|0;0/4|
|WALSHSTEP|0/4|not run|558,092|not run|
|CARRY13|3/4|4/4|558,092|0;0/4|

RUNFLIP stops after 2/4 pilot cases; WALSHSTEP after 0/4. Its accumulator cannot rejoin after a divergence under the constructor's copied-source continuation, so the bounded source constructor misses the frozen mask; this is a limitation of that joint source/model protocol. BITRANK passes its pilot 3/4 but only 2/4 fresh gate plants satisfy the facts. None of these stopped recipes receives an Eye run. BEATTY, TWOHOLE, ODDSKIP, GRAYCLOCK and CARRY13 pass and exhaust 2,790,626 nominal numeric settings in total.

Each of the seven admitted models has four fresh Eye-parent null outputs sealed/pushed before its sole parent census. The 1073 kernel preserves per-body histograms, lengths, all 36 forks, the 49-cell mask, no adjacent doubles and all 18 detected isomorph intervals as a ciphertext pattern. An independent detector checks every original interval; no plaintext copying is presumed. The feasibility-conditioned shuffler makes no mixing/exchangeability claim. All 28 nulls emit 0 keys, so none is NULL_LOOSE under the >1/4 rule. [EYE1074](../results/free_naming_1074_20261105/EYE1074.json) and [DEFERRED_EYE1074](../results/free_naming_1074_20261105/DEFERRED_EYE1074.json) contain the seven empty complete key sets. They are pushed before explicit independent decode/readability stages. There is no actual plaintext, A27 admission or ALERT draft. Eye0/null0 gives no contrast or cipher SIGNAL; arbitrary free names and broader models remain unexcluded.

## Sources, corrections, recount and delivery

The corrected 1066 metadata filter covers 1004 and 1006–1074 with explicit used_ids/books fields, excluding protected namespaces before reads. Initial reservations inspect 1899 safe descriptor observations/475 unique blobs; direct missing descriptors are [1015, 1045, 1050, 1074]. Own 1074 is naturally absent before its first reservation; inaccessible protected descriptors do not authorize job access. Initial 80 reserved public IDs and a further deferred reservation are disjoint from 1073 and the allowed historical reservations. Public English text is normalized to A27, with disclosed artificial joins at forks and model-conditioned four-character prose windows for the rejoin mask. Every plant contains a deliberately noncopied shifted 34-character passage. This conditional source is not a claim about the unknown Eye plaintext.

A title-only filter missed Tartuffe, a play, in free FOLD11 pilot case 0. The source audit marks an additional source failure; that already capped/failed case receives 0 credit, no gate source is affected, and it is not replaced. Prospective title review removes plays, verse, phrasebooks, indices and ambiguous mixed collections from deferred sources before any deferred plant; both initial and corrected source records are preserved. Raw and normalized hashes are independently checked against the refreshed safe reservation inventory. An audit assertion initially named the wrong free-pilot allocation; it stopped before deferred planting and was corrected from the actual allocation. No scientific outputs were regraded for this administrative mistake.

The original WEAVE3 affine pilot summary incorrectly required a silent null's status literally COMPLETE even when STRUCTURE_REJECTED proved its entire domain empty. [EVALUATOR_CORRECTION1074](../results/free_naming_1074_20261105/EVALUATOR_CORRECTION1074.json) preserves the original summary and corrects only that completeness bookkeeping before the fresh WEAVE3 gate. Its source-mask-failing plant stays failed, its 3/4 plant grades stay unchanged, and the owner threshold/solver/selection/source/seeds do not change. The corrected summary permits the fresh gate. Ordinary shared-origin push races are handled by pull/rebase/push; no other executor is interrupted.

A27 v3 is reconstructed under owned storage from the pinned 1073 public training bytes; table SHA 80e170ca and both historical control feature vectors match within 1e-7. No protected original scorer path is opened. [RECOUNT1074](../results/free_naming_1074_20261105/RECOUNT1074.json) independently verifies 300 saved primary calls and 20 independent finite-oracle comparisons, every declared interval/pruned subtree, input/output hashes, unique parent-call counts, null certificates and Git seal ancestry. Capped free prefixes receive no full-domain credit. DEVELOPMENT_CALL1074 accounts for an early uniform synthetic engineering run that predates the common call wrapper (200,000-key cap); it receives no pilot or gate credit. Synthetic seed replay regenerates 300/300 packets across 100 plants byte for byte; no Eye solver is rerun. GENERATED_MANIFEST1074 pins all retained ignored bulk and gives a synthetic-only regeneration command. No FN_OVERSIZE or request draft is needed because ungated free charts cannot proceed and every admitted finite census fits the budget.

Lane 1 folds every delivered pending IDEAS handoff verbatim with byte hashes before deletion. At this snapshot 1070 delivered=True, 1072 delivered=False; LEDGER_FOLD1074 is authoritative for a later close fold. The ledger has a five-full-sentence non-specialist summary and all 16 Tier 1 rows. README and the existing recovery-gate research-map node are updated. VALIDATION1074 records map build/tests, owned Python syntax, whitespace, frozen-pin preservation and the actual staged artifact-budget check. AGENTS.md receives no new Completed section.

All retained task inputs, outputs, caches and bulk stay in this repository under generated/fn1074 or owned tracked paths. The three early direct shell compiler builds inherited the runtime temporary-directory setting, so transient object locality was not explicitly pinned or audited; TEMP_LOCALITY1074 records this gap. Later Python-launched builds force temporary and cache paths under generated/fn1074. The record does not claim that every early transient compiler write was repository-local. Other clones are read-only for safe reservation metadata. No running 1009 job, copy, alias, output or process is touched; no 1070 ec/exact or 1072 cp/copy output path is written. No private fixture, scratch search, historical puzzle answer, game, Steam, saves, login, package/global installation, other-process intervention, system/power settings, event logs, contact or external research post is used. Requested Git delivery and public Gutenberg fetches are the only network actions. All admitted task stages are complete; there is no external blocker and no paused helper.

NEXT: Build a language-aware selector over certified free-naming alternatives on fresh synthetic WEAVE3 prose, keeping exact re-encryption and matched nulls.
