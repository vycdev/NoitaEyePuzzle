# Opening equality cribs in the reset toy

The packet's own shared-opening cribs do not add information to a physically
valid decoder in this model. All nine bodies reset to the same deck, and the
readers are injective.

Suppose two bodies have equal ciphertext through position t−1. At t=0 their
states are equal by reset. If their states agree at a position, equal emitted
ciphertext labels identify the same reader and therefore the same plaintext
symbol. Both states then undergo the same deterministic action, so they remain
equal. Induction proves that equal ciphertext prefixes force equal plaintext
prefixes under every legal key. At the first different ciphertext label, the
equal states and injective readers force different plaintext symbols.

Consequently the two LCPs are exactly equal for any completely decoded packet.
The B filter's t<LCP equality cribs are redundant on every legal class returned
by v4. Any removed class would reveal a solver/crib-implementation disagreement,
not a language effect. This is specific to common reset state and deterministic
injective read/update rules; it is not a claim about later non-prefix equalities
or encoders with independent body states.

The user-directed experiment still applies and counts this filter explicitly.
Any A-to-B improvement therefore comes from the changed source prior on the
same discovered catalogue, not from independent opening-crib information.
No unicity, crib-bit law, Eye input or key fitting is involved in this argument.
