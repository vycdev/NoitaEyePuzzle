# Shared-difference strengthening: matching and conditional path support

SOURCE and hand mathematics only. This note reads no actual graph, word,
numerical receipt, private fixture or ninth record, and executes no solver,
control, language component or custom function. The consumed wholeword and
rigid14 implementations remain unchanged. This note grants no runtime or
input admission and does not establish an Eye solution.

The antecedent is the fixed model already defined in the reviewed source:

    Q={0,33,...,58}, M=83,
    q_i-q_(i-1)=D[c_i] mod83 for i>=1,

with one shared inverse permutation D and unrestricted, separate preceding
memory seeds for each body's first output. A future actual stage must derive
the all-83 interior-output premise afresh before using the permutation rule.
No first rank, D value, translation, scale or sign gauge is justified.

The immutable wholeword source is
`scratch/plaintext_difference_wholeword_csp_core.py`, SHA256
`c2145ed85f24f3915ab723b6a1403943569db0c06c0aea54ea4552e29d1b28f7`.
Its current propagation uses ternary support and singleton AllDifferent.
The proposed rules below add information; they are not a larger resource
allowance for that consumed implementation.

## A complete matching is a necessary AllDifferent condition

Let A_c be the current domain of D[c]. Form a bipartite graph whose left
vertices are the 83 cipher labels and whose right vertices are residues 0..82.
An edge c--d exists exactly when d belongs to A_c. Any common inverse table
chooses 83 distinct edges, one incident to every vertex: a perfect matching.

Consequently the absence of a perfect matching is a sound contradiction.
This is strictly stronger than removing singleton values from other domains.
For example, domains A_0=A_1=A_2={0,1}, A_3={2,3,4}, A_4={2,3,4} contain
no singleton but the first three labels have only two possible images.
This abstract five-variable control has no plaintext or actual input.

An individual edge c--d is supported by AllDifferent exactly when a perfect
matching containing it exists. Fix c to d, remove that left/right pair, and
check whether the remaining graph has a complete matching. If it does not,
d can be removed from A_c. Exhaustively checking each extant edge by this
definition is finite and avoids relying on a specialized alternating-SCC
implementation for the initial correctness version.

A sound compact negative witness is a Hall-deficient set of left labels S:

    |union_(c in S) A_c| < |S|.

An independent checker can literally reconstruct this union and compare
cardinalities. A maximum matching can yield such a set by following alternating
paths from unmatched left vertices. The unmatched root reaches left vertices
S and right vertices T with N(S)=T; no reachable right vertex is unmatched,
otherwise an augmenting path exists. Matched right vertices correspond to
reachable left vertices other than the unmatched roots, so |T|<|S|.

For edge rejection, publish the deficient set in the reduced graph after the
declared c=d restriction, or publish the equivalent full-domain Hall statement.
The checker must validate the restriction and the exact domains at that proof
point. A claimed matching cardinality or producer search counter is not proof.
One perfect matching supports only the chosen edges, not every domain edge.

## Conditional wholebody paths can reject a shared inverse value

Fix one proposed value D[c]=d while retaining the other inverse domains.
For a body, let B_i be its current domain for rank q_i, a subset of Q.
At interior position i, define the allowed increment set

    E_i={d} if c_i=c, otherwise E_i=A_(c_i).

Define reachability sets by

    F_0=B_0,
    F_i={y in B_i: some x in F_(i-1) has y-x mod83 in E_i}.

If any F_i is empty, no complete rankword for that body extends D[c]=d,
so the proposed inverse value can be removed. The same fixed d must be used
at every occurrence of c in the body. Allowing a different value at each
occurrence of c would miss this strengthening.

Other repeated labels are temporarily allowed to choose different members
of their common domain at different occurrences. This is an over-approximation:
every complete shared-table rankword is still represented by the recurrence.
An empty reachable set therefore remains a sound rejection. A nonempty path
does not prove that those other repeated choices can be made consistently,
nor does it supply a common inverse, key or plaintext.

Each body is tested separately. There is no edge across a reset, no final-to-
initial wrap, and no condition on its preceding memory seed. Once a first
rank and complete inverse are chosen, the first observed output determines
that unrestricted seed. The first cipher label does not enter this path test.

An independent negative checker can reconstruct ordinary sets from the saved
domain snapshot and the literal body. It need not trust bitmask transitions,
cached reachable sets, an owner propagation order or a claimed empty endpoint.
Every iteration is bounded by the fixed body length and finite Q. Forward
and backward support can additionally prune rank domains, but that is a
separate rule requiring an explicit proof contract.

This conditional path rule can be viewed as singleton consistency for one
shared inverse variable across the whole chain. In a proposed implementation,
it should have deterministic ordering and its own predeclared finite work
limits. It must not silently become a full exhaustive inverse search inside
what is described as a single propagation task.

## Preserve a branch tree without copying a propagation transcript

A prospective stronger search can keep only its complete branching tree,
declared branch variables/values and terminal contradictions or full witnesses.
An independent checker can start from the fixed problem, recompute its own
sound propagation at each node, and verify the complete child partition.
This changes the proof representation, not the logical stopping condition.

The checker must reproduce the domains needed by each saved branch. If its
propagation is weaker or ordered differently, it cannot blindly treat an owner
branch list as exhaustive. One safe contract is a separately specified canonical
fixed point with deterministic rule order; another is to preserve enough
domain-change justifications for independent validation. Both require new
source, controls and resource scopes. Neither is implemented by this note.

Every completed branch must either have a checked contradiction or a complete
table/rankword/seed witness with literal forward re-encoding. Missing children,
partial trees, resource exhaustion, bad domains, incomplete path or matching
proofs remain UNKNOWN. A compact trace is not permission to skip contradiction
checking, assume a gauge or interpret a stopped search as exclusion.

## Prospective independent controls and limits

New controls should distinguish the added rules: a nonsingleton Hall failure;
a Hall-supported positive matching with all edges checked; a shared repeated
label whose fixed value has no wholebody path; a path that exists only because
other repeated labels were relaxed; and positive word plants with independent
literal permutation/first-rank oracles. These are prospective requirements,
not constructed or executed controls or calibration claims.

The complete control set, exact algorithm, proof wire, loop/counter limits,
outer byte/allocation caps and independent verifier must be frozen and fully
reviewed before any new execution. Actual first-eight input must be acquired
afresh only in a separately marked stage. The ninth remains unused until a
candidate mechanism and meaningful content justify independent holdout testing.
No control, solver, RAW, private, language table, historical numerical result
or additional actual attempt is admitted here.
