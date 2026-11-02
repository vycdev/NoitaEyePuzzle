# Map-passage projections, step910

Written before new map counts. Zero-based c1 indexing; all ends exclusive.
The machine laws, independent C83 bank, arbitrary initial bijective labels,
cyclic naming origin, delay3/window3 and common resets are unchanged905/908.
The counted baseline is exactly905+C1. No action bits, readable-text score,
guessed action row or decoded character enters a count.

## Starting menu and admitted relaxations

U6_LOCAL and U3_CUT are sound, deliberately weaker projections of U6 and U3.
They are admitted, including their conjunction. U2 receives a ceiling instead.
No additional candidate is added. The original U6 forecast25/20 and U3 forecast
20/15 are not forecasts for these relaxations. In particular these projections
cannot establish that the full map has little information about the key.

### U6_LOCAL: existential passage charts, with the K guard retained

For equal plaintext passages starting at s,u, their last-three-letter naming
histories agree at aligned k>=3. Updates from that point use equal delayed
letters. With gather decks D_A(k),D_B(k), there is therefore one face permutation
h=D_B(3) o inverse(D_A(3)) such that D_B(k)=h o D_A(k) throughout k>=3.
This is a relationship between face values, not physical site coordinates.

For I_ARC there is no guard: c_B(k)=h(c_A(k)). The two observed tails must be
isomorphic. A partial injective chart exists exactly when the two equality
patterns agree; every such partial chart extends to an83-face permutation.

For K_N1 let a,b denote the two observed sequences, including k=2 as a
predecessor. At k>=3 the unguarded reader is common in physical coordinates;
the fixed spare is also common. When guard branches agree, h(a_k)=b_k.
When only the left guard fires, its unguarded output was a_(k-1), giving
h(a_(k-1))=b_k. When only the right guard fires, h(a_k)=b_(k-1). Consequently
each k requires the disjunction

    h(a_k)=b_k OR h(a_(k-1))=b_k OR h(a_k)=b_(k-1).

With no adjacent doubles, each disjunct is sufficient in the relaxed model
with free per-clock regular/spare images and a common chart. The first can
always be realized with neither guard, the other two with one guard. Distinct
regular/spare values follow from the no-double inequalities and injection.
One Boolean variable per candidate chart edge, one positive clause per clock,
and pairwise at-most-one constraints on every source and target exactly decide
existence of this partial injection. Unused labels extend it to a permutation.
The SAT problem projects out the chart; it never returns a label-bank key.

Merge only overlapping spans on the same body pair and offset, yielding the
known12 windows. For each window read s+3..e-1 and u+3..v-1 (I_ARC), or include
the k=2 predecessors (K_N1). All these positions are beyond t24: the earliest
span starts28. POSITIONS.json supplies all explicit position pairs. Different
windows receive independent charts: the7 global closure cycles are relaxed,
not counted7 times or silently certified. Overlaps inside a merged window
share one chart. Missing linkage to reset states and shared legal action rows
is precisely the strength this relaxation sacrifices.

The predicate is independent of initial labels, bank and origin. Its exact
count over the905+C1 survivor space is C0 if it passes and0 otherwise. It
therefore restricts data consistency, not positive-case label-bank tuples.
This is an exact count on an empty key projection: exactly one projected
tuple is enumerated, with one chart-existence decision per window. It obeys
the2^24 per-tuple SAT restriction (1<=2^24); there is no sampled count. The
positive-case increment ceiling is exactly0 bits. Unknown action rows remain
relaxed existential quantities; this is not full U6 holonomy or a full key
completion test.

### U3_CUT: guaranteed untouched transport through a map support cut

Every I_ARC modified site is below H=111-2A (57 atA27,51 atA30); every K_N1
modified site is below H=56. This is908's proved sorted-support law. For an
initial face site q>=H+t without wrapping, every inverse card step is q->q-1,
so the physical site at emission t is q-t and must be a reader. The K spare
is0 or1, outside this corridor. This implication is necessary for all action
rows, all source letters, and all origins, without assuming inactive rows.

Inspect the coordinates in the union of the18 spans, and read eligible
occurrences H+t<83 of faces absent from all baseline+C1 faces. A face repeated
at multiple eligible map sites is one variable, with all its memberships
required. Inspecting or selecting the same face twice does not count it twice.
There are363 map positions in111 position classes. AtA27 I_ARC and either K
alphabet there are no eligible positions: even the first map clock28 lies
after the corridor closes. AtI_ARC A30 the only eligible positions are body1
t28,29,30,31, inside spans(1,2,+5) and(1,2,+40). All other map positions are
inspected and their cut implication is vacuous. This uses map-selected paths
but does not exploit equalities between different passage copies; that lost
coupling is disclosed, not presented as full U3 transport capacity.

After fixing any baseline bank and its m constrained face sites, each new
face is uniform among the83-m remaining sites in the nominal completion
menu. For selected face c the union of its potentially bad sites is confined
to q>=H+min_t(c), of size at most h_c=83-H-min_t(c). No unknown row is guessed.
A union bound over distinct selected faces gives the integer interval

    ceil(C0 * max(0,83-m-sum(h_c))/(83-m)) <= C_new <= C0.

The same bound holds after summing every baseline bank/prefix assignment.
All counts are integers before log2. It is a certified interval, not an exact
point estimate. If no face is selected the count is exactly C0. At most four
new faces give sum h_c<=4+3+2+1=10. The signed counter enforces m<=14, hence
the positive-case increment is universally <=log2(69/59)<0.227 bits. No
assumption about independence of face events is used. The conjunction with a
passing U6_LOCAL has the same interval. Origins remain wholly uncounted.

### U2: supplied common-state reader union

The longest supplied common reset prefix ends at fork24. Delay3 guarantees
common states only through emission27; the first different update can act
after27. The first map position is28. A copied plaintext suffix supplies
common right-hand gather updates, not equal decks: D1*V=D2*V iff D1=D2 for
bijective V. Equal suffixes cannot establish the missing equality premise.
Thus there is no proved common-state checkpoint in these map spans on which
the proposed A-site union capacity can be applied. The applicable U2 test
reads the map positions to check this premise, then adds no condition and
has exact0-bit ceiling. Using transported states instead needs unknown charts
and is U6, not a free common-state assertion. This is a ceiling for the stated
premise-only U2 construction, not for every conceivable union bound.

## Whole-map ceiling and obstruction to a useful ceiling

The label-bank parameter menu is finite: B_A=83/(83-A)*C(83-A,A) independent
banks and83! labelings. On model-consistent data any sound filter must retain
at least one label-bank pair. Therefore log2(83!*B_A) is a universal finite
upper bound on removed label-bank bits; conditional on905+C1 it tightens to
log2(C0/A), because allA origins survive that baseline. CEILING.json stores
the exact integers and computed logs, not a sampled estimate. For arbitrary
nulls a zero is possible and the removed-bit value is infinite; the finite
bound is explicitly conditional on model consistency. Origin/action bits are
excluded. These ceilings exceed20 for both machines and alphabets.

No sub20 whole-map bound is proved. The local-chart relaxation's free chart
can be absorbed by arbitrary hidden states for every initial labeling; this
proves its own0 ceiling only. Enforcing the real reset link requires the
shared legal U_a rows, each intervening plaintext letter and FIFO history,
the K guard/spare branches and the regionF/N support choice. These are finite
existential unknowns, not a reason to call the problem mathematically
uncountable. Enumerating all initial label-bank pairs greatly exceeds2^24.
The exact full projection is not supplied here. Supplying a small marked
label/bank projection and an existential legal-row completion certificate,
or proving a useful finite symmetry lower bound on survivor multiplicity,
would unblock a stronger counter or ceiling. No sampled SAT successes are
extrapolated to unvisited tuples.

## Controls and stop rule fixed before counts

Stage0:32 freshA27 cases/machine, medians within1 bit of15.15/9.69.
Stage2: exhaustive N7/A2,N9/A3 label-bank-origin toy interval checks, separate
chart permutation enumeration,64 fresh full-size cases per cell, two faults
per constraint. One construction repair maximum, with fresh controls if used.
Stage3:32 fresh plants/cell,64 paired renamed and64 literal nulls. Stop each
constraint whose certified upper median is<=1 in every cell. If all stop,
main and Eye count are forbidden by this stopping rule; report MAP_NOTHING
for these projections, not a whole-map refutation. Otherwise main would need
a pilot separation proof and256 fresh plants/cell; no main starts without it.
Stage6 independently rebuilds16 saved plants/cell and all labels/null rates.
