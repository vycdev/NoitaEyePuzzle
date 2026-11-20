"""Independent root masks for finite synthetic puzzles."""

def toy_root(case):
    """A superset of root domains, computed without invoking the clause solver."""
    n = case.n
    glyphs = (1 << n) - 1
    names = [1 << case.names[i] if i in case.names else
             glyphs & ~sum(1 << g for g in case.names.values()) for i in range(n)]
    rows = [
        [1 << ((case.moves[x][new] + 1) % n) if x in case.moves else
         glyphs & ~(1 << case.readers[x]) if new in case.readers else glyphs
         for new in range(n)] for x in range(case.a)
    ]
    states = {()}
    for crib in case.crib:
        length = next((i for i, x in enumerate(crib) if x is None), len(crib))
        states.update(tuple(crib[:i]) for i in range(1, length))
    return dict(status="ROOT_COMPLETE", root_domains=[
        g for row in [*rows, names, *([glyphs] * n for _ in range(len(states) - 1))] for g in row
    ])
