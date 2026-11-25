"""Propose non-adjacent reader layouts using only the Stage 1 residual."""

from itertools import combinations
from random import Random

from jl1778_data import used_counts
from jl1778_signal import N, Residual, legal_replacements
from nj1775_model import separated

BEAM_WIDTH = 384
ORDERS = 6
CANDIDATES = 3
REFINE = 24
SEED = 1778031


def reset_contradiction(packet):
    by_letter, by_glyph = {}, {}
    for message, (text, cipher) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        history = ()
        for clock, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
            for table, key, result, rule in ((by_letter, letter, glyph, "same reader, different glyphs"),
                                             (by_glyph, glyph, letter, "same glyph, different readers")):
                value, before = table.setdefault((history, key), (result, [message, clock]))
                if value != result:
                    return dict(rule=rule, positions=[before, [message, clock]], shared_clocks=clock)
            history += (letter,)
    return None


def beam(order, hard, soft):
    import numpy as np

    banks, costs = np.zeros((1, 1), dtype=np.int16), np.zeros(1)
    sites = np.arange(N, dtype=np.int16)
    for depth, current in enumerate(order[1:], 1):
        next_cost = np.broadcast_to(costs[:, None], (len(banks), N)).copy()
        fails = np.zeros(next_cost.shape, dtype=bool)
        for j, previous in enumerate(order[:depth]):
            distances = (sites - banks[:, [j]]) % N
            fails |= (distances <= 1) | (distances == N - 1) | (hard[previous, current, distances] != 0)
            next_cost += soft[previous, current, distances]
        next_cost[fails] = np.inf
        chosen = np.argsort(next_cost, axis=None, kind="stable")[:BEAM_WIDTH]
        chosen = chosen[np.isfinite(next_cost.ravel()[chosen])]
        if not len(chosen):
            return []
        parents, new = np.divmod(chosen, N)
        banks = np.column_stack((banks[parents], new.astype(np.int16)))
        costs = next_cost.ravel()[chosen]
    return [dict(zip(order, map(int, row), strict=True)) for row in banks]


def complete(sites, size):
    occupied = set(sites.values())
    bank = []
    for letter in range(size):
        if letter in sites:
            bank.append(sites[letter])
            continue
        forbidden = {(site + d) % N for site in occupied for d in (-1, 0, 1)}
        added = next(site for site in range(N) if site not in forbidden)
        occupied.add(added)
        bank.append(added)
    assert separated(bank, N)
    return bank


def fit(packet):
    import numpy as np

    witness = reset_contradiction(packet)
    if witness:
        return dict(status="PROVED_KEYLESS", witness=witness, candidates=[])
    residual = Residual(packet)
    used = used_counts(packet)
    anchor = min(used, key=lambda x: (-used[x], x))
    n_letters = packet["a"]
    hard = np.zeros((n_letters, n_letters, N), dtype=np.int32)
    soft = np.zeros((n_letters, n_letters, N))
    for a, b in combinations(sorted(used), 2):
        hard[a, b], soft[a, b] = np.asarray(residual.pairs[a, b]).T
        hard[b, a] = hard[a, b, -np.arange(N)]
        soft[b, a] = soft[a, b, -np.arange(N)]
    information = np.ptp(soft, axis=2) + 20 * np.ptp(hard, axis=2)
    rng = Random(SEED)
    all_banks = set()
    order_receipts = []
    for i in range(ORDERS):
        order = [anchor]
        remaining = set(used) - {anchor}
        preference = {x: (1 if i == 0 else rng.uniform(.6, 1.4)) for x in used}
        while remaining:
            letter = min(remaining, key=lambda x: (-preference[x] * sum(information[y, x] for y in order), x))
            order.append(letter)
            remaining.remove(letter)
        proposals = beam(order, hard, soft)
        order_receipts.append(dict(order=order, complete=len(proposals)))
        all_banks.update(tuple(complete(p, n_letters)) for p in proposals)

    def grade(sites):
        return (*residual.score(sites), sites)

    ranked = sorted(map(grade, all_banks))
    for _, _, sites in ranked[:REFINE]:
        layout = list(sites)
        for _ in range(3):
            improved = False
            for letter in sorted(set(used) - {anchor}):
                placed = {x: layout[x] for x in used if x != letter}
                allowed = legal_replacements([layout[x] for x in used], list(used).index(letter))
                old = layout[letter]
                best = (*residual.score(layout, letter), old)
                for site in allowed:
                    layout[letter] = site
                    candidate = (*residual.score(layout, letter), site)
                    if candidate < best:
                        best = candidate
                layout[letter] = best[2]
                improved |= layout[letter] != old
                layout = complete(placed | {letter: layout[letter]}, n_letters)
            if not improved:
                break
        all_banks.add(tuple(layout))

    ranked = sorted(map(grade, all_banks))
    candidates = [dict(rank=i + 1, sites=list(sites), hard=hard_cost, soft=soft_cost)
                  for i, (hard_cost, soft_cost, sites) in enumerate(ranked[:CANDIDATES]) if not hard_cost]
    return dict(status="READY" if candidates else "NO_LAYOUT_IN_BEAM", anchor=anchor, terms=residual.terms,
                orders=order_receipts, total_distinct=len(ranked), candidates=candidates)
