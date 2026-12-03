"""Revisit only the capped two-map neighborhoods using exact partial-chart deductions."""

from collections import Counter
import json
from pathlib import Path
import random
import signal
from time import perf_counter

from experiment import GENERATED, RESULTS, digest, read, write
from nearby_affine import (
    FIELD, PACKET_SECONDS, PAIR_TRIAL_CAP, TINY_SEED, TRAIN, BudgetExhausted, complete_chart_and_key,
    component_domains, fit_mutable, list_neighborhoods, tiny_exhaustive, validate_witness,
)


def split_edges(edges, chart):
    return {letter: [(u, v) for u, v in rows if u in chart and v in chart] for letter, rows in edges.items()}


def refine_and_search(p, training, anchors, planted, mutable, query, deadline):
    fixed = {letter: move for letter, move in planted.items() if letter not in mutable}
    edges = {letter: [(u, v) for name, u, v in training if name == letter] for letter in mutable}
    original_fixed_count = len(fixed)
    stats = Counter()
    chart = dict(anchors)
    while True:
        domains = component_domains(training, fixed, chart, p)
        stats["component_passes"] += 1
        for domain in domains:
            if len(domain) == 1:
                chart.update(domain[0][0])
        assert len(chart) == len(set(chart.values()))
        refined = fit_mutable(chart, p, fixed, split_edges(edges, chart))
        assert refined is not None
        moves, _, _ = refined
        if len(moves) == len(fixed):
            break
        for letter in set(moves) - fixed.keys():
            assert moves[letter] == planted[letter]
            del edges[letter]
        fixed = moves

    stats["moves_forced_in_singleton_components"] = len(fixed) - original_fixed_count
    stats["initial_chart_coordinates"] = len(chart)
    stats["open_components"] = sum(len(domain) > 1 for domain in domains)
    domains = [domain for domain in domains if len(domain) > 1]
    occupied = sum(1 << x for x in chart.values())

    def visit(index, used, fit):
        if index == len(domains):
            stats["legal_chart_assignments"] += 1
            return complete_chart_and_key(chart, p, fit, *query)
        for coordinates, mask in domains[index]:
            stats["assignment_trials"] += 1
            if stats["assignment_trials"] > PAIR_TRIAL_CAP or perf_counter() > deadline:
                raise BudgetExhausted
            if used & mask:
                continue
            chart.update(coordinates)
            more = fit_mutable(chart, p, fixed, split_edges(edges, chart))
            if more is None:
                stats["incompatible_partial_charts"] += 1
            else:
                result = visit(index + 1, used | mask, more)
                if result:
                    return result
            for glyph in coordinates:
                del chart[glyph]
        return None

    try:
        witness = visit(0, occupied, refined)
        status = "witness" if witness else "exhausted"
    except BudgetExhausted:
        witness = None
        status = "capped"
    return witness, {"status": status, **stats}


def tiny_audit():
    rng = random.Random(TINY_SEED)
    counts = Counter()
    for p, n in ((5, 32), (7, 16)):
        for _ in range(n):
            key = {letter: (a, rng.randrange(p)) for letter, a in zip("ABC", rng.sample(range(1, p), 3))}
            split = rng.randint(3, 10)
            quote = "".join(rng.choices("ABC", k=split + 1))
            glyphs = rng.sample(range(p), p)
            x = rng.randrange(p)
            path = [glyphs[x]]
            for letter in quote:
                a, b = key[letter]
                x = (a * x + b) % p
                path.append(glyphs[x])
            anchors = {g: glyphs.index(g) for g in rng.sample(glyphs, rng.randint(0, 3))}
            training = sorted(set(zip(quote[:split], path[:split], path[1:split + 1])))
            query = (quote[split], path[split], path[split + 1])
            for mutable in list_neighborhoods(key):
                expected = tiny_exhaustive(p, quote, path, split, anchors, key, mutable)
                result, stats = refine_and_search(p, training, anchors, key, mutable, query, float("inf"))
                assert stats["status"] != "capped" and (result is not None) == expected
                if result:
                    validate_witness(quote, path, split, anchors, result, key, mutable, p)
                counts["ambiguous" if result else "unambiguous"] += 1
    return dict(counts)


def main():
    signal.alarm(300)
    start = perf_counter()
    caps_file = RESULTS / "nearby_affine.json"
    original = read(caps_file)
    toy = tiny_audit()
    assert all(original["tiny"][kind] == count for kind, count in toy.items())
    packets_file, answers_file = GENERATED / "packets.json", GENERATED / "evaluator.json"
    main = read(RESULTS / "whole_suffix.json")
    assert digest(packets_file) == main["packets_sha256"]
    assert digest(answers_file) == main["evaluator_sha256"]
    rows = []
    for packet, answer in zip(read(packets_file), read(answers_file)):
        rune = packet["rune"]
        if rune not in original["cases"]:
            continue
        training = [tuple(edge) for edge in packet["training"]]
        anchors = dict(packet["anchors"][:16])
        quote, path = answer["quote"], answer["path"]
        planted = {letter: tuple(move) for letter, move in answer["key"].items()}
        query = quote[TRAIN], path[TRAIN], path[TRAIN + 1]
        for old in original["cases"][rune]["checked"]:
            if old["status"] != "capped":
                continue
            mutable = old["mutable"]
            witness, stats = refine_and_search(FIELD, training, anchors, planted, mutable, query, perf_counter() + PACKET_SECONDS)
            row = {"rune": rune, "mutable": mutable, **stats}
            if witness:
                alternate = validate_witness(quote, path, TRAIN, anchors, witness, planted, mutable, FIELD)
                row["witness"] = {"glyph": witness[2], "path": alternate, "chart": witness[0], "key": witness[1]}
            rows.append(row)
    assert len(rows) == 5
    totals = dict(Counter(row["status"] for row in rows))
    write(RESULTS / "resolved_nearby.json", {"prior_sha256": digest(caps_file), "script_sha256": digest(Path(__file__)),
                                            "tiny": toy, "cases": rows, "totals": totals})
    print(json.dumps({"totals": totals, "cases": rows, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
