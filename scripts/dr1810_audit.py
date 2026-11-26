"""Independent small-deck and planted audits for the drift bank screen."""

from collections import Counter
from itertools import combinations, product
from random import Random
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from dr1810_data import N, catalog, physical, physical_emit, physical_replay, seed
from dr1810_drift import (
    TOY_DECISION, actions, arcs_for, drift_table, increments, invert, load_solver,
    mask_of, node_map, rotate, set_bits, signed, solve_limited, tables,
)
from dr1810_sat import bank_clauses
from nj1775_model import bank, separated


def independent_push(rule, n):
    shape = catalog()[0][rule]
    identity = list(range(n))
    return [invert(physical(identity, r, rule, shape)) for r in range(n)]


def exhaustive_drift(rule, n):
    physical_maps = independent_push(rule, n)
    assert actions(rule, n) == physical_maps
    checks = 0
    records = {}
    for unread in (False, True):
        predicted = drift_table(rule, n, n + 1, unread)
        # Enumerate all choices at every depth. Histories with the same
        # current site are identical for every future tracked-card move.
        for start in range(n):
            paths = {start}
            for g in range(n + 1):
                observed = mask_of((p - start + g) % n for p in paths)
                assert observed == predicted[g], (rule, n, g, unread)
                checks += 1
                paths = {action[p] for p in paths for r, action in enumerate(physical_maps)
                         if p != r or not unread}
        fixed = next((i for i in range(n + 1) if predicted[i] == predicted[i + 1]), None)
        assert fixed is not None
        records["unread" if unread else "all"] = dict(saturates_at_clock=fixed,
                                                       sites=predicted[fixed].bit_count())
    return checks, records


def exhaustive_pair_tables(rule, n, span):
    """Enumerate literal interior reader strings for same/fork path tables."""
    physical_maps = independent_push(rule, n)
    table = tables(rule, n, span)
    comparisons = 0
    for d in set_bits(table.legal):
        readers = [r for r in range(n) if r not in {1, n - 1, (d + 1) % n, (d - 1) % n}]

        def follow(card, readers):
            for r in readers:
                if r == card:
                    return None
                card = physical_maps[r][card]
            return card

        for g in range(1, span):
            reached = {follow(physical_maps[0][0], s) for s in product(readers, repeat=g - 1)}
            reached.discard(None)
            assert bool(table.same[g] & 1 << d) == (d in reached)
            assert bool(table.different[g] & 1 << d) == any(p != d for p in reached)
            comparisons += 2
        left = []
        equal = []
        unequal = []
        for g in range(span):
            possible = [set() for _ in range(n)]
            for seq in product(readers, repeat=g):
                for p in range(n):
                    end = follow(p, seq)
                    if end is not None:
                        possible[p].add(end)
            left.append({p for p, end in enumerate(possible) if 0 in end})
            equal.append({p for p, end in enumerate(possible) if d in end})
            unequal.append({p for p, end in enumerate(possible) if end - {d}})
        for g, h in product(range(span), repeat=2):
            assert bool(table.fork_same[g * span + h] & 1 << d) == bool(left[g] & equal[h])
            assert bool(table.fork_different[g * span + h] & 1 << d) == bool(left[g] & unequal[h])
            comparisons += 2
    return comparisons


def full_plant(cipher, seq, reset, rule, table):
    physical_replay(cipher, seq, [reset] * len(cipher), rule)
    counts = Counter()
    n = len(reset)
    advances = independent_push(rule, n)
    delta = {kind: set(increments(rule, n, kind == "unread")) for kind in ("all", "unread")}
    intervals = {kind: drift_table(rule, n, table.span, kind == "unread") for kind in delta}
    for body, sites in zip(cipher, seq, strict=True):
        where = invert(reset)
        original = where[:]
        last_read = [-1] * n
        last_position = [0] * n
        for t, (glyph, r) in enumerate(zip(body, sites, strict=True)):
            assert where[glyph] == r
            assert intervals["all"][t] & 1 << ((r - original[glyph] + t) % n)
            prior = last_read[glyph]
            if prior >= 0:
                g = t - prior
                first_step = advances[last_position[glyph]][last_position[glyph]]
                assert intervals["unread"][g - 1] & 1 << ((r - first_step + g - 1) % n)
                counts["same_glyph_drift"] += 1
            last_read[glyph], last_position[glyph] = t, r
            for card, p in enumerate(where):
                q = advances[r][p]
                shift = signed(q - p + 1, n)
                assert shift in delta["all"]
                if card != glyph:
                    assert shift in delta["unread"]
                where[card] = q
            counts["card_steps"] += n

    for tier in ("A", "B"):
        arcs, _ = arcs_for(cipher, tier, table)
        paths, _ = node_map(cipher, tier)
        site_by_node = {}
        for path, sites in zip(paths, seq, strict=True):
            for node, r in zip(path, sites, strict=True):
                assert site_by_node.setdefault(node, r) == r
        for arc in arcs:
            d = (site_by_node[arc.last] - site_by_node[arc.first]) % n
            assert arc.allowed & 1 << d, (rule, tier, arc, d)
            counts[f"tier_{tier}_pair_constraints"] += 1
    return counts


def projected_oracle(arcs, n, k):
    """Enumerate fixed banks and reader coordinates, independently of CNF."""
    nodes = sorted({v for a in arcs for v in (a.first, a.last)})
    attached = {v: [] for v in nodes}
    for arc in arcs:
        attached[arc.first].append(arc)
        if arc.last != arc.first:
            attached[arc.last].append(arc)

    def place(sites, values):
        if len(values) == len(nodes):
            return True
        p = max((v for v in nodes if v not in values),
                key=lambda v: sum(a.first in values or a.last in values for a in attached[v]))
        for r in sites:
            values[p] = r
            if all(a.first not in values or a.last not in values or
                   (1 << ((values[a.last] - values[a.first]) % n)) & a.allowed
                   for a in attached[p]) and place(sites, values):
                return True
            del values[p]
        return False

    return any(separated(sites, n) and place(sites, {}) for sites in combinations(range(n), k))


def exact_tiny_sat(cipher, rule, tier, n, k, adjacent=False, deadline=None):
    """Physical state completion for tiny decks. Used as an exact oracle rung."""
    stop = process_time() + TOY_DECISION if deadline is None else deadline
    bank_bits, top, clauses = bank_clauses(n, k, adjacent)
    paths, places = node_map(cipher, tier)
    physical_maps = independent_push(rule, n)

    def variables(size):
        nonlocal top
        row = list(range(top + 1, top + 1 + size))
        top += size
        return row

    def deck():
        data = [variables(n) for _ in range(n)]
        nonlocal top
        for row in [*data, *zip(*data, strict=True)]:
            exactly = CardEnc.equals(list(row), bound=1, top_id=top, encoding=EncType.pairwise)
            clauses.extend(exactly.clauses)
            top = max(top, exactly.nv)
        return data

    resets = [deck() for _ in range(1 if tier == "B" else len(cipher))]
    states = [deck() for _ in places]
    for i, t in places:
        node = paths[i][t]
        before = states[paths[i][t - 1]] if t else resets[0 if tier == "B" else i]
        after = states[node]
        reads = variables(n)
        clauses.extend(CardEnc.equals(reads, bound=1, encoding=EncType.pairwise).clauses)
        for r, action in enumerate(physical_maps):
            clauses.extend(([-reads[r], bank_bits[r]], [-reads[r], before[r][cipher[i][t]]]))
            for p, q in enumerate(action):
                clauses.extend([-reads[r], -before[p][glyph], after[q][glyph]]
                               for glyph in range(n))
    with Cadical195() as solver:
        load_solver(solver, clauses, stop)
        return solve_limited(solver, stop)


def tiny_packets(rule, n, k):
    rng = Random(seed("tiny", rule, n))
    legal = bank("no-adjacent", seed("tiny-bank", rule, n), n, k)
    sites = [[rng.choice(legal) for _ in range(5)] for _ in range(3)]
    sites[1][:2] = sites[0][:2]
    reset = rng.sample(range(n), n)
    mixed = [reset, rng.sample(range(n), n), rng.sample(range(n), n)]
    return [
        physical_emit(sites, [reset] * 3, rule),
        physical_emit(sites, mixed, rule),
        [[0, 0, 0], [0, 1, 0], [0, 1, 2]],
        [[rng.randrange(n) for _ in range(4)] for _ in range(3)],
    ]


def auxiliary_core_audit():
    """Enumerate smaller position subsets for widened-bank toy cores."""
    from collections import defaultdict

    from dr1810_advance_core import certificate
    from dr1810_sat import advance_check

    n, k = 7, 2

    def legal(data):
        groups = defaultdict(set)
        for _, t, glyph in data:
            groups[glyph].add(t % n)

        def match(menus, used):
            return not menus or any(match(menus[1:], used | {p}) for p in menus[0] if p not in used)

        for picked in combinations(range(n), k):
            sites = set(picked)
            menus = [{p for p in range(n) if all((p - t) % n in sites for t in phases)}
                     for phases in groups.values()]
            if match(sorted(menus, key=len), set()):
                return True
        return False

    rng = Random(1810)
    counts = Counter()
    for _ in range(32):
        cipher = [[rng.randrange(4) for _ in range(4)] for _ in range(2)]
        packet = [(i, t, g) for i, b in enumerate(cipher) for t, g in enumerate(b)]
        actual = legal(packet)
        verdict, _, _ = advance_check(cipher, "B", 1, n=n, k=k)
        assert verdict == ("F" if actual else "I")
        counts["controls"] += 1
        if actual:
            continue
        minimum = next(m for m in range(1, len(packet) + 1)
                       if any(not legal(p) for p in combinations(packet, m)))
        result = certificate(cipher, "B", n, k, 2)
        selected = [(int(msg) - 1, t - 1, cipher[int(msg) - 1][t - 1])
                    for msg, t in result["positions"]]
        assert not legal(selected)
        assert result["certified_global_lower_bound"] <= minimum
        assert len(selected) == minimum and result["global_minimum_proven"], (cipher, minimum, result)
        counts[f"minimum_{minimum}"] += 1
    return counts
