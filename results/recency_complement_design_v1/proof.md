# Complement eligibility and forced-equality closure

## Complement gate

For a label set `A`, define `legal(S)` by projecting every reset-separated body onto `S` and rejecting any adjacent equal pair. In any partition `P` whose blocks are all legal, each block `S` has a legal complement `A\\S`: if that complement had adjacent projected labels `x,x`, then the occurrences are consecutive after labels in `S` are deleted. The unique block `T` containing label `x` is wholly inside the complement. Projecting the same body onto `T` also deletes every intervening label outside `T`, so it contains adjacent `x,x`, contradicting legality of `T`.

Therefore a candidate small pool is eligible exactly when both `S` and `A\\S` are legal. Every block of every legal full partition passes this filter. Restricting the size-1..3 packing menu to eligible pools preserves every partition's score, so the maximum-weight packing over the filtered menu remains a valid upper bound. The filter may remove legal pools that cannot participate in any legal full partition; it cannot remove a block of a valid partition.

The equivalent return-gap check scans each body for consecutive occurrences of an outside label `x`: the complement is illegal exactly when some repeated `x` has no member of `S` between its occurrences. The executable controls compare this criterion with direct projection for every subset and word in the declared finite menu.

## Forced equality

Maintain equivalence classes of labels, initially singletons. For any body positions containing the same label `x`, if every interior label already belongs to one forced class `C`, then every valid partition must place `x` in `C`. Otherwise the block containing `x` excludes the entire interior, making the two `x` occurrences adjacent in its projection. Merge `x` with `C` and repeat to a fixed point. This implication preserves every valid partition.

An ABA word forces the two labels equal. Propagation can go further: body `1,2,1` first forces `1=2`; body `0,1,2,0` then forces `0` into that class. The synthetic control confirms both the closure and the two valid partitions of four labels that satisfy the bodies.

## Scope and results

`design.py` checks all words of length at most five over alphabets of size one through five, every subset against both complement formulations, and every partition against pairs of reset-separated words of length at most three. It also checks soundness of forced-class propagation against all partitions for all one-body words in the stated finite domain, plus a multi-body propagation control. The 83-label positive control uses 27 triples and one pair, with forward and reverse bodies; it validates the fixed-partition plumbing only and carries no claim about actual data.

No actual catalog, private input, raw sequence, or ninth access was read. The legal pool counts in the result are synthetic counts only.
