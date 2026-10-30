# N11 constraint discovery without random base draws — step476

**Verdict: NO_DISCOVERY_GAIN.** The separate CP-SAT encoder passes **12/12 exhaustive tiny controls**, but finds **0 classes on either N11 pilot packet**, discovers the planted class **0/2**, and completes **0/2 catalogues**. Development **NOT RUN/8** and fresh rung **NOT RUN/4 plants +2 nulls**, under the binding power stop. No readable unknown text appeared; all inputs and outputs use anonymous synthetic symbols. No Eye input was read, hashed or fitted, and no owner recovery-gate credit follows.

Owner/orchestrator Tier1, lane1. Conservative start **2026-10-30T04:03:24Z**, four-hour monotonic awake cap. The research checkpoint, including supplied-component diagnostics, is **04:14:00Z**, **636.393s** elapsed; final preservation audit is **04:14:35Z**, **671.271s** elapsed. Closeout remains charged to the same cap. One computational worker at a time, numerical threads1; controlled workers lower their own priority. The initial1.8s development smoke test preceded worker priority lowering. All new task, temporary, cache, compiler and bulk writes are repository-local. [Clock](../results/ciphertext_only_n11_constraint_discovery_20261030/CLOCK.jsonl), [start](../results/ciphertext_only_n11_constraint_discovery_20261030/START.json).

## Stage0: regression and certified discovery bound

All **19/19**349 pins, **4/4**425 adapter pins and **10/10**463 freeze pins match. The missing lane1 archived349 binary is read only at its exact lane5 path. All eight development packets **425200000–007** regenerate to their recorded input SHA256s. No frozen349/425/463 file is edited. The diagnosis checkpoint is **04:05:40Z**,136.527s after start, within the30-minute stage cap. [Regression](../results/ciphertext_only_n11_constraint_discovery_20261030/REGRESSION.json), [historical manifest](../results/ciphertext_only_n11_constraint_discovery_20261030/SOURCE_MANIFEST.json).

The diagnostic uses only exposed002/006. For each, enumerate every effective two-swap permutation T0, reconstruct S from the planted U0=S∘T0, and retain S iff every planted effective action Uj also factors through a legal two-swap Tj. This exhausts the **same-effective-action, same-reader subfamily**, not all observationally equivalent actions/readers. There is exactly **one S and seven F extensions** in that subfamily for each packet. Every extension has the identical effective actions, plaintext and ciphertext. Anonymous alphabet alignment adds no extra bases; reader subsets are counted once.

The total proposal base space, conditional on containing the first ciphertext label, is `C(10,3) C(7,1) 11! = 33,530,112,000`. Thus the number of bases that can reach the planted class is certified in **[7,33,530,112,000]**. This broad interval explicitly leaves alternative effective-action/read sets unresolved. Its lower bound is constructive; its upper bound is the full base space.

For the seven-base subset the actual nonuniform TC proposal mass is exactly
`72579565371508206807176008063683312210644383 / 5670000000000000000000000000000000000000000000000000`, or **1.2800628813e−8 per draw**. Its expected waiting time is **78,121,162.217 draws** for either packet. Since the full planted class may admit additional bases, its true expected draw count is certified only in **[1,78,121,162.217]**. The78.1million figure is an exact subset expectation and an upper bound on the full-class expectation, not an estimate that all other equivalent bases are absent.

| Packet | Exact same-U bases | Expected draws to that subset |463 v5 draws/native second|Expected native seconds to that subset|
|---|---:|---:|---:|---:|
|425200002|7|78,121,162.217|8.239795|9,480,959.616|
|425200006|7|78,121,162.217|71.806979|1,087,932.724|

These are descriptive proposal-law expectations at historical measured throughput, not runtime forecasts for the new solver. No uniform-base assumption is used. [Exact count, probability and certified bounds](../results/ciphertext_only_n11_constraint_discovery_20261030/BASE_DIAGNOSIS.json).

## Stage1: independent encoder and soundness

The new tree uses OR-Tools CP-SAT9.15.6755. S is an unknown permutation; reader sites R are unknown and distinct; each per-letter T is an unknown effective composition of exactly two transpositions, including repeated swaps. Unknown plaintext letters choose U=S∘T at every step. Every body resets its deck, emits the ciphertext card at its reader site, then updates by that U. The full frozen no-double condition is enforced for every letter and every reader. F is existentially eliminated from discovery because any reader set extends to F and every admitted TC recipe and shuffle has strictly positive prior. Witnesses restore a legal F and ordered swap recipe.

The source constraints encode the prescribed first-divergence tree, block-edit choices, injective fork labels and four-copy motif equalities with the column6 edit exemption. All noisy background factors are positive. For support only, a longer allowed motif witness can be truncated to the minimum allowed length at the same legal starts; that minimum length is itself a term of the original source mixture. Thus existential minimum-length motif constraints describe the exact union of supported texts, while **scoring still calls the unchanged full Fraction source function**, summing all original lengths and geometries.

A restricted-growth plaintext string fixes the global alphabet gauge: first letter0, and each subsequent letter at most one plus the previous maximum. R is unsorted in the constraint model. Every alphabet orbit has exactly one such plaintext. Blocking its whole canonical plaintext excludes every key/source witness for precisely that physical class. Discovery never blocks a raw key.

Every constraint solution has positive frozen source probability and a legal physical witness. Conversely every positive-source physical class can relabel its letters canonically, choose its original source witness, and satisfy every constraint. Therefore **at solver completion the class set equals the unlimited positive-source catalogue**. Completion means an INFEASIBLE response after the last class block; no independent machine-checked UNSAT proof certificate is claimed.

A complete class list alone does not determine its posterior weights. A separate fixed-text, source-free all-solutions enumeration sums the full effective-key fibre, analytically marginalizing F and ordered swap recipes with the unchanged exact legal-action normalizers. Its auxiliaries are deterministic once the key and fixed text are supplied; unused reader labels are ordered to remove their residual gauge. It uses no raw-key blocking clauses. Both discovery **and every fibre** must finish before the posterior is called full. [Proof, exact mass argument and scope](../results/ciphertext_only_n11_constraint_discovery_20261030/DESIGN.md), [encoder](../results/ciphertext_only_n11_constraint_discovery_20261030/encoder476.py), [fibre integration](../results/ciphertext_only_n11_constraint_discovery_20261030/mass476.py).

Stage1 checkpoint is04:08:25Z, before the exhaustive suite. The clock was read at04:05:44Z before encoder implementation; that tool clock read is not a separate JSONL row. No random base draw or planted answer enters the discovery encoder.

## Stage2: exhaustive tiny controls

The twelve unchanged463 cases use seeds463000000–011, N6/N7, A3, one-swap actions and nine11-cell bodies. Cases008/009 are the unchanged matched nulls. The independent frozen v4 reference enumerates all223,200 bases across the suite. Its emitted files reproduce every recorded463 reference hash exactly.

**12/12 positive class sets**, **12/12 exact Fraction posteriors**, and **12/12 complete sets of maximizing98% ball centres** agree. All **12/12** solver catalogues end with INFEASIBLE after the last canonical-class block. Both null catalogues are empty. There are **28 positive class occurrences**, with **28 independently completed effective-key fibres**. Every solver class witness, every fibre key and all388 frozen-reference witness terms physically re-encrypt. Exact fibre masses match the independently reconstructed reference masses, rather than borrowing reference weights for selection. Total stage time is **31.031s**. [Controls](../results/ciphertext_only_n11_constraint_discovery_20261030/TINY_CONTROLS.json).

## Stage3: freeze and binding power pilot

Code, source references, proof, budget and stopping rule are sealed at **04:10:30Z**, before either pilot. Each pilot receives **one60s native solver seed**, equal to463's nominal per-seed budget. The measured construction/replay overhead is0.112045s. Its whole-pipeline allowance is `ceil(1.25 × (60+.112045)) = 76s`. Both measured pilot pipelines finish inside76s. Native solver wall time includes CP presolve and may slightly overshoot its internal check.

The gated development/rung protocol reserves four60s discovery seeds plus a separate60s allocation shared by exact key-fibre integration, and measured overhead plus25%, giving a **376s whole-pipeline cap**. This additional exact-weight allocation is explicit and is not charged as a historical463 discovery seed. Discovery stops early only on complete enumeration. A clean null needs no fibre integration and can finish all four discovery seeds within this allowance. No selection is returned when any discovered fibre is incomplete. The measured tiny overhead is an allowance, not a guaranteed N11 scoring forecast; the outer cap remains binding. No such development or null pipeline was run. [Protocol](../results/ciphertext_only_n11_constraint_discovery_20261030/PROTOCOL.json), [freeze](../results/ciphertext_only_n11_constraint_discovery_20261030/FREEZE.json).

|Packet|Native seconds|Positive classes|Planted class|Catalogue complete|Conflicts|Boolean propagations|Integer propagations|
|---|---:|---:|---|---|---:|---:|---:|
|425200002|60.020478|0|Absent|No: UNKNOWN|165,931|544,764,867|186,895,648|
|425200006|60.509596|0|Absent|No: UNKNOWN|150,154|522,450,182|202,678,358|

Both outputs are sealed before pilot grading. Stage0 had already used these two exposed answers for the explicitly requested base diagnosis, so this is dataflow withholding in an exposed development study, not new blindness. The input-only worker reads no evaluator answer. Planted discovery is **0/2**, completion **0/2**, positive classes/native second **0**, versus463 v5 **5.6715** (the requested rounded gate baseline5.67). None of the three power conditions passes. These empty timed catalogues are **not** proved empty posteriors or model exclusions. The research stops at **NO_DISCOVERY_GAIN**. [Pilot](../results/ciphertext_only_n11_constraint_discovery_20261030/PILOT.json), [output seals](../results/ciphertext_only_n11_constraint_discovery_20261030/PILOT_OUTPUT_SEAL.json).

### Where search stalls

Each N11 model has **13,684 integer variables**, **14,896 constraints**,13,026 element constraints and a6.64MB text model. Deck states and action-selected transition lookups contribute5,929 variables each, **86.66%** of the unexpanded variables together. Packet002 expands to156,616 presolved variables and finishes with241,866 Boolean variables; its search starts at4.23s. Thus the pilot actually searches, rather than spending its entire cap constructing or presolving the model. No class is found after316,085 total conflicts and1,067,215,049 Boolean propagations. Conflicts per found class are undefined because the denominator is zero.

A post-seal, descriptive supplied-component diagnostic on exposed002 uses a fixed5s allowance per group. Supplying S+R still returns UNKNOWN during presolve at5.012s. Supplying the effective actions U solves in **.341870s**, supplying the full plaintext solves in **2.710530s**, and supplying the full key solves in **.084026s**. Every returned diagnostic witness is independently replayed and Fraction-scored. These stronger-oracle probes earn no discovery or gate credit. They point to the coupled unknown action/trajectory/source variables as the practical bottleneck; they do not isolate a causal per-variable hardness ranking. In particular, S+R's5s presolve timeout cannot be compared as equal search effort to the successful probes.

The plaintext-supplied witness has different S and effective actions from the plant while reproducing its entire canonical plaintext, so the original seven-base subfamily is demonstrably not exhaustive. Its stage0 bounds remain conservative. The first diagnostic pass retained only statuses; its receipt remains ignored. The diagnostic was rerun to persist and physically validate all three returned witnesses before closeout. The frozen pilot, its outputs and verdict were unchanged. [Stall diagnostics](../results/ciphertext_only_n11_constraint_discovery_20261030/STALL.json), [model sizes](../results/ciphertext_only_n11_constraint_discovery_20261030/PREPARATION.json).

## Stop, preservation and delivery

**Development: NOT RUN/8**, rather than0/8. **Fresh rung: NOT RUN/4 plants +2 nulls**; no fresh packet is generated. N7/N9/N11 completion scaling and N13 are not run because the preceding gates fail. Historical425 development remains0/8, and463 pilot discovery remains0/2; no historical result is regraded. [Development stop](../results/ciphertext_only_n11_constraint_discovery_20261030/DEVELOPMENT.json), [rung stop](../results/ciphertext_only_n11_constraint_discovery_20261030/RUNG.json).

The final audit checks all23 older pins,10 step463 pins,6 task freeze pins, eight regenerated inputs, two pilot seals,28 tiny class witnesses,28 exact fibre witnesses and three supplied-component witnesses. Packets, answers, catalogues, CP models, logs, reference TSVs and binaries remain ignored, with byte sizes and SHA256s. [Audit](../results/ciphertext_only_n11_constraint_discovery_20261030/AUDIT.json), [bulk manifest](../results/ciphertext_only_n11_constraint_discovery_20261030/GENERATED_MANIFEST.json), [reproduction](../results/ciphertext_only_n11_constraint_discovery_20261030/REPRODUCE.md).

Lane1 folds pending handoffs verbatim into IDEAS and deletes the pending copies, updates the five-sentence daily summary and README, and rebuilds/tests the existing research-map node. Administrative handoffs supply no new validation to476. No AGENTS growth, Eye/private-fixture/historical Eye-answer access, game/saves/login/download/install/contact/external research posting, other-clone write, unrelated-process intervention, settings or power/event-log access occurs. No SIGNAL, Tier2 promotion, actual-input authorization or recovery-gate credit follows.

Delivery rebase folds **four** received handoffs468/470/472/474 verbatim, retaining their failed-control, incomplete-recount and descriptive-scope qualifications. This is administrative only and changes no476 scientific result. [Delivery receipt](../results/ciphertext_only_n11_constraint_discovery_20261030/DELIVERY_REBASE.json).

NEXT: Replace the full deck tableau with lazy inverse-card path constraints, retaining exact tiny catalogue and posterior controls before a new N11 power pilot.
