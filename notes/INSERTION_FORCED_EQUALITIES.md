# Key-independent plaintext equalities under fixed insertion

This test extracts a conditional plaintext equality skeleton, not a key or
letter assignment. It asks whether the existing fixed-insertion model says
anything about unknown content beyond the literal shared ciphertext prefixes.
No source language, dictionary, assumed isomorph plaintext or rank palette is
supplied. No claim of community-first discovery is made.

## Family and proof

The deck has N distinct labels. Each action emits its selected card, removes
it, and reinserts it at one fixed depth k. A stationary injective map takes
plaintext symbols to selected ranks. Bodies reset to one common unknown deck
and share the same first output. All depths k=0..N-1 and all initial deck orders
are allowed. There is no assumed bound on the plaintext inventory. A smaller
inventory or specified source might force additional equalities; this test
does not solve those constraints.

Use the exact owner routing and affine rank theorem in the
[existing derivation](../results/fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md).
After the first output, the pivot is at k. Each other label starts with its own
owner tag; when a new pivot is emitted, it exchanges owner tags with the old
pivot. Owner routing therefore depends only on ciphertext. Each of the N-1
initial tags has a fixed side bit L, with k equal to their sum.

For a previously emitted nonpivot c, let S be the owner tags of the other
nonpivot labels emitted more recently than c, and let n=|S|. Then

`r = k + 1 + n - sum(L_s for s in S) - (n+2)L_owner(c)`.

Replacing k by the sum of all side bits makes this an affine row `(b,a)`:
b=n+1; a has coefficient 1 off S and owner(c), 0 on S, and -(n+1) at owner(c).
An immediate pivot repeat instead has b=0 and all coefficients 1. The rank of
a first occurrence remains dependent on initial order and is omitted.

Every Boolean side vector is realizable by a deck at depth k=sum(L). Thus two
such rows give equal ranks for every allowed key if and only if their constants
and all coefficients are identical: evaluating their difference at the zero
vector and each unit vector proves necessity. Sufficiency is immediate.
This completeness assertion concerns the modeled repeated-event ranks only,
over **all** depths and unrestricted rank inventories. It is not a claim that
all other positions must differ in the true plaintext.

Equal ranks imply equal plaintext under the stated stationary injective map.
This does not assume that equal ciphertext means equal plaintext. The common
reset deck and first output are necessary for comparing rows across bodies
in the same owner-tag basis. Independent decks require independent variables.

## Test and interpretation

First, enumerate all length-four ciphertext words starting in label0, including
adjacent repeats, on deck sizes2..5. For every initial deck and insertion depth,
compare the derived rows with literal remove/insert ranks. Independently check
row-pair equality against their complete Boolean-cube value vectors.

Then compute row classes on the existing first-eight, marker-removed packet.
The packet has been used extensively; this is not a held-out validation. No
ninth message is needed, and the earlier all-nine observations are already
known. Compare classes with equality from identical literal ciphertext
prefixes. Record each class joining more than one prefix component, using
zero-based body event indices.

The test is useful only if it yields constraints beyond those shared prefixes.
Even then, every equality remains conditional on the mechanism. A candidate
source violating one would be incompatible with the stated model; passing
them would not validate the source or decode anything. Zero additional classes
means this exact row-identity extraction adds no content constraint on the
chosen packet. Do not tune depth, framing or sources after that outcome.

The falsifier for the derivation/implementation is any literal-rank mismatch
or counterexample to the universal-row criterion. The actual packet alone
cannot validate its own unknown plaintext. This is family-property analysis,
not an actual-input key-recovery run; the existing recovery gate remains intact.

## Reproduction

Python >=3.10, standard library only:

```text
python scripts/fixed_insertion_equalities.py controls
python scripts/fixed_insertion_equalities.py eye
```

The frozen source and packet hashes, budgets and access scope are in
`results/fixed_insertion_equalities_v1/`. Existing result files are compared
without overwriting them. Root owns the implementation; reviewers are read-only.
