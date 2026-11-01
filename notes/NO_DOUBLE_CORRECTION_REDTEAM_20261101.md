# Independent rebuild of the two no-double substitution channels

**USEFUL_PARTIAL / REQUIRED_RESERVE_BLOCK; not REPLICATION_COMPLETE.** The
independent proof and full-domain cold A/B reconstruction agree with841, and
both full physical mutants are detected. The required main and independent
main rebuild were **NOT_RUN**: the literal pre-main observation-reserve rule
cannot fit the100000cap. No readable Eye text appeared or was sought; no Eye
input was read, hashed, reconstructed or fitted.

Step842, lane1, new1039/841-R1. Start2026-11-01T17:25:04Z; hard deadline
20:25:04Z; science cutoff19:55:04Z preserves final30minutes for delivery.
Original proof/full-code Git seal **e2c52f53a0d66f3385630bec6f939af31d4bf811,
17:35:54Z**,650seconds after start and before historical841scientific access.
Controls17:36:14Z; full coldA/B seals17:36:46/48Z; full mutant seals17:37:57/58Z.
All main-dependent science stopped. Exact historical certificate comparison
followed those seals,17:39–41Z. [Checkpoints](../results/no_double_correction_redteam_20261101/CHECKPOINTS.jsonl)
and [original commit/source pins](../results/no_double_correction_redteam_20261101/FROZEN_PINS.json)
preserve timing and original blobs. No scientific source changed after freeze.

## What was independently proved

For supplied reset r, V(N,n,r) contains words whose first label differs from r
and whose adjacent labels differ. For N>=2 its size is(N-1)^n; at n0 it is
the singleton empty word. N1 has no positive-length centers; N0 with r in its
alphabet is undefined. The [pre-access proof](../results/no_double_correction_redteam_20261101/PROOF.md)
states every endpoint and quantifier, rather than tuning definitions to841.

F permits every at-most-one substitution, including an invalid received wire.
Its ambient ball volume is1+n(N-1), and distinct-center intersection sizes at
distance1,2,>=3 are N,2,0. Minimum distance3 is therefore necessary and sufficient
for F correction. Ambient packing uses N^n or the actual union of balls, not V.

K permits only received words still in V. At each edited position exclude the
old symbol and the distinct neighboring labels, including reset at the left
endpoint and only one neighbor at the right endpoint. For n>=1,

    volume_K(x)=2+n(N-3)+#{i<n:x_(i-1)=x_(i+1)}, x_0=r.

At n0 use1, at n1 use N-1, and at N2 the sole center has volume1. At distance2
only the two cross hybrids can be shared received words, and either may be
invalid. For example12and21 at N3,n2,reset0 have disjoint K balls{12,10}and
{21,20}; their F midpoints11and22 are invalid. Distance3 suffices for K but
is not necessary.

Variable-volume packing sums volumes of chosen centers and is bounded above
using the smallest-volume prefix over all V. Verified clique partitions give
another upper bound; neither implies achievability. A distance-two greedy
deletion argument constructs F codes of size at least
ceil((N-1)^n/[1+n(N-1)+binom(n,2)(N-1)^2]). For each fixed N>=3, both channels'
optimal block rate therefore tends to log2(N-1)bits/label. This is existence,
not an efficient finite decoder or streaming construction. The two channels'
redundancy inequalities use different ambient reference rates and cannot be added.

For any fixed-key/reset deterministic immediate causal one-label-per-letter
encoder, a reachable penultimate prefix with two legal final source branches
prevents universal detection without extra output, latency or a trailer. The
two final wires differ only at their last label, or injectivity already fails.
Whole-block coding has a different interface and is not excluded.

## Complete cold domain and separate certificates

Unchanged domain: N3,n0..5 and N4,n0..4,reset0. Each catalogue retains all
**184centers,1978physical no-change/error observations,705ambient words and
4281unordered center pairs**. All521invalid ambient words,986invalid F
observations, zero incidences/intersections, empty cases and no-change rows
remain in lawful reports. F/K incidences are1978/992; zero pair intersections
are2842/2955. Exactly **113distance-two pairs have disjoint K balls**.

A recursively constructs valid centers, explicit edit balls and set intersections.
B filters Cartesian words, scans ambient Hamming distances and checks positional
hybrids. C, the separate final consumer, builds V by radix expansion, finds valid
neighbors by membership, and reconstructs intersections from reverse received
incidences. A/B use different greedy/clique implementations; C checks every
selected code pair, clique pair, partition member and volume bound. No exact-alpha
optimization. Certificate identities are not a comparison criterion.

|N|n|F lower/upper|K lower/upper|
|---|---:|---:|---:|
|3|0|1/1|1/1|
|3|1|1/1|1/1|
|3|2|1/1|1/2|
|3|3|2/2|2/3|
|3|4|4/4|4/6|
|3|5|6/8|6/11|
|4|0|1/1|1/1|
|4|1|1/1|1/1|
|4|2|1/1|1/2|
|4|3|3/3|3/5|
|4|4|8/9|8/13|

These are checked bounds, not exact optima. Explicit own certificates and
every physical record are preserved in sealed ignored reports, with compact
certificates, hash/size manifest and exact regeneration instructions alongside.

The unchanged native witness is ONLY c(a)=(a+1,a+2,a+3)mod83, A27/30,
reset0 and identity naming, for ONE externally framed length3 codeword.
All57codewords and all3*82actual substitutions per word, plus no-change,
give **14079observations/catalogue**, all corrected and physically re-encrypted
by both lawful routes. That includes135/150invalid received words for A27/30.
Three labels carry one source letter; reset, supplied naming, start and length
are external side information. Arbitrary concatenation fails:123|345 doubles
at the boundary, with25/729and28/900bad ordered boundaries. No new code,
separator, repair, framing rebate or rescue of838's failed tag law is supplied.

## Controls, sealing and the precise stop

Every route uses production constructor -> semantic observer -> decision ->
complete Markdown -> full parser -> separate final consumer -> sealed streams.
All16small routes passed:11faults detected and5lawful baseline/covariance/
empty/N1-N2/capped-INCOMPLETE routes accepted. Small constructions total386,
including rows later deliberately omitted by omission faults. Reset, forbidden
neighbor count, invalid-word omission, distance3necessity for K, empty/no-change/
zero omission, upper-as-achievability, full-report alteration, verdict alteration
and cap-as-exact are covered. Law-assertion and report/interface checks are
distinct from physical sensitivity; naming alone supplies no matched-null credit.

Both physical mutants regenerated **all16057rows**, completed **94313consumer
checks each**, and retained unchanged rows. Actual edit-site rotation produces
1781tiny+14022native physical-edit mismatches, with254unchanged rows. Actual
decoded-source/corrected-state mutation produces30tiny+14022native mismatches,
with2005unchanged rows. These are semantic faults, not exceptions, schemas or
hashes. All four full lawful/mutant catalogues finish exactly94313consumer checks.
The full A/B pilot retains both113K-only distance2separations and the positive
distance3native correction witness. No control, pilot or reconstruction error,
startup stall, scientific repair or relaunch occurred.

Both lawful pilot streams were sealed before comparison. B began with absent
storage and read no primary output. The two full-domain mathematical invariants
agree; this is a **pilot reconstruction**, not a completed main/rebuild pair.
One author, known841outcomes, shared definitions/schema/serialization and helper
functions limit independence to algorithms; there is no human independence or
blind source-cohort claim. Post-seal receipt aggregation and the historical
certificate checker were written after own outputs, without changing science.

The prelaunch arithmetic already proved the required gate impossible:

    4 spent full catalogues + 2*(2 remaining full catalogues)
    =8*16057=128456 >100000, before any controls or delivery.
    Including386controls:128842 >100000.

Six actually executed catalogues would total96342before controls,96728with
controls; that smaller sum is NOT the demanded spent+twice-remaining forecast.
No catalogue is relabeled, reused as main or dropped to make the forecast pass.
[Failed forecast](../results/no_double_correction_redteam_20261101/FAILED_PRE_MAIN_FORECAST.json):
mainA and independent mainB **NOT_RUN**, REPLICATION_COMPLETE false, cadence
renewal false. Cadence remains completed837/nextdue842; the due audit is unresolved.

A second accounting qualification is retained: actual full-core label charges
5208430exceed the frozen2.6Msemantic+2.2Mserialization component estimate by
408430. That planning split was too low, although the executed overall hard
label cap remains met. The frozen implementation's twice-remaining label forecast
also fails. These are budget failures, not mathematical discrepancies; no
postpilot optimization, re-freeze, scientific repair or smaller domain was used.

## Historical comparison and inclusive accounting

Only after own complete pilot/mutant seals, the exact committed841note,
PROOF.md, MAIN_SUMMARY.json and TINY_CERTIFICATES.json were opened at snapshot
e2c52f53. No historical executable, ignored bulk, other-clone file,843/844work or
historical answer was accessed. All22explicit841certificates verify by own
graphs,1120checks/985certificate graph checks; mathematical outputs agree with
every tiny/native summary. Required proof statements have no discrepancy.
841's additional bmax-squared greedy lemma is consistent but unnecessary for
the independent proof. [Comparison](../results/no_double_correction_redteam_20261101/HISTORICAL_COMPARISON.json)
does not regrade any841failure or release its framing/nonconcatenation cost.

Actual physical/source constructions: **64614=4*16057+386**. No-change counts
each source center once; ambient/pair/certificate work is charged separately.
All scientific instrumented labels5225155 plus170784post-seal comparison labels gives
5395939; a200000total preparation/comparison/delivery reserve gives conservative
inclusive **5425155labels**, below6000000. The historical comparison consumes
170784of that reserve; remaining delivery uses at most29216coordinate charges.
Meters also record428099transitions,47475pair operations,91782incidences,
34293graph operations and638785parser/consumer checks, with separate historical
985graph/1120check work. Delivery limits include extra certificate export and
ledger/map operations. These are declared semantic coordinate/operation charges,
not Python instruction or statistical sample counts.

Measured supervised CPU4.589686seconds;250seconds reserved for all preparation,
tooling, bookkeeping, map/tests/Git and delivery, plus6launch-tail seconds,
is conservatively rounded up to **300inclusive CPU seconds**, below600.
All **6/6owned worker/probe children were collected**, including forwarded
SIGINT exit130 on the newly created probe handle. No helper remains. Absolute
Python-I-S-B through unchangedboot754, nonlogin pipes, entry markers,
faulthandler, alarm0, task-local caches and one-thread libraries were used.
One supervisor plus one serial scientific worker stayed within two processes.

All bulk is ignored:146files/4612161bytes, with compact manifest/receipts and regeneration commands
committed. Lane1 updates its ledger, five-sentence daily brief, README and map;
there were no ready committed pending handoffs at inspection, and837/840/841
were already folded by839. AGENTS does not grow. Required map/tests and staged
artifact-budget results are recorded in delivery receipts.

Preserve810miss;822PILOT_TOO_SLOW;823/824native aggregateNOT_RUN;
827frozen1188vs1494;829original route failure/prepilot repair/six-new scope;
834shared_split exception/no later physical pair-law credit;
835ALIAS_SCOPED/QUALIFIED_PARTIAL/full-pilotfaultsNOT_RUN;
838FAILED_REQUIRED_PILOT/no main/no cadence;840initial POST constructor
failure/prepilot reseal/administrative guard failures;841external framing and
nonconcatenation. No automatic family weight, actual key bit, natural-source
likelihood, passive identifiability, new family coverage, Tier2 or recovery credit.
Owner98%+proven-equivalence gate unchanged and unused. No game/Steam/login,
download/install/contact/external post, unrelated-process intervention,
other-clone write or system/power/event-log access occurred.

## Ranked unbuilt follow-ups

|Rank|Unstarted agent-only task|Unpaid condition|
|---|---|---|
|1|Prove finite-delay and termination lower bounds for causal single-error correction.|Charge every final output, trailer, reset and delay; full terminal branching.|
|2|Finish this unchanged main/rebuild pair only under a newly directed feasible reserve rule.|Current128842observation forecast is forbidden; no silent cap/rule amendment.|
|3|Give a finite high-rate V83block construction with bounded explicit decoding.|Packing and asymptotic existence are insufficient.|
|4|Characterize all distance-two pairs whose hybrids are invalid under reset constraints.|No source law or Eye likelihood inferred.|
|5|Prove sharper reset-uniform variable-volume packing upper bounds.|No exact-alpha or upper-as-achievability claim.|
|6|Specify and price concatenation-safe boundaries for the frozen standalone witness.|Do not add an uncharged separator or retrospectively alter this code.|

All six were unstarted at own scientific close. The delivery rebase later brought
ready843/844handoffs; only those committed texts were folded, without reading
scientific directories, ignored bulk or running work.843now reports a scoped
terminal-delay companion; its paid framing and lack of global optimality remain.
844retains its failed full copy-fixture pilot,18rejections from90rows/72unique
IDs, full physical mutants/main/rebuild NOT_RUN_RULE_STOP and forecast NOT_REACHED.
Neither repairs842or renews cadence. Original freezee2c52f53 rebased to9a2f77f8;
original delivery348cc180 rebased to6248198a; original UTC/raw commit/blob pins
are unchanged. Preparation/comparison/delivery stay within the same reserves.

Current NEXT: Specify a concrete cipher-family consumer for the paid framed-
correction interface, with a falsifiable prediction and fully charged boundaries.
No coding extension begins absent that consumer.
