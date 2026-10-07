# Exact fixed-insertion solver proof review

Scope: source-level mathematical review of `fixed_insertion_exact_v2/solver.py` and `fixed_insertion_design_v1/AFFINE_RANK_THEOREM.md`. No Eye/sourcebook/private fixtures were accessed. This is a proof checklist, not an independent execution result.

## Findings

I found no remaining soundness gap in the reviewed affine gate or rank search, subject to the stated common-reset schema and ordinary sequence inputs. The v1 false exclusions reported separately arose from tuple/list replay comparison; v2 normalizes each validated body to lists before replay.

The key implementation correspondence is correct: in `exprs`, `s` is built as `[owner[x] ...]`, so the coefficient subtraction is over the owner tags of the more-recent labels, as the theorem requires. The additional `owner[c]` tag is subtracted with multiplier `|S|+2`. For every generated form, `2*a + sum(coefficients) = N-1`; substituting `L=(x+1)/2` therefore gives a common constant `(N-1)/2` and the homogeneous repeated-plaintext equations in centered variables.

## Coverage checklist

- **Side assignments:** Gauss-Jordan returns a nullspace basis whose free-coordinate entries are the identity. Every true sign vector has free coordinates in `{−1,+1}`. A global sign flip makes the first free coordinate `+1`, so enumerating that fixed value, all signs on the remaining free coordinates, and both orientations covers every sign vector. Nullity above the cap returns `UNKNOWN`; nullity zero cannot yield a sign vector and is exhaustively rejected.
- **Modular exclusion:** The modulus is the prime 1,000,000,007. Any integer sign solution would reduce to a nonzero field solution, so inconsistency/full-rank exclusion is sound. Every enumerated candidate is then checked against the integer rank formulas, rank bounds, and injectivity before search. Rank loss outside the enumerated range returns `UNKNOWN`.
- **Rank assignments:** Candidate ranks for all repeated-output events are fixed by the affine forms. At propagation, the earliest unresolved event for a character either gives its forced current rank from an already bound ciphertext label, or branches over every currently unused stationary rank allowed by the side and binding constraints. Shared plaintext ranks and initial-slot/cipher-label bindings are maintained across bodies. When no suffix frontier remains, remaining used characters are assigned from all unused ranks; the first plaintext character is tried at its existing assigned rank, or at every still-unused rank; literal replay enforces the first ciphertext output and all later events. Thus first-only characters are covered.
- **Unseen slots:** After all transcript labels have bindings, any unbound labels occur nowhere in the supplied ciphertext bodies. Their order within a side cannot affect a replay, so filling them in one deterministic order is sufficient. A side-count mismatch rejects the candidate.
- **Schema and resets:** The solver enforces nonempty, aligned bodies; a common first plaintext character and ciphertext label; at most `N` used plaintext characters; and one shared stationary injective rank map. Each body restarts from the same post-first pivot state. These conditions are essential to interpreting `EXCLUDED`; it says nothing about inputs with body-specific resets, varying first symbols/labels, or a different insertion rule.
- **Caps:** Exhausting every side and rank branch yields `EXCLUDED`. Nullity and node caps return `UNKNOWN`, including a node cap reached while another candidate might still match. `MATCH` is accepted only after literal full-body replay.

## Theorem presentation note

The theorem text is internally consistent with the code’s tag routing and coefficient identity. Its use of the phrase “owner slot” should be read as the fixed side-bearing slot tag carried by the deterministic ownership routing, not as the current label’s own name after a swap. The code’s `owner` map makes this distinction explicit.

