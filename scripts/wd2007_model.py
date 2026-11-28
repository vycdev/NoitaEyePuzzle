"""Exact Separator16 window equations and independent puzzle replay checks."""

from collections import defaultdict
from itertools import combinations
from math import gcd

N = 83
SPACE = 26
WIDTH = 16


def inverse(permutation):
    result = [0] * len(permutation)
    for index, item in enumerate(permutation):
        result[item] = index
    return result


def affine_distance(deck, truth, full=True):
    """Minimize the transposition metric over affine coordinate relabellings."""
    n = len(deck)
    assert sorted(deck) == sorted(truth) == list(range(n))
    ref = inverse(truth)
    base = [ref[glyph] for glyph in deck]
    best = None
    for scale in range(1, n) if full else (1,):
        if gcd(scale, n) != 1:
            continue
        reciprocal = pow(scale, -1, n)
        for shift in range(n):
            point = [(x - shift) * reciprocal % n for x in base]
            seen = bytearray(n)
            cycles = 0
            for start in range(n):
                if seen[start]:
                    continue
                cycles += 1
                site = start
                while not seen[site]:
                    seen[site] = 1
                    site = point[site]
            candidate = n - cycles, scale, shift
            if best is None or candidate < best:
                best = candidate
    return dict(transpositions=best[0], multiplier=best[1], shift=best[2])


def space_schedule(plaintext):
    return [[letter == SPACE for letter in body] for body in plaintext]


def entry_states(move, schedules, starts):
    """R_t maps each instantaneous position to its reset position."""
    n = len(move)
    advance = [(p + 1) % n for p in range(n)]
    space = [advance[p] for p in move]
    states = {}
    for body, wanted in starts.items():
        transform = list(range(n))
        for t in range(max(wanted) + 1):
            if t in wanted:
                states[body, t] = transform
            pull = space if schedules[body][t] else advance
            transform = [transform[source] for source in pull]
    return states


def charts_for(move, schedules, windows):
    starts = defaultdict(set)
    for i, s, j, t, _ in windows:
        starts[i].add(s)
        starts[j].add(t)
    states = entry_states(move, schedules, starts)
    return [[states[j, t][p] for p in inverse(states[i, s])]
            for i, s, j, t, _ in windows]


def observed_arrows(cipher, windows):
    arrows = []
    for i, s, j, t, width in windows:
        cells = zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True)
        unique = sorted(set(cells))
        assert len({a for a, _ in unique}) == len({b for _, b in unique}) == len(unique)
        arrows.append(unique)
    return arrows


def score(positions, charts, arrows):
    return sum(chart[positions[a]] == positions[b]
               for chart, edges in zip(charts, arrows, strict=True) for a, b in edges)


def position_cells(cipher):
    """Identify shared-prefix cells so their schedule decisions cannot disagree."""
    nodes = {}
    rows = []
    for glyphs in cipher:
        parent = -1
        row = []
        for glyph in glyphs:
            parent = nodes.setdefault((parent, glyph), len(nodes))
            row.append(parent)
        rows.append(row)
    return rows, len(nodes)


def check_windows(answer, cipher, windows):
    deck, move, plain, readers = (answer[k] for k in ("q", "separator_row", "plaintext", "sites"))
    schedules = space_schedule(plain)
    charts = charts_for(move, schedules, windows)
    arrows = observed_arrows(cipher, windows)
    positions = inverse(deck)
    cell_count = 0
    for (i, s, j, t, width), chart in zip(windows, charts, strict=True):
        assert plain[i][s:s + width] == plain[j][t:t + width]
        # Independent physical entry decks compose directly in glyph coordinates.
        states = []
        for m, start in ((i, s), (j, t)):
            state = deck.copy()
            for letter in plain[m][:start]:
                state = state[1:] + state[:1]
                if letter == SPACE:
                    state = [state[src] for src in move]
            states.append(state)
        left, right = states
        glyph_map = [right[p] for p in inverse(left)]
        assert [deck[chart[positions[g]]] for g in range(N)] == glyph_map
        assert all(glyph_map[a] == b for a, b in
                   zip(cipher[i][s:s + width], cipher[j][t:t + width], strict=True))
        assert left[readers[plain[i][s]]] == cipher[i][s]
        assert right[readers[plain[j][t]]] == cipher[j][t]
        cell_count += width
    assert score(positions, charts, arrows) == sum(map(len, arrows))
    return dict(planted_windows=len(windows), aligned_cells=cell_count,
                entry_map_values=len(windows) * N, distinct_arrows=sum(map(len, arrows)))


def replay_sites(cipher, deck, move, schedule):
    """Necessary and sufficient full replay check with these fixed space times.

    The normalized sites read by spaces must be one site, disjoint from sites
    read by letters. Extend the nonadjacent occupied set to a legal 27-site bank.
    """
    if not any(any(body) for body in schedule):
        return None  # The alternative-space-site branch is handled separately.
    n = len(deck)
    space_sites, letter_sites = set(), set()
    for glyphs, flags in zip(cipher, schedule, strict=True):
        state = inverse(deck)
        push = inverse(move)
        for g, is_space in zip(glyphs, flags, strict=True):
            site = state[g]
            (space_sites if is_space else letter_sites).add(site)
            if len(space_sites) > 1 or len(letter_sites) > SPACE:
                return False
            if is_space:
                state = [push[(p - 1) % n] for p in state]
            else:
                state = [(p - 1) % n for p in state]
    space_site, = space_sites
    allowed = {p for p in range(n) if (move[p] + 1) % n != space_site}
    mandatory = space_sites | letter_sites
    if space_site in letter_sites:
        return False
    return extendable(mandatory, allowed, n)


def extendable(mandatory, allowed, n):
    if not mandatory <= allowed or len(mandatory) > SPACE + 1:
        return False
    if any((p + 1) % n in mandatory for p in mandatory):
        return False
    free = allowed - mandatory
    free -= {(p + offset) % n for p in mandatory for offset in (-1, 1)}
    start = next(p for p in range(n) if p not in free)
    run = maximum = 0
    for delta in range(1, n + 1):
        if (start + delta) % n in free:
            run += 1
        else:
            maximum += (run + 1) // 2
            run = 0
    return len(mandatory) + maximum >= SPACE + 1


def any_replay_at_move(cipher, deck, move):
    """Every space site determines one schedule even with all letter names free."""
    n = len(deck)
    push = inverse(move)
    for space_site in range(n):
        allowed = {p for p in range(n) if (move[p] + 1) % n != space_site}
        if space_site not in allowed:
            continue
        occupied = {space_site}
        for glyphs in cipher:
            current = inverse(deck)
            for g in glyphs:
                p = current[g]
                if p not in allowed or len(occupied) > SPACE + 1:
                    break
                if p not in occupied and ((p - 1) % n in occupied or (p + 1) % n in occupied):
                    break
                occupied.add(p)
                is_space = p == space_site
                if is_space:
                    current = [push[(q - 1) % n] for q in current]
                else:
                    current = [(q - 1) % n for q in current]
            else:
                continue
            break
        else:
            if extendable(occupied, allowed, n):
                return True
    return False


def toy_checks():
    """Compare the affine calculation with literal transposition BFS on tiny decks."""
    from collections import deque
    from itertools import permutations
    from random import Random

    tests = trace_cells = 0
    random = Random(200707)
    for n in (3, 4, 5, 6):
        target = tuple(random.sample(range(n), n))
        distances = {target: 0}
        queue = deque([target])
        while queue:
            state = queue.popleft()
            for a, b in combinations(range(n), 2):
                candidate = list(state)
                candidate[a], candidate[b] = candidate[b], candidate[a]
                candidate = tuple(candidate)
                if candidate not in distances:
                    distances[candidate] = distances[state] + 1
                    queue.append(candidate)
        for deck in permutations(range(n)):
            for full in (False, True):
                brute = min(distances[tuple(deck[(i * m + shift) % n] for i in range(n))]
                            for m in range(1, n) if gcd(m, n) == 1 and (full or m == 1)
                            for shift in range(n))
                assert affine_distance(deck, target, full)["transpositions"] == brute
                tests += 1
        for _ in range(30):
            move = random.sample(range(n), n)
            schedule = [[bool(random.randrange(2)) for _ in range(16)] for _ in range(2)]
            glyph_order = random.sample(range(n), n)
            windows = [(0, 5, 1, 8, 5), (0, 3, 1, 0, 5), (0, 12, 1, 8, 4)]
            charts = charts_for(move, schedule, windows)
            for chart, (_, s, _, t, _) in zip(charts, windows, strict=True):
                decks = [glyph_order.copy(), glyph_order.copy()]
                for i, end in enumerate((s, t)):
                    for is_space in schedule[i][:end]:
                        decks[i] = decks[i][1:] + decks[i][:1]
                        if is_space:
                            decks[i] = [decks[i][src] for src in move]
                for left, right in zip(*decks, strict=True):
                    assert glyph_order[chart[inverse(glyph_order)[left]]] == right
                    trace_cells += 1
    return dict(affine_brute_force_comparisons=tests, toy_map_values=trace_cells)
