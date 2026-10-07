# Shared-coordinate cycle consistency for arbitrary body offsets

The useful necessary condition is the full modular potential system. Given a candidate plaintext-rank sequence, every event must satisfy `X_c - O_b - Q_p = i (mod 83)`, where `X_c` is the shared coordinate of cipher label c, `O_b` is the shared offset for body b, and `Q_p` is the shared rank coordinate. Gaussian consistency retains all three shared-coordinate relationships and every body offset. It is necessary, not sufficient: this check does not enforce a bijective X or `|image(Q)| <= 30`.

The prior 11-element difference basis covers all 83 pair differences, so the old projection passes every stream. A four-event counterexample passes that projection but yields signed cycle residual `0 - 1 - 2 + 4 = 1 (mod 83)`, making the additive system inconsistent. A mod-5 exhaustive oracle agrees with the linear test for both a valid positive and a one-event negative.

On the frozen 914-event, 83-label synthetic positive, the planted key is bijective, Q has size 24, and the system is consistent. Incrementing the predeclared first cipher label preserves the old pair-projection pass but makes the new system inconsistent. No seed or mutation changes were made.

This is synthetic-only. It needs a proposed plaintext sequence, so it cannot reject ciphertext-only data without a candidate plaintext or known-plaintext source. No actual or derived Eye data was accessed.
