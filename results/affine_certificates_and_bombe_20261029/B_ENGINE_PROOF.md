# Necessary last-disturbance menus

All coordinates are modulo 83. At time t, emit the card at r[a_t], advance every card by one, then, for anchor_site, swap r[a_t]+1 with z[a_t]. Readers are distinct and nonadjacent. Every z lies outside the reader bank and differs from its own reader+1. Reset the same initial card permutation phi before every body.

Track a card c at its next observed output time t. An intervening action s that does not output c cannot move c from its emitted-card endpoint r[a_s]+1: before the advance that would have put c at r[a_s], contradicting the observed different output. Thus an intervening displacement can only move c FROM z[a_s] TO r[a_s]+1. If s is the last such displacement, ordinary advances afterwards give

    r[a_t] = r[a_s] + (t-s).

The last action s=t-1 is impossible because r[a_s]+1 is outside the read bank. If c was previously emitted at u, and never displaced subsequently, its location is z[a_u]+(t-u-1). If c has never been emitted in this reset body, its undisturbed location is phi[c]+t. These exhaustive alternatives give each event's disjunction:

- First output: r[a_t]=phi[c]+t OR r[a_t]=r[a_s]+(t-s), for s=0..t-2.
- Repeated output, most recent previous u: r[a_t]=z[a_u]+(t-u-1) OR r[a_t]=r[a_s]+(t-s), for s=u+1..t-2.

These are necessary conditions. The equations intentionally omit the earlier trajectory needed to reach a destination, and omit the requirement that all chosen last displacements form one common physical history. Passing them supplies no key or feasibility witness.

Each equality menu is checked against a modular equality store. The store holds initial-card sites as a partial permutation, reader and reader+1 sites as an injective set, and reader-versus-destination inequalities. A candidate equality is impossible if merging its two components creates a collision in one of these sets or violates z[a]!=r[a]+1. If precisely one alternative remains possible, that equality is forced. If none remains possible, the guessed crib is rejected. Menus with at least two possible alternatives remain undecided. Iteration ends at a fixed point or the first contradiction.

The C++ store uses disjoint-set potentials, 83-bit occupied-site sets and a trail. It undoes every merge after every guess and asserts restoration. Small menus are processed first, preserving stable body/time rule IDs. A rejection trace lists only the forced-menu IDs followed by the empty menu; at most N-1 component merges precede it. The Python checker rebuilds the menus independently and tests legal axioms using explicit component/position lists and sets. It verifies that each preceding menu truly forces one equality, then that the final menu has no legal alternative. No language score or bounded-search timeout can reject a crib.

For cycle83_swap1_100, the interface changes the action to a transposition of two fixed, distinct sites u[a],v[a] after the clock advance. A card's last displacement can now end at either endpoint after ANY earlier action s=0..t-1. Its menu is r[a_t]=phi[c]+t OR r[a_t]=u[a_s]+t-s-1 OR r[a_t]=v[a_s]+t-s-1. The store adds two endpoint variables per letter, replaces the anchor destination axioms by u[a]!=v[a], and retains the cyclebase nonadjacent-reader prior. This is a weaker necessary relaxation; the generator's additional no-double action restriction is not propagated. No engine or checker code consumes an Eye packet.
