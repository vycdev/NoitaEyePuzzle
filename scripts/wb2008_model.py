"""Independent shared-bank replay and brute-force checks for puzzle sheets."""

from itertools import combinations, product
from random import Random

from wd2007_model import inverse, toy_checks
from wj1969_windows import equalities


def detector_edges(windows):
    return sorted(set(equalities(windows)))


def complete_bank(occupied, forbidden, size, n):
    """Extend the mandatory sites on the cycle, or prove no extension exists."""
    if len(occupied) > size or forbidden in occupied:
        return None
    if any((site + 1) % n in occupied for site in occupied):
        return None
    free = set(range(n)) - occupied - {forbidden}
    free -= {(site + offset) % n for site in occupied for offset in (-1, 1)}
    fill = []
    previous = False
    for step in range(1, n):
        site = (forbidden + step) % n
        previous = site in free and not previous
        if previous:
            fill.append(site)
    if len(fill) + len(occupied) < size:
        return None
    return sorted(occupied | set(fill[:size - len(occupied)]))


def replay(cipher, deck, move, space_site, schedule=None, size=27):
    """Replay physical glyph arrays with one shared fixed reader table."""
    n = len(deck)
    if schedule is None:
        schedule = [[-1] * len(body) for body in cipher]
    forbidden = inverse(move)[(space_site - 1) % n]
    occupied = {space_site}
    traces = []
    for body, flags in zip(cipher, schedule, strict=True):
        state = deck.copy()
        traced = []
        for glyph, flag in zip(body, flags, strict=True):
            site = state.index(glyph)
            is_space = site == space_site
            if flag >= 0 and flag != is_space:
                return None
            traced.append(site)
            occupied.add(site)
            state = state[1:] + state[:1]
            if is_space:
                state = [state[source] for source in move]
        traces.append(traced)
    bank = complete_bank(occupied, forbidden, size, n)
    if bank is not None:
        return traces, bank
    return None


def score(trace, edges):
    return sum(trace[i][s] == trace[j][t] for (i, s), (j, t) in edges)


def prefix_schedule(packet, plain):
    ends = [0] * len(plain)
    for i, s, j, t, _ in packet["windows"]:
        ends[i] = max(ends[i], s)
        ends[j] = max(ends[j], t)
    return [[int(letter == 26) if t < ends[i] else -1 for t, letter in enumerate(body)]
            for i, body in enumerate(plain)]


def encode(text, deck, move, readers):
    output = []
    for body in text:
        current = deck.copy()
        glyphs = []
        for letter in body:
            glyphs.append(current[readers[letter]])
            current = current[1:] + current[:1]
            if letter == len(readers) - 1:
                current = [current[x] for x in move]
        output.append(glyphs)
    return output


def brute_toys():
    rng = Random(200811)
    tested = feasible = 0
    for n, size in [(4, 2), (5, 2), (6, 3), (7, 3), (8, 3)]:
        for repeat in range(30):
            deck, move = (rng.sample(range(n), n) for _ in range(2))
            text = [[rng.randrange(size) for _ in range(k)] for k in (3, 5)]
            readers = rng.sample(range(n), size)
            cipher = encode(text, deck, move, readers)
            if repeat % 3 == 0:
                cipher[1][3] = rng.randrange(n)
            edges = [((0, 0), (1, 0)), ((0, 2), (1, 2)), ((1, 2), (1, 4))]
            for mode, s in product(range(3), range(n)):
                flags = [[-1 if mode == 0 or (mode == 1 and t >= 2)
                          else int(a == size - 1) for t, a in enumerate(body)] for body in text]
                actual = replay(cipher, deck, move, s, flags, size)
                all_replays = []
                for letters in combinations([p for p in range(n) if p != s], size - 1):
                    table = (*letters, s)
                    if any((p + 1) % n in table or (move[p] + 1) % n == s for p in table):
                        continue
                    decoded = []
                    for body, decisions in zip(cipher, flags, strict=True):
                        state = deck.copy()
                        row = []
                        for g, space in zip(body, decisions, strict=True):
                            options = [k for k, p in enumerate(table) if state[p] == g]
                            if not options or (space >= 0 and space != (options[0] == size - 1)):
                                break
                            letter = options[0]
                            row.append(table[letter])
                            state = state[1:] + state[:1]
                            if letter == size - 1:
                                state = [state[x] for x in move]
                        else:
                            decoded.append(row)
                    if len(decoded) == len(cipher):
                        all_replays.append(decoded)
                assert bool(actual) == bool(all_replays)
                if actual:
                    assert all(actual[0] == item for item in all_replays)
                    assert score(actual[0], edges) == score(all_replays[0], edges)
                    feasible += 1
                tested += 1
    return dict(shared_bank_brute_comparisons=tested, feasible=feasible, **toy_checks())
