"""Two independent exact weighted injective-matching implementations."""

from collections import defaultdict


def reduce_weights(weights, forced):
    """Keep the forced edges, then free the remaining token/glyph subproblem."""
    names = {token for token, _ in forced}
    glyphs = {glyph for _, glyph in forced}
    if len(names) != len(forced) or len(glyphs) != len(forced):
        raise ValueError("Inconsistent forced edges")
    fixed = sum(weights[edge] for edge in forced)
    reduced = {(token, glyph): weight for (token, glyph), weight in weights.items()
               if weight > 0 and token not in names and glyph not in glyphs}
    return fixed, reduced


def token_mask(weights, forced=()):
    fixed, remaining = reduce_weights(weights, forced)
    encoded, named = defaultdict(set), defaultdict(set)
    for token, glyph in remaining:
        encoded[token].add(glyph)
        named[glyph].add(token)
    unvisited = set(encoded)
    while unvisited:
        pending = [min(unvisited)]
        component_tokens, component_glyphs = set(), set()
        while pending:
            token = pending.pop()
            if token in component_tokens:
                continue
            component_tokens.add(token)
            for glyph in encoded[token] - component_glyphs:
                component_glyphs.add(glyph)
                pending.extend(named[glyph])
        unvisited -= component_tokens
        indexes = {token: 1 << i for i, token in enumerate(sorted(component_tokens))}
        dp = {0: 0}
        for glyph in sorted(component_glyphs):
            previous = dp
            dp = previous.copy()
            for token in named[glyph]:
                bit, weight = indexes[token], remaining[token, glyph]
                for mask, value in previous.items():
                    if not mask & bit:
                        target = mask | bit
                        dp[target] = max(dp.get(target, 0), value + weight)
        fixed += max(dp.values())
    return fixed


def rectangular(weights, forced=()):
    """Hungarian assignment with one zero-weight dummy glyph per free token."""
    fixed, remaining = reduce_weights(weights, forced)
    tokens = sorted({token for token, _ in remaining})
    glyphs = sorted({glyph for _, glyph in remaining}) + [None] * len(tokens)
    costs = [[-remaining.get((token, glyph), 0) for glyph in glyphs] for token in tokens]
    nr, nc = len(tokens), len(glyphs)
    row_dual, col_dual = [0] * (nr + 1), [0] * (nc + 1)
    owner, previous = [0] * (nc + 1), [0] * (nc + 1)
    for row in range(1, nr + 1):
        best, used = [float("inf")] * (nc + 1), [False] * (nc + 1)
        owner[0] = row
        j = 0
        while True:
            used[j] = True
            i = owner[j]
            delta, entering = float("inf"), 0
            for k in range(1, nc + 1):
                if used[k]:
                    continue
                candidate = costs[i - 1][k - 1] - row_dual[i] - col_dual[k]
                if candidate < best[k]:
                    best[k], previous[k] = candidate, j
                if best[k] < delta:
                    delta, entering = best[k], k
            for k in range(nc + 1):
                if used[k]:
                    row_dual[owner[k]] += delta
                    col_dual[k] -= delta
                else:
                    best[k] -= delta
            j = entering
            if owner[j] == 0:
                break
        while j:
            k = previous[j]
            owner[j] = owner[k]
            j = k
    kept = set(forced)
    for j in range(1, nc + 1):
        if owner[j] != 0:
            edge = (tokens[owner[j] - 1], glyphs[j - 1])
            if edge in remaining:
                kept.add(edge)
    assert sum(weights[edge] for edge in kept) == fixed - sum(row_dual) - sum(col_dual[1:])
    return sum(weights[edge] for edge in kept), kept
