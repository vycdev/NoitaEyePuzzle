# Exact lag-2 plaintext-memory support feasibility (synthetic design)

## Model

For a fixed prime modulus M and lag 2, use `q_i = a*c_i + beta*q_(i-2) + delta (mod M)` for `i>=2`, where `q` is an affinely scaled plaintext code, `a` is invertible, and `q_0,q_1` are reset states. The assigned normalized case has `a=1`; cardinality tests do not depend on `a` because multiplication by a nonzero residue is a permutation.

The two parity classes are independent recurrence chains, but they share one plaintext codebook. Therefore taking the maximum of each chain's minimum support is only a lower bound: the two chains may require disjoint code values. Instead, form a support bitmask for every possible seed in each chain and test every pairwise union. This gives the exact minimum union support over all reset vectors for fixed `beta` and `delta`.

## Gauge reduction and work count

A common translation `q'_i=q_i+s` preserves support and changes `delta` to `delta+(1-beta)s`.

- If `beta != 1`, choose `s=delta/(beta-1)` to set `delta'=0`. Enumerate all `M^2` seeds `(q_0,q_1)`; this includes `beta=0` correctly.
- If `beta=1`, delta is invariant. Choose `s=-q_0`, fix `q'_0=0`, and enumerate the relative seed `q'_1=q_1-q_0` and every delta: `M^2` representatives.

The quotient preserves the minimum union support exactly, rather than separately optimizing the chains. Across all beta this is `(M-1)M^2+M^2=M^3`; at M=83, 571,787 representatives per body. Masks allow cheap pairwise unions, and a `>K` partial-support cutoff can be added without changing the result.

## Reversal

For the unnormalized affine form `q_i=a*c_i+beta*q_(i-2)+delta`, let `r=c[::-1][:-2]` and `s=q[::-1][2:]`. For `beta != 0`, direct substitution gives, for `j>=2`,

`s_j = (-a/beta)*r_j + (1/beta)*s_(j-2) - delta/beta`.

Thus the reversed, two-boundary-trimmed stream has `a'=-a/beta`, `beta'=1/beta`, `delta'=-delta/beta`, with its first two `s` values as reset seeds. Its output is a subset of the original plaintext stream, so support cannot increase. This establishes necessary reversed-token coverage for nonzero beta; it does not justify halving the forward coefficient menu. At beta=0 the reciprocal derivation fails. The common interior has a shifted pointwise relation, but the omitted tail seeds prevent claiming closure under the same full-output boundary policy; beta=0 reversal is not claimed.

## Controls

`audit.py` passed full unquotiented-vs-gauge-reduced minimum-support comparisons over every ciphertext stream of lengths 5 mod 3 and 4 mod 5, for every beta (243×3 and 625×5 comparisons). Four planted M=83 cases including beta 0 and 1 passed. A complete synthetic 83-beta scan checked exactly 571,787 representatives.

The fixed M=5, beta=0 fixture has per-chain minima `[2,2]`, so the prior max-chain bound is 2, while exact seed-union minimum is 4. Therefore cap K=3 is rejected exactly; this verifies the benefit of unioning seed masks. All checks are synthetic and executed under normal Python without reading Eye input/results.

## Conclusion and artifacts

The lag-2 exact union criterion is algebraically sound, treats beta=0 gauge correctly, and is tractable for a later bounded actual screen if separately authorized. Its result is an exact support-feasibility decision for each fixed beta, not a plaintext or a proof that any surviving coefficient is meaningful. `audit.py` is the compact implementation/control source. No actual status is claimed.
