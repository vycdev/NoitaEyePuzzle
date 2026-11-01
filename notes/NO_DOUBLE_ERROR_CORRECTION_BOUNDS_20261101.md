# Single-error correction inside the no-double wire language

**COMPLETE within the frozen synthetic scope. No readable Eye text appeared or
was sought.** Unrestricted substitutions require minimum Hamming distance three.
If received words must remain valid, distance two can suffice: invalid midpoint
wires can remove every shared error observation. This is a coding-theory result,
not an Eye decoder, new cipher family, natural-source likelihood or recovery claim.

Step841, lane3, new1033/838-U3. Start2026-11-01T16:25:25Z; paper ready16:38:21Z;
original Git freeze **84a37be0a2829f9d169f73fb5dbbdbcd200ba96a at16:38:44Z**,
before outcomes and within45minutes. Controls16:39:15–19Z; complete cold A/B
pilot16:39:19–22Z; authorizing forecast16:39:22Z; main and independent absent-
storage rebuild16:39:22–24Z. Science finished16:39:24.825Z. The hard deadline
is19:25:25Z with science cutoff18:55:25Z, preserving the final30minutes for
delivery. Clocks and collected exits are in the stage checkpoints.

The [pre-outcome proof](../results/no_double_error_correction_bounds_20261101/PROOF.md)
contains all quantifiers, endpoint/reset cases and the native paper contract.
The [protocol](../results/no_double_error_correction_bounds_20261101/PROTOCOL.md),
[original source pins](../results/no_double_error_correction_bounds_20261101/FROZEN_PINS.json)
and raw original commit preserve the initial freeze through any delivery rebase.
There were **no scientific repairs, unexpected failures, stalls or relaunches**.

## Universal bounds: two different channels

Let Q have N>=2 labels, let r be a supplied predecessor, and let V(N,n,r)
contain exactly the length-n words whose first label differs from r and whose
adjacent labels differ. V at n=0 is the singleton empty word and |V|=(N-1)^n.
N=1 has no positive-length centers and is treated separately in the proof.

Channel F permits no change or any single label substitution, including a
received reset violation or double. Its received space is Q^n. Each ball has
1+n(N-1) words. For distinct centers, intersection sizes at Hamming distances
1,2,>=3 are respectively N,2,0. Consequently distance>=3 is necessary and
sufficient for correction of every allowed F error. The ambient packing bound
is M[1+n(N-1)]<=N^n; using the union of all V-centered F balls can sharpen it.
Using |V| as the entire F received space would be wrong.

Channel K retains only substitutions received inside V, again including no
change. At position i the forbidden-neighbor set contains the predecessor
(r at position1) and, unless i is last, its right neighbor. Its exact number
of changed labels is N-1 minus the number of DISTINCT forbidden neighbors.
For n>=1, write t for the number of equal distance-two neighbors, including
comparisons with reset x0=r. Then

    |B_K(x)| = 2 + n(N-3) + t.

At n=0 the volume is1; at n=1 it is N-1. For N>=3 the minimum and maximum
are 2+n(N-3) and1+n(N-2), respectively; N=2 has one valid word and volume1.
The proof explicitly handles both endpoints and repeated distance-two values.

For K, distance1 centers share N minus their common forbidden-neighbor count
received words. Distance2 centers share exactly those of their TWO hybrids
that lie in V, which can number0,1 or2. Distances>=3 have no intersection.
At N3,n2,r0, centers(1,2),(2,1) have disjoint K balls{(1,2),(1,0)} and
{(2,1),(2,0)}. Their F balls intersect at(1,1),(2,2), both invalid. Thus the
K criterion is ball disjointness with this hybrid test, not distance3 necessity.

Every K-correcting code satisfies sum of its center volumes<=|V|. Sorting ALL
V-center volumes gives a sound variable-volume upper bound: no code may have
more centers than the longest smallest-volume prefix whose sum fits |V|.
The simpler M<=floor(|V|/[2+n(N-3)]) holds for N>=3,n>=1. Clique partitions
give additional explicit necessary upper certificates. **An upper bound is
never a constructed decoder or an achievability claim.**

For every injective whole-block encoding of ALL A^L source words, substitute
M=A^L into these inequalities. The F ambient bit redundancy is at least
log2(1+n(N-1)); K's redundancy relative to n log2(N-1) is at least
log2(2+n(N-3)) for N>=3,n>=1. These use different reference rates and are not
additive penalties. A greedy deletion argument constructs F-correcting codes
of size at least ceil((N-1)^n/[1+n(N-1)+binom(n,2)(N-1)^2]). Hence for EACH
fixed N>=3, the optimal block information rate in either channel tends to
log2(N-1) bits per wire label as n grows. This quantified asymptotic existence
result supplies no short-block efficient encoder or high-rate streaming code.

For EVERY deterministic causal immediate encoder with fixed key/reset and
source length L>=1, a reachable length-(L-1) prefix with at least TWO legal
last-letter branches prevents universal detection if there is no trailer,
latency or later output. The two sources have the same first L-1 outputs and
distinct final labels, or losslessness already fails. Changing one final label
into the other gives another legal full wire under both channels. Arbitrary
whole-block coding has a different interface and escapes this argument.

## Exhaustive small domains and checked certificates

Both routes cover **N3,lengths0..5 and N4,lengths0..4, reset0**, without sampling:
184 valid centers,1978 no-change/edited observations,705 ambient received words
and4281 unordered distinct center pairs per catalogue. All521 invalid ambient
words, all986 invalid F error observations, zero-incidence ambient words,
every zero pair intersection and both empty domains remain in the full report.
F has1978 center/received incidences and K has992; these are separate from the
4281 pair incidences. Of those pairs F has2842 zero intersections and K2955.
The difference is precisely **113 distance-two pairs with disjoint K balls**.

|N|n|Centers|F observations/incidences|K incidences|Pairs|F greedy lower / upper|K greedy lower / upper|
|---|---:|---:|---:|---:|---:|---:|---:|
|3|0|1|1|1|0|1 /1|1 /1|
|3|1|2|6|4|1|1 /1|1 /1|
|3|2|4|20|10|6|1 /1|1 /2|
|3|3|8|56|24|28|2 /2|2 /3|
|3|4|16|144|56|120|4 /4|4 /6|
|3|5|32|352|128|496|6 /8|6 /11|
|4|0|1|1|1|0|1 /1|1 /1|
|4|1|3|12|9|3|1 /1|1 /1|
|4|2|9|63|39|36|1 /1|1 /2|
|4|3|27|270|153|351|3 /3|3 /5|
|4|4|81|1053|567|3240|8 /9|8 /13|

Lower entries are the frozen lexicographic greedy codes, not optimized codes.
In particular a greedy lower1 does not deny the explicit two-word K example.
Upper entries take the minimum of checked packing and explicit clique-partition
certificates. All code members, clique members and their domain indices are
in [TINY_CERTIFICATES](../results/no_double_error_correction_bounds_20261101/TINY_CERTIFICATES.json).
No exact independence-number search or native enumeration was used.

A recursively generates valid wires, constructs physical edits and intersects
explicit ball sets. B filters Cartesian products, counts received incidence
against centers, and uses local positional intersection formulas. C expands
radix integers, checks reset/adjacency, independently checks local forbidden-
neighbor volumes and candidate lists, and verifies every code/clique certificate.
All pair counts, zeros and incidence rows agree, not merely an aggregate score.

## Native standalone existence witness

The paper accepted only c(a)=(a+1,a+2,a+3)mod83 for0<=a<A, A27 or30, reset0,
supplied identity labels and ONE externally framed length3 codeword. The first
label differs from reset; consecutive labels differ; distinct sources differ
at all three positions. A majority-residue decoder and B pair-consistency
decoder independently reconstruct the source and physically re-encrypt it.
C independently infers the source and checks re-encryption distance/corrected
status from the complete parsed report.

|A|No-change + all edited observations|Valid received|Invalid received, also corrected|Bad ordered concatenation boundaries|
|---|---:|---:|---:|---:|
|27|6669|6534|135|25 /729|
|30|7410|7260|150|28 /900|

**14079/14079 observations correct per full catalogue**, including57 no-change
and14022 actual substitutions. Four pilot/main/rebuild catalogues enumerate
56316 native observations. Invalid words are corrected in F, not silently
discarded by the K restriction. This demonstrates existence against extending
838's tag-specific A^2 obstruction to all codes; it does not rescue838's law.

Cost is **three labels per ONE source letter**, or3log2(83) available bits
for log2(A) source information. Identity naming is supplied, with no fitted
permutation; a hypothetical arbitrary unknown naming would cost log2(83!) bits.
Reset0, exact length and starting position are external side information.
Framing is charged explicitly and no transmitted delimiter is asserted.
Arbitrary concatenation can double: `(1,2,3)|(3,4,5)` corresponds to0 then2.
Exactly b=a+2 causes a boundary double in the allowed range. No repair, state,
hidden separator, arbitrary copy/header, flatness or mod101 promise is added.

## Gates, reporting and independent rebuild

Every control and science run uses the SAME constructor -> semantic observer
-> decision -> complete Markdown -> parser -> independent C consumer -> seal
route. The full report contains every physical observation, pair, received
incidence, certificate and decision. It is parsed before oracle comparison;
neither schema/hash failures nor exceptions count as detecting a mechanism.

**14/14 faults detected and2/2 legal routes passed.** Regenerated physical
faults omitted invalid observations, dropped reset, omitted empty/no-change,
changed received symbols, accepted ambiguous inverses or falsely corrected
native sources. Local-volume and false-distance3 faults supply law sensitivity.
Missing boundary costs, upper-as-achievability, altered full report/headline
and cap-as-exact supply interface/integrity credit. The reset and omitted-invalid
mutants each regenerated their ENTIRE predeclared N3/N4,length0..2 affected
domain and finished semantic checks; neither stopped on an exception. Control
domains are smaller than the science domains, exactly as prospectively frozen.
Legal whole-rule reversal includes reset; real empty/no-change/zero cases pass.
These are controlled code/channel contrasts, not statistical family power.

The cold A/B pilot covered the ENTIRE finite/native domain. Both accepted,
retained the constrained-channel counterexample and positive distance3 witness,
and sealed seven equal streams. The pre-main **spent + twice remaining +
delivery** forecast was99520 physical rows,5493659 checked/emitted coordinate
charges and250.930 CPU seconds, within every cap; separate graph/transition/
pair/parser forecasts also passed. See [AUTHORIZING_FORECAST](../results/no_double_error_correction_bounds_20261101/AUTHORIZING_FORECAST.json).

Main A and independent B again sealed all seven equal streams before comparison:
**3147088 bytes** spanning wires, errors, incidence, certificates, decision,
complete Markdown and consumer. The full Markdown alone is1572417 bytes, kept
ignored. B's output storage was absent at launch and no primary path was supplied.
One author and shared definitions, schema, edit-loop plumbing, certificate
algorithm, renderer and C consumer limit the independence claim; wire domain,
intersection/incidence counting and native decoder routes differ. This is
algorithmic rebuilding, not human independence or a new blind source cohort.

There were no control/pilot/main/rebuild failures or repairs. The only nonzero
worker exit was the prescribed own-handle interrupt probe, exit130; it forwarded
the interruption and collected the child. All **21/21 supervised worker/probe
children were collected**, both supervisors exited0, and no helper remains.
No startup stall, restart, installation or compilation occurred.

Inclusive actual physical/source observations **66406**, of which64228 are the
four full catalogues and2178 controls. A source center is its no-change event,
counted once; ambient received catalogues and pair work have separate operation
ledgers. Scientific meters:3685871 label-coordinate charges,35764 pair operations,
247331 graph operations,449884 incidence/transition operations,312858 parser/
consumer checks. Delivery reserves100000 further label charges and10000 parser
checks, for conservative totals **3785871 labels and322858 parser checks**.
Supervised process/child CPU including the probe is6.828600 seconds;200 seconds
for preparation/tooling/delivery,21 launch-tail seconds and20 additional delivery
seconds give247.828600, rounded up to **250 inclusive CPU seconds**. All limits
include controls, pilots, rebuilding, preparation and delivery; see [accounting](../results/no_double_error_correction_bounds_20261101/DELIVERY_ACCOUNTING.json).

The unchanged754boot, absolute Python-I-S-B, non-login pipes, entry markers,
faulthandler, disabled inherited alarms, task-local caches and one-thread settings
were used. Bulk222 files/13155014 bytes is ignored with a committed
[size/hash manifest](../results/no_double_error_correction_bounds_20261101/GENERATED_MANIFEST.json)
and [regeneration instructions](../results/no_double_error_correction_bounds_20261101/REPRODUCE.md).

Only owned results/note/pending paths changed. No shared ledger/map/README/
AGENTS edits, map build, other pending/clone writes, Eye read/hash/reconstruction/
fit, private fixture or historical answer, game/Steam/login, download/install,
external research post/contact, unrelated process action or system/power/event-log
access occurred. The98%+proven-equivalence gate remains unchanged and unused.
Staged artifact-budget and whitespace checks pass; the frozen scientific source
files have no diff from the original pre-outcome commit. Delivery commits only
the owned note, this results directory and step841 pending handoff.

## Unbuilt questions and preserved qualifications

Ranked by immediate usefulness and low expected compute, none started:

|Rank|Unbuilt agent-only follow-up|Unpaid contract|
|---|---|---|
|1|Prove finite-delay/termination lower bounds for causal single-error correction with full source branching.|Specify delay, final flush, and allowed errors before claiming streaming feasibility.|
|2|Construct a high-rate whole-block code inside V83 with an explicit bounded decoder.|Finite-block redundancy and encoder complexity, not just packing necessity.|
|3|Derive reset-uniform improved variable-volume packing certificates.|No exact-alpha or achievability claim from an upper bound.|
|4|Characterize exact distances-two hybrid obstructions under other local constraints.|Keep channel received-space restrictions explicit.|
|5|Design a concatenation-safe standalone codebook with charged boundary cost.|No hidden separators or state repair to this frozen witness.|
|6|Extend the two-channel distinction to one deletion or two substitutions.|New errors, framing and ball-intersection proof required.|

No cadence is earned merely by internal B or this controlled construction.
837 independently completed and earns cadence837,nextdue842;838 stays
FAILED_REQUIRED_PILOT/no main/no cadence. Preserve810miss;822PILOT_TOO_SLOW;
823/824native aggregateNOT_RUN;827frozen1188versus1494;829original route
failure/pre-pilot repair/six-new scope;834shared_split exception/no later
physical pair-law credit;835ALIAS_SCOPED/QUALIFIED_PARTIAL/full-pilot faultsNOT_RUN.
No automatic family weights, actual key bits, natural-source likelihood,
passive identifiability, family coverage, recovery or high-rate streaming credit.

NEXT: Prove finite-delay and termination lower bounds for causal single-error correction with full source branching, with every final output label charged.
