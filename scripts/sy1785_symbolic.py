"""Shared symbolic L1249 move sites and a crib-only selector for practice decks."""

from collections import Counter
from math import sqrt
from unittest.mock import patch

from dc1483_lean import CompactPool, Endpoint
from ds1484_packets import legal_row
from sc1409_replay_sat import FALSE, TRUE, Permutation
import sc1409_sat


def strictly_ordered(formula, left, right, active):
    """When active, the left endpoint precedes the right endpoint."""
    prefix = FALSE
    for a, b in zip(left.guards.values(), right.guards.values(), strict=True):
        formula.add(-active, -b, prefix)
        new_prefix = formula.fresh()
        formula.add(-a, new_prefix)
        formula.add(-prefix, new_prefix)
        formula.add(-new_prefix, a, prefix)
        prefix = new_prefix


def symbolic_factor(pool, move):
    """Identity or two canonical transpositions, sharing at most one endpoint."""
    formula, n = pool.formula, pool.n
    active = formula.fresh()
    endpoints = []
    for _ in range(4):
        guards = {slot: formula.fresh() for slot in range(n)}
        formula.exactly_one(list(guards.values()))
        formula.add(active, guards[0])
        endpoints.append(Endpoint(guards, formula.bits(guards, pool.label_width)))
    for left, right in ((0, 1), (2, 3), (1, 3)):
        strictly_ordered(formula, endpoints[left], endpoints[right], active)

    for site, arcs in enumerate(move.inverse):
        diagonal = arcs.get((site + 1) % n, FALSE)
        here = [endpoint.guards[site] for endpoint in endpoints]
        for guard in here:
            formula.add(-active, -guard, -diagonal)
        formula.add(-active, diagonal, *here)
        formula.add(active, diagonal)

    rotation = [pool.constant_endpoint((site + 1) % n).bits for site in range(n)]
    pool.transfer(rotation, [move.bits(True, site) for site in range(n)], endpoints)
    formula.phases.append(-active)
    return endpoints


def move_arcs(formula, n, masks, letter, readers):
    """Bridge the endpoints to the inherited reader's arc and position clauses."""
    forbidden = set(readers)
    domains = [0] * n
    for new, mask in enumerate(masks):
        for old in range(n):
            if (mask >> old) & 1 and (old != readers[letter] or new not in forbidden):
                if letter != 0 or old == (new + 1) % n:
                    domains[old] |= 1 << new
    return Permutation(formula, domains)


class SymbolicPool(CompactPool):
    def __init__(self, formula, case, root, free):
        self.free = frozenset(free)
        assert len(self.free) <= 3 and not (self.free & case.moves.keys()) and 0 not in self.free
        with patch.object(sc1409_sat, "key_variables", self.keys):
            super().__init__(formula, case, root, 0)

    def keys(self, formula, case, domains):
        n = case.n
        names = Permutation(formula, domains[case.a * n:(case.a + 1) * n])
        moves = []
        with formula.section("symbolic_sites"):
            for x in range(case.a):
                move = move_arcs(formula, n, domains[x*n:(x+1)*n], x, case.readers)
                if x in self.free:
                    self.factors[move] = symbolic_factor(self, move)
                moves.append(move)
        return names, moves

    def emit(self, edge):
        choices = super().emit(edge)
        if not choices:
            raise EmptyEmission
        return choices


class EmptyEmission(Exception):
    """A deck has no admissible reader for a required glyph."""


def constrain_menus(case, root, menus, free, incumbents):
    """Intersect arc masks with the union of retained legal menu rows."""
    masks = root["root_domains"].copy()
    admitted = {}
    for x, rows in enumerate(menus):
        if x in free:
            continue
        n = case.n
        if x in case.moves:
            rows = [case.moves[x]]
        elif incumbents:
            rows = rows[:1]
        old_masks = masks[x*n:(x+1)*n]
        rows = [row for row in rows if legal_row(row, x, case.readers, n)
                and all(mask & (1 << ((old + 1) % n))
                        for old, mask in zip(row, old_masks, strict=True))]
        if not rows:
            return None, {}
        united = [0] * n
        for row in rows:
            for i, old in enumerate(row):
                united[i] |= 1 << ((old + 1) % n)
        masks[x*n:(x+1)*n] = united
        admitted[x] = rows
    return root | {"root_domains": masks}, admitted


def add_menus(pool, admitted):
    formula = pool.formula
    with formula.section("hard_menus"):
        for x, rows in admitted.items():
            if len(rows) == 1:
                continue
            selectors = []
            move = pool.moves[x]
            for row in rows:
                selected = formula.fresh()
                selectors.append(selected)
                for site, old in enumerate(row):
                    formula.add(-selected, move.inverse[site][(old + 1) % pool.n])
            formula.exactly_one(selectors)
            formula.phases.append(selectors[0])


def replay_end(cipher, crib, pulls, sites, deck, start=0, stop=None):
    """Trace the current proposal up to its first failed emission."""
    read_at = {site: x for x, site in enumerate(sites)}
    history = []
    for i in range(start, len(cipher) if stop is None else stop):
        letter = read_at.get(deck.index(cipher[i]))
        if letter is None or crib[i] is not None and crib[i] != letter:
            break
        history.append((letter, deck))
        deck = [deck[old] for old in pulls[letter]]
    return history


def rank_rows(packet, proposal, soft):
    """Rank by observed transition count and the first failed glyph's path."""
    from numpy import load, log, maximum

    n, sites = packet["n"], packet["sites"]
    fixed = set(dict(packet["moves"]))
    pulls = [[(old + 1) % n for old in row] for row in proposal["T"]]
    exposed = Counter()
    seen_prefixes = set()
    blame, hidden = Counter(), Counter()
    failures = []
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        for i, (left, right) in enumerate(zip(crib, crib[1:])):
            if right is not None and left is not None:
                prefix = tuple(cipher[:i+2])
                if prefix not in seen_prefixes:
                    seen_prefixes.add(prefix)
                    exposed[left] += 1
        trace = replay_end(cipher, crib, pulls, sites, proposal["q"])
        failed = len(trace)
        failures.append(failed if failed < len(cipher) else None)
        hidden.update(x for i, (x, _) in enumerate(trace) if crib[i] is None)
        if failed == len(cipher) or not failed:
            continue
        glyph = cipher[failed]
        last_seen = next((i for i in range(failed - 1, -1, -1) if cipher[i] == glyph), 0)
        target = [sites[crib[failed]]] if crib[failed] is not None else sites
        best = Counter()
        for i in range(failed - 1, max(-1, last_seen - 1, failed - 25), -1):
            x, before = trace[i]
            if x not in fixed:
                after = [before[old] for old in pulls[x]]
                origin = after.index(glyph)
                for at in target:
                    if at == origin:
                        continue
                    amended = after.copy()
                    amended[origin], amended[at] = amended[at], amended[origin]
                    limit = min(len(cipher), failed + 12)
                    suffix = replay_end(cipher, crib, pulls, sites, amended, i + 1, limit)
                    preserved = all(action == trace[t][0]
                                    for t, (action, _) in enumerate(suffix[:failed-i-1], i+1))
                    extension = len(suffix) - (failed - i - 1)
                    if preserved and extension > 0:
                        penalty = .25 if crib[i] is not None else 1.
                        best[x] = max(best[x], extension * penalty / sqrt(failed - i))
            target = [pulls[x][site] for site in target]
        blame.update(best)

    margins = {}
    with load(soft, allow_pickle=False) as data:
        scores = log(maximum(data["moves"], 1e-250))
        for x, rows in enumerate(proposal["rankings"]):
            if len(rows) >= 2:
                a, b = rows[:2]
                margins[x] = float(sum(scores[x, i, u] - scores[x, i, v]
                                       for i, (u, v) in enumerate(zip(a, b, strict=True)) if u != v))
    candidates = [x for x in range(1, len(sites)) if x not in fixed]
    scores = {x: blame[x] / sqrt(1 + exposed[x]) for x in candidates}
    order = sorted(candidates, key=lambda x: (exposed[x] > 0, -round(scores[x], 12),
                                               -hidden[x], exposed[x], margins.get(x, 0.), x))
    return dict(order=order, first_failures=failures,
                rows={x: dict(constrained_occurrences=exposed[x], hidden_proposal_occurrences=hidden[x],
                              blame=round(scores[x], 12), menu_margin=margins.get(x)) for x in order})
