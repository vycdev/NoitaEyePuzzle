# Third-order input-driven feedback algebra audit

## Model and criterion

The frozen candidate is `q[i] = c[i] - b1*c[i-1] - b2*c[i-2] - b3*c[i-3] (mod 83)`, with `b1,b2` unrestricted and `b3 != 0`. If `q[i] = a*p[i]+k` for an invertible affine map and at most 30 plaintext code values, then each body’s residual support after the first three positions is at most 30. Allowing each body its own coefficients, affine codebook, scale, and offset is a relaxation; failure for all tuples on any body excludes only that stated third-order family for that body. Initial conditions justify dropping the first three outputs.

## Independent derivation

For reversed `c`, write `r=b3^-1` and set

`b1'=-b2*r`, `b2'=-b1*r`, `b3'=r` (mod 83).

At reverse index corresponding to forward output i, direct substitution gives `q_rev = -r * reverse(q_fwd)`. Thus reversal preserves support size. Applying the transform twice returns `(b1,b2,b3)`, so it is an involution and bijection on exactly the menu with `b3 != 0`. The complete menu size is `83^2*82 = 564,898`; reversal must not halve it.

Under a global affine label change `c'=u*c+v`, residuals become `q'=u*q + v*(1-b1-b2-b3)`. For `u != 0`, this preserves support cardinality. These facts establish the stated support test's invariances but do not establish any key or plaintext.

## Controls and interpretation

`audit.py` independently checked all 100 coefficient triples mod 5 and 300 reversal-sequence identities; it checked uniqueness and involution for all 564,898 mod-83 tuples; and three planted mod-5/mod-83 encoder controls passed roundtrip, reversal, and affine-covariance checks. Result: **PASS**, source/synthetic only; no Eye input or actual trial read.

The audit supports the algebra and the per-body rejection criterion as stated. The criterion is necessary, not sufficient. It does not address nonlinear ciphertext relabeling, homophony, position-dependent keys, or other hidden-state models. It is structurally distinct from the previously noted stationary homophone, cumulative-cube, autonomous recurrence, and lower-order feedback screens.

Artifact: `scratch/third_order_feedback_algebra_v1/audit.py`.
