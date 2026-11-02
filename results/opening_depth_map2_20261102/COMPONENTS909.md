# Frozen nested topology components, step909

Declared before any component census, pilot, main or conditional-tree draw.
Run only for stage2 sources labelled TOPOLOGY_CARRIES or BOTH_NEEDED. If a
source is DEPTH_CARRIES this topology menu is not substituted for the requested
depth design; a depth menu must be frozen separately before its draws. Skip
sources labelled EITHER_SUFFICES. No selection of components by observed share.

The menu has **three** nested components (log2(3)=1.5849625007 bits paid by each):

1. ROOT_SIZES: root has exactly two children, with unordered sizes {3,6}.
   All body assignments, all descendant topology and all depths are generated.
2. ROOT_PARTITION: root children are exactly {0,1,2} and {3,4,5,6,7,8}.
   Descendant topology and all depths are generated; only this partition of
   labelled bodies is supplied. This implies ROOT_SIZES.
3. FULL_TOPOLOGY: every clade and fork multiplicity of the supplied tree,
   with its labelled bodies: root -> (012,345678); 012 -> (0,1,2);
   345678 -> (3,5,4678); 4678 -> (4,678); 678 -> (6,7,8).
   **All depths are generated conditionally**, including the root. This
   implies ROOT_PARTITION. No arm supplies the whole tree or any depth.

Each component is an event under the unchanged GL_COPY_mu12 law: random order
of nine labels; each added label chooses a uniform earlier parent; independent
geometric support0 mean12 copy lengths, capped at min(endpoint lengths)-2;
pair depths are minima along inherited paths. Draws are rejected **only** until
the event holds. This is IID conditional rejection, not a planted topology
with transported depths, label relabelling approximation, MCMC or a source
rejection on MAPW. Frontier recursively splits groups above four leaves.

For efficient exact rejection the latent construction is compiled in C++ with
one MT19937_64 stream, unbiased uniform integer selection, 53-bit uniforms and
the same geometric inverse CDF. It is checked against unchanged pinned893.py
on >=4096 prescribed latent histories, including cap/tie edge cases, before
scientific sampling. The compiler and sampler run serially; the RNG samples
the ensemble and is not itself a graded cipher/key choice.

Prices: one independent, fixed **2^26=67,108,864** unconditional-tree census,
same trees for all three nested events. P(component) is estimated by k/N;
price=-log2(k/N)+log2(3). Give exact Clopper-Pearson two-sided intervals with
Bonferroni alpha=.05/3 per event, hence simultaneous coverage >=95% under the
IID ensemble. Convert probability endpoints in reverse order into bit bounds.
A zero is not infinite model price; give its finite price lower bound and
infinite upper bound. No stopping/extension based on the census counts.

Conditional pilot256, then fresh main1024 trees/component, shared between
sources with independent suffix text seeds. Each component/stage has a separate
tree stream from seed(909, component_trees, stage, arm). Each source is balanced
512 EN/512 FI in main and uses the pinned language/book schedule. Text seeds
start909 and include stage, component, source and index. One conditional tree
stays fixed over unchanged aligned-run24 source retries. Each main has1024
paired structural nulls/source/component using the unchanged null packer.
The pilot is a construction/rate checkpoint, not a component-selection or
share-stopping gate. No pilot arm is discarded or tuned.

The gap is stage2 TEYE_DGEN minus TGEN_DGEN, separately for each source and
EN/FI stratum. Recovery fraction=(component share - TGEN_DGEN share)/gap;
leave it undefined when gap<=0. For a rigorous conservative 95% interval,
invert exp[-n KL(observed proportion || p)] with log(6/.05), independently
for the component, baseline and target. Union of three two-sided Chernoff
bounds gives a 95% simultaneous rectangle for these three mean probabilities,
valid for independent nonidentical Bernoulli blocks under the fixed book
schedule. Evaluate the fractional-linear ratio at all rectangle corners;
if the denominator can reach0, the interval is unbounded and cannot pass an
interval criterion. These are per source/language/component 95% intervals,
not a simultaneous discovery guarantee over the exposed menu.

Fixed step label: any validation or main null count>2/1024 -> FAILED_CONTROL.
MAP_CHEAP if some component's **upper price bound <=6 bits** and one source
has pooled fraction>=.5, 95% lower bound>.25, share>=.082, and both languages'
point fractions>=.25. MAP_CHEAP_SCOPED if the analogous fraction, lower-bound
and .082 conditions hold in only one language for a <=6-bit component.
MAP_DEAR requires both C1 and G3L measured: every component whose price is
under10 bits has pooled fraction<.25 and 95% upper<.5 on each source, while
FULL_TOPOLOGY has pooled fraction>=.5 on both. A price interval straddling10
precludes MAP_DEAR. Otherwise MAP_PRICED. Do not apply planner weights.

Separate validation recounts >=16 balanced blocks/source/null cell/arm and
every passing stage3 main row, reconstructs all tables and the final label,
and checks component membership with independently rebuilt clades. Four faults
must reach the final label as FAILED_CONTROL. A conditional generator has its
own5400-second elapsed cap; the overall12600-second cap always takes priority.

A positive does not show that the late card works: it is untested. The frontier
rule, MAPW clauses, lengths and component menu are Eye-exposed. The menu term
pays only for the three declared component choices; it is not a full price for
all historical exploration or a cipher-key price. No unknown plaintext is read
or fitted, and no seeded pseudorandom cipher choice is graded.

## Construction amendment 1: exact rare-event completion

The fixed census has zero FULL_TOPOLOGY hits, hence direct rejection is not a
feasible way to complete1280 conditional draws in the task budget. Before any
conditional draw, replace **only its sampling algorithm**, not its event or law,
by exact integration of the latent parent choices and fork depths:

For any permutation of arrival order, each target clade must be connected in
the parent tree. A new leaf must attach to an earlier leaf in the smallest
target clade containing it that has an earlier member. These parent options
are necessary and sufficient for connected clades. Each edge joining children
of an internal node must have exactly that node's depth; descendant depths
must be strictly larger. For an arrival at step j, its node weight at depth d
is sum over these allowed parents of P(min(Geom12,endpoint_cap)=d)/j.
Multiply these weights at each node. Sum depths0..134 recursively by suffix
dynamic programming. Enumerate all9!=362880 arrival orders, select an order
proportional to its partition function, then select depths from the DP and
parents from their conditional weights. Raw capped tails use the geometric
memoryless law. Thus the result is the exact GL_COPY law conditional on the
same full labelled topology, with no MCMC or approximate relabelling.

Check64 full order partition functions using an independent60-digit Decimal
implementation, and all675 DP entries for each. Independently replay every
saved latent conditional tree. Full probability is the sum of the362880
partition functions divided by9!. This also gives an enumerated price.
The positive rational arithmetic circuit contains fewer than10^10 elementary
operations; constants are exact small integers, and all nonzero values remain
normal. With unit roundoff u, gamma=10^10*u/(1-10^10*u) encloses its relative
rounding error (including the final serial sum). Report [computed/(1+gamma),
computed/(1-gamma)], then convert to bit bounds and add log2(3). Retain the
original census and its independent interval alongside this tighter result.
This algorithmic completion was triggered by rarity, not a failed rate control;
no component, threshold, text seed, count or source law changes.
