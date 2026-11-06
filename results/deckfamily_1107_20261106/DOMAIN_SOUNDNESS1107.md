# Independent necessary-domain proof and finite family

The public puzzle recipe emits `D_t(bank[a_t])`, then right-composes
`U_c = tau_c C`, where `C(x)=x+1`, `tau_0=id`, and `tau_1=(p q)`.
Every message resets to one common unknown permutation `D_0` of the 83 glyphs.
Source ranks are 0 through 26. Every arithmetic bank in this experiment is
injective because 83 is prime and `m` is nonzero modulo 83.

## Translation quotient

Conjugating every site by a translation preserves the directed cycle C.
Translate p to zero: the bank becomes `(m a+s-p) mod83`, and the other
endpoint becomes `k=q-p`. The same unordered transposition can instead be
normalized from q; that gives `(m,s-k,83-k)`. Exactly one of k and 83-k is
in 1..41. No nonzero translation stabilizes an unordered pair in odd order:
a translation that exchanges the endpoints would require twice its displacement
to be zero. Thus the representatives are exactly 82*83*41 = 279,046 geometries.
The experiment uses no reflection or source-letter relabelling quotient.
The centralizer of a directed full cycle consists of its powers, hence precisely
these translations; a reflection sends C to its inverse and is not silently used.
Literal card-array conjugacy checks on reduced n=7,8,9 cover all reduced ports,
all invertible multipliers, and all bank shifts. Even-n half-turn stabilizers
are explicitly excluded from the uniqueness claim; the actual n=83 is odd.

## Tier A

For each site x, let R_0(x)={x}, and
`R_(t+1)(x)=R_t(U_0(x)) union R_t(U_1(x))`.
These are exactly the possible initial origins of an individual card lookup
when past actions are unrestricted. Put `B_t=union_a R_t(bank[a])`.
The initial site of the fixed observed glyph at any body position t must lie
in B_t, under every source sequence, naming, and fixed letter-to-action map.
Two occurrences of the same glyph whose B sets are disjoint are impossible.
An empty intersection over several occurrences is also impossible. Neither
certificate assumes that different action paths are jointly realizable.
The fast implementation uses the algebraically equal rotating coordinates
below; the independent replay uses literal right-action coordinates above.
Every retained tier-A certificate is independently replayed, including its
site counts, without executing the fast implementation.

## Tier B

Write `D_t=D_0 F_t C^t`. The transition changes only F entries at
`p+t` and `q+t` modulo 83. Each changed output is a conditional equality
with one of the two preceding entries; the source rank controls the public
parity action in P. U permits either action at each prefix node without
requiring one common letter map, and therefore includes every fixed 27-bit map.
An observation equates the initial origin at `bank[a]+t` to `N_g`, the single
initial site for glyph g. All 83 N variables, including unseen glyphs, form a
bijection. Equal ciphertext prefixes share their reset path: for any fixed
legal naming and fixed letter map, an injective bank gives a unique source
rank from the output and entering deck, then a unique action and next deck.
This sharing remains a necessary condition for every fixed letter map in U.
U is a relaxation for that fixed-map family, not an assertion of independent
physical actions across otherwise identical reset prefixes.

Origin components begin at their true singleton and later forward unions.
Source letters and action classes begin unrestricted. Every update retains
all values supported by its exact local conditional equality, source-action
relation, or observation. An unselected origin component is restricted by an
observation only if every remaining source choice selects that same component.
This avoids imposing the observation on a component that need not be read.
The independent Python checker and fast C++ implementation were separately
written from these relations; neither imports or copies 1086/1104 deck code.
The new literal encrypter constructs all physical card-array entries after
every output and does not use the rotating circuit.

The naming routine first obtains a perfect matching by augmenting paths.
In the directed graph on glyphs, an edge g->h means that g can take the site
currently assigned to h. An unmatched edge belongs to some perfect matching
exactly when it lies in an alternating directed cycle, equivalently when h
can reach g. Matched edges are always retained. Transitive closure therefore
retains exactly all edges of all perfect matchings. Failure to find a perfect
matching proves Hall infeasibility. Full permutation enumeration checks the
independent routine edge for edge on 128 fresh reduced graphs.

All deletions are necessary local consequences. A complete physical witness
is itself a matching and supports every local relation, so induction preserves
it through every deletion and every fixed-point iteration. Domains decrease
monotonically and there are finitely many values, so iteration terminates.
EMPTY certifies impossibility. OPEN denotes a necessary relaxation; it is
not a physical key witness, selected naming, plaintext, or recovery result.
The tier-B certificate is the frozen deterministic fixed-point EMPTY result
with member coordinates, packet hash and implementation hash, independently
replayed on the reserved uniform death sample. Tier-A certificates additionally
carry explicit occurrence coordinates and origin-site counts.

Opening pairs are the root two-source assignments compatible with final
source/action/origin/naming domains and with a perfect naming matching after
both initial origins are assigned. Their census is exact for this stated
necessary relaxation. It does not certify a whole physical path or a complete
1099 source-class census. All true pairs survive this necessary filter.
No language score, guessed source word, detected-copy assumption, or source
prior enters either legality tier.
