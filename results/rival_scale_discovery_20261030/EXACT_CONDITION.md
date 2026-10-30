# Period-two reader/action symmetry

Let a legal key emit D(r_a), then update D to D composed with U_a.
Readers are injective. Let sigma exchange two letters and fix all others.
Suppose a site involution H satisfies:

1. H preserves the key's region F, and H(r_a)=r_sigma(a).
2. H composed U_a = U_sigma(a) composed H for every letter a.

Keep the readers and initial deck. Define U'_a=U_a composed H and replace
letter a at clock t by sigma^t(a), independently restarting t=0 in each body.
Then every ciphertext is identical, for every finite collection of texts.

Proof: the rival deck at clock t is D_t composed H^t. Emission is
D_t(H^t(r_sigma^t(a)))=D_t(r_a). Using equivariance and H^2=identity,
the next deck is D_t H^t U_sigma^t(a) H = D_t U_a H^(t+1).
Induction starts at the common reset deck. This is a full-state identity,
so no assumption about small deck size, an odd prime, or a text period enters.

For the TC factorization U_a=S composed T_a, set S'=S composed H and
T'_a=H composed T_a composed H. Conjugation transports every recorded
transposition endpoint and preserves its number and order. H preserves F,
so the same within/cross-region recipe types remain legal. The shuffle S'
has positive support in the finite TC law for 0<c<1: any permutation's
crossing rows can be uncrossed by a matching and the remainder permutes each
region. No-double legality survives because H permutes the reader bank:
U'_a(R)=U_a(R), and the forbidden reader r_a was already outside that set.
Thus this construction is legal under the support of the two tested TC/K0
families. It does not assert equal prior masses for the original and rival.

Necessity holds within the stated full-state ansatz, for all possible words:
if readers and reset deck are unchanged, D'_t=D_t H^t and the odd-clock
letter map is sigma, then the first transition forces U'_a=U_a H. The next
emission forces H r_sigma(a)=r_a, and the next transition forces
H U_sigma(a) H=U_a. These imply conditions1/2 except F preservation, which
is an explicit sufficient legality restriction of our neighbourhood.
For a single finite text, unqueried sites and unreachable transitions need
not obey these identities. The condition is therefore not necessary for
every finite rival. The broader finite deck theorem from732/736 remains:
queried initial-deck sites must have exactly the observed label equalities.

For a specified naming, the cost is

    C_odd = sum over bodies b and odd t of 1{p[b,t] is in the exchanged pair}.

An opening-trie node contributes its number of descendant bodies times
that indicator. After branching, count each body cell individually, even
when tokens agree. Let C_even be the analogous even-clock count. Under
one optimal global alphabet permutation the exact distance is

    C = min(C_odd, C_even),   G = 1 - C / sum_b length[b].

The contingency matrix has one2x2 block for the exchanged pair and diagonal
entries for every other letter, so the only useful assignments on that
block are identity and exchange. This proves the minimum formula. If the
odd naming is optimal, extending a body by one cell adds one exactly when
its new clock is odd and its token is in the pair. With stationary pair
frequency f, the expected unaligned cost is f/2 times the added length;
the exact formula, rather than that distributional approximation, is used.

The saved732400000 witness, after deck-coordinate conjugation and one
global alphabet alignment, has unchanged readers[2,6,5,3], identity reset
deck, sigma=(2 3), H=(0 1)(3 5), and U'_a=U_a H for all four letters.
Its original reader/action/deck arrays differ only because the enumerator
uses different site coordinates and anonymous letter names. In common
coordinates every action and the common shuffle change; the initial deck
and readers do not. Exactly21 cells change, at clocks3,5,7,11,13,15,17.
All are occurrences of letters2/3 at odd clocks. Three cells share the
012 opening node at clock3; the remaining18 lie on singleton paths.
Five changed cells meet the older inclusive per-body opening cutoff,
which counts the fork token too; that is a different statistic.
