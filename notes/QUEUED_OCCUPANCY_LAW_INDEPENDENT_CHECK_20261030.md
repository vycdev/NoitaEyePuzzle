# Step635 — independent queued occupancy and moved-support check

**AGREES_FINITE.** The specified synthetic panel agrees exactly between two
independently authored numerical engines and the conditional matrix formula.
There are **0 discrepancies in 219,744 rational cells**, with no missing cells.
The independent matching census also agrees in all 8 cells/382 ordered pairs.
No readable unknown text appeared or was sought; no Eye data were used.

The task started **2026-10-30T09:51:16Z**, with a hard deadline of12:51:16Z.
Research and reconstruction finished **10:11:45.575Z**, at **1,229.575 charged
awake seconds**, before delivery checks and Git operations.
UTC elapsed is conservatively charged as awake time on this nonsleeping Mac.
The [clock](../results/queued_occupancy_law_independent_check_20261030/CLOCK.jsonl)
records stage starts, completion checkpoints and 200-key full-run checkpoints.
One sequential worker, one numerical thread and Python 3.12's standard library
were used; there were no package installations, downloads or helper workers.
The shell did not resolve `python`; all commands used the absolute venv Python.

The [scope and proof audit](../results/queued_occupancy_law_independent_check_20261030/PROOF.md)
was written before numerical computation. The later machine-readable
[protocol](../results/queued_occupancy_law_independent_check_20261030/PROTOCOL.json)
transcribes that declaration. This is an independent theory replication of
step621, separate from step632. Targeted IDEAS and research-map consultation
found related step490 fixed-reader work, but no identical completed FIFO and
matching panel. No step632 artifact was read. Producer code was inspected for
conventions; no producer codec, matching enumerator, formula reducer or checker
was imported or executed.

The [result](../results/queued_occupancy_law_independent_check_20261030/SUMMARY.json),
[full census](../results/queued_occupancy_law_independent_check_20261030/FULL.json),
[controls](../results/queued_occupancy_law_independent_check_20261030/CONTROLS.json)
and [consumer receipt](../results/queued_occupancy_law_independent_check_20261030/CONSUMER.json)
are compact committed evidence. Bulk keys, integer path histograms, logs,
excluded failed receipts and empty-directory reconstructions are ignored and
listed with byte sizes/SHA256 in the
[manifest](../results/queued_occupancy_law_independent_check_20261030/GENERATED_MANIFEST.json).

## Algebra and conditioning

A deck maps sites to distinct card labels. Composition AB means A(B(i)).
Emission D(r) precedes the pull update D←D U_x, U_x=S T_x. For d>0,
the oldest queue entry commits after emission, and the current letter is then
appended; a blank commits S only. For d=0 the current letter commits. The
reader is2*((current+sum(nonblank queue letter+1)) mod R).

For two decks A,B, define Delta=A^-1 B. At a common reader, output equality
is equivalent to Delta(r)=r. Immediately after the unequal fork actions
commit, Delta=U_a^-1 U_b=T_a^-1 T_b=V. Its exact support is
{i:T_a(i)≠T_b(i)}, contained in the union of the action supports. Subsequent
common actions P=U_c1…U_cn give Delta=P^-1 V P, so output equality is
equivalent to V(P(r))=P(r).

For independent uniform j-edge matchings on a rail of m sites, a site is
fixed by V exactly if both matchings leave it unmatched or give it the same
partner. Its fixed probability is
(1−2j/m)^2+(m−1)*(2j/[m(m−1)])^2. Therefore expected moved support is
**4j−4j²/(m−1)**. This is an expectation over independent uniform matching
keys; expectations add across rails. It does not establish uniformity of any
finite-bit matching sampler.

Occupancy conditions on the entire fixed key and the ordered unequal fork.
The fork is not averaged with pi_a*pi_b. Both identically reset bodies process
every shared length-d prehistory; its letters and all common suffix letters
are iid with pi, independent of the key and fixed fork. Lag ell is emission
on the ell-th common input. The fork commits **after emission at lag d**;
its first affected emission is lag d+1, with exponent zero in the formula.

At lags1..d the decks agree, but readers differ by the fork difference modulo
R. This gives zero equality in this alphabet-two panel, where R=3 or4.
In general the zero claim requires unequal fork labels modulo R; merely
different labels would not suffice if their difference were a multiple of R.
This qualification does not contradict the producer's alphabet below R41.

After flush, the d queued common letters plus the current letter form an iid
reader window independent of the ell−d−1 committed common letters. With
w_d(i)=Pr(2*((c0+sum(ch+1,h=1..d)) mod R)=i),
M_ij=sum_c pi_c[U_c(i)=j], and v(i)=[V(i)=i], the exact marginal is
**w_d^T M^(ell−d−1) v**, for ell>d. No mixing or stationary-reader
approximation is involved, and occupancy at different lags is not independent.

Equal full physical states require equal decks and queues. After flush,
B=sigma A instead expresses persistent covariance under a fixed card-label
permutation sigma; it can hold with unequal decks and unequal outputs.
Output equality is only the fixed-point event at the current reader.
The encoder here does not use the last emitted label as state. A nonidentity
V prevents equal decks under later common updates even when outputs agree.

## Exact finite coverage

The odd-N rails are X={0,2,…,2(R−1)}, Y=complement, with S(i)=i+1 mod N.
Each letter action has exactly one pair on each rail. The recursive matching
builder and the independent complete-permutation/involution filter enumerate
the same matchings. Every ordered pair is counted once with equal weight.

|Rail m|Pairs j|Matchings|Ordered pairs|Exact moved-support histogram, support:count|Mean and formula|
|---:|---:|---:|---:|---|---:|
|3|0|1|1|0:1|0|
|3|1|3|9|0:3,3:6|2|
|4|0|1|1|0:1|0|
|4|1|6|36|0:6,3:24,4:6|8/3|
|4|2|3|9|0:3,4:6|8/3|
|5|0|1|1|0:1|0|
|5|1|10|100|0:10,3:60,4:30|3|
|5|2|15|225|0:15,3:60,4:30,5:120|4|

The occupancy panel covers 324 N7 keys and 3,600 N9 keys, both ordered forks
0/1 and 1/0, delays 0/2/3, and pi=(1/2,1/2),(1/3,2/3). Every common
prehistory of length d and every suffix prefix through lag d+3 is enumerated.

|Delay d|Prehistories per key/fork|Suffix lags|Maximal words per key/fork|Prefix visits per key/fork|
|---:|---:|---|---:|---:|
|0|1|1–3|8|14|
|2|4|1–5|128|248|
|3|8|1–6|512|1,008|

|Quantity|Exact completed coverage|
|---|---:|
|Ordered two-letter action keys|3,924|
|Key/fork/delay records|23,544|
|Shared-prehistory/fork roots|102,024|
|Maximal prehistory/suffix words|5,085,504|
|Suffix-prefix visits, two bodies in each engine|9,966,960|
|Integer lag histogram rows per engine|109,872|
|Key/fork/delay/pi/lag rational comparison cells|219,744|
|Missing rational cells|0|
|Engine or formula discrepancies|0|
|Observed suffix adjacency doubles / state-control errors|0 /0|

The direct engine pulls arrays of card labels; the second engine moves labeled
cards through inverse locations, deriving its queue and action application
separately. Each visits every literal prefix. Histograms count equal outputs by
the total number of ones in the prehistory and suffix, excluding the conditioned
fork. Exact polynomial weights reuse those counts for both pi laws. Unobserved
future letters contribute no duplicate multiplicity. Comparisons happen per
key, fork, delay, pi and lag before any average across keys. The full receipt
retains all56 rational mean-occupancy rows, including the suppressed lags.

## Controls, pilot and retained harness failures

Identity V has post-flush probability1. The nonidentity N7-K0001 has fixed
set{0,1,2,4}; its X readers are initially fixed although later transported
readers need not be. N9-K0010 fixes only site0 within X, giving first-post-flush
probability1/2 under uniform pi and1/3 under pi=(1/3,2/3) at d0. Literal
reader-window enumeration establishes these boundary expectations independently
of the matrix implementation. All declared delays include their last suppressed
lag where present and first post-flush lag; d0 has no suppressed lag.

All 7,848 letter actions preserve their rails and satisfy
X∩S(T(X))=empty; blank S passes too. This gives the no-double condition for
all reachable rail readers, independent of iid weights. Physical suffix
comparisons have zero doubles and zero deck/queue boundary errors.

Four actual faulty implementations were submitted to the real comparison
checker and rejected, with saved witnesses independently replayed:

|Fault|Recorded witness|
|---|---|
|Opposite action composition|N7-K0000,d0,fork0/1,suffix00: correct outputs2/2, faulty4/4|
|Omitted queue contribution|N7-K0000,d2,prehistory00,suffix0: correct5/3, faulty3/3|
|One-step exponent/flush shift|N7-K0001,d0,lag1,uniform: correct1, faulty1/2|
|Wrong matching weights|m3,j1: fixed-support-zero mass1/3 becomes3/8; moved-three mass2/3 becomes5/8|

The actual JSON and Markdown writer was rehearsed on synthetic evidence fixtures
for agreement, a discrepancy with the replay flag set, incomplete coverage,
control failure and budget stop. These writer fixtures are not scientific
counterexamples.
The serialized verdicts are respectively AGREES_FINITE, COUNTEREXAMPLE,
INCOMPLETE, FAILED_CONTROL and INCOMPLETE. No target sign, rising curve or
agreement with producer theory determines continuation.

Two logging bugs were each fixed once, with sources and failed receipts
preserved in ignored storage and described in
[REPAIR.json](../results/queued_occupancy_law_independent_check_20261030/REPAIR.json).
The first duplicated the stage-name argument after writing the initial pilot;
that run is excluded. The second duplicated a clock field at forecast logging,
after a passed pilot/consumer. Neither changed the numerical model or panel.
Controls were rerun after each fix. A third workflow issue was an unused pilot
assertion requiring zero scientific discrepancies. It had not fired, but it
contradicted the required continuation rule. After removing it, the already
completed first pilot/full/consumer pass was archived under
generated/excluded_pre_gate_fix, and the entire unchanged pilot/full/consumer
sequence was repeated once. Only the repeated sequence is retained for the
verdict and counts here. The
[retained source commitment](../results/queued_occupancy_law_independent_check_20261030/RETAINED_PIPELINE_SOURCE.json)
predates that pilot. No earlier scientific result is erased or regraded; no
blindness or fresh-data claim is made. Scientific discrepancies remain results.

The retained deterministic six-key N7 pilot covers 36 records, 15,240 visits
and 336 rational cells. It agrees exactly, serializes both formats, rejects the
exponent mutation, and reconstructs into an initially absent directory.
Enumeration/serialization took 0.365616 seconds; independent reconstruction and
full pilot physical replay took 1.068648 seconds. Scaling their sum to 3,924 keys
gives 938.009 seconds; twice that plus 1,200 seconds reserved for delivery is
3,076.018 seconds, below 9,921.095 seconds remaining at the forecast. Thus the
entire unchanged panel was feasible and was run. Runtime did not require a
domain or sample-size reduction. The retained full enumeration, comparisons
and serialization took **268.580485 seconds**. The earlier archived full pass
also had zero discrepancies, but its coverage is not added to these counts.

## Independent reconstruction and scope of the result

The separate consumer imports neither numerical engine. It reads serialized
keys and path counts into empty owned storage, builds explicit rational M
matrices and literal d+1-letter reader distributions, reconstructs all rational
summaries and every discrepancy record, and independently rebuilds the matching
census. Its third physical implementation rotates card arrays and swaps
destination slots, enumerating complete literal words separately per lag.

It physically replays a fixed stratified six keys per N, both forks and all
delays: 72 records/30,480 visits, plus all 15 saved boundary witnesses and 4
faulty-implementation witnesses.
The reconstruction contains zero scientific discrepancy witnesses because the
complete primary panel contains zero discrepancies. Exact consumer counts and
elapsed time are recorded in the consumer receipt: **60.443774 seconds** for
the retained full reconstruction. No conditional finite agreement is inferred
from the replay subset alone.

**Finite agreement supports only the stated conditional algebra and finite
implementation.** It says nothing about N83 sampler uniformity, natural prose
crossings, the existence of a rising empirical strength curve, model exclusion,
removed key bits, recovery-gate credit or a new cipher candidate. It changes
no family weight, gate/card policy or shared ledger. The98% plus proven
equivalence recovery gate remains unchanged.

The [reproduction instructions](../results/queued_occupancy_law_independent_check_20261030/REPRODUCE.md)
give exact commands, dependencies, weighting, inputs, regeneration and checks.
The artifact-budget checker, task-local documentation/integrity checks and
staged whitespace check are run for delivery. Shared map generation and writes
to IDEAS, README, AGENTS, research-map.json/html are reserved for lane1.

NEXT: Derive an exact finite transfer operator for isolated forks under a specified first-order Markov source, retaining the queue and source context, then independently exhaust a tiny synthetic panel.
