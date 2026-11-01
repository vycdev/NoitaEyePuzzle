# Arithmetic explanation of first-return collisions

**COLLISION_CHARACTERIZATION_COMPLETE for the general hidden-run theorem and
the frozen finite graph; one erroneous decimal in the frozen proof is retained
and excluded from that claim.** The native162edges have the exact disjoint
partition **82+42+24+14=162**, with4788absent pairs. Exact alpha stays
**UNKNOWN,42..52**, with the historical capped search preserved. No readable
Eye text appeared, and no Eye input was read, hashed, reconstructed or fitted.

Step827/lane1, owner/orchestrator direction; queue995/821-Q2 and825-U1.
UTC start2026-11-01T12:57:00Z; hard end15:57:00Z; science cutoff15:27:00Z,
reserving the final30minutes. All elapsed time is charged awake. The
[proof](../results/first_return_collision_arithmetic_20261101/PROOF.md),
[protocol](../results/first_return_collision_arithmetic_20261101/PROTOCOL.md),
both algorithms, complete finalizer/renderer/parser/consumer, fault recipes and
runtime were sealed as **85e6de96ccb1e851028c2d2ab57024bd9780d376** before controls,
pilot or new graph outcomes. The known historical162/4788/42..52was disclosed;
this is not outcome-blinded. It uses no828/829input and starts none of the
ranked follow-ups. Interval/source-support/segmentation lines remain resting.

## The arithmetic reduction

For prime p, visible S={0,...,N-1}, N>=2, hidden H of size h=p-N, take a
nonzero step b and its modular inverse u. In the clock t=u*z mod p, adding b
is just advancing one clock position. Map only the hidden residues into this
clock and split them into maximal cyclic consecutive runs. A run beginning
at a with length L gives the visible shortcut

```
x = b(a-1) mod p  ->  y = b(a+L) mod p,  using L+1 raw hops.
```

This directly constructs every non-direct return. It examines hidden points,
not every visible start for every pair. Put shortcuts sharing(x,y) into one
bucket, then add the legal direct step delta=(y-x)mod p to that bucket.
Every bucket is a collision clique, with explicit hop counts and endpoints.
Conversely, two distinct steps cannot agree when both returns are direct,
so every collision belongs to one of these buckets. This proves both
directions without the finite census. It also handles any specified visible
subset; only the additional interval formulas require consecutive coordinates.

There are R<=(p-1)h shortcut records. A bucket has at most h shortcut steps,
because their first hidden points from the same x are distinct. Thus the total
number of pair/start/destination witnesses is
W=sum binomial(m+1,2)<=(h+1)R/2, where m is bucket multiplicity. Deterministic
hidden-clock construction costs O(p*h*log(h+1)+p*log p+W) arithmetic operations,
plus O(p^2) if every absent pair must also be emitted. These are arithmetic
operation bounds, not bit complexity. Dense hidden sets need not give a speed
gain. With h=0 there are no runs, all returns are direct, and no collisions.

For2h<p the consecutive interval gives a simpler classification. Small positive
steps s<h traverse the ordinary residue classes of H: for r=0,...,s-1,
L=1+floor((h-1-r)/s), x=N+r-s and y=(N+r+L*s)mod p. Negative small steps
reverse those arcs. For h<=b<=p-h every hidden point is isolated; each hidden
z gives x=z-b and y=z+b-p, with one hidden point between them. These formulas
were frozen and agree exactly with the general clock construction wherever
their premises hold in the declared domain.

At p101/N83 this is **306 small-step runs plus1188 isolated runs=1494**.
The frozen proof displays the correct expression2*sum(1..17)+66*18 but writes
its value as1188. That scalar is false. Both implementations, the separately
checked interval formulas and all sealed outputs report1494. The original
file and its hash remain unchanged; there is no post-pilot scientific repair,
rerun, reduced domain or regrade. The valid general proof and3156-record
full-domain bound do not depend on that erroneous evaluation. The
[retained error record](../results/first_return_collision_arithmetic_20261101/FROZEN_PROSE_COUNT_ERROR.md)
also records the scope of two theorem-overclaim controls. This completion does
not certify every assertion in the frozen prose.

## Why there are162edges

The endpoint buckets have the following exact multiplicities. A bucket with
m shortcut steps also contains its one direct step and contributes
binomial(m+1,2) pair/start/destination witnesses.

|Shortcut steps m|Buckets|Shortcut records|Collision witnesses|
|---|---:|---:|---:|
|1|1322|1322|1322|
|2|58|116|174|
|3|8|24|48|
|4|8|32|80|
|Total|1396|1494|1624|

Several witnesses can support the same step pair. The pre-frozen edge signature
uses the set of hop-length categories over all its witnesses; the native graph
happens to have only singleton signatures. Thus the following classes are
disjoint, not overlapping tallies chosen after inspection.

|Edge class|Raw hop counts|Distinct step pairs|
|---|---|---:|
|DIRECT_SINGLE|1 and2|82|
|DIRECT_LONG|1 and at least3|42|
|SINGLE_LONG|2 and at least3|24|
|BOTH_LONG|Both at least3|14|
|Total||162|

Two distinct two-hop steps cannot share an endpoint from the same start,
since2b=2d mod odd p implies b=d. Long-run/long-run conflicts matter: at
x81, steps2 and4 both return to0 after10and5raw hops respectively. The
claim that every collision includes a direct return is therefore false.
Likewise step1 from82 takes19raw hops to0, refuting a universal two-hop bound.

The complete output retains every absent pair and all1624native collision
witnesses, not just the first one. This exact bucket construction and disjoint
count sum explain the162edge graph; the finite totals do not prove the
general theorem. No new alphabet menu or independence optimization was run.

## Fixed-set symmetries

Reversing a raw cycle before deletion reverses the visible cycle, so
F_{-b}=F_b^{-1}. A collision x->y becomes y->x for the negated pair.
Reflection R(z)=N-1-z mod p preserves this fixed S and H and changes addition b
to addition -b. It therefore transports the witness to(Rx,Ry) for the
negated pair. Combining gives(Ry,Rx) for the original pair. Every witness
image and every explicit step-pair orbit is authenticated in the consumer.

Nonzero coordinate translations do not preserve a nonempty proper fixed S
in a prime cyclic group: translation invariance would include the whole
p-cycle. Translating the set as well gives an isomorphic different coordinate
description. Supplied arbitrary visible names conjugate the maps and preserve
equality, but do not preserve literal modular arithmetic in those names.
No broader fixed-S multiplier symmetry is claimed.

## Complete validation, controls and limits

Exactly29cells: p5,7,11,13 with every N=2,...,p-1, and p101/N83. Each full
observer covers **9920map states,6174pairs,418716pair-state comparisons**.
The small cells contribute28cells/1620states/1224pairs/7866pair-state checks;
native contributes8300/4950/410850. Total shortcut records2122, witnesses2750,
edges710and absent pairs5464 across all29cells. The sparse predicate and
independent observer agree on every record. The observer constructs each raw
j*b mod p cycle, deletes hidden positions, then examines every pair/state
without an early stop. No other prime or hidden-set sweep ran.

Controls completed before the cold pilot: **12isolated faults rejected**, two
explicit false arithmetic assertions refuted, baseline cross-observer agreement
and two legal supplied-name companions accepted. There were18small-fixture
routes, no full native control build. Faults cover skipped hidden hops,
reversed modular order, illegal0, missing absent pair/state, fabricated
destination, false fixed-S translation, nonconsecutive interval overclaim,
cap called exact, suppressed discrepancy, changed classification and changed
report. Interface-only faults are identified in
[CONTROLS.json](../results/first_return_collision_arithmetic_20261101/CONTROLS.json).
The translation mutation changes supplied destinations, rather than testing
a fully conjugated translation with forged set metadata; the nonconsecutive
fixture deliberately misstates its coordinate set. Both change witness tables,
but neither gives a broad theorem-verifier sensitivity claim. Naming checks
explicitly conjugate and canonicalize supplied names and earn zero sensitivity
credit. This is algebraic sensitivity, not statistical family power.

Cold pilot rebuilt all4950native pairs/all83states with both algorithms and
the production route, rejected both false arithmetic assertions with actual
witnesses, and compared complete bytes. Worker CPU **0.438759seconds**;
factor-two inclusive forecast **463.594886CPU seconds<600**. Main and separate
empty rebuild then produced **242140identical semantic/report/consumer/decision
bytes**, sealed before either opened the other's output. There are exactly
four physical catalogue builds: pilotA/B and full mainA/rebuildB;36440map
states total. Consumers verify stored run coverage/maps and every pair/state
without constructing another physical catalogue. No inverse catalogue ran.

General bounds allow3156runs/22432witnesses per complete domain and16MB per
route. Actual compact full object/report/consumer/decision bytes are242140per
route; bulk remains ignored and is pinned in the manifest. Consumer scans,
controls, pilot, both builders, comparison, historical adapter and delivery are
all charged. The original scalar error is the only new scientific discrepancy;
there were no failed process attempts, source repairs, startup stalls or relaunches.

Only after both new seals and exact comparison were825's REGENERATE.md and
its named history825.py inspected for paths. That adapter identifies the
committed821 GRAPH.json plus825 SUMMARY/HISTORICAL_COMPARISON fields;825
has no separate committed GRAPH.json. New projection matches **all92540graph
bytes,8300map values and4950edge/absence records** and the825summary fields.
825's pre-pilot diagnostic repair and comparison-adapter failure remain recorded;
no825ignored bulk or original capped proof tree was needed. The historical
comparison is an administrative format adapter, not a primary graph input.

## Runtime and delivery

Proof/source seal13:03:57Z; controls13:04:08Z; pilot13:04:11..12Z;
primary13:04:18Z; independent rebuild13:04:23..24Z; byte comparison13:04:24Z;
historical comparison13:05:36Z. Every stage has before/after UTC checkpoints.
The paper stage was under60minutes and controls before pilot under30minutes.
All subsequent work is delivery under the same hard clock/CPU cap.

Unchanged absolute754bootstrap, absolute Python -I -S -B, non-login pipes,
first-statement markers/faulthandler, disabled inherited alarms and one-thread
task-local temp/cache were used. The own-handle interruption rehearsal forwarded
SIGTERM and collected the expected exit23. Every supervised child is collected
before replacement; no worker spawns helpers. There is no unrelated-process,
power, settings or event-log access. Final measured/conservatively charged CPU,
collection counts, source provenance and ignored-byte hashes are in
RUNTIME_SUMMARY/FREEZE_PROVENANCE/MANIFEST. The conservative210second allowance
covers preparation, direct administration and delivery in addition to measured
supervised CPU. No install, download, game, Steam, login, private fixture,
historical answer, contact or external research post occurred.

Lane1 folds ready pending handoffs administratively, updates the five-sentence
daily summary/brief and existing map node, and runs normal map build/tests and
the staged artifact check. AGENTS stays unchanged.822PILOT_TOO_SLOW and
824native aggregateNOT_RUN remain unchanged, as do823's unevaluated native
aggregates. No828/829waiting or scientific replay occurs. Git uses low-thread
maintenance-off options; original freeze IDs/source blobs survive any rebase.

The reduction changes how this mechanical model is described and verified: a
sparse list of hidden runs explains its pointwise ambiguities. It does not
change the transition law or prove a better Eye fit, natural reset flatness,
source support, copied-passage behavior, unknown-key recovery, family points,
actual recovered bits or measured Eye likelihood. The98%-plus-proven-equivalence
owner recovery gate remains unchanged and unused.

Ranked unbuilt ideas, none started:

1. Prove a divisor/interval formula for endpoint-bucket multiplicities, retaining
   this exact graph and no alpha search (30min).
2. Derive componentwise independence bounds from bucket cliques while retaining
   capped exact-alpha UNKNOWN (40min).
3. Classify source restrictions defeating reset-word reachability necessity
   (30min, proof only).
4. Account for menu/naming/reset mechanical description costs without fitting
   (25min).
5. Prove deterministic return-delay bounds for already certified menus
   (30min, no inverse recatalogue).
6. Characterize supplied-coordinate copied-word transport requirements
   (40min, no Eye input).

NEXT: Prove a divisor/interval formula for endpoint-bucket multiplicities on
this fixed consecutive-set model, without another alphabet search.

## Final delivery receipt

The complete semantic certificate OBJECT.json is239518bytes; its report2312,
consumer146and decision164bytes, totaling242140. All12/12supervised children
were wait4-collected, including the expected interruption; measured supervised
CPU4.062463seconds. With the210second preparation/direct-delivery allowance
and measured snapshot overhead, conservative inclusive CPU was214.553502seconds
at13:10:21Z, below600. Final receipts may conservatively update snapshot overhead.
No helper remains. Map build passed231nodes/7routes/67scoped exclusions,
all11normal map tests passed, and the staged artifact check passed. One delivery
whitespace warning (extra ledger EOF blank) was trimmed, with no scientific
change. Ready825rows were folded and deleted with a size/hash receipt.

Original freeze85e6de96 and scientific delivery3018c3d1 were pushed successfully
without rebase; PUBLICATION/FREEZE_PROVENANCE preserve exact IDs and source blobs.
No frozen scientific source changed after pilot. The retained scalar error and
all earlier failure/NOT_RUN scopes remain visible.
