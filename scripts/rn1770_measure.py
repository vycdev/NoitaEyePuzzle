"""Measure early reset-site restrictions for the 83-card puzzle model."""

from collections import defaultdict
from math import log2

from rr1769_measure import N

WINDOWS = (12, 18, 24, 36, 48)
ARMS = ('strict', 'one_miss')
SITES_ALL = frozenset(range(N))
LOG_FACTORIAL = [0.0]
for i in range(1, N + 1):
    LOG_FACTORIAL.append(LOG_FACTORIAL[-1] + log2(i))


def candidate_sites(hits, window, arm, grid):
    """Use only repeats after collapsing shared-opening emissions."""
    domains, votes, observations = [], [], []
    for glyph in range(N):
        times = [t for t, _ in hits.get(glyph, ()) if t < window]
        support = [0] * N
        for t in times:
            for site in grid[t % N]:
                support[site] += 1
        required = len(times) - (arm == 'one_miss')
        domain = (frozenset(site for site, count in enumerate(support) if count >= required)
                  if len(times) >= 2 else SITES_ALL)
        domains.append(domain)
        votes.append(support)
        observations.append(len(times))
    return domains, votes, observations


def prune(domains):
    """Return maximum matching size and all edges in any perfect matching."""
    n = len(domains)
    options = [sorted(domain) for domain in domains]
    owner = [-1] * n

    def augment(glyph, seen):
        for site in options[glyph]:
            if site in seen:
                continue
            seen.add(site)
            if owner[site] == -1 or augment(owner[site], seen):
                owner[site] = glyph
                return True
        return False

    size = sum(augment(g, set()) for g in sorted(range(n), key=lambda g: (len(options[g]), g)))
    if size != n:
        return size, None

    # Contract the matching. An edge can replace a matched edge precisely
    # when it lies on an alternating cycle, including matched self-loops.
    reach = [sum(1 << owner[site] for site in row) for row in options]
    for middle in range(n):
        bit = 1 << middle
        for g in range(n):
            if reach[g] & bit:
                reach[g] |= reach[middle]
    kept = [frozenset(site for site in row if reach[owner[site]] & (1 << g))
            for g, row in enumerate(options)]
    return size, kept


def bit_bounds(domains):
    """Bound log2(n! / number of legal one-to-one decks) for a feasible graph."""
    n = len(domains)
    groups = defaultdict(int)
    for sites in domains:
        groups[sites] += 1
    # Bregman–Minc bounds the number of decks above. Permuting the
    # assigned sites within equal-domain groups bounds it below.
    lower = LOG_FACTORIAL[n] - sum(
        count * LOG_FACTORIAL[len(sites)] / len(sites) for sites, count in groups.items())
    upper = LOG_FACTORIAL[n] - sum(LOG_FACTORIAL[count] for count in groups.values())
    assert lower <= upper + 1e-9
    return [max(0.0, lower), max(0.0, upper)]


def measure(hits, window, arm, grid, reset=None):
    raw, support, counts = candidate_sites(hits, window, arm, grid)
    size, kept = prune(raw)
    effective = raw if kept is None else kept
    restricted = [g for g, domain in enumerate(effective) if len(domain) < N]
    wrong = None
    if reset is not None:
        inverse = {g: site for site, g in enumerate(reset)}
        wrong = sum(inverse[g] not in effective[g] for g in restricted)
    row = dict(
        window=window, arm=arm, trie_emissions=sum(counts), repeated=sum(k >= 2 for k in counts),
        restricted=len(restricted), raw_restricted=sum(len(dom) < N for dom in raw),
        named=sum(len(dom) == 1 for dom in kept) if kept is not None else 0,
        raw_named=sum(len(dom) == 1 for dom in raw), empty=sum(not dom for dom in raw),
        matching_feasible=kept is not None, deficit=N - size,
        matching_edges_removed=sum(map(len, raw)) - sum(map(len, kept)) if kept is not None else None,
        bits=bit_bounds(kept) if kept is not None else None,
        wrong=wrong,
        error=wrong / len(restricted) if wrong is not None and restricted else None,
    )
    return row, raw, kept, support, counts
