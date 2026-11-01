from common801 import *
from collections import Counter

def build_note(cat,native,pilot,controls,replay,order):
    return f'''# Donor context theorem — step801, lane3

**THEOREM_COMPLETE for the quantified interval criterion, component-incidence identity and degree-only counterexample family below. Native lift status is separate. No readable Eye text was sought or produced.** This is synthetic theory and a complete finite catalogue, not another source census or a recovery experiment.

Catalogue: **{cat['evaluations']} evaluations / {cat['constructs']} constructions**. All runs, edge categories, forced/literal component partitions and R/J/M agree with an independent implementation. Every one of the24 category orders is tested on every graph. Native: **{native['certificates']} certificates / {native['witnesses']} named witnesses**, each at L24,s0 ands3, independently replayed. [REPLAY.json](../results/donor_context_theorem_20261101/REPLAY.json) records the empty reconstruction.

Start **2026-11-01T05:41:44Z**, hard deadline08:41:44Z, reserved delivery from08:11:44Z. UTC elapsed is charged awake on the supplied never-sleeping Mac. Stage checks and checkpoints are in [CHECKPOINTS.jsonl](../results/donor_context_theorem_20261101/CHECKPOINTS.jsonl). This task uses one serial numerical worker, one-thread libraries, unchanged754 -I -S -B bootstrap and non-login pipes. Own-handle signal forwarding and wait4 collection passed before pilot. No Node was needed.

## Definitions and exact scope

Bodies are finite strings x_i, with zero-based clocks. Use distinct body pairs i<j, never within-body pairs. For offset delta!=0, the clipped diagonal domain is D=[max(0,-delta),min(n_i,n_j-delta)). Its maximal literal equality intervals [e,f) satisfy x_i[t]=x_j[t+delta] throughout and cannot extend inside D. For integer L>=1 and s>=0, set T=L+s. Detect iff f-e>=T, then retain [e+s,f). Thresholding precedes trimming. The first and last body boundaries count as maximal boundaries.

Each retained t creates an undirected edge ((i,t),(j,t+delta)). Nonsingleton connected components are literal position classes. R counts their positions; J counts the classes. M counts retained intervals per (i,j,delta), merged only when overlap has positive length; touching endpoints do not merge. M is not R-J: one length-three degree-two copy has R6,J3,M1. Our largest field is zero when no nonsingleton class exists; the historical convention is max(1,largest). Both conventions are compared explicitly in native replay.

A normalized book is a specified finite character string B. A donor k carries book ID b_k and interval [q_k,q_k+ell_k). An occurrence writes donor column u at clock p+u with letter B[q_k+u], clipped to the physical body. Writes are ordered. Final provenance pi(i,t) is the **last** surviving write, retaining donor ID, book/coordinate, column and write ID; untouched base positions have their known base role. Missing metadata is UNKNOWN. If the same donor ID is reused, its book interval is consistent. Equal literal output does not identify a donor or any provenance.

Protected openings and their first differing clocks are verified separately. The local no24 rule prohibits a same-clock equal24-window whose start is strictly after the pair's first differing clock. Zero offsets contribute no shifted edges, including openings and later returns. A shifted edge can coexist with either a pass or failure of no24. Trimming s3 cannot legalize a forbidden untrimmed same-clock24 run.

The historical source definitions are resolved only through the three requested notes and their exact manifests. [INPUT_ALLOWLIST.json](../results/donor_context_theorem_20261101/INPUT_ALLOWLIST.json) and [EXTRACTION.json](../results/donor_context_theorem_20261101/EXTRACTION.json) retain paths, hashes and definition locators. Only the historical observer's three pure functions are relocated by AST; no historical main, import-time write, clock, key/cipher/solver or source-population runner is executed. The pre-exposure observer seal is retained. No natural book or historical accepted/rejected source population is reread.

## Universal context criterion

Fix any final, contiguous aligned interval I=[a,b) whose equality is certified, whether by one surviving donor's equal columns or by the overlap of normalized-book coordinates of different donors. Let alpha be the maximal number of equal positions immediately left of I within D, and beta the analogous number to its right. In final bodies the unique maximal equality interval containing I is

    E=[a-alpha,b+beta).

**For every finite body tuple, every legal last-write plan, every such I, and every L>=1,s>=0, I is contained in a detected untrimmed run if and only if delta!=0 and (b-a)+alpha+beta>=L+s.** Its retained donor-position contribution is exactly

    I intersect [a-alpha+s,b+beta) = [max(a,a-alpha+s),b),

interpreted as empty if the lower endpoint reaches b. Thus a short donor interval can promote a run yet itself be completely trimmed. Context changes both threshold eligibility and the trimming origin. The formula also covers a long donor interval whose previously discarded prefix becomes admitted because the literal run starts earlier.

Proof: a certified equality interval has no internal mismatch. Maximal left/right extension stops precisely at a mismatch or D's endpoint, so E is its unique maximal equality component on this diagonal. The observer definition gives the displayed iff and intersection directly. No probabilistic premise is used. Clipping changes D and the surviving I. Overwriting requires recomputing the final provenance islands before applying the statement: a destroyed historical interval supplies no certificate. A matching overwrite can preserve E while splitting a former forced interval; an unequal overwrite splits E too. Different donors' book-overlap intervals pull back by t=p_k+(q-q_k); their alignment offset is (p_l-q_l)-(p_k-q_k). Repeated coordinates are allowed, not independent samples.

For each maximal final interval with constant donor ID and affine equal columns, keep its own trimmed edges only if its untrimmed length>=T. Their union is F, the forced donor-only graph. F is a subgraph of the literal graph because its maximal literal extension starts no later. Classify remaining detected position edges as C (same donor/column admitted by literal context), B (different donors at the same book coordinate), O (other literal, including residual, cross-role and periodic/different-coordinate matches), or U (missing provenance at either endpoint). These are disjoint descriptive labels under this declared priority. A whole run/component can contain several labels. They are not exclusive causal explanations; U is never reassigned to a convenient cause.

## Exact incidence identity and counterexample family

Form every component of F on the **entire** finite position set, including isolated positions. Contract each to a node weighted by its number of positions. Add incidence edges induced by every certified C/B/O/U edge. Then each final literal component is exactly the union of forced blocks in one incidence component, and its size is the sum of those weights. Proof: contraction preserves precisely the paths between blocks; expansion recovers them, with disjoint vertex sets. This is an exact verifiable identity and a bound when only an edge superset is known. It handles repeated book coordinates, clipping, overwrites and arbitrary transitive joins; a donor-degree cap alone omits these incidence links.

For a scaling counterexample, fix T=L+s and a synthetic interval W of length T. Choose W and a separator so every adjacent character in U=W+separator differs; the uppercase alphabet plus space suffices. For native T24 or27, examples of six-word W are six copies of `ABA `, or three `ABA ` followed by three `ABAB `, with separator `C `. Regard the final trailing space as an internal book coordinate, followed by another word in the synthetic book. For any integer k>=1 and opening length p>=0, set

    x_0 = O^p D U^k
    x_1 = O^p E F U^k.

Use O,D,E,F outside U's letters. Assign donor r (r=0..k-1) to the W occurrence in each body, with **all k donors reading the same book interval**. Every donor has degree two and one occurrence per body; F has largest two. The first fork is p. After it, the only initial comparison is U's first letter against F, then all same-clock comparisons are adjacent characters in U, hence unequal. No24 holds for every k, indeed there is no post-fork same-clock equality.

All cross-body W starts differ by 1+(r-r')*len(U), never zero. For every column u>=s, the k positions in each body are joined to all k in the other body by qualifying W runs. Maximal extension can only retain additional positions: each such column lies at least s after its occurrence start. Therefore a literal class has **at least2k positions**, while forced largest remains two. Letting k grow proves there is no finite bound depending only on donor degree, even with two bodies, legal forks and no24. Periodic/transitive extra joins cannot weaken this lower bound.

Assumptions versus actual primitives: repeated normalized coordinates, copying, clipping, protected openings and no24 match the supplied primitives. General last-write/overwrite handling is broader than the selected781 factories, whose suffix streams append without interior overwrites. The scaling family varies donor count and body length; actual circulation/record menus have fixed four/three donors and fixed native lengths. It does **not** assert unbounded size inside those fixed menus or positive probability under their natural-book laws. The native supplied geometry below supplies a finite compatible degree-two/literal-four example. Neither that example nor the family measures the frequency of this mechanism.

## Partial information and order dependence

An equivalent observer generates every equal T-window and keeps its last L aligned positions. The union over sliding windows equals each maximal run's retained [e+s,f). This is the independent validator's algorithm and also gives a completion bound. With known letters and independent unknown residual positions, put a window in the lower graph when all its equalities are known; put it in the upper graph when its equalities have at least one completion consistent with the fixed letters. Every completion graph lies between these graphs. For shared symbolic variables, check feasibility by equality closure and reject conflicting fixed letters; individual unknown positions are the special case exercised here.

Contracting lower components and adding all upper incidences bounds every completion's largest class and R by the corresponding weight sums. It can be useful: masking four context letters gives largest in[0,2], R in[0,54] at s0 and[0,48] at s3. The upper component size two certifies that no completion can merge more positions into one class. Existence of a nontrivial class remains unresolved. Unknown provenance is separately retained as U in the observed graph; the completion exercise additionally withholds those letters. The possible-edge union need not have one simultaneous realization. No24 is omitted in this conservative upper graph, so adding it can only reduce possible completions. J and M have no analogous edge-monotonic endpoint bound.

All final edge sets, category counts, R, J and M are invariant under the order of category addition. Total increments telescope to those totals. Per-category R/J/M increments can depend on order. In particular J can decrease when two existing classes merge. For M, intermediate masks are represented by their maximal contiguous selected-support intervals on each original diagonal, then the same strict-overlap reducer is applied. At the full union these are exactly the original literal intervals. This explicit intermediate convention matters: M is not a function of a component partition, and splitting a certificate at an artificial provenance boundary must not silently define a different final M.

The native shared construction illustrates F-first R/J additions108/54 followed by B additions0/-27; B-first contributes108/27 followed by F additions0/0 at s0. In the context witness, C-first creates one interval and O adds zero; O-first creates two separated intervals and C adds minus one by bridging them. These are bookkeeping differences, not unique causal allocations. The complete tiny catalogue has {order['any_order_dependence']} order-dependent evaluations; metric-specific counts are in [ORDER_SUMMARY.json](../results/donor_context_theorem_20261101/ORDER_SUMMARY.json).

## Instrument, frozen catalogue and prospective budget

The brute-force start-pair observer was written and shell-hash sealed before historical observer implementation exposure. The independent validator reconstructs last writes separately, enumerates T-windows, uses a separate DSU and classifier, and compares every run, edge and component. The complete construct/provenance/observe/classify/JSON/finalizer/renderer/parser/validator rehearsal precedes the pilot. Controls cover L-1/L, L+s-1/L+s, zero offsets, disjoint/overlapping/touching intervals, clipped tails, matching overwrites, periodicity, shared coordinates, residual-only/mixed joins and incomplete provenance.

Controls: **{controls['fixtures']} fixtures / {len(controls['mutants'])} rejected mutants / {controls['finalizer_states']} finalizer states**. Rejected consumers include degree-as-literal-cap, omitted context, wrong-end trimming, M=R-J, unique category causation, stale overwrite metadata and forced assignment of missing provenance. Each rejection reaches FAILED_CONTROL through the actual serialized first-match rule. Label precedence is FAILED_CONTROL; CONTROL_ORDER_MISSED; INPUT_LIMITED/INCOMPLETE; INSTRUMENT_WEAK/PILOT_TOO_SLOW; THEOREM_COMPLETE; THEORY_PARTIAL.

One pre-seal fixture-construction error was caught while building this instrument: the missing-provenance marker lay at a position discarded by trimming, so that intended mutant had no retained U edge. The failed own child and original code are preserved. Moving the marker to a retained position changes the fixture, not an observer/scientific output; the entire rehearsal was then rerun before DOMAIN_FREEZE or any pilot. No literal/provenance oracle discrepancy occurred, no frozen outcome was regraded and no required check was late. This development repair is explicit in [REPAIRS.json](../results/donor_context_theorem_20261101/REPAIRS.json); it is not a cure of793/781's historical order. Two optional historical helper filenames were absent; all needed implementations were built locally, so neither blocked a stage.

The prospective domain is every binary normalized book of length4, every pair of binary length4 base bodies, and six fixed donor plans; plus every binary length3 book, every triple of binary length3 bodies and three plans. Plans include empty, copy, short copy, shared coordinates, clipping and overwrite. Each construction is evaluated at (L,s)=(3,0),(3,1),(4,0),(4,1). Counts are16*16^2*6=24576 two-body and8*8^3*3=12288 three-body constructions, retaining duplicate outputs as distinct plan/base units. The freeze predates outcomes. Pilot uses the first book in each slice, without outcome selection.

Pilot **{pilot['evaluations']} evaluations** took **{pilot['elapsed_seconds']:.6f}s**. It detects planted context/shared joins and passes the complete faulty-consumer rule. Factor2 allocation for full enumeration plus independent empty rebuild was **{pilot['forecast_full_plus_empty_factor2_seconds']:.6f}s**, below the2400s catalogue-stage allowance and leaving native work plus1800s delivery reserve. Full enumeration took **{cat['elapsed_seconds']:.6f}s**; independent empty enumeration took **{replay['catalogue']['elapsed_seconds']:.6f}s**. Their measured sum is below the frozen allowance. No census, source regeneration or solver search was started.

The nonzero-offset length bound makes all three-body slices and all but the two-body L3,s0 slice empty. This is a limitation of the deliberately small frozen domain, not evidence that the underlying mechanisms are absent. Larger threshold/trimming boundaries are supplied controls and native certificates, not retrospectively added catalogue units. There is no empirical frequency or population inference from these finite counts. In the nonempty slice, context edges occur in7168 evaluations, shared-coordinate edges in6144, forced/literal partitions differ in10880 and mixed/order-dependent evaluations number8704. The rows below sum R/J/M over each complete slice; largest is the slice maximum, not a pooled graph.

<!-- CATALOGUE_TABLE -->
{render(cat['rows'])}<!-- END_CATALOGUE_TABLE -->

## Native certificates and separate lift status

All eight witness names were fixed before construction. Their nine body lengths and36 pairwise opening lengths are extracted as constants from the allowlisted source definition; bodies total1027 positions. Every construction preserves that exact opening tree and protected first forks. Five named witnesses (ten settings) pass no24 and the structural copy/clip geometry. They are supplied synthetic geometry, not a new word-source recipe or a positive-probability assertion for either selected natural-source law.

CONTEXT_SHORT uses a23-character donor, two matching characters on each side, and an exact27-run at offset5; at s3 one donor character is trimmed. CONTEXT_BREAK preserves donor degree, intervals, lengths, positions and openings while changing those context letters; detection disappears. CLIPPED_CONTEXT leaves23 donor letters at the first body's tail; four left context letters suffice, including at s3.

SHARED_TWO has two degree-two donors at the same normalized-book coordinates, with starts40/45 and50/55. It has27 size-four classes at s0,24 at s3, and M6. COORDINATE_BREAK changes the second donor's book interval to a different synthetic passage of the same length; its forced graph is unchanged, but classes have size two and M2. Thus matching degree/length geometry alone cannot certify the literal cap. These two matched comparisons preserve the local no24 law and all native lengths/openings.

OVERWRITE_CONTEXT changes final provenance without changing the letter: the former27-donor interval splits into12 and14 donor islands, so forced edges vanish and context/shared certificates explain the literal run. It passes no24 but **does not lift to the selected append-only primitives**. PERIODIC_BOUNDARY has largest80/74 at s0/s3 and fails no24, so it supplies no lawful native lift. These are explicit boundary failures of the named constructions, not impossibility proofs about every overwrite/periodic design. No finite-menu miss is relabelled impossible. UNKNOWN_RESIDUAL preserves four missing labels; its two rows are INPUT_LIMITED/INCOMPLETE, without changing the theorem's partial-information quantifier.

<!-- NATIVE_TABLE -->
{render(native['rows'])}<!-- END_NATIVE_TABLE -->

Each certificate stores complete synthetic inputs, final provenance, maximal runs, exact literal/forced classes, category edges, no24 result and completion bounds in ignored generated storage. Independent replay reconstructs every plan, checks every certificate and compares the safely extracted historical observer too. [NATIVE.json](../results/donor_context_theorem_20261101/NATIVE.json) is the compact summary; [GENERATED_MANIFEST.json](../results/donor_context_theorem_20261101/GENERATED_MANIFEST.json) supplies hashes/sizes and [REPRODUCE.md](../results/donor_context_theorem_20261101/REPRODUCE.md) gives empty-storage commands.

## Preservation and limitations

All allowlisted historical bytes are unchanged. The complete tiny catalogue and native certificates rebuild in empty task storage; rendered tables are parsed and independently checked. Every own descendant is collected, including the failed pre-seal rehearsal. No startup stall or uncollected replacement occurred. Task-local temp/cache/compiler paths are used; no process lookup, inherited-process investigation or signals occur. Shared IDEAS/README/AGENTS/map files and other pending handoffs are untouched.

Historical798/796 production remains0/9652 proposal observations and0/4096 accepted-source attributions, all UNKNOWN rather than observed zeros. Historical781 FAILED_CONTROL,793 CONTROL_ORDER_MISSED,796 FAILED_CONTROL and798 PILOT_TOO_SLOW remain unchanged. Companion bias, family odds and source probabilities are unmeasured; nothing here implies small unmeasured bias. No raw Eye read/hash/fit, private fixture/historical answer, natural-book acquisition, game/save/login, installation, contact, external research post, other-process intervention, system/power setting or event-log access occurred. No language recovery, cipher/key cohort, actual-message run, family points, key bits, cadence inference or recovery-gate credit is authorized or claimed.

## Five ranked unbuilt questions

These are proposals only; no follow-up or source census is authorized by this report. Ranking uses60 times subjective plausibility divided by estimated minutes, not evidential weight.

1. Prove an output-sensitive validator bound for interval/incidence certificates, retaining repeated coordinates and clipping, then test only these supplied certificates.25min,0.90,score2.16.
2. Define a canonical interval-ledger convention for partial category M and prove exactly which increments survive changes of representation.20min,0.70,score2.10.
3. Characterize the maximum shared-coordinate class under fixed donor count and native lengths with no24, using symbolic constructions rather than source draws.30min,0.70,score1.40.
4. Prove how the protected opening tree constrains completion bounds without treating zero-offset openings as shifted matches.35min,0.65,score1.11.
5. Characterize when individually feasible residual-window edges have a jointly realizable completion; supply a minimal incompatibility certificate.45min,0.65,score0.87.

NEXT: Prove an output-sensitive interval/incidence certificate validator bound on the supplied synthetic witnesses, without a source census.
'''

def deliver():
    checkpoint('stage5_delivery_before')
    cat=read(D/'CATALOGUE.json');native=read(D/'NATIVE.json');pilot=read(D/'PILOT.json')
    controls=read(D/'CONTROLS.json');replay=read(D/'REPLAY.json')
    assert cat['elapsed_seconds']+replay['catalogue']['elapsed_seconds']<=pilot['forecast_full_plus_empty_factor2_seconds']
    changes=Counter();observed=0
    with (G/'full/catalogue.jsonl').open() as f:
        for line in f:
            r=json.loads(line);observed+=1;anychange=False
            for k in ('R','J','M'):
                index=('R','J','M').index(k)
                varied=any(len({v[index] for v in alternatives})>1 for alternatives in r['increments'].values())
                changes[k]+=int(varied);anychange |= varied
            changes['any']+=int(anychange)
    assert observed==cat['evaluations']
    order=dict(evaluations=observed,metric_order_dependent=dict(changes),
        any_order_dependence=changes['any'],final_R_J_M_invariant=True,
        increments_telescope=True,M_intermediate_convention='maximal contiguous selected-support intervals')
    save(D/'ORDER_SUMMARY.json',order)
    save(D/'REPAIRS.json',dict(scientific_mismatches=0,post_freeze_value_changes=0,
      preseal_fixture_repair=dict(failed_log='generated/controls_0.log',collected='generated/controls_0.watch.json',
       preserved_code='generated/controls_preseal_bad_unknown801.py',
       defect='Unknown marker at trimmed position; intended U mutant unexercised',
       correction='Move marker to retained position, replay whole complete chain before freeze/pilot',
       historical_order_credit=False),optional_missing_helpers_built_locally=True))
    note=build_note(cat,native,pilot,controls,replay,order)
    path=ROOT/'notes/DONOR_CONTEXT_THEOREM_20261101.md';path.write_text(note)
    state=passing();assert finalizer(state)=='THEOREM_COMPLETE'
    save(D/'DECISION.json',dict(label=finalizer(state),state=state,
        native_status='FIVE_LAWFUL_GEOMETRIES; APPEND_ONLY_BOUNDARY; NO24_INCOMPATIBLE; UNKNOWN_PROVENANCE',
        no_population_claim=True,historical_production_unknown=True,recovery_credit=0))
    pending='''# Step801 lane3 Tier1 handoff

Context can extend a short surviving donor overlap into a detected literal run; the exact criterion and weighted component-incidence identity are proved, with a degree-two family whose literal classes grow at least2k while no24 holds. All147456 frozen tiny evaluations and16 native certificates independently replay, including matched context/coordinate controls; source production remains UNKNOWN and no readable Eye text or recovery credit is claimed.

|Tier|Question|Method|Result and limits|Evidence|
|---|---|---|---|---|
|1|801 context promotion|Final provenance islands plus maximal literal left/right extension; threshold L+s before trimming|THEOREM_COMPLETE: exact universal iff and retained intersection; clipped/overwrite boundaries explicit|notes/DONOR_CONTEXT_THEOREM_20261101.md; results/donor_context_theorem_20261101/DECISION.json|
|1|801 degree versus literal class size|Weighted forced-component incidence graph; legal degree-two scaling family|No degree-only literal cap; largest>=2k with two bodies and no24. Actual fixed donor-count/length menus remain bounded; no population claim|results/donor_context_theorem_20261101/THEOREM_FREEZE.md|
|1|801 complete synthetic catalogue|36864 constructions,147456 threshold evaluations; all24 orders and independent empty rebuild|All exact edges/classes/R/J/M agree;8704 order-dependent evaluations; higher threshold and three-body slices structurally empty|results/donor_context_theorem_20261101/CATALOGUE.json; results/donor_context_theorem_20261101/REPLAY.json|
|1|801 native certificates|Eight named witnesses at L24,s0/3, exact native lengths/opening tree; two matched comparisons|Context23+4 detected versus broken context absent; shared degree2 gives largest4 versus control2. Five lawful geometries, overwrite append-only boundary, periodic no24 failure, missing provenance UNKNOWN|results/donor_context_theorem_20261101/NATIVE.json|
|1|801 controls/order/preservation|15 fixtures,14 rejected mutants,128 first-match states before pilot; own-handle runtime control|Pre-seal trimmed-marker fixture error preserved and repaired before freeze; no scientific discrepancy or late required control. Historical781/793/796/798 labels unchanged; production0/9652 and0/4096 remains UNKNOWN|results/donor_context_theorem_20261101/CONTROLS.json; results/donor_context_theorem_20261101/PRESERVATION.json|

NEXT: Prove an output-sensitive interval/incidence certificate validator bound on the supplied synthetic witnesses, without a source census.
'''
    (ROOT/'notes/pending/step801_IDEAS_ROWS.md').write_text(pending)
    checkpoint('stage5_delivery_after')

if __name__=='__main__':deliver()
