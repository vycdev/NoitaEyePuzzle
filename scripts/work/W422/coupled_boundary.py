"""Search the same smaller orbit with coupled, rather than frozen, factors."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import gcd
import subprocess
from time import monotonic, process_time

from boundary import keys, replay, witness
from classify import (GENERATED, RESULTS, all_cpu, difference, load, normalize, store, value)
from repair_audit import archive_eye
from smaller import read_forms


def peel_product(factors, forms):
    incident = [defaultdict(set) for _ in factors]
    active = set(forms[0])
    for support, lane in zip(incident, forms):
        assert set(lane) == active
        for card, expr in lane.items():
            for variable in expr:
                support[variable].add(card)
    removed = []
    pending = active.copy()
    while pending:
        card = min(pending)
        pending.remove(card)
        variables = [next((v for v, c in exprs[card].items()
                           if support[v] == {card} and gcd(c, q) == 1), None)
                     for q, exprs, support in zip(factors, forms, incident)]
        if None in variables:
            continue
        active.remove(card)
        removed.append((card, variables))
        for exprs, support in zip(forms, incident):
            for v in exprs[card]:
                support[v].remove(card)
                if len(support[v]) == 1:
                    pending.update(support[v])
    return sorted(active), removed


def unit_normalize(expr, modulus):
    if not expr:
        return ()
    if gcd(expr[0][1], modulus) == 1:
        return normalize(expr, modulus)
    return min(tuple((v, c * unit % modulus) for v, c in expr)
               for unit in range(1, modulus) if gcd(unit, modulus) == 1)


def pair_clauses(factors, forms, active):
    panels = defaultdict(list)
    for card in active:
        panels[card[0]].append(card)
    rows = Counter()
    for cards in panels.values():
        for a, b in combinations(cards, 2):
            clauses = tuple(unit_normalize(tuple(sorted(difference(lane[a], lane[b], q).items())), q)
                            for q, lane in zip(factors, forms))
            if not any(clauses):
                return None
            rows[clauses] += 1
    return rows


def call_native(factors, preferred, rows, seconds, seed):
    lane_vars = [sorted({v for case in rows for v, _ in case[i]}) for i in range(len(factors))]
    indices = [{v: i for i, v in enumerate(variables)} for variables in lane_vars]
    payload = [f"{len(factors)} {len(rows)}"]
    for i, q in enumerate(factors):
        payload.append(f"{q} {len(lane_vars[i])}")
        payload.append(" ".join(str(preferred[i].get(v, 0)) for v in lane_vars[i]))
    for clauses, count in sorted(rows.items()):
        payload.append(str(count))
        for lane, expr in enumerate(clauses):
            payload.append(" ".join([str(len(expr)), *(f"{indices[lane][v]} {c}" for v, c in expr)]))
    completed = subprocess.run([str(GENERATED / "coupled"), str(seconds), str(seed)], text=True,
                               input="\n".join(payload) + "\n", capture_output=True, check=True)
    info, *lines = completed.stdout.splitlines()
    status, steps, restarts, pairs, cost, cpu = info.split()
    report = {"status": status, "steps": int(steps), "restarts": int(restarts),
              "best_pairs": int(pairs), "best_cost": int(cost), "native_cpu": float(cpu),
              "rows": len(rows), "variables": [len(x) for x in lane_vars]}
    if status != "FEASIBLE":
        return None, report
    assert len(lines) == len(factors)
    assigned = [by_lane.copy() for by_lane in preferred]
    for lane, variables, line in zip(assigned, lane_vars, lines):
        vals = list(map(int, line.split()))
        assert len(vals) == len(variables)
        lane.update(zip(variables, vals))
    assert all(any(value(dict(row), by_lane, q) for row, by_lane, q in zip(clauses, assigned, factors))
               for clauses in rows)
    return assigned, report


def construct(factors, forms, preferred, seconds, seed):
    active, deferred = peel_product(factors, forms)
    tree = pair_clauses(factors, forms, active)
    if tree is None:
        return None, {"status": "FORCED_PAIR", "native_cpu": 0}
    params, report = call_native(factors, preferred, tree, seconds, seed)
    report["private_glyphs"] = len(deferred)
    if params is None:
        return None, report
    occupied = defaultdict(set)
    coords = {}
    for card in active:
        g = tuple(value(lane[card], vector, q) for q, lane, vector in zip(factors, forms, params))
        assert g not in occupied[card[0]]
        occupied[card[0]].add(g)
        coords[card] = g
    all_sites = tuple(product(*(range(q) for q in factors)))
    for card, parameters in reversed(deferred):
        used = occupied[card[0]]
        site = next(g for g in all_sites if g not in used)
        for i, (q, lane, vector, v) in enumerate(zip(factors, forms, params, parameters)):
            expr = lane[card]
            coefficient = pow(expr[v], -1, q)
            before = value(expr, vector, q)
            vector[v] = (vector.get(v, 0) + (site[i] - before) * coefficient) % q
        used.add(site)
        coords[card] = site
    assert coords == {card: tuple(value(lane[card], vector, q)
                                  for q, lane, vector in zip(factors, forms, params))
                      for card in forms[0]}
    return coords, report


def brute_group(factors, forms):
    all_cards = forms[0]
    variables = [keys(lane, all_cards) for lane in forms]
    lists = [tuple(product(range(q), repeat=len(xs))) for q, xs in zip(factors, variables)]
    for digits in product(*lists):
        params = [dict(zip(xs, seq)) for xs, seq in zip(variables, digits)]
        positions = {(p, tuple(value(lane[p, glyph], x, q) for q, lane, x in zip(factors, forms, params)))
                     for p, glyph in all_cards}
        if len(positions) == len(all_cards):
            return True
    return False


def qualify():
    n = 0
    for factors in ((2, 3), (4, 3), (2, 2, 3)):
        for sample in range(4):
            a = {(0, 0): {}, (0, 1): {1: 2}, (0, 2): {1: 1}, (0, 3): {1: 1, 2: 1}}
            b = {(0, 0): {}, (0, 1): {2: 1}, (0, 2): {1: 1}, (0, 3): {2: 1}}
            if sample == 1:
                a[0, 1] = {}
                b[0, 1] = {}
            elif sample == 2:
                a[0, 3] = {2: 1}
                b[0, 3] = {2: 2}
            elif sample == 3:
                b[0, 3] = {2: 1, 3: 1}
            forms = [a if i < len(factors) - 1 else b for i in range(len(factors))]
            observed, details = construct(factors, forms, [{} for _ in factors], .1, 42268800 + n)
            assert (observed is not None) == brute_group(factors, forms), (factors, sample, details)
            if observed is None:
                assert details["status"] == "FORCED_PAIR"
            n += 1
    return n


def run():
    start, wall_start = all_cpu(), monotonic()
    controls = qualify()
    cutoff = start + 1120
    audit, _ = archive_eye()
    decisions = load(RESULTS / "classification.json")["decisions"]
    report = {"controls": controls, "attempts": []}
    for index, row in enumerate(decisions):
        if all_cpu() >= cutoff - 20:
            break
        mask = row["deletions"]
        kept = set(audit.columns) - set(mask)
        projected = {q: read_forms(audit, kept, q, process_time() + 10)[0] for q in (2, 4, 17)}
        cards = tuple(projected[17])
        decks = row["witness"]["reset_decks"]
        gauged = {}
        for p, (observed, deck) in enumerate(zip(audit.rows, decks)):
            positions = {glyph: t for t, glyph in enumerate(deck)}
            for g in set(observed):
                gauged[p, g] = (positions[g] - positions[observed[0]]) % 83
        for t, factors in enumerate(((4, 17), (2, 2, 17))):
            seconds = min(75, cutoff - all_cpu() - 3)
            if seconds <= 0:
                break
            before = all_cpu()
            start_lanes = [dict() for _ in factors]
            for v, card in enumerate(cards, 1):
                p = gauged[card]
                residues = (p % 4, p % 17) if t == 0 else (*divmod(p % 4, 2), p % 17)
                for lane, digit in zip(start_lanes, residues):
                    lane[v] = digit
            seed = 42268600 + 20 * index + t
            coordinates, attempt = construct(factors, [projected[q] for q in factors], start_lanes,
                                              seconds, seed)
            attempt.update(mask=mask, factors=factors, seed=seed, aggregate_cpu=all_cpu() - before)
            if coordinates is not None:
                attempt["witness"] = witness(audit, kept, coordinates, factors)
                attempt["replay"] = replay(audit, kept, attempt["witness"])
            report["attempts"].append(attempt)
            report.update(aggregate_cpu=all_cpu() - start, wall_seconds=monotonic() - wall_start)
            store(RESULTS / "coupled_boundary.json", report)
            print(mask[:2], factors, attempt["status"], attempt.get("best_pairs"), flush=True)


if __name__ == "__main__":
    run()
