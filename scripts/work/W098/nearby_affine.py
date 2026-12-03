"""Find exact first-glyph rivals with at most two modified affine letter maps."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import random
import signal
from time import perf_counter

from experiment import GENERATED, RESULTS, digest, read, write

FIELD = 83
TRAIN = 96
PAIR_TRIAL_CAP = 40_000
PACKET_SECONDS = 45
TINY_SEED = 20261203298


def make_graph(training, fixed, p):
    graph = {}
    for letter, u, v in training:
        if letter not in fixed:
            continue
        a, b = fixed[letter]
        inv = pow(a, -1, p)
        graph.setdefault(u, []).append((v, a, b))
        graph.setdefault(v, []).append((u, inv, -b * inv % p))
    return graph


def compatible_root_by_walk(root, value, graph, anchors, claimed, p):
    """Propagate literal values for a root without composing symbolic expressions."""
    coordinates = {root: value}
    occupied = {value: root}
    queue = [root]
    for u in queue:
        x = coordinates[u]
        if anchors.get(u, x) != x or claimed.get(x, u) != u:
            return None
        for v, a, b in graph.get(u, ()):
            y = (a * x + b) % p
            if coordinates.get(v, y) != y or occupied.get(y, v) != v:
                return None
            if v not in coordinates:
                coordinates[v] = y
                occupied[y] = v
                queue.append(v)
    return coordinates


def component_domains(training, fixed, anchors, p):
    graph = make_graph(training, fixed, p)
    remaining = set(anchors) | {g for _, u, v in training for g in (u, v)}
    claimed = {x: u for u, x in anchors.items()}
    domains = []
    while remaining:
        root = min(remaining)
        expressions = {root: (1, 0)}
        queue = [root]
        for u in queue:
            s, t = expressions[u]
            for v, a, b in graph.get(u, ()):
                if v not in expressions:
                    expressions[v] = a * s % p, (a * t + b) % p
                    queue.append(v)
        remaining.difference_update(expressions)
        viable = []
        for value in range(p):
            coordinate = {u: (a * value + b) % p for u, (a, b) in expressions.items()}
            injective = len(set(coordinate.values())) == len(coordinate)
            anchor_agreement = all(anchors.get(u, x) == x and claimed.get(x, u) == u
                                   for u, x in coordinate.items())
            edge_agreement = all(coordinate[v] == (a * coordinate[u] + b) % p
                                 for u in coordinate for v, a, b in graph.get(u, ()))
            direct = compatible_root_by_walk(root, value, graph, anchors, claimed, p)
            if injective and anchor_agreement and edge_agreement:
                assert coordinate == direct
                mask = sum(1 << x for x in coordinate.values())
                viable.append((coordinate, mask))
            else:
                assert direct is None
        assert viable
        domains.append(viable)
    return sorted(domains, key=len)


def fit_mutable(coordinates, p, fixed, mutable_edges):
    """Return determined coefficients and all single/zero-pair restrictions."""
    determined = dict(fixed)
    reserved_slopes = {a for a, _ in fixed.values()}
    free = {}
    for letter, edges in mutable_edges.items():
        pairs = [(coordinates[u], coordinates[v]) for u, v in edges]
        if len(pairs) <= 1:
            free[letter] = pairs
            continue
        x1, y1 = pairs[0]
        x2, y2 = pairs[1]
        a = (y2 - y1) * pow((x2 - x1) % p, -1, p) % p
        b = (y1 - a * x1) % p
        if not a or a in reserved_slopes or any((a * x + b) % p != y for x, y in pairs[2:]):
            return None
        determined[letter] = a, b
        reserved_slopes.add(a)
    available = sorted(set(range(1, p)) - reserved_slopes)
    return determined, free, available


def admissible_query_moves(letter, fit, p):
    determined, free, available = fit
    if letter in determined:
        yield determined[letter]
    elif free[letter]:
        x, y = free[letter][0]
        for a in available:
            yield a, (y - a * x) % p
    else:
        # In this arm the offset is unrestricted, and using any one free slope suffices.
        for b in range(p):
            yield available[0], b


def complete_chart_and_key(coordinates, p, fit, letter, source, true_glyph):
    determined, free, available = fit
    coords_to_labels = {x: g for g, x in coordinates.items()}
    unused_labels = set(range(p)) - coordinates.keys()
    unused_coordinates = set(range(p)) - coords_to_labels.keys()
    for a, b in admissible_query_moves(letter, fit, p):
        y = (a * coordinates[source] + b) % p
        chart = dict(coordinates)
        if y in coords_to_labels:
            target = coords_to_labels[y]
            if target == true_glyph:
                continue
        else:
            alternative = unused_labels - {true_glyph}
            if not alternative:
                continue
            target = min(alternative)
            chart[target] = y

        chart.update(zip(sorted(unused_labels - chart.keys()), sorted(unused_coordinates - {y} if y in unused_coordinates else unused_coordinates)))
        assert len(chart) == len(set(chart.values())) == p
        keys = {**determined, letter: (a, b)}
        spare_slopes = iter(value for value in available if value != a)
        for name, pairs in free.items():
            if name == letter:
                continue
            slope = next(spare_slopes)
            offset = (pairs[0][1] - slope * pairs[0][0]) % p if pairs else 0
            keys[name] = slope, offset
        return chart, keys, target
    return None


class BudgetExhausted(Exception):
    pass


def search_neighborhood(p, training, anchors, planted, mutable, query, trial_cap, deadline):
    fixed = {letter: move for letter, move in planted.items() if letter not in mutable}
    movable = {letter: [] for letter in mutable}
    for letter, u, v in training:
        if letter in movable:
            movable[letter].append((u, v))
    for edges in movable.values():
        assert len({u for u, _ in edges}) == len(edges)

    domains = component_domains(training, fixed, anchors, p)
    stats = Counter()
    chart = {}

    def combine(index, used):
        if index == len(domains):
            stats["complete_charts"] += 1
            fit = fit_mutable(chart, p, fixed, movable)
            if fit is not None:
                stats["charts_with_legal_maps"] += 1
                return complete_chart_and_key(chart, p, fit, *query)
            return None
        for assignment, mask in domains[index]:
            stats["assignment_trials"] += 1
            if stats["assignment_trials"] > trial_cap or perf_counter() > deadline:
                raise BudgetExhausted
            if mask & used:
                continue
            chart.update(assignment)
            result = combine(index + 1, used | mask)
            if result is not None:
                return result
            for glyph in assignment:
                del chart[glyph]
        return None

    try:
        witness = combine(0, 0)
        status = "witness" if witness else "exhausted"
    except BudgetExhausted:
        witness = None
        status = "capped"
    return witness, {"status": status, "domains": Counter(map(len, domains)), **stats}


def list_neighborhoods(key):
    for size in (0, 1, 2):
        yield from combinations(sorted(key), size)


def validate_witness(quote, path, split, anchors, witness, planted, mutable, p):
    chart, keys, target = witness
    assert sorted(chart) == list(range(p)) and sorted(chart.values()) == list(range(p))
    assert all(chart[glyph] == coord for glyph, coord in anchors.items())
    assert set(keys) == set(planted) and len({a for a, _ in keys.values()}) == len(keys)
    assert all(a in range(1, p) and b in range(p) for a, b in keys.values())
    assert all(tuple(keys[letter]) == tuple(move) for letter, move in planted.items() if letter not in mutable)
    # Construct visible inverse tables from destination coordinates, then traverse
    # their inverses to replay the trajectory independently of the component search.
    names = {coord: glyph for glyph, coord in chart.items()}
    moves = {
        letter: {names[(y - b) * pow(a, -1, p) % p]: names[y] for y in range(p)}
        for letter, (a, b) in keys.items()
    }
    word = [path[0]]
    for letter in quote:
        word.append(moves[letter][word[-1]])
    assert word[:split + 1] == path[:split + 1]
    assert word[split + 1] == target and target != path[split + 1]
    assert all(chart[v] == (keys[letter][0] * chart[u] + keys[letter][1]) % p
               for letter, u, v in zip(quote, word, word[1:]))
    return word


def tiny_exhaustive(p, quote, path, split, anchors, planted, mutable):
    """Enumerate mutable map tuples and reset coordinates, independently of chart graphs."""
    maps = list(product(range(1, p), range(p)))
    fixed = {letter: move for letter, move in planted.items() if letter not in mutable}
    for moves in product(maps, repeat=len(mutable)):
        keys = {**fixed, **dict(zip(mutable, moves))}
        if len({a for a, _ in keys.values()}) != len(keys):
            continue
        for x in range(p):
            glyph_coords = dict(anchors)
            reverse = {value: label for label, value in anchors.items()}
            for index in range(split + 1):
                g = path[index]
                if glyph_coords.setdefault(g, x) != x or reverse.setdefault(x, g) != g:
                    break
                a, b = keys[quote[index]]
                x = (a * x + b) % p
            else:
                if x in reverse:
                    if reverse[x] != path[split + 1]:
                        return True
                elif set(range(p)) - glyph_coords.keys() - {path[split + 1]}:
                    return True
    return False


def tiny_audit():
    rng = random.Random(TINY_SEED)
    counts = Counter()
    for p, n in ((5, 32), (7, 16)):
        for _ in range(n):
            key = {letter: (a, rng.randrange(p)) for letter, a in zip("ABC", rng.sample(range(1, p), 3))}
            split = rng.randint(3, 10)
            quote = "".join(rng.choices("ABC", k=split + 1))
            glyphs = rng.sample(range(p), p)
            state = rng.randrange(p)
            path = [glyphs[state]]
            for letter in quote:
                a, b = key[letter]
                state = (a * state + b) % p
                path.append(glyphs[state])
            anchors = {g: glyphs.index(g) for g in rng.sample(glyphs, rng.randint(0, 3))}
            training = sorted(set(zip(quote[:split], path[:split], path[1:split + 1])))
            query = (quote[split], path[split], path[split + 1])
            for mutable in list_neighborhoods(key):
                expected = tiny_exhaustive(p, quote, path, split, anchors, key, mutable)
                witness, stats = search_neighborhood(p, training, anchors, key, mutable, query, PAIR_TRIAL_CAP, float("inf"))
                assert stats["status"] != "capped" and (witness is not None) == expected
                if witness:
                    validate_witness(quote, path, split, anchors, witness, key, mutable, p)
                counts["ambiguous" if witness else "unambiguous"] += 1
                counts[f"field_{p}"] += 1
    assert counts["ambiguous"] and counts["unambiguous"]
    return dict(counts)


def run():
    frontier_file = RESULTS / "frontier.json"
    frontier = read(frontier_file)["cases"]
    packets_file = GENERATED / "packets.json"
    answers_file = GENERATED / "evaluator.json"
    primary = read(RESULTS / "whole_suffix.json")
    assert digest(packets_file) == primary["packets_sha256"]
    assert digest(answers_file) == primary["evaluator_sha256"]
    packets, answers = read(packets_file), read(answers_file)
    cases = {}
    for packet, answer in zip(packets, answers):
        rune = packet["rune"]
        row = frontier[rune]["doses"]["16"]
        if row["first_stop_witness"]:
            continue
        assert not row["prefix"]
        quote, path = answer["quote"], answer["path"]
        planted = {letter: tuple(move) for letter, move in answer["key"].items()}
        training = [tuple(edge) for edge in packet["training"]]
        anchors = dict(packet["anchors"][:16])
        assert all(answer["chart"][coord] == glyph for glyph, coord in anchors.items())
        query = quote[TRAIN], path[TRAIN], path[TRAIN + 1]
        witness = None
        checked = []
        deadline = perf_counter() + PACKET_SECONDS
        menu = list(list_neighborhoods(planted))
        for mutable in menu:
            if perf_counter() > deadline:
                break
            result, stats = search_neighborhood(FIELD, training, anchors, planted, mutable, query, PAIR_TRIAL_CAP, deadline)
            checked.append({"mutable": mutable, **stats})
            if result:
                alternate = validate_witness(quote, path, TRAIN, anchors, result, planted, mutable, FIELD)
                chart, key, target = result
                witness = {"chart": chart, "moves": key, "alternate_path": alternate, "mutable": mutable,
                           "true_next_glyph": path[TRAIN + 1], "alternative_next_glyph": target}
                break
        counts = Counter(item["status"] for item in checked)
        cases[rune] = {
            "checked": checked, "menu": len(menu), "unrun": len(menu) - len(checked),
            "counts": dict(counts), "witness": witness,
            "exhausted_without_witness": counts["exhausted"] == len(menu),
        }
    assert len(cases) == 5
    return cases


def main():
    signal.alarm(300)
    start = perf_counter()
    toy = tiny_audit()
    cases = run()
    summary = {rune: {"menu": case["menu"], "unrun": case["unrun"], **case["counts"]} for rune, case in cases.items()}
    write(RESULTS / "nearby_affine.json", {
        "script_sha256": digest(Path(__file__)), "frontier_sha256": digest(RESULTS / "frontier.json"),
        "tiny_seed": TINY_SEED, "tiny": toy, "cases": cases,
    })
    print(json.dumps({"tiny": toy, "summary": summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
