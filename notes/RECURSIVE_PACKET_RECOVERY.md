# Can the recursive packet cipher be recovered?

This is one capability test for the exact [published operation](RECURSIVE_PACKET_PATTERNS.md).
It does not extend the completed short-window search. The unknown is the full
83-card state; plaintext ranks remain unrestricted in 0..41. No language score,
known plaintext or mod-101 condition is supplied. No Eye recovery is authorized
by this synthetic test alone.

## What a recoverable key means here

Every allowed selector moves its emitted card to position 82. For any deck
after the first emission, all 42 selectors have distinct initial-deck preimages
that emit the same first label and reach that deck. If all records share that
first label, these alternatives can use identical suffix ranks in every record.
The literal original initial key and first plaintext unit are not identifiable
under this unconstrained-rank model.

Further ambiguity can occur inside a common prefix. For an old-to-new position
permutation G_p, a previous emitted card moves from 82 to f(p)=G_p(82).
For example f(4)=f(39)=1. If every record shares two ciphertext labels, fix
the common state after both. Both selectors in that fiber give predecessor
states with the correct previous label at 82, and both have first-step
preimages. Their later suffixes can be identical. A fiber collision at an
arbitrary later step need not extend through all earlier prefix constraints.

The predeclared key equivalence is equality of the **entire deck immediately
after the longest common ciphertext prefix**. Equal decks there decode every
subsequent label identically. This definition uses ciphertext alone to select
the checkpoint; it does not inspect a hidden answer. It does not assert that
the checkpoint deck is unique or recoverable. Initial-key equality, prefix
plaintext, full plaintext, and suffix plaintext are scored separately.

## Exact occurrence-interval model

One common permutation X gives each label's position at that checkpoint. For
each body and label, track its position only until its first occurrence, then
from position 82 between successive occurrences. At an intervening output,
the shared plaintext selector p must differ from the tracked label's current
position; apply G_p. At the label's next occurrence, its position must equal p.
There is no need to track that label after its last occurrence. Selectors for
identical ciphertext prefixes share variables because the known-state inverse
is deterministic. All initial positions satisfy AllDifferent.

Each packet of old positions [lo,hi) moves by delta=83-hi-lo. A transition is
therefore represented by one row (p,lo,hi,delta), bounds lo<=x<hi and y=x+delta.
The full source operation needs 219 packet rows rather than 3,486 separate
position images. The inverse uses [83-hi,83-lo) with displacement -delta.

Header reachability is retained: reverse the common header using these inverse
maps, requiring each prior emitted label to be at 82. Set only the first rank
to zero, using its proved initial-key freedom, to construct a representative
initial deck. Forward decoding must reproduce all selected rank strings and
the observed input. A second solve forbids the selected checkpoint deck and
must prove INFEASIBLE to establish uniqueness. A timeout proves no uniqueness.

## Frozen capability decision

Before fresh packets, compare complete feasible checkpoint-deck sets against
literal enumeration of initial keys. Exhaust all two-body, length-four,
no-adjacent-repeat packets with a common first label for N=2,3, and add four
fixed packets each for N=4,5. These are visible implementation checks, not
blinded recovery successes.

The capability batch has four independently seeded random 83-card keys. Each
has eight records totaling 914 events, a common eight-unit header and uniform
42-rank tails. The first two tails start with distinct uniformly chosen ranks,
ensuring that the maximal common prefix is exactly eight. Each case also has
a withheld ninth record of 113 units. These are synthetic fixtures, not a
language model or an unexposed ninth Eye message.

Freeze source and settings before generation. Per case allow 30 seconds to
build, 60 seconds for feasibility, 30 for uniqueness, and a 125-second outer
process timeout. Use one solver worker, the specified fixed solver seed,
128 MiB maximum serialized model and a requested 2 GiB solver memory limit.
The memory setting is not a claim of an operating-system memory sandbox.

A success requires the exact checkpoint deck, proved uniqueness, exact
training suffixes, and an exact withheld suffix. At least three of four must
succeed. Capped, ambiguous, erroneous and incorrect cases fail capability;
timeouts remain UNKNOWN for exclusion. A failed batch stops this version:
no added seeds, time, alphabet settings, or scoring adjustments. Passing
still requires matched nulls and independently checked predictions before
any separate actual-input recovery protocol.

## Result: stopped at 0/4

All four fresh cases hit the outer timeout without a candidate. No uniqueness
or plaintext prediction was reached. The [independent post-seal audit](../results/recursive_packet_recovery_v1/EVALUATION_REVIEW.json)
verified the recorded hashes and separately re-encoded all 4,108 training and
withheld events. Each fixture has the declared eight-event common prefix.
The empty worker logs do not locate the internal phase that timed out.

This version fails capability and is stopped. No matched nulls or Eye recovery
ran. The result does not falsify the cipher family. False exactness flags in
the evaluation represent absent predictions, not proposed wrong plaintexts.

## Storage and reproduction

Root writes the implementation. Read-only reviewers own no paths. The worker
receives only its exported script, protocol and input packets in a temporary
working directory. Answers and withheld inputs remain in a separate evaluator
directory outside both that directory and the repository. All four candidate
files are sealed by hash before the evaluator reads answers. This prevents
accidental input mixing; it is not OS permission isolation or model-wide
blinding. Historical answer files are not moved or copied.

The evaluation publishes seeds, hashes, sizes and summaries, not bulk plaintext
or keys. Retain external answer files and receipts. Dependency versions are
pinned in `results/exact_wheel_gate_v1/requirements.txt`; the existing dependency
installation is reused without rerunning that stopped experiment. The frozen
protocol records commands. For a historical replay, copy its protocol and
control receipt into a fresh output directory and pass that directory with
`--out`, and the four published seeds with `--seeds` to `prepare`. Such a replay
is explicitly marked as a replay and cannot run in the official gate's output
directory. The four keys and seeds must be distinct; a collision stops the
preparation rather than triggering resampling. Only a finished process with
a completed feasibility result can count as success, even if a capped process
left a candidate file.
