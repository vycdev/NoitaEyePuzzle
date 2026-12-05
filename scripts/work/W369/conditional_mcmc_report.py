"""Exact tiny detailed balance and independent conditional-rank replay."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median
import sys

from equal_replay import backward, packet, rank_round
from fiber_report import tiny_fiber, tiny_probability
from primary_report import read_table, wilson


def local_moves(word):
    visits = defaultdict(list)
    for i, rank in enumerate(word):
        visits[rank].append(i)
    choices = [slots for slots in visits.values() if len(slots) >= 3]
    if not choices:
        return {word: Fraction(1)}
    output = defaultdict(Fraction)
    for slots in choices:
        possible = list(combinations(range(len(slots) - 1), 2))
        for a, b in possible:
            lo, mid_left, mid_right, hi = slots[a], slots[a + 1], slots[b], slots[b + 1]
            first, second = word[lo + 1:mid_left + 1], word[mid_right + 1:hi + 1]
            between = word[mid_left + 1:mid_right + 1]
            proposed = word[:lo + 1] + second + between + first + word[hi + 1:]
            output[proposed] += Fraction(1, len(choices) * len(possible))
    return dict(output)


def finite_reversibility():
    graphs = (
        (52, 0, 1, 52, 1, 0, 52),
        (52, 0, 52, 42, 0, 42, 1),
        (52, 0, 52, 1, 52, 42, 52),
        (52, 1, 42, 2, 52),
    )
    result = []
    for template in graphs:
        trails = tiny_fiber(template)
        probability = {word: tiny_probability(word, Fraction(11, 200)) for word in trails}
        z = sum(probability.values())
        mass = {word: w / z for word, w in probability.items()}
        local = {word: local_moves(word) for word in trails}
        assert all(set(local[word]).issubset(trails) and sum(local[word].values()) == 1 for word in trails)
        kernel = {}
        for word in trails:
            kernel[word] = {}
            for other in trails:
                if word == other:
                    continue
                q = local[word].get(other, 0)
                assert q == local[other].get(word, 0)
                proposal = Fraction(7, 8) * q + Fraction(1, 8 * len(trails))
                kernel[word][other] = proposal * min(Fraction(1), mass[other] / mass[word])
            kernel[word][word] = 1 - sum(kernel[word].values())
        degrees = sum(bool(weight) for paths in local.values() for weight in paths.values())
        assert all(mass[x] * kernel[x][y] == mass[y] * kernel[y][x] for x, y in product(trails, repeat=2))
        two_steps = {
            x: {y: sum(kernel[x][k] * kernel[k][y] for k in trails) for y in trails}
            for x in trails
        }
        ordinal = [Fraction(0), Fraction(0), Fraction(0)]
        toy_order = {path: sum(x >= 41 for x in path[1::2]) for path in trails}
        for z_state, x, y, w in product(trails, repeat=4):
            mass_on_quad = mass[x] * two_steps[x][z_state] * two_steps[z_state][y] * two_steps[z_state][w]
            g = sum(toy_order[v] > toy_order[x] for v in (y, w))
            e = sum(toy_order[v] == toy_order[x] for v in (y, w))
            for i in range(g, g + e + 1):
                ordinal[i] += mass_on_quad / (e + 1)
        assert ordinal == [Fraction(1, 3)] * 3
        result.append({"fiber_size": len(trails), "involutive_edges": degrees, "exact_rank_distribution": ["1/3"] * 3})
    return result


def distance(first, second):
    return sum(a != b for la, lb in zip(first, second) for a, b in zip(la[25:], lb[25:]))


def verify_selected(rows, filename):
    count = 0
    worst = 0.0
    with open(filename, "rb") as stream:
        for record in rows:
            if record["phase"] != "1" or int(record["index"]) >= 4:
                continue
            parent = packet(stream)
            score = backward(parent)
            worst = max(worst, abs(score - float(record["full"])))
            statistic = rank_round(float(record["full"]))
            before = [Counter(zip(panel, panel[1:])) for panel in parent]
            endpoints = []
            for _ in range(200):
                sampled = packet(stream)
                assert all(Counter(zip(p, p[1:])) == h and p[-1] == old[-1] for p, h, old in zip(sampled, before, parent))
                endpoints.append(sampled)
                count += 1
            g, e, r = (int(record[k]) for k in ("greater", "equal", "ordinal"))
            others = [rank_round(backward(x)) for x in endpoints[1:]]
            assert g == sum(v > statistic for v in others), (record["arm"], record["index"])
            assert e == sum(v == statistic for v in others)
            assert 1 + g <= r <= 1 + g + e
            assert distance(parent, endpoints[0]) == int(record["root_moved"])
            assert sum(distance(parent, panel) for panel in endpoints[1:]) == int(record["branch_moved"])
        assert not stream.read(1)
    assert count == 1600 and worst <= 1e-10
    return {"selected_endpoints_and_stems": count, "parent_score_max_difference": worst}


def main():
    source, examples, destination = sys.argv[1:]
    rows = read_table(source)
    assert len(rows) == 1536
    calibration = [row for row in rows if row["phase"] == "0"]
    assert len(calibration) == 1024

    def full_key(row):
        return float(row["full"]), int(row["tie_full"])

    def values(subset, name):
        return [int(row[name]) for row in subset]

    cutoff = sorted(map(full_key, calibration))[973]
    groups = {}
    for arm, name in [(0, "mixture"), (1, "fixed")]:
        data = [row for row in rows if row["phase"] == "1" and int(row["arm"]) == arm]
        assert len(data) == 256
        exact = sum(int(row["ordinal"]) <= 10 for row in data)
        inclusive = sum(1 + int(row["greater"]) + int(row["equal"]) <= 10 for row in data)
        full = sum(full_key(row) > cutoff for row in data)
        groups[name] = {
            "call_counts": {"randomized_conditional": exact, "inclusive_conditional": inclusive, "full": full},
            "intervals": {name: wilson(count, len(data)) for name, count in
                          zip(("randomized_conditional", "inclusive_conditional", "full"), (exact, inclusive, full))},
            "median_tied_references": median(values(data, "equal")),
            "mean_root_moved_fraction": sum(values(data, "root_moved")) / (256 * 811),
            "mean_branch_moved_fraction": sum(values(data, "branch_moved")) / (256 * 199 * 811),
            "local_acceptance": sum(values(data, "local_accepted")) / sum(values(data, "local_trials")),
            "global_acceptance": sum(values(data, "global_accepted")) / sum(values(data, "global_trials")),
        }
    fixed = groups["fixed"]["call_counts"]
    mixture = groups["mixture"]["call_counts"]
    good_size = fixed["randomized_conditional"] <= 20 and fixed["full"] <= 20
    output = {
        "groups": groups,
        "calibration_cutoff": cutoff,
        "qualifies_conditional_power": good_size and mixture["randomized_conditional"] >= 64,
        "at_least_15pp_power_gap": good_size and mixture["full"] - mixture["randomized_conditional"] >= 39,
        "finite_reversibility": finite_reversibility(),
        "audit": verify_selected(rows, examples),
    }
    Path(destination).write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
