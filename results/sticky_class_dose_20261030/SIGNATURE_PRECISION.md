# Initial reader colours in a fixed-label parity signature

This is a report-only precision note, added after the valid screen. It changes no factory, statistic, kill, selection, label or measured value. All680 recorded certificates have the graph-flip predicate false, so this additional premise changes none of their recorded parity conclusions. No bank/parity/block kill was used.

The `universal_flip_coloring` field in the mechanical certificate tests the exact graph property that every action reverses a common two-colouring on reachable components. A source-independent *output-label versus position* parity lock also requires all fixed initial reader sites in each connected component to have the same colour. Components can be oriented independently to make that colour zero. The conditional parity sentence in THEORY.md must be read with this initial-reader alignment premise. For FIFO R63 the fixed-reader criterion is not applied as a complete signature; its established one-defect transport law remains the relevant scoped statement.

For fixed readers, the full necessary and sufficient condition is

    c(U_a(x)) = c(x) XOR 1 for all a and reachable x,
    c(r_a) = 0 for every a.

Sufficiency follows by induction along every prefix action word. Necessity follows because every prefix word and every next reader letter is permitted, so its reachable face has parity equal to the prefix length; prepending any action reverses it. Thus a reachable component must be bipartite, and readers in that component must share one bipartition side. Labels outside reachable components are unrestricted.

A small legal counterexample shows why the extra premise matters. On six sites let R=(0,3), U0=(0 4)(1 3)(2 5), U1=(0 5)(1 4)(2 3), with identity initial deck. Both actions reverse the site partition {0,1,2}/{3,4,5}. The no-double conditions hold: U0(R)={4,1} excludes0 and U1(R)={5,2} excludes3. But the two readers have opposite colours. Plaintext0101 emits ciphertext0120, so label0 returns at odd gap3. Graph bipartiteness alone is not the output parity signature.

The three studied laws still have no universally forced proper reachable bank, output parity lock or nontrivial clock block: the pre-statistic certificates already include legal keys reaching all83 sites with non-bipartite action graphs. All-key invertibility, no doubles and covariance proofs are unchanged. This clarification is LATE_DESCRIPTIVE and earns no independent evidence or weight.
