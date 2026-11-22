"""Construct whole decks for anonymous return patterns in the floor-reader puzzle."""

from dataclasses import dataclass

N, A = 83, 27
READERS = tuple(N * index // A for index in range(A))
GAPS = (4, 7, 10)


@dataclass(frozen=True)
class Witness:
    reset: tuple
    letters: tuple
    moves: tuple


def footprint(gap):
    return (0, 1, 2, gap, gap + 1, gap + 2)


def canonical(glyphs):
    names = {}
    return tuple(names.setdefault(glyph, len(names)) for glyph in glyphs)


def restricted_growth(prefix=(0,), length=6):
    if len(prefix) == length:
        yield prefix
        return
    for value in range(max(prefix) + 2):
        yield from restricted_growth(prefix + (value,), length)


def adjacent_conflict(pattern, times):
    return any(v == u + 1 and pattern[i] == pattern[i + 1]
               for i, (u, v) in enumerate(zip(times, times[1:])))


def candidates(gap):
    for pattern in restricted_growth():
        if pattern[0] == pattern[3] and not adjacent_conflict(pattern, footprint(gap)):
            yield pattern


def complete_moves(requests):
    """Complete a partial site bijection on the union of its inputs and outputs."""
    sources = {source for source, _ in requests}
    targets = {target for _, target in requests}
    assert len(requests) == len(sources) == len(targets)
    pairs = [*requests, *zip(sorted(targets - sources), sorted(sources - targets), strict=True)]
    return tuple(sorted((source, target) for source, target in pairs if source != target))


def advance(deck):
    return deck[1:] + deck[:1]


def apply_moves(deck, moves):
    moved = deck.copy()
    for source, target in moves:
        moved[target] = deck[source]
    return moved


def construct(gap, pattern, *, tied, unrestricted=False):
    """Return a legal 83-card witness or None for an observed adjacent repeat."""
    assert gap in GAPS and len(pattern) == 6 and pattern == canonical(pattern)
    assert pattern[0] == pattern[3]
    times = footprint(gap)
    if adjacent_conflict(pattern, times):
        return None

    glyphs = [None] * (gap + 3)
    for time, glyph in zip(times, pattern, strict=True):
        glyphs[time] = glyph
    for time in range(3, gap):
        glyphs[time] = max(pattern) + time - 2

    letters = list(range(gap + 3))
    if tied:
        letters[gap] = letters[0]
    read_at = [READERS[letter] for letter in letters]
    opening = {read_at[0]: glyphs[0], (read_at[1] + 1) % N: glyphs[1]}
    assert len(opening) == 2 and max(glyphs) < N
    unused = iter(glyph for glyph in range(N) if glyph not in opening.values())
    reset = tuple(opening[site] if site in opening else next(unused) for site in range(N))

    rows = [()] * A
    deck = list(reset)
    for time, letter in enumerate(letters):
        assert deck[read_at[time]] == glyphs[time]
        base = advance(deck)
        if time == gap - 1:
            # Set both emissions across the second use of the pure shared row.
            moves = complete_moves([
                (base.index(glyphs[gap]), read_at[gap]),
                (base.index(glyphs[gap + 1]), (read_at[gap + 1] + 1) % N),
            ])
        elif time not in (0, gap, gap + 2):
            moves = complete_moves([(base.index(glyphs[time + 1]), read_at[time + 1])])
        elif time == gap + 2 and unrestricted:
            # Exercise a genuinely wider used row after the last observed emission.
            emitted_site = (read_at[time] - 1) % N
            cycle = [site for site in range(N) if site != emitted_site][:5]
            moves = tuple(zip(cycle, cycle[1:] + cycle[:1], strict=True))
        else:
            moves = ()

        assert all(source != (read_at[time] - 1) % N for source, _ in moves)
        rows[letter] = moves
        deck = apply_moves(base, moves)

    return Witness(reset, tuple(letters), tuple(rows))
