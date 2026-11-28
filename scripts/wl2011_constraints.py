"""A guarded copy-window cut in post-frame join coordinates."""

# (left body, left start, right body, right start, width), as in wj1969_windows.
WINDOWS = ((6, 70, 8, 71, 28), (6, 71, 8, 72, 28))
CELL_PAIRS = tuple(((6, 70 + offset), (8, 71 + offset)) for offset in range(29))


def endpoint_collision(glyphs):
    """Did the first and last aligned arrows violate injectivity of one chart?"""
    first, last = [tuple(glyphs[body][clock] for body, clock in cells)
                   for cells in (CELL_PAIRS[0], CELL_PAIRS[-1])]
    if None in (*first, *last):
        return False
    return ((first[0] == last[0]) != (first[1] == last[1]))


def full_window_clause(glyphs, copy_literals):
    """Return a CNF clause for two whole-copy selectors, or None."""
    if endpoint_collision(glyphs) and all(window in copy_literals for window in WINDOWS):
        return [-copy_literals[window] for window in WINDOWS]
    return None


def cell_pair_clause(glyphs, copy_literals):
    """Return the guarded cut for the 29 aligned cell ties, or None."""
    if endpoint_collision(glyphs) and all(pair in copy_literals for pair in CELL_PAIRS):
        return [-copy_literals[pair] for pair in CELL_PAIRS]
    return None
