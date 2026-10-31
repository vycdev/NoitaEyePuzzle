# Step 765: binary index projection and counting

M1 is the pinned 753/749 finite IR and exact CNF. Every action, reader,
source-support relation, normalized packet, canonical token sequence, lazy
emission policy, and physical refinement rule is unchanged for M6 search.
The only replaced finite variables are `pathidx`. Their defining relation is
`i = N*p + next`, where `p` and `next` retain their original one-hot domains.

For a path-index domain of K=AN values M6 allocates b=ceil(log2 K) bits.
For each legal pair (p,next), one clause per index bit forces the binary code
N*p+next whenever those two original one-hot literals hold. Exactly one pair
holds, so there is exactly one code and no unused binary code is possible.
No independent domain constraint for that index is required.

Every action-output value needed by a mux is converted from its unchanged
one-hot domain to ceil(log2 N) bits, cached once per finite variable. Each
one-hot value implies every bit of its unique binary representation. A
constant is represented by signed TRUE literals. A cached conversion bit is
therefore a defined auxiliary, not a new key choice.

For each output bit, a padded binary mux tree selects the bits of Uflat[i].
Illegal padded leaves copy Uflat[0]; they are unreachable by the defining
index relation. A tree node z is exactly (s ? high : low), expressed by four
clauses. Equal children collapse to that child. Every retained mux-node
auxiliary is uniquely defined by its selector and children. The root bits
are equated to the bits of the original previous path position (or constant
card at the first step). Index bit order is least-significant first.

Consequently, every complete M1 assignment projects to exactly one M6
assignment on original finite variables plus the defined binary auxiliaries,
and conversely every M6 model reconstructs exactly one legal M1 path index.
The original path-index one-hot literals and the original linear-relation
selector literals disappear. This is a bijection after projecting those
representation auxiliaries, with identical keys and canonical token texts.
The proof applies to the finite relaxation at each refinement as well as to
full physical paths. Independently replaying every accepted class remains
mandatory and does not depend on this proof.

The original emitter asserts domain size <1000; the full N83 index requires
2241 values. M6 never invokes that one-hot guard for replaced path indices.
The original M1 guard is lifted only by arithmetic counting, never to emit a
full target-size CNF. All other domain guards remain active.

Full-size counts use exactly 753's compact action-table construction for its
88,108,488,218-clause comparator; enumerating all m-swap recipe rows at N83
is not itself feasible. This changes the representation of action legality
for the count audit only, as in 753. It does not change the key law. Search
and small catalogue equivalence retain M1's unedited recipe tables.
