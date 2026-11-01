# Step785 delayed open toy

All sites and letters are named. The pull update is `D'[x]=D[U_old[x]]`,
where `old` is the FIFO entry emitted three clocks earlier; a blank uses the
fixed `S(x)=x+1 mod N`. Reading occurs before updating. At delay zero the
current letter commits and there is no register shift. Bodies reset deck and
FIFO independently. No guard or auxiliary bank is added.

For R at N11, X={0,2,4,6,8}, its complement has six sites including10,
and `read(a,q)=2*((a+sum(q_i+1 for nonblank q_i)) mod5)`.
The unchanged maximal matching/interleave rule at prefix k2 selects one
uniform unordered pair in X and one in its complement, independently per
named letter. A random maximal matching with a shuffled edge order gives the
same partial matching law: each selected pair has the same number of maximal
extensions. There are150 action maps per letter. The spare site is part of
the six-site complement; it is not an independently fixed site.

For I, the bank is an independent A-subset of the cycle with a cyclic origin.
The pinned735 stars-and-bars construction chooses a uniform composition of
N−2A extra gaps and a uniform starting site. Its A representations per bank
give uniform unordered banks, each with A equiprobable origins. Read at
`B[(a+sum(q_i+1)) mod A]`. The k2 law selects one disjoint pair in B and
one in its complement. There are84/126 action maps for A3/A4. Odd k1 has
no integral balanced k/2 definition in the unchanged IRREG law; that
report-only census case is explicitly NOT_DEFINED rather than rounded into
a new law. The primary k2 family is legal.

For a rail with n sites and j disjoint unordered pairs,
`M(n,j)=n!/((n−2j)! 2^j j!)`. Abstract labelled R keys number
`N! [M(|X|,jx) M(N−|X|,jy)]^A`. I keys include
`A*N/(N−A)*choose(N−A,A)` cyclic-origin bank choices and `N!` decks,
then the independent within-bank action choices. These count descriptions,
not distinguishable keys, recoverable entropy, or the support of finite seeds.
The fixed delay adds no key choices.

Every allowed T preserves the read bank B and its complement. B is independent
in the cycle, so `U(B)=S(T(B))=S(B)` is disjoint from B. A card just emitted
at B moves outside B under the inverse physical update. The next read stays
in B, including warm-up blanks. Thus doubles are impossible for every key,
deck, plaintext and reachable register. No key rejection or orbit selection
is required; S by itself is an N-cycle and belongs to the blank-commit action
set used in the reported orbit census. Action-only orbits are reported
separately in the supplementary census.

Two registers agree after d common letters. At that boundary let sigma be the
face-label bijection sending the first deck to the second. Every subsequent
common right action preserves `D2=sigma(D1)` and every common read commutes
with sigma. The fixed relabelling is a ciphertext relation, not plaintext
recovery.

The decoder enumerates a shared partial injection from observed labels to
initial cards while guessing numeric letters, carrying the delayed register
and physically updated deck. Unused card names are completed only after a
full text. The node cap and first-binding traversal are exactly774's design.
Every R/I key has S crossing its bank, so774's OPEN crossing rejection accepts
every draw; there is no hidden selection for coverage or legality.

The direct CNF uses744's finite model and one-hot emitter,753's unchanged source
support, a labelled reset deck permutation, the exact matching law and a
delayed physical deck tableau. Queue contents are prior plaintext variables;
their modular sum selects the reader, and the t−d letter selects the action.
No free shuffle or arbitrary site conjugation is introduced. Numeric letters
are not restricted-growth constrained: arbitrary renaming would change the
register's arithmetic. Canonical classes are formed only after legal physical
replay. Tiny exhaustive identity checks compare all numeric texts, a stronger
check than comparison of canonical class sets alone.

OPEN means only more than f=5 labels, not uniform output. Flatness and the
majority-clock-parity bank classifier are descriptive. The classifier uses
only ciphertext occurrence positions, predicts bank membership on ties,
and is scored on observed labels against the initial deck's B faces. We
also report balanced accuracy and all-gap / gap≤12 parity shares. It is
fixed before any search and does not gate a method or family.

A first source-positive physical class may be the planted class or a rival.
Both count as first-class events. All rows remain at weight zero, remove no
Eye key bits, and give no credit toward the98% plus proven-equivalence gate.
