"""Independent forward replay by deleting holes from complete orbits."""

from functools import lru_cache


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "".join(
    char for char in map(chr, range(33, 127)) if not "A" <= char <= "Z"
)[:53]


@lru_cache(maxsize=None)
def components(order, dr, dc):
    rows = range(9)
    cols = range(10)
    sites = [(r, c) for r in rows for c in cols]
    if order == "column":
        sites.sort(key=lambda point: point[::-1])
    index = {site: rank for rank, site in enumerate(sites)}
    successor = [index[((r + dr) % 9, (c + dc) % 10)] for r, c in sites]
    visited = set()
    cycles = []
    for root in range(90):
        if root in visited:
            continue
        path = []
        node = root
        while node not in visited:
            path.append(node)
            visited.add(node)
            node = successor[node]
        assert node == root
        cycles.append(tuple(path))
    return tuple(cycles)


@lru_cache(maxsize=None)
def occupied_successors(order, dr, dc):
    forward = [None] * 83
    for cycle in components(order, dr % 9, dc % 10):
        surviving = [rank for rank in cycle if rank < 83]
        for origin, target in zip(surviving, surviving[1:] + surviving[:1]):
            forward[origin] = target
    assert sorted(forward) == list(range(83))
    return tuple(forward)


def schedule(setting, west):
    """Build the whole common period at once from the two repeated words."""
    row_letters, col_letters = "MUNA" * 5, "LINTU" * 4
    if west and setting.swap_west:
        row_letters, col_letters = col_letters, row_letters
    if setting.axes == "column":
        row_letters = "A" * 20
    if setting.axes == "row":
        col_letters = "A" * 20
    return tuple(
        occupied_successors(setting.order, setting.sign * ALPHABET.index(a), setting.sign * ALPHABET.index(b))
        for a, b in zip(row_letters, col_letters)
    )


def forward(text, tables, chart):
    return [chart[tables[index % 20][ALPHABET.index(letter)]] for index, letter in enumerate(text)]
