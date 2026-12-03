"""Near-complete Parker single-error certificates and tightness witnesses."""

from collections import Counter, deque
from itertools import permutations
import json
from time import perf_counter

from repair import replays, replace_letter
from screen import P, RECEIPTS, plants


SEED = 20261203377
CASES = 8


def blocker_index(theta, p):
    result = {(y - d) % p: d for d, y in enumerate(theta)}
    assert len(result) == p
    return result


def switch_conditions(theta, inverse_z, old_d, h, p):
    new_d = (old_d + h) % p
    blocker = inverse_z[(theta[old_d] - new_d) % p]
    assert len({old_d, new_d, blocker}) == 3
    switch = (theta[blocker] - old_d - theta[new_d] + new_d) % p == 0
    return new_d, blocker, switch


def residual_orders(theta, old_d, new_d, blocker, p):
    unfilled_z = {(theta[d] - d) % p for d in (old_d, new_d)}
    orders = []
    for y0, y2 in permutations((theta[new_d], theta[blocker])):
        if {(y0 - old_d) % p, (y2 - blocker) % p} == unfilled_z:
            orders.append((y0, y2))
    return orders


def local_pass_partial(theta, old_d, new_d, blocker):
    constraints = {d: y for d, y in enumerate(theta) if d not in (old_d, new_d, blocker)}
    constraints[new_d] = theta[old_d]
    return constraints


def tiny_audit():
    results = []
    for p in (3, 5, 7):
        legal = [perm for perm in permutations(range(p))
                 if len({(y - d) % p for d, y in enumerate(perm)}) == p]
        counts = Counter()
        for theta in legal:
            inverse_z = blocker_index(theta, p)
            for d in range(p):
                for h in range(1, p):
                    new, blocker, decision = switch_conditions(theta, inverse_z, d, h, p)
                    orders = residual_orders(theta, d, new, blocker, p)
                    partial = local_pass_partial(theta, d, new, blocker)
                    assert len(set(partial.values())) == len({(y - x) % p for x, y in partial.items()}) == p - 2
                    brute = [perm for perm in legal if all(perm[x] == y for x, y in partial.items())]
                    assert len(brute) <= 1 and len(brute) == len(orders) == decision
                    counts["trials"] += 1
                    counts["legal_switches"] += decision
        results.append({"field": p, "legal_full": len(legal), **counts})
    return results


def suite(theta, p=P):
    inverse_z = blocker_index(theta, p)
    total = Counter()
    first = None
    for d in range(p):
        for h in range(1, p):
            new, blocker, decision = switch_conditions(theta, inverse_z, d, h, p)
            orders = residual_orders(theta, d, new, blocker, p)
            assert len(orders) == decision
            total["trials"] += 1
            total["legal_switches"] += decision
            if decision:
                total["nonfixing_possible"] += theta[d] != 0 and 0 in (theta[new], theta[blocker])
                if first is None:
                    first = (d, h, new, blocker)
    return total, first


def step(theta, state, letter):
    return (state + theta[(letter - state) % P]) % P


def shortest_path(theta, letters, start, target):
    queue = deque([start])
    predecessors = {start: None}
    while queue and target not in predecessors:
        state = queue.popleft()
        for letter in letters:
            next_state = step(theta, state, letter)
            if next_state != state and next_state not in predecessors:
                predecessors[next_state] = (state, letter, next_state)
                queue.append(next_state)
    if target not in predecessors:
        return None
    path = []
    state = target
    while predecessors[state] is not None:
        row = predecessors[state]
        path.append(row)
        state = row[0]
    return path[::-1]


def route_disclosures(theta, letters, differences):
    trace = []
    locations = []
    state = -differences[0] % P
    for d in differences:
        target_state = -d % P
        path = shortest_path(theta, letters, state, target_state)
        if path is None:
            return {"status": "unreachable", "difference": d}
        trace.extend(path)
        state = step(theta, target_state, 0)
        locations.append(len(trace))
        trace.append((target_state, 0, state))

    assert all(s != t and b in letters for s, b, t in trace)
    assert all(left[2] == right[0] for left, right in zip(trace, trace[1:]))
    assert replays(trace, theta)
    return {"status": "SAT", "trace": trace, "disclosed_indices": locations}


def routed_witness(theta, switch):
    old, h, new, blocker = switch
    shifted = tuple((y - theta[new]) % P for y in theta)
    assert shifted[new] == 0 and shifted[old] != 0
    orders = residual_orders(shifted, old, new, blocker, P)
    assert len(orders) == 1
    alternative = list(shifted)
    alternative[new] = shifted[old]
    alternative[old], alternative[blocker] = orders[0]
    letters = sorted([0, h] + [b for b in range(1, P) if b != h][:4])
    differences = [old] + [d for d in range(P) if d not in (old, new, blocker)]
    routed = route_disclosures(shifted, letters, differences)
    if routed["status"] != "SAT":
        return routed
    assert len(routed["disclosed_indices"]) == P - 2
    assert {i for i in range(P) if shifted[i] != alternative[i]} == {old, new, blocker}
    supplied = [routed["trace"][i] for i in routed["disclosed_indices"]]
    changed = replace_letter(supplied, 0, h)
    assert not replays(changed, shifted) and replays(changed, alternative)
    return {**routed, "letters": letters, "switch": switch, "true_theta": shifted,
            "alternative_theta": alternative, "altered_row": changed[0]}


def run():
    started = perf_counter()
    tiny = tiny_audit()
    affine_total = Counter()
    for a in range(2, P):
        affine, _ = suite(tuple(a * d % P for d in range(P)))
        assert affine["legal_switches"] == 0
        affine_total.update(affine)
    cases = []
    witness = None
    for case_number, (metadata, theta, _) in enumerate(plants(SEED, CASES), start=1):
        counts, first = suite(theta)
        cases.append({"case": case_number, **metadata, **counts, "first_switch": first})
        if first is not None and witness is None:
            witness = {"case": case_number, **routed_witness(theta, first)}

    receipt = {"seed": SEED, "field": P, "tiny": tiny, "affine": {"slopes": P - 2, **affine_total},
               "nonlinear": cases, "witness": witness, "seconds": perf_counter() - started}
    (RECEIPTS / "bound.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("tiny", "affine", "nonlinear", "seconds")}, indent=2))
    if witness:
        print("Routed witness:", witness["status"], len(witness.get("trace", ())), "trace rows")


if __name__ == "__main__":
    run()
