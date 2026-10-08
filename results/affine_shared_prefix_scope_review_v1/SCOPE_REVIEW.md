# Affine shared-prefix scope review

**Result:** The finite-group and synthetic GAK controls passed. The public fixed-point lemma is sound under identical plaintext actions after the differing predecessor. A shared ciphertext run alone does not establish that premise.

The audit used only the fixed synthetic controls in `MENU.json`; it did not use local cipher data or the public note's example symbols as inputs. The frozen execution checked all 42² affine composition pairs for N=7 and all 6806² pairs for N=83, identities/inverses, right-updates, reference-point-zero readout fibers, and every point for every nonidentity affine map. The fixed-point histograms were N=7: six with zero fixed points and 35 with one; N=83: 82 with zero and 6723 with one; none had two fixed points.

For one common key per modulus, six used plaintext actions had distinct nonzero translation/coset labels and nontrivial multipliers. The exact right-update ciphertexts were:

- N=7: `ACE -> [1,0,3]`, `BDF -> [2,0,3]`.
- N=83: `ACE -> [1,0,1]`, `BDF -> [2,0,1]`.

In both cases, different predecessor ciphertext symbols are followed by two equal, varying ciphertext symbols, while the plaintext actions in those positions differ. These examples directly show why ciphertext equality alone does not imply shared plaintext actions.

The conditional lemma remains valid: if the same plaintext actions are applied on the right after the differing predecessor, the discrepancy `d = right_state * inverse(left_state)` remains constant. Matching ciphertexts mean `d` fixes the left state's readout point. Since a nonidentity affine map over a prime field fixes at most one point, two distinct matched outputs are impossible under that shared-plaintext premise. A controlled identical-action suffix confirmed one matched output followed by divergence.

There is a separate scope issue in the public note's enumeration. Its §5 enumerates only affine maps `(a,b)` with `b != 0`, equivalently maps moving reference point 0. But a differing predecessor output `p` establishes only `d(p) != p`; for nonzero `p`, it does not establish `d(0) != 0`. Nonidentity maps `(a,0)` with `a != 1` can move `p` while fixing 0, so that enumeration is not literally exhaustive over all discrepancies allowed by a differing predecessor. This does not invalidate the universal fixed-point lemma: it already covers those maps and still bounds their fixed points by one.

Accordingly, shared-prefix ciphertext structure by itself cannot support the exclusion step. It needs independent evidence of identical plaintext actions over the matched segment, plus the specified common-key, right-multiplication, point-stabilizer readout model. This audit reaches no conclusion about any particular corpus and makes no claim of a new community discovery.

The execution record's `differing_predecessor_discrepancy` field was calculated after the first matched output, not at the beginning of the shared suffix; do not use that diagnostic field as the initial discrepancy. At the shared-suffix start, direct composition gives d=(5,4) for N=7 and d=(43,42) for N=83. The ciphertext outputs and full-group checks above are unaffected.

Pins: `run_audit.py` SHA-256 `c6bd5d8f2228de29746c6b8ecd6794718118fcb4be43f0d2831541b0eb49c10d`; `MENU.json` SHA-256 `6afbfca49dd1c96427195002d4bb57fe4d0727fb5aea44e53617a39573fb6eeb`; `PUBLIC_CLAIM_SCOPE.md` SHA-256 `b651b1a62e4cc46ac2ffcaaff108c79a07cb2c33cd8d1b784f2e312aca30acb84`.
