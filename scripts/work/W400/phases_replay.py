"""Independent W400 letter-difference and finite-domain phase checks."""

from itertools import permutations, product
from random import Random

from replay import kernel


def disjoint_translates(components, modulus):
    groups = tuple(sorted(components, key=len, reverse=True))
    if len(groups) < 2:
        return True
    candidates = [tuple({frozenset((value + d) % modulus for value in group) for d in range(modulus)})
                  for group in groups[1:]]

    def recurse(index, seen):
        if index == len(candidates):
            return True
        for row in candidates[index]:
            if row.isdisjoint(seen) and recurse(index + 1, seen | row):
                return True
        return False

    return recurse(0, set(groups[0]))


def letter_equations(rows, modulus=83):
    """Eliminate phases with same-row differences between letter coordinates."""
    constraints = {}
    for row in rows:
        root, rank = row[0]
        for letter, glyph in row:
            constraints.setdefault(root, []).append((letter, (glyph - rank) % modulus))
            constraints.setdefault(letter, []).append((root, (rank - glyph) % modulus))
    seen = {}
    groups = []
    for seed in constraints:
        if seed in seen:
            continue
        seen[seed] = 0
        frontier = [seed]
        active = {seed}
        residues = {0}
        for src in frontier:
            for dst, offset in constraints[src]:
                proposal = (seen[src] + offset) % modulus
                if dst in seen:
                    if seen[dst] != proposal:
                        return False
                    continue
                if proposal in residues:
                    return False
                seen[dst] = proposal
                active.add(dst)
                residues.add(proposal)
                frontier.append(dst)
        assert len(active) == len(residues)
        groups.append(residues)
    return disjoint_translates(groups, modulus)


def window_groups(panel, title, start, slope=0):
    groups = []
    prior = None
    for pos, letter in enumerate(title, start):
        if panel.rows[pos] != prior:
            groups.append([])
            prior = panel.rows[pos]
        groups[-1].append((letter, (panel.values[pos] - slope * pos) % 83))
    return groups


def audit_screen(panels, titles, result):
    verified = [[] for _ in titles]
    for title_id, title in enumerate(titles):
        for panel_id, panel in enumerate(panels):
            for stop in range(24 + len(title), len(panel.values) + 1):
                start = stop - len(title)
                blocks = window_groups(panel, title, start)
                if any(kernel(tuple(letter for letter, _ in block)) != kernel(tuple(rank for _, rank in block))
                       for block in blocks):
                    continue
                if letter_equations(blocks):
                    final_begin = len(panel.rows) - panel.rows.count(panel.rows[-1])
                    prior_begin = final_begin - panel.rows.count(panel.rows[-1] - 1)
                    mode = {len(panel.rows): 'end', final_begin: 'before_last_pair'}.get(stop, '')
                    verified[title_id].append(((panel_id, start, stop), blocks, stop > prior_begin, mode))
    for title_id, options in enumerate(verified):
        expected = [entry[0] for entry in options]
        observed = [(window.panel, window.start, window.stop) for window, _ in result['local'][title_id]]
        assert expected == observed
    matches = {scope: set() for scope in result['compatible']}
    for triple in product(*verified):
        ids = tuple(row[0][0] for row in triple)
        if len(set(ids)) < len(titles):
            continue
        groups = [group for row in triple for group in row[1]]
        if not letter_equations(groups):
            continue
        coords = tuple(row[0] for row in triple)
        matches['suffix'].add(coords)
        if all(row[2] for row in triple):
            matches['terminal'].add(coords)
        if triple[0][3] and all(row[3] == triple[0][3] for row in triple):
            matches['anchors'].add(coords)
    for scope, rows in result['compatible'].items():
        observed = {tuple((window.panel, window.start, window.stop) for window in triple) for triple in rows}
        assert matches[scope] == observed
        packed = {frozenset()}
        for panels in {frozenset(coords[0] for coords in triple) for triple in observed}:
            packed.update({known | panels for known in packed if known.isdisjoint(panels)})
        assert max(map(len, packed)) // len(titles) == result['scores'][scope]


def planted_cells(panels, titles, layouts, charts, offsets, keys, slope):
    for placement in layouts:
        for window in placement:
            panel = panels[window.panel]
            alphabet = {rank: letter for letter, rank in enumerate(charts[keys[window.title]])}
            a = slope[window.title] if isinstance(slope, tuple) else slope
            readback = [alphabet[(panel.values[pos] - a * pos - offsets[window.panel][panel.rows[pos]]) % 83]
                        for pos in range(window.start, window.stop)]
            assert tuple(readback) == titles[window.title]


def finite_oracle(candidate, seed):
    rng = Random(seed)
    for case in range(128):
        modulus = 5 if case % 2 == 0 else 7
        letters = rng.randrange(2, modulus + 1)
        chart = rng.sample(range(modulus), letters)
        groups = []
        for _ in range(rng.randrange(1, 6)):
            offset = rng.randrange(modulus)
            group = []
            for _ in range(rng.randrange(1, 6)):
                letter = rng.randrange(letters)
                group.append((letter, (chart[letter] + offset) % modulus if case % 4 < 2 else rng.randrange(modulus)))
            groups.append(group)
        active = sorted({letter for group in groups for letter, _ in group})
        exact = False
        for mapping in permutations(range(modulus), len(active)):
            chart = dict(zip(active, mapping))
            if all(len({(glyph - chart[letter]) % modulus for letter, glyph in group}) == 1 for group in groups):
                exact = True
                break
        assert (candidate(groups, modulus) == 'compatible') == exact
        assert letter_equations(groups, modulus) == exact
    return 128
