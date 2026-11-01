# The native interval obstruction is an instrument result

For the fixed native fixture, each of eight classes has L=536870912 phases.
The frozen depth7 tree has128 leaves per class, each4194304 phases long.
The phase-to-state multiplier moduloL is125988319. Even the smallest
unreduced phase interval spans

    (4194304-1)*125988319 = 528433184346657 >= L.

Consequently the specified modular interval hull is [0,L-1] at every node,
irrespective of its starting phase. In class r the state hull is
[r,r+8(L-1)]. Adding1831565813 crosses2^32 for every r=0..7, so the first
word's state hull becomes [0,2^32-1]. All remaining interval circuit steps
retain a full word hull: xor's free-bit mask is full; the first multiplication
has minimum0 and maximum(2^32-1)^2; subsequent modular products/additions
cross a modulus. This closure repeats at every word. No32-bit state is tried.

All ordered distinct pairs in W=[0,1,2,41,42] are admitted by these full
word hulls. Starting from either target0 or1, the physical endpoint hull is
the entire W after one swap and remains so after8. It contains both read
and escape sites. Every node is therefore ?, yielding empty lower accepting
sets and universal upper accepting sets for both letters. The entire joint
cap calculation is unknown, with certified uniform-state bounds [0,1].

This proves that increasing the number of leaves up to the FROZEN depth7
cannot help this interval abstraction on this fixture. It does not prove
that exact native acceptance is difficult, rare, likely or impossible. It
does not establish the cost of a different representation or justify a state
sweep. No cheap complete native search is forecast from toy timings.

The independent validator checks the modular crossings at every one of2040
saved nodes and all bound arithmetic. Empty/universal enclosures are valid
without trusting a symbolic verdict. The meaningful fixture has legal
eight-swap escape words for both targets (794 criterion); that existential
word fact is not promoted to seeded reachability or cap success.
