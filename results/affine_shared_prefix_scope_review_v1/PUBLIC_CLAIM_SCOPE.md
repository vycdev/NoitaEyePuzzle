# Public claim scope reference

Primary source reviewed: https://raw.githubusercontent.com/hansborr/noita-eye-puzzle-scratchpad/main/research/findings/agl-exclusion.md (retrieved 2026-10-08).

The note defines right-multiplication GAK with affine state `(a,b)`, update `state' = compose(state, element)`, reference-point readout `state(0)=b`, and point stabilizer of zero. Its §4.1–4.3 proof is conditional on both messages running the same plaintext/key elements through the shared segment, so the left discrepancy remains constant. Under that premise, two distinct matching outputs force a nonidentity affine discrepancy to fix two points, contradicting the prime-field fixed-point lemma.

The note's §4.4 application infers this premise from a shared ciphertext segment after differing predecessor symbols. Ciphertext equality by itself does not imply plaintext equality. This review tests that logical boundary with exact synthetic common-key examples. No source ciphertext values from the note or workspace are used as computational inputs.
