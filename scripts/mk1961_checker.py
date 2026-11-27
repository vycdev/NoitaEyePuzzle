"""Count distinct Noita glyphs read one body clock apart across bodies."""

from collections import Counter, defaultdict
from itertools import combinations

LIMIT = 16
VARIANT = 'frame-stripped-body-clock-zero'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def witnesses(bodies):
    by_clock = [defaultdict(list) for _ in range(max(map(len, bodies)))]
    for body, glyphs in enumerate(bodies):
        for clock, glyph in enumerate(glyphs):
            by_clock[clock][glyph].append(body)
    return sorted((glyph, left, t, right, t + 1)
                  for t, (early, late) in enumerate(zip(by_clock, by_clock[1:]))
                  for glyph in early.keys() & late.keys()
                  for left in early[glyph] for right in late[glyph] if left != right)


def reference(bodies):
    matches = []
    for left, right in combinations(range(len(bodies)), 2):
        for i, j in ((left, right), (right, left)):
            for t, (x, y) in enumerate(zip(bodies[i], bodies[j][1:])):
                if x == y:
                    matches.append((x, i, t, j, t + 1))
    return sorted(matches)


def partition(matches, windows, forks):
    window_cells = {(body, t) for i, s, j, u, w in windows
                    for body, start in ((i, s), (j, u)) for t in range(start, start + w)}
    fork_by_pair = {(i, j): d for i, j, d in forks}
    result = []
    for glyph, i, t, j, u in matches:
        window_endpoints = int((i, t) in window_cells) + int((j, u) in window_cells)
        at_fork = fork_by_pair[tuple(sorted((i, j)))] in (t, u)
        group = ('both_in_windows' if window_endpoints == 2 else
                 'one_in_window' if window_endpoints == 1 else 'at_fork' if at_fork else 'elsewhere')
        result.append(dict(glyph=glyph, early=[NAMES[i], t], late=[NAMES[j], u],
                           window_endpoints=window_endpoints, at_pair_fork=at_fork, group=group))
    counts = Counter(row['group'] for row in result)
    return result, {group: counts[group] for group in ('both_in_windows', 'one_in_window', 'at_fork', 'elsewhere')}
