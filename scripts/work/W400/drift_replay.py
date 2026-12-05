"""Direct slope enumeration and letter-equation replay for W400 follow-up B."""

from collections import defaultdict
from itertools import combinations, product
from random import Random

from phases_replay import letter_equations
from replay import kernel


def direct_slopes(letters, clock, ranks, modulus):
    repeats = []
    prior = {}
    for i, letter in enumerate(letters):
        previous = prior.setdefault(letter, i)
        if previous != i:
            repeats.append((clock[i] - clock[previous], ranks[i] - ranks[previous]))
    target = kernel(letters)
    results = {}
    for slope in range(modulus):
        if any((difference - slope * gap) % modulus for gap, difference in repeats):
            continue
        adjusted = tuple((rank - ranks[0] - slope * (t - clock[0])) % modulus for t, rank in zip(clock, ranks))
        if kernel(adjusted) == target:
            results[slope] = tuple(zip(letters, adjusted))
    return results


def verify_plant(panels, titles, layouts, charts, slopes, phases, kind):
    for placement in layouts:
        for window in placement:
            panel = panels[window.panel]
            chart = charts[window.title if kind == 'split' else 0]
            inv = {rank: letter for letter, rank in enumerate(chart)}
            body = []
            for i in range(window.start, window.stop):
                row = panel.rows[i]
                base = (panel.values[i] - phases[window.panel][row] - i * slopes[window.panel][row]) % 83
                body.append(inv[base])
            assert tuple(body) == titles[window.title]


def candidates(panels, titles):
    locals_by_title = [dict() for _ in titles]
    for title_id, title in enumerate(titles):
        for panel_id, panel in enumerate(panels):
            for end in range(24 + len(title), len(panel.values) + 1):
                start = end - len(title)
                cuts = (start,) + tuple(i for i in range(start + 1, end) if panel.rows[i] != panel.rows[i - 1]) + (end,)
                profiles = []
                for a, b in zip(cuts, cuts[1:]):
                    local = direct_slopes(title[a - start:b - start], range(a, b), panel.values[a:b], 83)
                    groups = defaultdict(set)
                    for advance, pattern in local.items():
                        groups[pattern].add(advance)
                    if not groups:
                        break
                    profiles.append(tuple(groups.items()))
                if len(profiles) != len(cuts) - 1:
                    continue
                feasible = set()
                for variants in product(*profiles):
                    patterns, slopes = zip(*variants)
                    if letter_equations(patterns):
                        allowed = frozenset(a for a in range(83) if all(a in row for row in slopes))
                        feasible.add((patterns, allowed))
                if feasible:
                    locals_by_title[title_id][(panel_id, start, end)] = feasible
    return locals_by_title


def scopes_for(panels, locations):
    modes = []
    terminal = True
    for p, _, stop in locations:
        panel = panels[p]
        final_begin = len(panel.rows) - panel.rows.count(panel.rows[-1])
        before_prior = final_begin - panel.rows.count(panel.rows[-1] - 1)
        terminal &= stop > before_prior
        modes.append({len(panel.rows): 'end', final_begin: 'before_last_pair'}.get(stop, ''))
    if modes[0] and len(set(modes)) == 1:
        return ('anchors', 'terminal', 'suffix')
    if terminal:
        return ('terminal', 'suffix')
    return ('suffix',)


def connected_letters(rows):
    graph = defaultdict(list)
    for row in rows:
        origin, offset = row[-1]
        for letter, glyph in row:
            graph[origin].append((letter, glyph - offset))
            graph[letter].append((origin, offset - glyph))
    origins = {}
    for root in graph:
        if root in origins:
            continue
        frontier = [root]
        origins[root] = root, 0
        for symbol in frontier:
            base = origins[symbol][1]
            for other, delta in graph[symbol]:
                coordinate = root, (base + delta) % 83
                if other not in origins:
                    origins[other] = coordinate
                    frontier.append(other)
                else:
                    assert origins[other] == coordinate
    return origins


def reference_triples(verified):
    flattened = [tuple((loc, value, connected_letters(value[0]))
                       for loc, choices in options.items() for value in choices) for options in verified]
    if not all(flattened):
        return

    def edges(first, second):
        shared = sorted(set(first[0][2]) & set(second[0][2]))
        pairs = tuple(combinations(shared, 2))

        def projection(positions):
            return tuple((positions[y][1] - positions[x][1]) % 83 if positions[x][0] == positions[y][0]
                         else None for x, y in pairs)

        lookup = defaultdict(set)
        for index, (_, _, values) in enumerate(second):
            lookup[projection(values)].add(index)
        wildcard = {key: values for key, values in lookup.items() if None in key}
        precalculated = {}
        all_links = []
        for loc, _, values in first:
            key = projection(values)
            if key not in precalculated:
                compatible = lookup.get(key, set()).copy()
                for other, matches in (lookup if None in key else wildcard).items():
                    if not any(a != b for a, b in zip(key, other) if a is not None and b is not None):
                        compatible |= matches
                precalculated[key] = compatible
            all_links.append({index for index in precalculated[key] if second[index][0][0] != loc[0]})
        return all_links

    a, b, c = flattened
    uv, uw, vw = edges(a, b), edges(a, c), edges(b, c)
    for i, seconds in enumerate(uv):
        for j in seconds:
            for k in uw[i] & vw[j]:
                locations, values, _ = zip(a[i], b[j], c[k])
                yield locations, values


def audit_screen(panels, titles, result):
    verified = candidates(panels, titles)
    for independent, local in zip(verified, result['local']):
        received = {(window.panel, window.start, window.stop): set(profiles) for window, profiles in local.items()}
        assert received == independent
    matched = {law: {scope: set() for scope in scores} for law, scores in result['scores'].items()}
    for placements, profiles in reference_triples(verified):
        groups, slopes = zip(*profiles)
        scopes = scopes_for(panels, placements)
        if letter_equations([row for candidate in groups for row in candidate]):
            for scope in scopes:
                matched['private'][scope].add(placements)
            if set.intersection(*(set(values) for values in slopes)):
                for scope in scopes:
                    matched['common'][scope].add(placements)
    for law, scopes in matched.items():
        for scope, triples in scopes.items():
            expected = {tuple((w.panel, w.start, w.stop) for w in trio) for trio in result['matches'][law][scope]}
            assert triples == expected
            disjoint = {frozenset()}
            for triple in {frozenset(entry[0] for entry in row) for row in triples}:
                disjoint |= {old | triple for old in disjoint if old.isdisjoint(triple)}
            assert max(map(len, disjoint)) // 3 == result['scores'][law][scope]


def finite_slopes(make_block, allowed, seed):
    rng = Random(seed)
    for case in range(256):
        q = rng.choice((5, 7, 11))
        n = rng.randrange(1, q + 1)
        clock = tuple(sorted(rng.sample(range(q), n)))
        style = case % 4
        letters = tuple(rng.randrange(q) for _ in range(n)) if style else tuple(range(n))
        chart = rng.sample(range(q), q)
        a, b = rng.randrange(q), rng.randrange(q)
        if style in (0, 1):
            obs = tuple((chart[letter] + a * t + b) % q for letter, t in zip(letters, clock))
        else:
            obs = tuple(rng.randrange(q) for _ in range(n))
        got = allowed(make_block(letters, clock, q), obs, q)
        assert got == set(direct_slopes(letters, clock, obs, q))
    return 256


def verify_projected_joins(join, compatibility, seed):
    from collections import namedtuple

    Window = namedtuple('Window', 'panel title option')
    rng = Random(seed)
    texts = ((1, 2, 3, 5), (1, 2, 4, 5), (1, 3, 4, 5))
    for case in range(128):
        common = rng.sample(range(83), 6)
        local = [dict() for _ in texts]
        for title_id, text in enumerate(texts):
            for panel in rng.sample(range(6), 4):
                place = Window(panel, title_id, 0)
                entries = []
                for option in range(rng.randrange(1, 4)):
                    chart = common if (case + panel + option) % 3 == 0 else rng.sample(range(83), 6)
                    split = rng.randrange(1, len(text))
                    rows = (text[:split], text[split:])
                    if option % 2 == 0:
                        rows = ((text[0], *text[:split]), (text[0], *text[split:]))
                    offsets = [rng.randrange(83), rng.randrange(83)]
                    codes = tuple(tuple((letter, (chart[letter] + offset) % 83) for letter in group)
                                  for offset, group in zip(offsets, rows))
                    slopes = frozenset(rng.sample(range(4), rng.randrange(4)))
                    entries.append((codes, slopes))
                local[title_id][place] = tuple(entries)
        private, common_advance = set(), set()
        for locations in product(*local):
            if len({where.panel for where in locations}) != len(texts):
                continue
            for options in product(*(by_title[w] for by_title, w in zip(local, locations))):
                groups, slopes = zip(*options)
                if compatibility(sum(groups, ())) == 'compatible':
                    private.add(locations)
                    if frozenset.intersection(*slopes):
                        common_advance.add(locations)
        assert join(local, compatibility) == (private, common_advance)
    return 128
