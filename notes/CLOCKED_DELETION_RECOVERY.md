# Clocked rank deletion: a distinct exact recovery gate

October 9, 2026. This is a synthetic capability test, not an Eye decoder.
It investigates one complete transducer family before any actual-input search.
It leaves the mod101 observations unexplained and cannot be promoted as a
joint explanation from its structural features or a planted recovery alone.

**Deferred before full-size calibration.** Only the 158 tiny solver/oracle
comparisons and 7,776 known-key roundtrips ran. No fresh recovery packets,
full-size solver results, final source freeze, or Eye-input run exist. The
protocol below records a proposed experiment, not an executed recovery gate.
The user's constructive steering takes priority: this model supplies no joint
checksum explanation or independently useful prediction, so further calibration
is not the next research task. Preserve this draft without tuning or more runs.

Source review found the deletion equations and whole-key blocking sound, but
the tiny cases all use a single body. They do not adequately check shared keys
across multiple bodies. The runner's proposed withheld check re-encodes the
evaluator's plaintext after answer access; that is a consistency check, **not
a prediction sealed before answers**. General output-law identifiability is
also unresolved; the chosen exact-key criterion does not prove the absence of
other observational equivalences. These limitations must be resolved before
any separately justified reopening. See the [disposition and source hashes](
../results/clocked_deletion_gate_v1/DISPOSITION.json). Original scripts, controls
and draft protocol are preserved, including the superseded prediction wording.

## Encoder, inverse and parameters

Fix one secret order of 83 labels and one set Q of 27 distinct ranks from
0..81. A record starts with a public seed label, which is framing rather than
encoded plaintext. Reset the clock to zero. At event t, remove the previous
output from the full static order, select rank `(q+t) mod82`, emit its label,
and set previous to that label. Restore the static order before the next
selection. Every plaintext rank q in Q is legal at every event.

This is causal, reversible for a known key, and has no adjacent repeats.
Identical rank prefixes from a common seed produce identical output prefixes.
No finite-message flatness theorem or numeric-checksum property is asserted.

Let x(v) be label v's position in the full order. For an observed edge u to v,
its deletion rank and plaintext rank satisfy

```text
d(u,v) = x(v) - [x(u) < x(v)]
q_t = (d(u,v) - t) mod82.
```

These equations are necessary and sufficient for literal deletion/selection
under the given order, rank set, time origin and seed. They quantify over all
83! orders, all 27-rank sets and all finite legal input words. The exact solver
uses one permutation x, one rank-set indicator, and one comparison per distinct
directed edge. A repeated edge shares its deletion rank across every phase.
No numerical label order, source text, isomorph correspondence or fitted
alphabet mapping is supplied.

The earlier [rank-deletion bound](RANK_DELETION_SUPPORT.md) assumes an unchanging
allowed rank book; here that book translates by t. The earlier byte decoder
tests fixed orders and byte packing. The [period-83 wheel](PERIODIC_NOREPEAT.md)
is position-only, whereas deletion depends on the previous output and has
82 ranks. The [82-cycle deck](CYCLE82.md) moves cards persistently. This model
combines existing primitives, but its shared order-comparison constraints and
clocked ranks are a distinct hypothesis, not another setting of those tests.

## Key identity and falsifier

The key is the full ordered list plus the unordered numeric set Q. Permuting
the names of uniformly sampled plaintext actions is an unavoidable gauge;
action names are therefore represented by their rank values. No rotation,
reversal, unused-entry change or post-result decoder equivalence is allowed.
This is numeric-unit recovery, not recovery of language letters.

After finding one key, the solver blocks that complete order and rank set.
Only an INFEASIBLE second solve proves uniqueness within this family. A second
key, cap or unknown outcome fails the capability gate. It does not disprove
the family or justify a new equivalence convention. A future actual-input
INFEASIBLE result would reject only the stated framing and model; no actual
packet is authorized by this calibration protocol.

## Frozen calibration

First compare the exact solver, including the second-key result, to complete
tiny order/rank-set enumeration in 158 cases. Check another 7,776 literal
encoder/inverse roundtrips. The control suite has a 60-second budget and must
exercise infeasible, unique and multiple-key cases before preparation.

Four fresh independent seeds generate shuffled 83-label orders and uniform
27-subsets of the 82 ranks. Each case supplies eight records of lengths
115,115,114,114,114,114,114,114 including their seed label: 914 observed symbols
and 906 encoded units. A common random eight-unit header is followed by iid
uniform rank choices. All records share one public random seed label. A ninth
114-symbol record is reserved by the evaluator. This is a declared synthetic
source law, not an inference about Eye language or framing.

Each case gets one CP-SAT feasibility call of 60 seconds and one uniqueness
call of 30 seconds, with a 120-second outer process cap including model build.
Four cases run concurrently, one solver thread each. No objective, warm start,
restart, added seeds or budget extension is used. OR-Tools is pinned to
9.14.6206 from the already installed isolated dependency folder.

Freeze source, this protocol and controls before generating packets. Export
only the standalone worker and four input packets to a fresh solver directory
outside this repository. Keep answers and withheld messages in a separate
evaluator directory; export no historical answers. The process has no OS file
permission barrier, so this is separation with audited reads, not technical
blinding. Root is sole writer; reviewers read exact named files.

Seal all four chosen outputs before the evaluator reads answers. A case passes
only with the exact planted order and Q, a unique key, exact numeric plaintext
on all fitted records, and all 113 withheld outputs predicted correctly.
At least 3/4 must pass. Failure stops this version; it is not a cipher exclusion.
Passing only opens independent matched-null and prediction review, not an
automatic Eye run. The [protocol](../results/clocked_deletion_gate_v1/PROTOCOL.json)
and freeze record preserve the exact rules, commands and hashes.
