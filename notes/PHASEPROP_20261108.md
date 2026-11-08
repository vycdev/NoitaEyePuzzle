# PHASEPROP — step 1191, lane 1

**No readable Eye text appeared.** Native A controls **PASS**; whole-packet CP-SAT B **DROPPED_FAILED_CONTROL**. Exposed result **POWERED**, pilot pick **A**, hardest powered rung **C12**. Owner gate **PASS**, per-plant counts **[1026, 1027, 1027, 1027]**, marginal **False**. Eye **CAPPED**, first-death interval **[255, None]**, **INDETERMINATE**, partial rank **{"equal":0,"greater":0,"less":0,"total":12,"unresolved":12}**. LP decoder line **ACTIVE**. No broad cipher exclusion, new independent cipher SIGNAL or Tier2 promotion.

Start **2026-11-08T03:31:57+00:00**; hard deadline **2026-11-08T07:01:57+00:00**; research/replay checkpoint **2026-11-08T05:33:05.624082+00:00**, **7268.624 charged awake seconds**. All elapsed time is charged on this nonsleeping Mac. One numerical worker, one library thread, CP-SAT num_workers=1, 6 GiB per solver child. Slow source/compiler/solver/replay calls are individually timed foreground-owned children, sampled only by libproc and reaped with wait4. No ps/top or other-process inspection.

## Pins and source

PINS1191 verifies DECODER_FREEZE1184, BINACT/LPFRONT sources and binaries, the 1180 rule/chart definition, unchanged binary and ternary 1188 development plants/nulls and compact receipts, the frozen 1188 prefix scheduler and all twelve 1184 comparison seeds. Packet SHA 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f was metadata only until FREEZE1191 was committed and pushed. No jf1190/jointfit_1190 or mg1189/m1gate_1189 scientific output was read. Named pending handoffs alone are eligible for byte-exact ledger folding.

Fresh public books are **[71030, 71032, 71034, 71035, 71036, 71037, 71038, 71039]**; public URLs, normalization hashes and reservation metadata are retained in SOURCES1191/RESERVATIONS1191. Freshness is conditional on accessible administrative metadata, excluding protected concurrent lanes. Gate seeds1191400000–3/nulls1191450000–3, parent1191300000–3, spare dev1191100000–1/nulls1191150000–1 and random1191600000+ are reserved before case generation. Development reuses the exact1188 packets and seeds unchanged. The gate source is the inherited finite4–7character public-book-window grammar with shared opening/copy/inequality geometry, no ciphertext selection or key redraw. These are synthetic character-window controls, not continuous natural passages or an established Eye plaintext prior. Matched nulls retain the frozen four-cell block shuffle and preservation predicates; synthetic parent doubles use the inherited parent+2 bound, while Eye parents retain strict no-doubles.

The initial book range was already reserved; selection moved to earlier unreserved public books before any plants. One native build had a JSON-string quoting error, corrected before controls or exposure. Both failed administrative/build receipts remain preserved.

## All-cell propagator and whole-packet encoding

Native A retains LPFRONT MRV, exact Hall matching, conditional occurrence requirements, reset join rule and bounded dead-state memo. Each prefix[0,49) and suffix[49,end) is a segment; every propagation pass rebuilds the allowed(phase,letter,step) tuples for every cell, using shared inverse-naming domains q[g], reusable h domains, cribs and branch requirements. Forward reachability starts at the segment origin; backward support starts at its end. The current walked boundary phase is enforced inside that chain. Supported pairs project to q[g] at every occurrence; a forced letter's supported step can fix its h bit. Naming and h changes trigger another whole-packet pass until fixed point. An empty path/domain is a conflict. The public reset overwrites the discarded prefix phase; it does not equate that phase with the suffix origin.

A legal key always retains its physical path in each chain. Forward/backward pruning removes only tuples without a supported complete segment path; q intersections and forced-letter h projection are necessary consequences. Repeated-position correlations are relaxed, never assumed. The search still enumerates every original action branch unless capped, and complete leaves literally re-encrypt the packet. Derived pair sets are recomputed rather than trailed, so memo state remains sufficient. One pass costs O(Ncells*P*A*K), plus naming/Hall work; a node may need several fixed-point passes and lookahead calls. Timing tables report total cost rather than treating domain singletons as recovered text. The ternary extension conservatively records singleton h restrictions; unsupported two-of-three restrictions may be relaxed, preserving completeness.

CP-SAT B has inverse naming variables with AllDifferent, one h variable per letter, phase/letter/pair variables per cell, allowed chart-pair/naming tables, Element channels for h[letter], exact modular transition tables and public reset overwrites. Its complete reduced keysets pass, but OR-Tools9.15.6755 aborts during an additional reduced prefix check with its own `Infeasible solution!` assertion. B is dropped under the task rule, without a development pilot, fallback or retry. This is a failed executable control, not a claim that the mathematical encoding is UNSAT. The abort log reports an unexpected automatic `/tmp/wrong_response.pb.txt` dump despite repository-local TMPDIR; it was not opened, hashed, moved or deleted. All intentional task/temp/cache/bulk writes are repository-local.

## Copy-anchor rule

Between overwrites, equal plaintext windows have equal reusable step increments, so their phase difference d is constant modulo13. Simultaneous resets replace d with the public reset-phase difference; differently placed resets break that premise. Write T_c(j,a)=C_c(P_j((a+1)^5 mod83)). Equal windows emit sigma(T_c(j,a)) and sigma(T_e(j+d,a)). For d=0 under fixed chart contexts, the streams are related by the fixed permutation sigma*C_e*C_c^-1*sigma^-1 and hence have isomorphic equality patterns. For every nonzero d, exhaustive chart identities exhibit a repeated source coordinate with inconsistent target images, ruling out one universal glyph map. A particular nonzero-offset window may still be isomorphic by chance, and the converse is unproved.

Therefore the existing ciphertext-only map detector supplies branch ordering only. Native action order favors compatible equal-letter choices in currently aligned detected windows; CP-SAT orders corresponding decision variables first. No copy, offset, letter equality or anchor negation is imposed as a constraint; all branches remain. COPY_ANCHORS1191 stores the algebra and finite witnesses.

## Controls and exposed comparison

Twelve reset-spanning reduced puzzles match an independent full key enumerator, unchanged BINACT, unchanged LPFRONT, A, B and propagator-removed A0: **60 complete keyset comparisons**. A0 preserves all12 keysets. Dropping one known valid support is caught in all24 A/B mutant comparisons. Both faults are independently exhaustive UNSAT, and both encodings recover supplied-key1027/1027. Native also passes four exact first-death boundary controls. B's additional boundary control2 aborts; it is dropped. Four fresh ternary reduced keysets and one1027supplied-key check pass before ternary exposure.

Pilot caps60s, selected development caps600s; B is omitted by the failed-control rule. Budget rows*full caps are recorded before admission. Native pilot singleton_cells is the last completed consistent all-cell scan on a visited branch, not a recovery count; CP-SAT would report returned tightened pair domains, which are a different solver-state diagnostic. Selection follows the frozen rule without answer tuning.

|engine|rung|status|correct|seconds|nodes|singletons|
|---|---|---|---|---|---|---|
|A|C12|SAT|1027|5.756519709|1029|1027|
|A|R|CAPPED|None|58.004657625|689|4|

The exact same development packets, with unchanged LPFRONT1188 rows alongside:

|engine|case|rung|status|correct|seconds|nodes|depth|singletons|ms_per_node|
|---|---|---|---|---|---|---|---|---|---|
|A|0|C12|SAT|1027|5.696141708|1029|1027|1027|5.5356|
|LPFRONT1188|0|C12|CAPPED|None|599.17072475|2536448|300|None|0.2362|
|A|1|C12|SAT|1027|5.80422925|1029|1027|1027|5.6407|
|LPFRONT1188|1|C12|CAPPED|None|599.019007042|2420430|369|None|0.2475|
|A|0|R|CAPPED|None|598.004134875|8929|139|4|66.9732|
|LPFRONT1188|0|R|CAPPED|None|599.006082834|1018880|230|None|0.5879|
|A|1|R|CAPPED|None|598.008675584|8173|94|6|73.1688|
|LPFRONT1188|1|R|CAPPED|None|599.0366485|840190|230|None|0.713|

Depth is branch-local walked action cells; singletons are branch-local support diagnostics. Neither is recovered plaintext coverage. Correct counts exist only for complete legal returned texts. CP-SAT fallback is None.

## Fresh gate

Status **PASS**, rung **C12**, equal cap **180s**, counts **[1026, 1027, 1027, 1027]**, marginal **False**.

|case|kind|status|correct|seconds|readable|returned_full_count|singletons|
|---|---|---|---|---|---|---|---|
|0|plant|SAT|1026|5.728651|None|None|1027|
|0|null|UNSAT|None|0.002697291|False|None|0|
|1|plant|SAT|1027|5.734665417|None|None|1027|
|1|null|UNSAT|None|0.004145584|False|None|0|
|2|plant|SAT|1027|5.910118417|None|None|1027|
|2|null|UNSAT|None|0.0029015|False|None|0|
|3|plant|SAT|1027|5.846471958|None|None|1027|
|3|null|UNSAT|None|0.003151459|False|None|0|

DECODER_FREEZE1191 and GATE_FREEZE1191 precede fresh case generation. All8 outputs are sealed before grading. Success requires at least3/4 plants >=1007/1027, exact legal planted/recovered full re-encryptions certifying every residual, and all4 matched nulls complete/unreadable. A3/4 pass is marginal. Capped nulls retain their counts and cannot qualify. No prior C24 pass transfers to R.

## Eye legality and scaling

Route **CRIB_MENU_DRAFT_PLUS_LEGALITY**; initial300s control resolved **False**. Eye first-death interval **[255, None]**, label **INDETERMINATE**, partial rank **{"equal":0,"greater":0,"less":0,"total":12,"unresolved":12}**.

|kind|case|seed|status|interval|death|seconds|
|---|---|---|---|---|---|---|
|iid|0|1184600400|CAPPED|[166,null]|None|598.001667875|
|iid|1|1184600401|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|iid|2|1184600402|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|iid|3|1184600403|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|opening_conditioned|0|1184600500|CAPPED|[200,null]|None|598.004267791|
|opening_conditioned|1|1184600501|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|opening_conditioned|2|1184600502|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|opening_conditioned|3|1184600503|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|parent|0|1184300000|CAPPED|[243,null]|None|598.003318334|
|parent|1|1184300001|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|parent|2|1184300002|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|
|parent|3|1184300003|NOT_RUN_FROZEN_BRANCH|[1,null]|None|None|

The first frozen control receives300s. If it resolves, the Eye and remaining controls receive300s in frozen order while full caps fit; otherwise the Eye plus the first control of each frozen kind (indices0,4,8, in frozen order) receives600s. In the latter branch the other9 controls stay unattempted by design, not graded or imputed. Every one of the12 regenerated packet byte hashes matches the frozen1184 input seal. A capped probe only limits a computational ceiling, never supplies an UNSAT upper bound. Prefix SAT keys are physically replayed. SURVIVAL_EXCESS needs a certified20cell gap over all12 bounded controls; NO_EXCESS needs a bound ruling it out; otherwise INDETERMINATE. Interval overlap is not an exact rank or p-value. A C12-only gate produces a written menu-request draft and the passed public-phase prefilter controls, with no guessed-crib Eye run. Only explicitly supplied cells0/49 have text-blind phase.

|case|rung|engine|status|correct|seconds|nodes|depth|singletons|
|---|---|---|---|---|---|---|---|---|
|0|H|A|CAPPED|None|598.005862917|4428|92|0|
|1|H|A|CAPPED|None|598.00414725|5203|65|0|
|0|TERNARY_R|A|CAPPED|None|598.014884625|6496|187|18|
|1|TERNARY_R|A|CAPPED|None|598.010515125|4553|195|43|

With the entire h map supplied, 0/2 naming-hidden plants qualify at the recovery threshold. The naming-hidden stage remains a computational wall on at least one exposed plant even with h supplied; this does not identify h as the sole bottleneck or prove mathematical non-identifiability.

## Replay and closeout

Independent literal physical replay passes for **10 full keys**, **11 prefix keys**, **64 enumerated keys**, **21571 emitted cells**. Fresh source regeneration replays **4 gate plants** and **8 nulls** byte-exactly; all4 reused binary/ternary development packets retain their original pins and pass physical replay. Historical and frozen science-code/actual-solver-input pins match; the ancillary null-packet path versions are documented below. All owned children are reaped, peak nonpreflight RSS **152.312MiB**, monitor faults0. The CP-SAT assertion is retained as a failed-control receipt. Bulk inputs/books/binaries/outputs stay ignored under generated/pp1191 with SHA/size manifest and replay commands.

Lane1 folds all available pending handoffs byte-for-byte, checks1189/1190 again, updates IDEAS/README/the existing research-map node, runs map tests and staged artifact budget, and commits/pushes every stage. No AGENTS growth, private fixture/scratch search, historical Eye answer, protected lane scientific read, other-clone write, game/Steam/saves/login/contact/external research post/global installation/other-process intervention/system or power change/event-log access. The owner98% plus proven equivalence rule remains unchanged.

Early close (new1960): **5331.4seconds remain**. C12 development and fresh-gate solves consumed seconds rather than their reserved caps. Every passing-encoding development row and mandatory H/ternary scaling row received its full requested cap. CP-SAT follow-up is forbidden by its failed-control drop; gate/actual-input routing follows the frozen powered rung; the first-control outcome fixes the prescribed comparison branch. No extra guessed-crib Eye campaign or repeated capped solve is authorized merely to spend the remaining budget.

Verification correction: I reused four gate-null packet filenames for the later solver specifications. The actual sealed solver inputs and outputs remain untouched. The verification-only [adapter](../scripts/pp1191_regen_adapter.py) reconstructs and archives every original null packet against its immutable pre-solve SHA/size seal, and proves both builder export and actual solver ciphertext equal that original packet. [Version receipts](../results/phaseprop_1191_20261108/NULL_PACKET_VERSIONS1191.json) preserve both versions; no key, budget, source law, result or grade changed. The original failed verifier and its receipt remain preserved. A one-line report whitespace check was corrected before delivery.

The [C12 menu request draft](PHASEPROP_C12_MENU_DRAFT_20261108.md) includes a passed anonymous-class certificate at the actual public-phase first cells; the class indices are variable names, not proposed plaintext. [Explicit gate equivalence certificates](../results/phaseprop_1191_20261108/EQUIVALENCE1191.json) link both legal physical keys to the identical ciphertext for every recovered gate plant.

NEXT: Test early MRV branching on shared naming domains in PHASEPROP, with fresh ciphertext-only synthetic plants and exact controls before any new Eye run.
