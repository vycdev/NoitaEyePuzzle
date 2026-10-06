# Move connectivity control for the depth-one recency gate

The single-label feasibility-preserving move proposal has a genuine topology
problem: the legal set need not be connected under single-label changes.
`result.json` exhausts set partitions through six labels on a deterministic
family of short, body-resetting synthetic words. The smallest witness contains
independent `A-B-A` and `C-D-C` bodies, forcing A=B and C=D. The all-in-one
partition is legal, and `{A,B}|{C,D}` is legal, yet no legal single-label
reassignment from the all-in-one state can start that split. Label swaps are
not evaluated by this single-label graph.

Batch split controls split a supplied whole subset of one class into a fresh
class and require both resulting parts and the whole candidate partition to
satisfy every clause. Batch merge is always legal for legal source states:
merging plaintext classes can only add equalities. Every legal partition is a
coarsening of its own target partition, so from one pool, splitting target
blocks one at a time gives a legal path. This proves reachability when the
split subsets are known; it does not find them, and it gives no practical
search guarantee.

Therefore a legal-key validator plus single-label reject-on-invalid moves is
not a viable complete search strategy. A decoder search must include
coordinated split/merge moves or enumerate candidate partitions; it must also
avoid describing feasibility as successful decoding. The control is synthetic
and provides no claim about the actual cipher.


The original receipt remains at result.json; the corrected exhaustive and swap controls are recorded in attempt_03/result.json.

