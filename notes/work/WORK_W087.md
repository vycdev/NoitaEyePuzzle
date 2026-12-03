# W087 — Check all-distinct coefficients across parity-restricted decks (Codex worker, GPT-6.2 Sol, 2026-12-03T12:01:02Z–2026-12-03T12:30:18Z UTC)

## Result

Six normalized quadruples give only five residues in the even block permutations, falsifying W087’s proposed local bound.
Choosing each block’s sign and repairing global parity proves that an all-distinct linear projection covers all 101 values on either full parity coset.
The range proof also works for arbitrary distinct card values, and a sufficient product orbit varies just six four-card blocks after choosing their positions.
A separate 84-state synthetic orbit emits all 83 modeled raw values and branches under two even actions without repeated neighbors.
The proof is conditional on which states are reachable. The Eye sequences were unused and the puzzle remains unsolved.

## Test as fixed before running

Fixed 2026-12-03T12:02:08Z UTC. Use the published support count of 83 from
`notes/EYE_FACTS.md` and the abstract 83-card, F101 model in
`notes/LINEAR_DECK_RANGE.md`. The latter settles unrestricted permutations
and repeated coefficients under fixed parity. The targeted ledger and
research-map search found I2157-1 recorded as gathered and unrun, consistent
with `notes/gather/GATHER_2157.md` and `notes/check/CHECK_2157.md`. This test
covers the remaining all-distinct, entire-parity-coset case. Inputs are
restricted to these published notes and abstract integers. Do not open the
Eye corpus, use a ciphertext sequence, or carry out a key fit.

For the 9,702 ordered pairs `x,y ∈ {2,…,100}, x≠y`, compute the exact
residue set for `(0,1,x,y)` dotted with the 12 even permutations of
`(0,1,2,3)`. Enumerate those permutations independently by inversion
counting and generator closure. Compare every residue set, not just
cardinalities. Also check the corresponding odd images by explicitly
enumerating odd permutations and by swapping the last two coefficient
positions. Record the full size histograms, digest and first minimum
witnesses. Audit the bijection under coefficient affine normalization and
the residue translation under a shift of the card block.

Compare literal decks with predicted block sums and parity counts at
`n=7,p=11` (one four-card block and three repair cards, all 5,040 decks)
and `n=10,p=13` (two four-card blocks plus two repair cards, all 288
block-structured decks spanning both parities). At each size use ascending,
generated nonmonotone distinct and repeated coefficient vectors and
contiguous and interleaved position blocks. Deliberately disable parity
repair and admit one odd block permutation as mismatch controls. Use the
constant quadruple in F101 and distinct (0,1,2,3) in F5 as controls for
failure of a six-residue threshold. Also check the exact block sumset and
independently reconstruct literal decks yielding each target residue on
both signs for four abstract 83-position vectors, two position layouts
and one menu of all 101 residues for each deck sign.
Use fixed integer constructions and exact arithmetic throughout.

The proposed route passes when all even images have at least six residues,
the independent sets and controls agree, and the block embedding and
Cauchy–Davenport argument prove all 101 values on each entire parity
coset. A true block with five or fewer residues defeats this proof route
and leaves the all-distinct family open under the primary test. Any replay
disagreement suspends the conclusion pending diagnosis. These are exhaustive
finite checks and a conditional theorem. There is no statistical claim,
sampled null, or readability test. Use at most one process per implementation
and a 120-second compute cap per command. A cap leaves its uncompleted
check UNKNOWN.

### Follow-up 1 — Select the better parity in each block

Fixed 2026-12-03T12:05:19Z UTC after the primary even-only test. The primary test
found six size-five even images, including `(0,1,2,100)`. The repaired
criterion is that every normalized ordered quadruple has at least six
residues on one of its two local signs. Choose the larger local image,
breaking ties in favor of even, before making any within-block choices.
The spare cards may toggle the resulting fixed overall parity. Recompute
all 9,702 sign pairs independently with the three pairwise-sum coordinates
for a quartet and compare the resulting exact images against the
literal permutation method. Report the joint histogram and worst cases.
A block with both images below six defeats this repair. A matching
census, parity audit and the same sumset bound certify that all 101
residues occur under either full parity coset. Show the sign adjustment
constructively on an 83-card control assembled with twenty known size-five
even blocks, alongside the primary four vectors and two layouts. Include
a 7-card literal check with the same bad block and both repaired signs.
Test the omission of the local signs in the parity calculation as a
negative control. Use one process and a 120-second compute cap, with
uncompleted checks UNKNOWN. No new Eye input.

### Follow-up 2 — Fix every local parity

Fixed 2026-12-03T12:06:58Z UTC. Follow-up 1 found a six-residue local choice in
all 9,702 cases. Test a smaller orbit in which every block has a fixed
local sign, even when it is the smaller image, and all three remaining
cards are frozen. Pair the twenty blocks. Exact criterion is that every pair
sumset has at least 11 residues. Cauchy–Davenport already gives this if
both images have size at least 6 or if one has size 5 and the other
at least 7. Normalize every size-five or size-six image into its
affine set class and test all unordered 5/5 and 5/6 class pairs at all
100 nonzero relative scales. Use both literal sum loops and bit rotations
for exact replay. Compare with the independent Hadamard image census,
and verify that every member maps onto its representative. A pair
smaller than 11 defeats this paired proof. Otherwise, ten pairs force
all 101 residues in the smaller orbit. Exhaust one two-block, 8-card
deck construction across all four sign patterns with no repair, checking
the literal image and its overall parity against the sumset. On full-size
controls, exercise all-even size-five blocks, all-odd size-five blocks,
alternating signs and a deterministic mix. Certify the selected range
with a literal deck of the correct sign per residue for each control.
Fixed compute cap 120 seconds, one process, no additional Eye input.

### Follow-up 3 — Allow arbitrary card values in F101

Fixed 2026-12-03T12:08:41Z UTC. The first two proofs use consecutive card blocks.
Test whether the adaptive parity argument extends to any set of 83
distinct numeric cards, even when the cards have no prescribed order or
spacing. At quartet size, enumerate all normalized ordered quadruples
and pass to affine equivalence classes of unordered four-element sets.
Independent translations and nonzero dilations on the coefficient and
card sides preserve each range size. Reordering toggles the two parity
labels exactly when its permutation is odd, so it preserves the larger
size. Swapping the two sets in a pair preserves the sign images by
inversion. Verify orbit coverage by the independent affine stabilizer
count summing to the number of four-subsets of F101. Compute the exact
two-sign images for every unordered pair of representatives with
replacement, comparing inversion enumeration with the Hadamard formula.
Report the minimum of the two-sign maxima and first counterexample, if
any. The lift to arbitrary 83-card sets passes only if the minimum is at
least six, the replays match, and the same twenty-block argument applies.
Also build complete literal witnesses over four heterogeneous 83-value
codebooks on both global signs, judging parity relative to sorted card
values and using cycle parity after rank conversion. If a pair has
both images below six, report it and leave this universal lift open.
Fixed compute cap 120 seconds, one process, no additional Eye input.

### Follow-up 4 — Regroup coefficient positions for arbitrary card values

Fixed 2026-12-03T12:11:10Z UTC. Follow-up 3 found one reduced pair with both
local images size five, so arbitrary fixed pairings defeat that version
of the block lemma. Keep the four-card label blocks fixed but allocate
the coefficient positions before fixing local signs. Recover every
representative pair for which either sign has fewer than six residues.
For each card class, and each normalized ordered coefficient triple
`(0,1,t)` with `2≤t≤100`, count fourth coefficients whose quartet
belongs to any of its forbidden coefficient classes. Independently
compute the same completion lists by normalizing the ordered triples of
each forbidden class. The criterion is at most three forbidden fourths
for every triple and card class. This lets a greedy choice of three
positions extend at every step because at least seven positions remain
before the last four-card block and at least four possible fourths remain.
Then both local signs have at least six residues, so the 20-block
sumset proof works with arbitrary fixed local signs and the three
remaining cards frozen after assignment. This generalizes the full
parity-coset claim to arbitrary fixed card values when all 83
coefficients are distinct. If a completion menu exceeds three, this
stronger greedy certificate stays open.

Build a legal 83-cycle potential difference with the original five-residue
counterexample after coefficient centering. Replay the arbitrary-card
witnesses by computing the potential before and after the move as well as
by the linear dot product. Cover both deck signs with one set of labelled
blocks forcing a regroup at the first greedy step and at the final step
and four heterogeneous codebooks from Follow-up 3. The skipped-regroup
control must retain a below-six image. The selected defect must be visible
under a legal coefficient vector, independent of the range proof.
Use one process, fixed 120-second compute cap, no new Eye input.

### Follow-up 5 — Keep only two anchor positions when regrouping

Fixed 2026-12-03T12:14:43Z UTC. Follow-up 4's bound failed because one anchored
triple admits five forbidden fourths. Fix two coefficient positions and
consider all unordered pairs of remaining positions together. For each
card class, construct a graph on coefficients normalized against the
anchors 0 and 1, with a forbidden edge for every remaining pair that
makes either local parity image smaller than six. Replay the graphs by
direct normalized-quadruple classification and by the stored
completion lists. Exhaust the clique size using the active vertices
and all complete induced subsets up to graph degree plus one. The
83-card repair passes if no graph has a five-clique. Before the final
block at least five vertices remain beyond the two anchors, so a
nonedge suffices. Record the exact maximum clique and the smallest
remaining-position count guaranteed by this argument. Include an
83-card test with the final three anchored positions chosen from a
known degree-five witness so the first-three rule fails. Check exact
potential differences for every residue witness via the legal 83-cycle
potential on both global signs. No additional Eye input. Fixed compute
cap 120 seconds, one process, and uncompleted checks remain UNKNOWN.

### Follow-up 6 — Reduce the number of varying blocks

Fixed 2026-12-03T12:16:06Z UTC. The forbidden graphs for a six-residue floor
were triangle-free. For floors seven through twelve, build the
corresponding graph for all 417 card classes. Use an independently
verified coloring of each forbidden graph as a clique upper bound.
For each floor `s`, fix `m = ceil(100/(s-1))` four-card blocks, keep both
anchors per block, and let the other cards stay frozen. A floor passes
only if every graph has a proven clique upper bound strictly below
`83-4*(m-1)-2`, the smallest number of remaining pair candidates'
vertices. If several pass, report all certified settings and replay the
one with the fewest moving blocks, breaking a tie in favor of the
higher floor. Validate its assignment and exact potential differences
on both signs for the four heterogeneous codebooks and the
three-anchor stress control. This proof establishes sufficiency only.
A loose graph bound does not disprove the corresponding orbit.
Use one process, fixed 120-second compute cap, no new Eye input.

### Follow-up 7 — Use additive energy to certify still smaller products

Fixed 2026-12-03T12:18:06Z UTC. Follow-up 6 certifies ten varying blocks with
an eleven-residue floor on both signs. For each product size from four
through nine, require both local signs to have twelve distinct residues
and bounded additive energy. For two local images `A,B`, compute energy
from their difference multiplicities and use Cauchy–Schwarz twice:
`|A+B| ≥ (|A||B|)^2 / sqrt(E(A) E(B))`. Pair the chosen blocks. For
each size, set the smallest integer pair bound needed for the paired
Cauchy–Davenport calculation to reach 101, including an unpaired
size-twelve block for odd sizes. Fix the largest integer energy cap
that forces this pair bound. Check energy independently from ordinary
sum multiplicities and certify the forbidden graphs by verified coloring.
Pass only when the maximum color count is strictly below the final
available vertices. Replay all 101 values on each sign for the
smallest passing product size with the same five full-size controls.
If no size passes, retain the ten-block result. A graph bound that
falls short provides no lower bound on the actual required number
of blocks. One process, fixed 120-second compute cap, no new Eye input.

### Follow-up 8 — Construct a small legal orbit with all 83 raw emissions

Fixed 2026-12-03T12:20:10Z UTC. The prior biased boundary uses a repeated
coefficient vector. Check the smaller-orbit assumption with an
unbiased raw linear potential and 83 distinct difference coefficients.
First construct an 83-state rotation with emissions given by zero,
successive excursions to 1 through 41 omitting 6 and back to zero,
then 48 and 6. The cyclic first differences determine the position
coefficients. Require distinct coefficients, exact physical replay,
legal even moves, raw outputs in 0 through 82, and no adjacent repeats
including wraparound. It is a support-subset control.

Next try the smallest possible full-support closed orbit. A closed
period of 83 emitting each value 0 through 82 once is incompatible
with telescoping mod 101. For period 84 fix an even action with cycle
lengths `21,21,21,4,4,3,3,3,3`. The two independent response tables are
`(0,1,3,2)` and the starts of 21 consecutive length-four intervals with
one unit of overlap at 31. Evaluate their sum on time modulo 4 and 21.
For each common period, recover the required aggregate difference
vector by centered cyclic differences. Split the four-cycle profile
into two rows and the 21-cycle profile into three rows with zero row
sum and globally distinct coefficients, using deterministic random
disjoint column tuples and exact residue-state dynamic programming.
Reserve four fixed opposite-paired length-three coefficient rows with
zero aggregate. Use seed 8708, at most 2,048 disjoint-column attempts
per period, and a 120-second compute cap. Pass only with 83 distinct
coefficients, an even legal action and 84 distinct closed deck states
whose exact raw output is 0 through 82, with only 31 occurring twice
and no adjacent repeats. Compare literal before/after potentials,
direct linear dots and the CRT table for every state. If the bounded
construction fails, the small full-support orbit stays UNKNOWN.
No Eye contents, plaintext or key recovery.

### Follow-up 9 — Test two always-legal actions on the 84-state orbit

Fixed 2026-12-03T12:22:54Z UTC. Follow-up 8 found the minimum-size full-support
closed orbit. Test a branching version of the same smaller-orbit law.
Use the same 84-state cycle structure, the same four-phase table and
the same 21 starts with entries at indices 8 and 9 swapped. Fix two
actions `T` and `T^43` and reserve both signs of the small-cycle
coefficient values when allocating the longer rows. This preserves
distinct difference coefficients under the two step sizes. Use seed
8709 with the same allocation cap and freeze both replay formulas:
for time `t`, the emissions should be `B[t mod 21]+A[t mod 4]` and
`B[t mod 21]+3-A[(t-1) mod 4]`. Require both actions to remain in
the same 84 even states, each with full raw support, distinct
coefficients and zero bias. Require distinct emissions between the
two actions at every state and no repeats for any of the four ordered
action pairs at any state. Use the previous ascending table as a
negative control for mixed-action adjacency. One process, fixed
120-second cap, no new Eye input and no plaintext.

### Follow-up 10 — Exhaust actions in the constructed 84-state orbit

Fixed 2026-12-03T12:24:00Z UTC. Both actions passed the branching control.
Freeze its initial deck, potential and orbit. A fixed right action
that is legal everywhere in this orbit must send the identity deck
to one of its 84 states, and is therefore one of the 84 powers of
`T`. Enumerate every power. Retain actions whose difference
coefficients are all distinct, whose raw range is a subset of 0 through
82 and whose self-successions have no adjacent equal values. Among
those actions, exhaust maximal compatible sets. Compatibility
requires distinct emissions by different actions at each state and
no repeat for either immediate cross-action order. Use exactly the
same rule for every pair. Independently compare every action's
literal before/after differences with cyclic sums of the one-step
output and report which retained actions cover the whole alphabet.
This closes the legal-action menu only for the fixed witness.
One process, 120-second compute cap, no new Eye input.

### Independent compiled replay

Fixed 2026-12-03T12:25:42Z UTC. Replay the two conclusions that depend on the
largest finite censuses without importing the Python code or reading
its receipts. Reproduce the primary histogram by direct arithmetic and
the arbitrary-card orbit count by a separate implementation of
normalization. For the six-block certificate, compute additive energy
by bitset intersection counts under rotation, using only twelve-element
images, and certify every forbidden graph by an independent
degree-ordered greedy coloring checked edge by edge. Require matching
primary counts, arbitrary-card class count and size-twelve-pair count,
and at most 60 verified colors for every graph. This is a replay of
the frozen rule and does not change it. One process, 120-second compute
cap, no new Eye input.

## What was run

All commands ran from the repository root. Run the Python rows in order
with `PYTHONDONTWRITEBYTECODE=1 python3 scripts/work/W087/<file>.py`.
The corresponding JSON files are in `results/work/W087/`. The interpreters
were Python 3.9.6 and Apple clang 21.0.3. No package installation was needed.

| Script | Complete menu or replay | Approximate runtime |
| --- | --- | ---: |
| `block_images.py` | 9,702 ordered normalized quadruples and both sign images. Separate generator and inversion enumerations, with 19,404 affine checks | 1.90 s |
| `range_witnesses.py` | 5,040 seven-card decks, 288 block-structured ten-card decks per layout, and 1,616 full-size witnesses | 0.49 s |
| `adaptive_parity.py` | 19,404 independently evaluated sign images, a tiny repaired block and 2,424 full-size witnesses | 1.50 s |
| `fixed_block_parity.py` | 400 relative-scale cases, 40,320 eight-card permutations and 404 full-size witnesses | 1.10 s |
| `arbitrary_card_values.py` | 87,153 unordered affine-class pairs, 174,306 independent sign images and 808 full-size witnesses | 22.83 s |
| `regroup_coefficients.py` | Complete small-image class and normalized completion census, 12 legal replays of the original defect and 1,010 physical potential witnesses | 21.65 s |
| `two_anchor.py` | Five nonempty forbidden graphs and 202 physical potential witnesses on the stress case | 0.49 s |
| `smaller_orbit.py` | Six local floors across all 417 card classes and 1,010 physical replays of the selected setting | 25.10 s |
| `energy_orbit.py` | 43,212 energy replays, six product sizes across the same classes and 1,010 physical replays | 36.78 s |
| `closed_orbit.py` | Two fixed synthetic profiles and 167 physical state transitions | 1.97 s |
| `branching_orbit.py` | 168 physical state-action transitions and 336 adjacency checks per profile, on both the selected and ascending controls | 1.94 s |
| `power_menu.py` | All 84 powers and 7,056 exact state-action replays | 0.59 s |
| `independent_replay.cpp` | Independent primary and arbitrary-class census, bitset energy calculations and coloring checks | 1.39 s |

Compile and run the independent replay after creating the allowed generated
directory. The first compilation used the environment’s repository-local
temporary directory for its transient object. The final replay used the
work-item directory and removed the executable.

```sh
TMPDIR="$PWD/generated/work_W087" clang++ -Wall -Wextra -Wpedantic -O2 -std=c++17 scripts/work/W087/independent_replay.cpp -o generated/work_W087/independent_replay
generated/work_W087/independent_replay > results/work/W087/independent_replay.json
```

## Results

### The even-only claim fails, and both whole parity cosets still have full range

The two independently generated lists of 12 even permutations agreed.
The even and odd size histograms were identical, with counts
`{5:6, 6:18, 8:354, 9:84, 10:2004, 11:480, 12:6756}`.
The first even exception was `(0,1,2,100)`, with residues
`{2,3,4,7,100}`. For `(0,1,2,3)` the even set was
`{4,6,7,11,12,14}` and the odd set was `{5,8,9,10,13}`.
There were six cases with sizes `(5,6)`, another six with `(6,5)`,
and zero with both sizes below six. The defect also occurred in a legal
83-cycle potential. Centering the coefficients to sum to zero preserved
the five-residue image size. The constant F101 and distinct F5 controls
produced one and three residues, respectively.

For an ordered quartet of distinct coefficients, subtract the first
coefficient and divide by the difference of the first two. This yields
`(0,1,x,y)` with exactly the enumerated domain. If the original
coefficient vector in the block is `a = h + d u`, where `d ≠ 0`,
and the labels are `b + (0,1,2,3)`, then the block sum becomes
`d Σ u_i q_i + 6h + b Σ a_i` for `q` a permutation of the rank labels.
The affine map on the score preserves cardinality on each sign.

Partition 80 positions into twenty disjoint ordered blocks and allocate
one consecutive quartet of cards to each. Choose a sign with at least
six residues before selecting any block permutation. Every choice in
that block then contributes the same sign relative to the reference
deck, including on an interleaved position layout. For either desired
global sign, order two of the three unused cards to adjust the product
of the block signs and the reference sign. Fix the unused cards in that
order. The total image includes the sum of the twenty independent
block images translated by the fixed contribution of those cards.
Iterating Cauchy–Davenport gives at least
`min(101, 20×6−19) = 101` distinct residues. The literal controls
caught the omitted repair, the injected odd permutation and the
omitted local sign. Choosing the odd block on all twenty deliberately
bad even blocks still gave all 101 residues on each global sign.
[Davenport, *On the Addition of Residue Classes*](https://academic.oup.com/jlms/article-abstract/s1-10/1/30/2194148)

A second exact proof with consecutive labels keeps every local sign
fixed. The size-five and size-six images reduced to one and three
affine classes. The 400 relative-scale tests gave a minimum sumset
size of 13 in the 5/5 case and 16 in the 5/6 case. Cauchy–Davenport
gives at least 11 for every other pair. Ten disjoint pairs therefore
give `min(101, 10×11−9) = 101` with all three unused cards frozen.
Both all-five full-size controls passed. The four sign patterns on
the eight-card control yielded 16, 13, 19 and 16 residues, each with
exactly 144 decks of the predicted sign.

### Independently checking the local parity calculation

The pairwise-sum coordinates of `a = (a₀,a₁,a₂,a₃)` are
`u = a₀+a₁−a₂−a₃`, `v = a₀−a₁+a₂−a₃` and
`w = a₀−a₁−a₂+a₃`. The two signs use the two orientations of the
triangle on these three coordinates. Each orientation permits the
four sign patterns with sign product positive. For the consecutive
card quartet the corresponding coordinates are `(−4,−2,0)`.
Subtracting the common center and multiplying by −2 gives the
values `±(2u±v), ±(2v±w), ±(2w±u)` for one orientation, with
the reversed ordered pairs for the other. The 19,404 exact images
from this formula agreed with literal permutation evaluation.

The formula also gives a direct check of the six-residue adaptive
floor. Distinct original coefficients imply that `u,v,w` are
pairwise different up to sign, since their pairwise sums and
differences are twice differences of original coefficients. If
none is zero and none of `2u±v, 2v±w, 2w±u` is zero, every directed
pair contributes two different sign classes. If the union has at
most two classes, the sum of their squares is the same at each pair,
so `4u²+v² = 4v²+w² = 4w²+u²`. This forces `u²=v²=w²`
because the determinant on the two differences is 13, invertible
in F101.

If all three coordinates are nonzero and some pair yields zero,
cycle the indices and change signs to take `v=2u`. That pair
supplies the class of `4u`. If `w=±4u`, the next supplies
`8u` and the last supplies `7u` and `9u`. Otherwise the next
pair has two nonzero classes. For an image with at most two nonzero
classes it must contain the class of `4u`, which forces
`w=±8u`. The final pair then supplies the two different classes
of `15u` and `17u`, neither the class of `4u`.

If a coordinate is zero, put it last and scale the middle coordinate
to 1, so the first is `t`. The sign classes come from
`2t+1, 2t−1, 2, t`. For `t=±2` they already have size at least
three. Otherwise there are two different nonzero classes from 2
and `t`. An image of size below six requires both `2t±1` to lie
in `{0,±2,±t}`. The two linear conditions intersect only at
`t=±1/2` in F101. This is the five-residue shape
`{0,±2,±1/2}`, and reversing orientation uses ratio `±2`
and supplies at least six. This explains the two sign minima
without relying on the census.

### Arbitrary numerical card values and smaller product orbits

Normalizing unordered four-subsets gave 417 classes, with
392, 24 and 1 having stabilizer sizes 1, 2 and 4. Their orbit
sizes sum to all 4,082,925 unordered four-subsets. Affine maps on
the two sides multiply and translate the image, and reordering
either side at most interchanges the signs. Swapping the two sides
preserves the sign sizes by permutation inversion. Thus the
87,153 unordered pairs of classes suffice. The pair with
both representatives `(0,1,10,11)` yielded five residues
on both signs, defeating the extension with freely prescribed
block pairings. Five representative pairs in total had a sign
below six.

Fix the first two coefficient positions in each block. Normalize
their values to 0 and 1 and draw a forbidden edge between two
remaining values if their quartet has a sign below the selected
floor. For floor six the five nonempty graphs had at most
24 edges, were triangle-free, and agreed with the independent
completion-list construction. Three remaining vertices are
enough to find a nonedge. Fixing **three** positions instead can
fail. The worst triple, `(0,1,22)` for card class `(0,1,22,23)`,
has five forbidden fourths. An actual final seven positions
`(0,1,22,21,23,65,78)` defeated that first-three rule. The
two-anchor rule recovered the full field on both deck signs in
the same control. With distinct coefficients, arbitrary F101
card values are therefore compatible with the full-range proof
after assigning the blocks. The actual proof of impossibility
for an 83-value raw alphabet uses this full range.

The number of blocks could be reduced from twenty to ten by
finding an exact local floor of eleven on both signs. The
largest verified coloring used 23 colors with 45 available
vertices at the final block. A floor of twelve alone used up
to 47 colors on that same 45-vertex menu and did not certify
that rule.

A stronger range certificate uses just six chosen four-card
blocks. Each local sign has 12 distinct values and additive
energy at most 609. For sets `A,B`, Cauchy–Schwarz bounds the
size of the sumset from below by
`(|A||B|)^2 / sqrt(E(A)E(B))`, where
`E(A)=Σ_d r_(A−A)(d)^2`. Indeed, the energy of the sum
multiplicities equals the dot product of the two difference
multiplicities, and each set has `|A||B|` total ordered pairs.
For these blocks this forces at least 35 residues per pair.
Three pairs give `min(101, 3×35−2) = 101`. Independent proper
colorings used at most 47 colors in Python and 50 in C++ on
the forbidden graphs. Before the last six-block assignment
there are 61 available vertices beyond the two anchors.
Two share a color and hence form a permitted pair. The other
59 deck positions may be frozen. Either global parity can be
chosen via one local block. Each sign image already meets the
conditions, so this preserves the range. The four- and five-block
caps had a complete forbidden graph for at least one card
class and fail this uniform-energy construction. Six is a
sufficient size. Five synthetic card-and-coefficient configurations replayed all 101 residues on each deck sign via the
physical potential calculation.

### A closed smaller orbit can reproduce the raw support and no-repeat rule

For a position cycle of length `n` with consecutive starting
labels, each cyclic first difference of the desired output
determines one coefficient. If `c_t` is the output and
`q_t(j) = base + (j+t) mod n`, then
`c_(t+1)−c_t = −n a_(n−1−t)` for a zero-sum coefficient
block. The response has mean zero on a closed cycle. The
83-cycle control used 83 different coefficients and emitted
43 values within the modeled raw range, all without adjacent
repeats. A single closed 83-state trace covering 0 through 82
would emit each once and have sum 70 modulo 101. Telescoping
requires sum zero. Thus full raw support under this one-action
closed-orbit premise needs at least 84 states.

The 84-state synthetic construction attains the bound. The cycle
lengths `21,21,21,4,4,3,3,3,3` give an even move of order
84. The four-phase and 21-phase tables visit all 84 pairs
by coprimality. Each 21-phase value starts a four-value
interval. The intervals cover 0 through 82, with only 31
shared by two. The total sum is zero mod 101, allowing the
two centered response tables to add to the raw output.
The exact coefficient allocation took four attempts for
the shorter phase and one for the longer phase. All 84
transitions replayed with 83 distinct coefficients and
zero adjacent repeats, including wraparound.

The two-action variant swaps table entries at indices 8 and
9 so the starts 28 and 31 are no longer adjacent. It took
28 short-phase attempts and one long-phase attempt.
Both `T` and `T^43` have 83 distinct difference coefficients
and emit the full raw range across the same 84 states. They
give different values at each state and all 336 ordered
adjacency checks passed. The ascending control had one
collision for each mixed order. All 7,056 state-action
pairs for powers of `T` replayed by literal potential
differences, dot products and cyclic sums. Only steps 1 and
43 satisfied the retained-action rule. They form the unique
maximal compatible set for this fixed witness.

## Limits

The obstruction requires all deck states in the indicated parity
coset, or the specified product subset, to be legal input states
for the action. It covers the raw F101 linear difference of a fixed
potential with an injective interpretation of the output. The
older repeated-coordinate proof completes the case of 83
consecutive labels under the original raw-range premise.
With arbitrary label values, the extension here concerns
all-distinct difference coefficients. Smaller reachable sets,
different output laws and state-dependent action sets remain
possible. The 84-state example constrains the reachability
assumption and has no inferred connection to the Eye cipher.

The sole Eye fact used was the published count of 83 glyphs.
There were no Eye sequences, fitted keys, candidate plaintexts
or statistical significance claims. All finite menus completed.
The original even floor, the arbitrary fixed-pair floor and
the first-three greedy rule have exact counterexamples.
Minimality of the six-block certificate and other potentials
on smaller orbits remain open.

## Next

- Given an independently motivated deck-action model, check whether
  its reachable states contain the six-block product for each
  relevant action. Budget 60–90 minutes once the actions are specified.

The original claim, consecutive and arbitrary full-coset repairs,
smaller product certificates and the full action menu of the
reachable-orbit counterexample are complete. Further progress on
reachability requires a particular cipher model or a new orbit
assumption, so this screen stops before the one-hour budget.

WORK_SUMMARY id=W087 verdict=TOOL readable=no gate=none eye_data=no minutes=29
