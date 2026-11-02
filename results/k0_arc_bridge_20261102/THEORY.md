# K0Q frame law and constructive sampler

Fix N=83, |F|=41, |N\F|=42, |R|=A and H=14. The reference frame law is
TC109's uniform-shuffle law: the ordered reader is uniform without replacement;
F is a uniform 41-set containing R; independent uniform within-region permutations
are followed by K disjoint cross-region image exchanges, with
K ~ Binomial(41,15673386/10^9). The deck is an independent uniform permutation
(the favorite-card representation gives this same marginal). This is the
probabilistic shuffle prior implemented by TC109. It does not enumerate the
finite deterministic PRNG seed image or assert independent floor buckets in the
literal 32-bit stream. All action proposals, rejection carry-over and the
100000 cap use the actual unmodified Core.rng stream.

The root convention is fixed: start at literal site 0, follow S, and stop on
visiting the 14th F site. Reject if the cycle closes before that visit. W is
those first 14 F sites, without an omitted F site in the stretch. Condition on
P={p in R:S[p] in R} being a subset of W. There is no restart on another cycle,
choice by text, language score, output, detector or cap success. WN is the first
13 N sites in canonical cycle order, rooted at 0 and then least unseen roots.
The physical stretch includes any intervening N sites; its span counts edges,
so a 14-site all-F prefix has span 13. The root convention is an implementation
choice fixed before any bridge outcomes, not a claim that all arc conventions
have this prior price.

Given K=k, S is uniform among permutations with k F-to-N and k N-to-F edges.
Their number is 41!42! choose(41,k)choose(42,k). Every accepted permutation has
exactly one prefix path from 0 through its 14th F site. Classify that path by
root type (R, F\R, N), r visited R sites, n visited N sites and x F-to-N edges.
It has x+1 N-to-F edges for an N root and x otherwise. The number of binary
F/N words is choose(13,x)choose(n-1,x-1) for an F root, and
choose(13,x)choose(n-1,x) for an N root, with the all-F boundary handled
separately. Multiply by the binomial choice of R positions among the F
positions and by falling factorials for all distinct labeled path vertices.

After fixing the path, remaining rows have three types: a unvisited R rows,
b unrestricted F rows (including the last path vertex), and c N rows.
Columns have counts cr, cb, cn of R, F\R and N. For l remaining F-to-N and
h remaining N-to-F edges, let u be the number of restricted R rows sent to N.
The exact number of completions is the sum over legal u of

    choose(a,u) choose(b,l-u) choose(c,h)
      (cn)_l (cb)_(a-u) (cr+cb-a+u)! (c-h)!.

Restricted rows left in F must land in F\R; all other remaining assignments
are unrestricted within the selected regions. The sampler selects u with
these integer weights, selects each row/column subset uniformly, and assigns
each remaining bijection uniformly. Thus every legal completion has equal
probability conditional on its prefix and k.

Let L=lcm_k choose(42,k). After cancellation of choose(41,k), each state's
unnormalized integer weight is its path-and-completion count times the root
type's size times

    q^k (10^9-q)^(41-k) L / choose(42,k), q=15673386.

The exact normalizer divided by
83 (10^9)^41 41!42! L is Pr(condition). Integer randrange and cumulative integer
weights avoid floating-point categorical approximation. Region and reader
labels, ordered reader names and deck labels are sampled uniformly with the
selected root type. The result is exactly the stated conditional shuffle law.
Finite exhaustive tests at N=5 and N=7 compare all permutation counts by root
type and k, rather than only checking that drawn frames satisfy the condition.
Scaled N=23/H4/A7 and N=41/H7/A13 comparisons use separately written direct
uniform-frame rejection, not the constructive sampler's completion code.

For every full-size draw, R subset F, |WF|=14, |WN|=13, both pools have at least
two members and P subset WF. Criterion794 therefore proves that the original
eight-step proposal language contains an accepted tape for each letter. It
does not prove actual seeded cap success; that is checked separately.

For the IRREG reader factor, the specified machine replaces the frame and bank
by its independent no-neighbor bank and +1 permutation. F is an independent
uniform superset of that bank. P is empty, the single cycle always supplies 14
F sites, and K0P and K0Q supports coincide under the stated root convention.
This factor changes frame geometry and bank naming together; it is not a
controlled estimate of naming alone. Its rejection predicate requires each
accepted action to map the entire reader bank outside itself, as needed for
rotating naming. Fixed readers retain K0's per-letter predicate. FIFO3 retains
K0's existing virtual bank guard, which may fire; no extra guard is added.

The bridge, map/site assumptions, sizes, thresholds and gap region were chosen
after earlier exposed results, including866. Neither the frame price nor the
synthetic bridge grants recovered key bits, recovery-gate credit or an Eye fit.

On a frame admitted by K0Q, K0P's support recipe also returns exactly W:
mandatory P is already inside the first14 F sites, so earliest-F padding to14
cannot reach beyond those14 sites. With the same ordered support and actual
Core.rng stream, the accepted tapes agree. Thus K0Q is K0P conditioned on this
frame event; the SUPPORT contrast includes that frame-prior conditioning and
does not identify a support-shape intervention on an otherwise fixed frame.
