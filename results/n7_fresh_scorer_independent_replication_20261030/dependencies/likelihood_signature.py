"""A sufficient signature for exact complete-source likelihood, fixed params.

Every background/BE factor is invariant under an independent global letter
permutation at its own column. All cross-column factors are the shared motif
tokens, whose cells lie in bodies1/2 strictly after clock5. Their whole equality
partition preserves every possible motif constraint, including the one BE6
overwrite. The pair below therefore determines the likelihood, even though it
need not determine the plaintext's global class. This is exact memoization.
"""
from common import canon

def signature(bodies):
    columns=tuple(canon(row[t] for row in bodies if t<len(row)) for t in range(max(map(len,bodies))))
    motif_domain=canon(x for i in (1,2) for x in bodies[i][6:])
    return columns,motif_domain
