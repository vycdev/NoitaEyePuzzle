# Root-only equivalence with emit-before-right-update

Write the deck as a bijection D from sites to emitted labels. A letter a emits D(r_a), then replaces D by D composed with U_a. The original reset word begins a; replace it by b and leave its entire suffix and all readers/actions unchanged.

To coalesce the complete state immediately after the first update, the new deck is uniquely

    D' = D composed U_a composed inverse(U_b).

Its first emission equals the original iff U_a(inverse(U_b)(r_b)) = r_a, equivalently

    inverse(U_a)(r_a) = inverse(U_b)(r_b).

This is necessary and sufficient for this universal, suffix-independent absorption. D' is a permutation; action, reader-bank, shuffle and no-double legality are unchanged. If the equality holds, every reset body has exactly the same ciphertext after replacing its first a by b. All108 saved rivals satisfy it under the planted actions and readers, and all108 explicit D' witnesses physically replay.

It is not a necessary condition for every rival of a finite ciphertext. For fixed legal readers/actions and any proposed finite text, compute each queried initial-deck site by composing the preceding U actions into the current reader. A free legal deck exists exactly when the resulting site equalities are identical to the ciphertext-label equalities. This is the necessary-and-sufficient finite condition: the resulting injective partial site-to-label assignment completes to a permutation. FINITE_ROOT_CONDITION.json supplies a legal5-site counterexample to the stronger necessity claim.

For a second shared clock, retain first letter a and replace clock1 x by y. Coalescence after clock1 forces D' = D Ua Ux inverse(Uy) inverse(Ua). Its clock1 emission needs inverse(Ux)(r_x)=inverse(Uy)(r_y), and its clock0 emission additionally requires Ux inverse(Uy) to fix inverse(Ua)(r_a). The root collision by itself therefore does not suffice. A clock1-only replacement costs nine characters, a two-clock replacement eighteen; on1027 characters these are0.87634% and1.75268%. At500, one is within2%, two are not. These are conditional equivalences, not new rivals measured on the eyes.

The N83 count explicitly extends613's K0 convention F=A and m=1, rather than assuming an unspecified83-site prior. Set g=83-A, h=min(A,g), c=7836693/500000000. A shuffle has K~Binomial(h,c) crossed reader preimages. A reader with preimage in F must swap to a uniform site of G. A reader with preimage v in G has, after no-double rejection, probability q at each other G site and q0 at v, where

    wG = 2(1-c)/(83(g-1))
    wX = c/83 * (1/A + 1/g)
    z = 1-A*wX
    q = wG/z; q0 = (1-(g-1)*wG-A*wX)/z.

Two distinct outside preimages have collision probability J=2*q0*q+(g-2)*q*q. Every pair with at least one preimage inside F has collision probability1/g. Hence the expected number of root alternatives for a uniform root letter is exactly

    (A-1)/g + h(h-1)c^2/A * (J-1/g).

THEORY.json gives the exact fractions:0.464177103957 for A27 and0.547041818550 for A30. This is a count under that stated key law, not an Eye estimate, a number of A-maximal rivals, or a decoder success probability. The finite100000-action-retry qualification is bounded separately in the receipt.
