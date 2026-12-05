"""Show when the free-start projection equals the common-start projection."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from time import process_time

from screen import RECIPES, RESULTS, graph_inputs, save
from split_start import decide, overlap, physical_replay


def occurrences(words, rows):
    first_classes = {word[0] for word in words}
    by_action = {action: [] for action in first_classes}
    for p, (word, row) in enumerate(zip(words, rows)):
        for t, (a, glyph) in enumerate(zip(word, row), 1):
            if a in by_action:
                by_action[a].append((p, t, glyph))
    return sorted(tuple(members) for members in by_action.values())


def independent_occurrences(words, rows):
    out = set()
    for word in words:
        first_action = word[0]
        members = tuple((p, t, rows[p][t - 1]) for p, other in enumerate(words)
                        for t in range(1, len(other) + 1) if other[t - 1] == first_action)
        out.add(members)
    return sorted(out)


def valid(classes):
    return all(all(t == 1 for _, t, _ in group) and len({g for _, _, g in group}) == 1
               for group in classes)


def check_capsule(cert, words, rows, modulus):
    """Third certificate route, directly adding the literal prefix rows."""
    balance = Counter()
    cells = set()
    for p, t, weight in cert["terms"]:
        assert (p, t) not in cells and 0 <= p < len(words) and 1 <= t <= len(words[p]) and weight
        cells.add((p, t))
        balance["s", p] -= weight
        balance["x", rows[p][t - 1]] += weight
        for action, count in Counter(words[p][:t]).items():
            balance["d", action] -= weight * count
    a, b = cert["cards"]
    balance["x", a] -= 1
    balance["x", b] += 1
    assert a != b and all(not (v % modulus if modulus else v) for v in balance.values())
    return len(cells)


def audit_stars(record, words, rows, modulus):
    union = defaultdict(set)
    total = 0
    for cert in record["star_certificates"]:
        a, b = cert["cards"]
        union[a].add(b)
        total += check_capsule(cert, words, rows, modulus)
    partition = sorted(tuple(sorted((root, *leaves))) for root, leaves in union.items())
    pairs = [pair for group in partition for pair in combinations(group, 2)]
    assert len(set().union(*(set(g) for g in partition))) == sum(map(len, partition))
    assert partition == sorted(map(tuple, record["forced_equalities"]))
    assert len(pairs) == record["forced_pairs"]
    return {"certificates": len(record["star_certificates"]), "terms": total, "pairs": len(pairs)}


def controls():
    words = ((0, 2, 3), (0, 3, 2), (1, 2, 2))
    rows = ((1, 2, 4), (1, 3, 4), (0, 1, 2))
    groups = occurrences(words, rows)
    assert groups == independent_occurrences(words, rows) and valid(groups)
    result = decide(words, rows, words, rows, 5, float("inf"), overlap(rows))
    assert result["status"] == "FEASIBLE"
    witness = result["witness"]
    coords, shifts = map(dict, (witness["coordinates"], witness["action_scalars"]))
    shared_start = 3
    for group in groups:
        p, t, card = group[0]
        shifts[words[p][t - 1]] = (coords[card] - shared_start) % 5
    changed = {**witness, "starts": [shared_start] * len(rows), "action_scalars": shifts.items()}
    failed_words, failed_rows = ((0, 0), (0, 0)), ((1, 2), (2, 0))
    assert not valid(occurrences(failed_words, failed_rows))
    return {"lift": physical_replay(changed, words, rows, 5),
            "split_only_control_inapplicable": True}


def main():
    report = {"controls": controls(), "scopes": {}}
    for name in RECIPES:
        for scope in ("all", "anchor"):
            started = process_time()
            words, rows, other_words, other_rows, graph = graph_inputs(name, scope)
            classes = occurrences(words, rows)
            assert classes == independent_occurrences(other_words, other_rows)
            data = json.loads((RESULTS / f"{name}_{scope}.json").read_text())
            report["scopes"][f"{name}_{scope}"] = {
                "direct_links": graph["direct_links"], "first_action_classes": classes,
                "transfer_condition": valid(classes),
                "field_replay": audit_stars(data["field"], other_words, other_rows, 83),
                "integer_replay": audit_stars(data["integers"], other_words, other_rows, None),
                "cpu_seconds": process_time() - started,
            }
    save("opening_transfer", report)
    print({name: (len(data["first_action_classes"]), data["transfer_condition"])
           for name, data in report["scopes"].items()})


if __name__ == "__main__":
    main()
