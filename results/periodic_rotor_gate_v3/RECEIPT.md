# Period-27 rotor triangle control receipt

The frozen control uses `c_i = pi^(i mod 27)(E(p_i))` and independently resets each body at phase zero. The codebook is injective with `E(A)=0,E(B)=1`. The permutation cycles labels `0 -> 1 -> 2 -> 0` and fixes the other 80 labels, so it has order 3 and satisfies `pi^27=id`.

The two 27-symbol bodies are `A^27` and `B^27`. Their observed phase supports are `{0,1}`, `{1,2}`, and `{2,0}` for residues 0, 1, and 2; later phases repeat these sets. Connecting labels that co-occur at any phase yields all three edges of a triangle. A common-map coloring requires three colors, but the explicit valid rotor uses two plaintext identities. Thus the coloring condition rejects a valid member of the ciphertext-side rotor family and cannot be used as a general exclusion for it.

The test also checks the full 83-label permutation/inverse for every phase 0 through 26, exact decoding of both complete bodies, and independent phase-zero reset. The previous ABAB-to-0000 example is retained as a valid but insufficient illustration: its aggregate conflict graph is edgeless and remains two-colorable.

Run `python results/periodic_rotor_gate_v3/triangle_control.py`. Result: PASS. This is a synthetic counterexample only. No actual or private input was read, and no Eye mechanism or key is claimed.
