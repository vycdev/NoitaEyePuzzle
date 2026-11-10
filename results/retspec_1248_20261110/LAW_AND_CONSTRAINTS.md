# Return identity, reader conventions, and what may be imposed

Write functions on the left: FG means F composed with G. A deck D maps sites
to glyphs. With emit-before-update, y_t=D_t(r_a) and D_(t+1)=D_t U_a. Therefore

    y_t = y_(t+k)  iff  (U_a_t ... U_a_(t+k-1))(r_a_(t+k)) = r_a_t.

The product has k moves, in chronological left-to-right order. D_t cancels
because it is injective. This needs neither a copied passage nor a known reset
deck; common reset is relevant to cross-body comparisons, not this identity.
To follow the actual read card forward instead, use the inverse product, namely
U_a_(t+k-1)^-1 ... U_a_t^-1 acting on r_a_t. This is why treating a physical
destination table as a pull table gives the wrong law.

For emission after the current letter's move, the product instead contains
U_a_(t+1) through U_a_(t+k). For a different fixed reader convention replace
r_a by its effective reader rho_a. For a history-dependent reader the two
endpoints are the actual rho_t/rho_(t+k); a letter-pair-only restriction is
then unjustified. TCKEY1234 itself specifies emit-then-rotate-and-swap with
r_a=3a, so its U_a must include both rotation and the whole letter action.
Conjugating all coordinates together preserves every return condition.

Thirty known-key synthetic texts pass 167,400 pre-move and167,400 post-move
indicators, including nonreturns and independently replayed physical cards.
Half the checks use different random injective readers. The reversal mutation
is distinguished. See LAW_CHECK.json.

## No doubles is a conditional key restriction

Each ACTUALLY OCCURRING adjacent plaintext pair a,b must satisfy
U_a(r_b) != r_a. There are at most729 pair types, no matter how many times
they occur. The data do not imply the inequality for an absent pair. A solver
can use occurrence indicators or post the inequality at each adjacent latent
letter pair. If a guessed plaintext has a forbidden pair, it must be rejected:
that occurrence emits an adjacent ciphertext double, irrespective of D0.

The all729-pair rule is a useful sufficient no-double modelling choice, rather
than a theorem about the unknown key. Under independent uniform S83 moves with
fixed injective A27 readers, U_a^-1(r_a) is uniform among83 sites. It must avoid
the27 reader sites, so the fraction of full keys retained is exactly
(56/83)^27 =0.0000243202612032:99.9975679739% removed,15.32748175 nominal bits.
For a supplied source with d_a distinct observed successors after a, the exact
retention fraction is instead product_a(1-d_a/83). Repeated occurrences of a
bigram do not multiply that cost again. D0 is unrestricted in both counts.
CONSTRAINT_COST.json gives optional public-prose top20 menus and their costs.

The analogous gap-k constraint is an equality at each observed return and an
inequality at each nonreturn, evaluated along the actual k-letter move word.
These overlapping restrictions are not independent; no product of empirical
return probabilities is a valid key-count fraction. A statistical gap deficit
alone never justifies a universal ban on all triples or longer words.

## Hard implications of the specified insertion references

For physical remove-and-insert-at-bottom82 with readers0,3,...,78, the just-read
card is at82 at gap1. Each further insertion lifts it by at most one site.
At gaps2/3/4 it is at least81/80/79, all beyond the largest reader78. Hence this
exact rule forbids every return at gaps1..4, for any text and any initial deck.
It is refuted by even one positive gap2,3,or4 observation; a nonsignificant
statistical placement cannot rescue a hard contradiction.

For insertion at depth40, all sites79..82 remain fixed and are never readers.
At most79 labels can appear from any reset. The observed83-label inventory
therefore refutes this precise insertion rule without a source prior. This
does not exclude a fixed destination plus additional reshuffling of other cards.

Prescribing only the physical destination q_a of each read card fixes one
image per independent permutation and keeps83^-27 of the general family
(the exact bit cost is in CONSTRAINT_COST.json). Specifying the
entire deterministic insertion action is far stronger: fraction(1/83!)^27.
These fractions price assumptions, not recovered Eye key bits.

Fixed destination alone has no longer stay-away implication. For q=40 or82,
set every U_a to the swap(r_a,q), except U_1(0)=q,U_1(q)=3,U_1(3)=0.
Every read card still moves physically to q, every action is universally
no-double legal, yet identity-reset text0,1,0 emits0,3,0. This exact gap2 witness
passes separate physical replay in FIXED_DESTINATION_COUNTEREXAMPLE.json.
