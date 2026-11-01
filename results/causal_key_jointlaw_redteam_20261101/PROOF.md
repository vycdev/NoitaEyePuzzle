# Independent paper argument, step834

Start 2026-11-01T14:36:36Z; written before numerical outcomes. One author,
independent implementation, disclosed claims; no person-level blindness.

Let 1<=A<=N-1 and N>=3. Each context carries an independently uniform ordered
A-injection into the labels other than the entering output. A prefix context
is a source history; a feedback context is (time,previous output). Reset is
virtual coordinate0. A fixed source, independent of the key, encounters a new
context at every time along one body, even in feedback because time is part
of the address. Conditional on the complete past, the selected image is
uniform on the N-1 permitted labels. Both fixed-word laws therefore assign
(N-1)^(-L) to every legal no-double wire of length L and zero to every other
wire. This is an iid-table ensemble assertion, not a single-key frequency law.
Source mixtures independent of the key inherit the equality.

The fork requires A>=2: use source words auu and buu, a!=b. Their root images
are distinct by injectivity. At time1 the two feedback addresses have different
previous outputs; the prefix histories also differ. These two independent
injections have permitted sets with N-2 common labels. Thus the probability
of second-output coalescence is (N-2)/(N-1)^2. Conditional on that event,
feedback time2 uses exactly the same (2,previous) address and the same input
u in both bodies, so the third outputs agree surely. Prefix histories au and
bu remain different; their fresh independent injections give third equality
with probability 1/(N-1). The joint second-and-third equality probabilities
are respectively (N-2)/(N-1)^2 and (N-2)/(N-1)^3. The root injection and later
tables are independent. Distinct-context independence, reset, source/key
independence, and reuse of the very same key across bodies are essential.
With separate independent body keys the entire pair law factors into the same
two one-body laws for both models, hence NO_CONTRAST. In particular the two
root images need no longer differ. A=1 admits no distinct-letter fork.

For N3,A2,L3, the source tree has seven internal nodes. Each prefix bit affects
a reachable node and can be recovered from the complete response function:
follow that history and inspect the output for next input0. Thus all128 prefix
keys give distinct functions on epsilon and all8 length3 words. Responses at
shorter histories are determined by these leaves; no extra depth is inferred.

Feedback uses bit0 at the root, bits2 and3 at time1 (previous1/2), and bits4,5,6
at time2. Bit1 (time1,previous0) is unreachable from reset. Both source inputs
at either time1 state produce every label other than that state. Their union
is all three labels, so all three time2 contexts are reachable in the complete
source tree, whatever the key. Each of these six used bits is recoverable from
the function. Consequently there are64 functions, each with exactly two of
the128 padded keys; the padded-key entropy7 is function entropy6.

Every feedback function has a prefix realization by assigning each prefix
node its reached feedback injection. At time1 the two first outputs are1/2
in some order; their successor sets intersect in exactly label0. Thus exactly
two depth2 histories reach0. Prefix permits their next-input injection bits
to differ; feedback forces them equal. This single binary constraint removes
exactly half the prefix functions. Feedback support is a proper subset of
prefix support, intersection64, prefix-only64, feedback-only0. Different
ensemble laws do not imply disjoint deterministic transduction sets. The
complete-law check, including every ordered source pair, is still necessary:
a single advertised event does not certify the implementation.

The induced uniform response-function laws have entropy7 and6 bits. For a
deterministic factory fed by b fixed fair master bits, its function support
has size at most2^b and every atom has mass an integer multiple of2^(-b).
Exact uniform prefix/feedback function laws therefore require b>=7/b>=6,
respectively; these bounds are achieved here. Using all seven padded feedback
bits does not make a seventh distinct-function bit. This is a finite factory
lower bound, never an estimate of an actual cipher's key or recovered bits.
A variable-length terminating fair-bit factory has expected input length at
least the output entropy (its stopping transcripts form a prefix code);
worst-case length and expectation are different costs. A nonuniform factory
must supply at least that output entropy and the appropriate atom masses;
support alone does not ensure a uniform law. A deterministic finite PRNG with
b fair seed bits cannot exceed2^b response functions or evade divisibility;
having enough seeds does not establish independent uniform context tables.
No full-depth or native keyspace assertion is made.

Local inversion follows by locating the observed output in the ordered
injection; source history and feedback addresses can then be reconstructed
inductively. Excluding the previous label proves no doubles. Naming conjugates
the output coordinates and reset, without creating sensitivity evidence.
