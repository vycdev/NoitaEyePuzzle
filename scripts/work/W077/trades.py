"""Certify capped W077 examples using bounded changes to the planted table."""

from collections import Counter
from itertools import permutations
import json
import random
from time import perf_counter

from bound import blocker_index
from repair import FRESH_CASES, FRESH_SEED, locally_legal, replays, replace_letter
from screen import CASES, DOSES, P, RECEIPTS, SEED, plants, prefixes


MAX_SUPPORT = 7
PACKET_NODES = 50_000
TOTAL_LIMIT_SECONDS = 8 * 60
TINY_SEED = 20261203477
TINY_CASES = 64


def small_trade(theta, locked, original, displaced, deadline, p=P,
                max_support=MAX_SUPPORT, node_limit=PACKET_NODES):
    free = set(range(p)) - locked
    inverse_z = blocker_index(theta, p)
    blocker = inverse_z[(theta[original] - displaced) % p]
    touched = {original, displaced, blocker}
    assert len(touched) == 3 and touched <= free
    options = {d: [(j, inverse_z[(theta[j] - d) % p]) for j in sorted(free) if j != d]
               for d in free}
    nodes = 0

    def search(assigned, support, used_y, used_z):
        nonlocal nodes
        if nodes == node_limit or perf_counter() >= deadline:
            raise TimeoutError
        nodes += 1
        pending = support - assigned.keys()
        if not pending:
            return assigned
        d = min(pending)
        for j, k in options[d]:
            if j in used_y or k in used_z or k not in free:
                continue
            expanded = support | {j, k}
            if len(expanded) > limit:
                continue
            witness = search({**assigned, d: theta[j]}, expanded, used_y | {j}, used_z | {k})
            if witness is not None:
                return witness
        return None

    try:
        for limit in range(3, min(max_support, p) + 1):
            assignment = search({displaced: theta[original]}, touched, {original}, {blocker})
            if assignment is not None:
                key = tuple(assignment.get(d, theta[d]) for d in range(p))
                assert sum(a != b for a, b in zip(theta, key)) == limit
                assert len(set(key)) == len({(y - d) % p for d, y in enumerate(key)}) == p
                return "SAT", limit, key, nodes
    except TimeoutError:
        return "UNKNOWN", None, None, nodes
    return "NO_SMALL_TRADE", None, None, nodes


def tiny_audit():
    rng = random.Random(TINY_SEED)
    result = {}
    for p in (3, 5, 7):
        keys = [perm for perm in permutations(range(p))
                if len({(y - d) % p for d, y in enumerate(perm)}) == p]
        counts = Counter()
        for _ in range(TINY_CASES):
            theta = rng.choice(keys)
            original, displaced = rng.sample(range(p), 2)
            blocker = blocker_index(theta, p)[(theta[original] - displaced) % p]
            available = sorted(set(range(p)) - {original, displaced, blocker})
            locked = set(rng.sample(available, rng.randrange(len(available) + 1)))
            distances = [sum(a != b for a, b in zip(theta, key)) for key in keys
                         if key[displaced] == theta[original] and all(key[d] == theta[d] for d in locked)]
            status, distance, _, _ = small_trade(theta, locked, original, displaced, float("inf"), p)
            assert status == ("SAT" if distances else "NO_SMALL_TRADE")
            assert distance == min(distances, default=None)
            counts[status] += 1
        result[p] = counts
    return result


def confirm(rows, index, wrong_letter, theta, deadline, **limits):
    s, b, _ = rows[index]
    original, displaced = (b - s) % P, (wrong_letter - s) % P
    corrupt = replace_letter(rows, index, wrong_letter)
    locked = set(locally_legal(rows[:index] + rows[index + 1:]))
    assert locally_legal(corrupt) is not None and not replays(corrupt, theta)
    status, support, key, nodes = small_trade(theta, locked, original, displaced, deadline, **limits)
    assert key is None or replays(corrupt, key)
    return {"status": status, "support": support, "nodes": nodes, "key_hex": bytes(key).hex() if key else None}


def run():
    started = perf_counter()
    deadline = started + TOTAL_LIMIT_SECONDS
    audit = tiny_audit()
    base = json.loads((RECEIPTS / "repair.json").read_text(encoding="utf-8"))
    results = []
    unknown = {"UNKNOWN", "NOT_RUN"}
    for i, (_, theta, trace) in enumerate(plants(SEED, CASES), start=1):
        original_prefixes = dict(prefixes(trace, DOSES))
        for cell in base["primary_unflagged"]:
            if cell["case"] == i and cell["status"] in unknown | {"SAT"}:
                report = confirm(original_prefixes[cell["dose"]], cell["row_index"], cell["row"][1], theta, deadline)
                results.append({"cohort": "primary", "case": i, "dose": cell["dose"],
                                "row": cell["row_index"], "wrong": cell["row"][1], "prior": cell["status"], **report})

    for i, (_, theta, trace) in enumerate(plants(FRESH_SEED, FRESH_CASES), start=1):
        _, rows = next(prefixes(trace, (24,)))
        cells = base["fresh"][i - 1]["unflagged_completions"]
        selected = [cell for cell in cells if cell["status"] in unknown]
        matched = next((cell for cell in cells if cell["status"] == "SAT"), None)
        if matched is not None:
            selected.append(matched)
        for cell in selected:
            report = confirm(rows, cell["row_index"], cell["wrong"], theta, deadline)
            results.append({"cohort": "fresh", "case": i, "dose": 24, "row": cell["row_index"],
                            "wrong": cell["wrong"], "prior": cell["status"], **report})

    summary = Counter(f"{cell['cohort']}/{cell['prior']}/{cell['status']}" for cell in results)
    supports = Counter(cell["support"] for cell in results if cell["support"] is not None)
    receipt = {"results": results, "summary": summary, "supports": supports, "tiny_audit": audit,
               "tiny_seed": TINY_SEED, "max_support": MAX_SUPPORT, "packet_nodes": PACKET_NODES,
               "total_limit_seconds": TOTAL_LIMIT_SECONDS, "seconds": perf_counter() - started}
    (RECEIPTS / "trades.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("summary", "supports", "tiny_audit", "seconds")}, indent=2))


if __name__ == "__main__":
    run()
