"""Audit exact directed-Euler support and score increasingly local controls."""

import argparse
import itertools
import math
import time
from collections import Counter

from audit import audit_result, paired_null_checks
from core import BULK, FOLDS, LENGTHS, OUT, PALETTES, glyph_text, read, rng_for, utc, write
from develop import diff, independent_profiles
from solve import budgeted_solve
from source import EulerSampler, Exhausted, load_books, plant, random_key

PRIME = (1 << 61) - 1
DOSES = ((0, 1), (1, 2), (3, 4), (7, 8))


def graph_from_counts(counts):
    adj = {v: {} for endpoints in counts for v in endpoints}
    for (x, y), multiplicity in counts.items():
        if x != y:
            adj[x][y] = multiplicity
    return adj


def tree_matrix(adj, root):
    vertices = sorted(set(adj) - {root})
    return [
        [sum(adj[x].values()) if x == y else -adj[x].get(y, 0) for y in vertices]
        for x in vertices
    ]


def integer_determinant(matrix):
    if not matrix:
        return 1
    previous = 1
    for index in range(len(matrix)-1):
        lead = matrix[index]
        pivot = lead[index]
        assert pivot > 0
        for row in matrix[index+1:]:
            coefficient = row[index]
            for col in range(index+1, len(matrix)):
                row[col] = (pivot*row[col] - coefficient*lead[col]) // previous
            row[index] = 0
        previous = pivot
    assert matrix[-1][-1] > 0
    return matrix[-1][-1]


def contracted_trees(adj, root):
    graph = {vertex: neighbors.copy() for vertex, neighbors in adj.items()}
    multiplicity = 1
    while True:
        forced = next((vertex for vertex in sorted(graph)
                       if vertex != root and len(graph[vertex]) == 1), None)
        if forced is None:
            break
        (destination, weight), = graph.pop(forced).items()
        multiplicity *= weight
        for vertex, edges in graph.items():
            redirected = edges.pop(forced, 0)
            if redirected and vertex != destination:
                edges[destination] = edges.get(destination, 0) + redirected
    return multiplicity * integer_determinant(tree_matrix(graph, root))


def modular_determinant(matrix):
    product = 1
    for index in range(len(matrix)):
        pivot_row = next((row for row in range(index, len(matrix)) if matrix[row][index] % PRIME),
                         None)
        if pivot_row is None:
            return 0
        if pivot_row != index:
            matrix[index], matrix[pivot_row] = matrix[pivot_row], matrix[index]
            product = -product
        lead = matrix[index]
        pivot = lead[index] % PRIME
        product = product * pivot % PRIME
        inverse = pow(pivot, -1, PRIME)
        for row in matrix[index+1:]:
            coefficient = row[index] * inverse % PRIME
            if coefficient:
                for col in range(index+1, len(matrix)):
                    row[col] = (row[col] - coefficient*lead[col]) % PRIME
                row[index] = 0
    return product % PRIME


def count_trails(counts, root):
    if not counts:
        return 1
    adj = graph_from_counts(counts)
    trees = contracted_trees(adj, root)
    assert trees % PRIME == modular_determinant(tree_matrix(adj, root))
    outdegree = Counter()
    for (u, _), n in counts.items():
        outdegree[u] += n
    orders = math.prod(math.factorial(outdegree[u] - int(u != root)) for u in adj)
    permutations = math.prod(math.factorial(n) for n in counts.values())
    trails, remainder = divmod(trees * orders, permutations)
    assert trails >= 1 and remainder == 0
    return trails


def exhaustive_tiny():
    paths = [(0,), (1,), (2,)]
    instances = groups = 0
    for _length in range(2, 11):
        paths = [(*path, n) for path in paths for n in range(3) if n != path[-1]]
        counts = Counter(
            (path[0], path[-1], tuple(sorted(Counter(zip(path, path[1:])).items())))
            for path in paths
        )
        for (_left, right, bigrams), n in counts.items():
            assert count_trails(dict(bigrams), right) == n
        instances += len(paths)
        groups += len(counts)
    return {"paths": instances, "groups": groups}


def suffix_control(bodies, dose, rng):
    numerator, denominator = dose
    control, support = [], []
    for body in bodies:
        k = (len(body)-1) * numerator // denominator
        suffix = body[k:]
        counts = Counter(zip(suffix, suffix[1:]))
        size = count_trails(counts, suffix[-1])
        null_suffix = EulerSampler(suffix).draw(rng)
        assert size != 1 or suffix == null_suffix
        control.append([*body[:k], *null_suffix])
        support.append(size)
    return control, support


def class_radii():
    examples = read(BULK / "source_pressure_texts.json")
    radii = {}
    for name, row in examples.items():
        candidates = row["selection"]["candidates"]
        if row["selection"]["status"] != "complete" or not candidates:
            continue
        texts = list(dict.fromkeys(tuple(map(bytes, item["text"])) for item in candidates))
        ceilings = [max(diff(p, q) for q in texts) for p in texts]
        constant = sum(len(set(values)) == 1
                       for values in zip(*(itertools.chain.from_iterable(text) for text in texts)))
        radii[name] = {"diameter": max(ceilings), "selected_radius": ceilings[0],
                       "best_legal_radius": min(ceilings), "universally_agreed_cells": constant}
        assert ceilings[0] <= sum(LENGTHS) - constant
    return radii


def run():
    started = utc()
    start = time.process_time()
    tiny = exhaustive_tiny()
    books = load_books()
    profiles = independent_profiles(books)
    cutoff = read(OUT / "development.json")["cutoff"]
    cases, inspect_examples = {}, {}
    for index, (i, j) in enumerate(itertools.combinations(range(1, 9), 2)):
        fold = index % len(FOLDS)
        models, independent = profiles[fold]
        for language in PALETTES:
            for u, v in ((-1, 2), (1, -2)):
                tag = f"{language}-{i},{j},{u},{v}"
                key = random_key(rng_for("euler-dose", tag, "key"), (i, j, u, v))
                try:
                    row = plant(books[language], FOLDS[fold], language, key,
                                rng_for("euler-dose", tag, "source"))
                except Exhausted as exc:
                    cases[tag] = {"status": "generation cap", "error": str(exc)}
                    continue
                outcomes = {}
                for dose in DOSES:
                    name = f"{dose[0]}/{dose[1]}"
                    try:
                        y, support = suffix_control(
                            row["cipher"], dose, rng_for("euler-dose", tag, name)
                        )
                    except RuntimeError as exc:
                        outcomes[name] = {"status": "generation cap", "error": str(exc)}
                        continue
                    changes = paired_null_checks(row["cipher"], y, directed=True)
                    for body, alt in zip(row["cipher"], y):
                        k = (len(body)-1) * dose[0] // dose[1]
                        assert body[:k+1] == alt[:k+1]
                    result = budgeted_solve(y, models, cutoff)
                    if result["status"] == "complete":
                        audit_result(y, independent, result, cutoff, check_tail=False)
                    outcomes[name] = {
                        "status": result["status"], "candidates": len(result["candidates"]),
                        "offered": result["offered"], "support_per_body": support,
                        "support": math.prod(support), **changes,
                    }
                    if result["offered"] and changes["changed_cells"]:
                        preference = (-changes["changed_cells"], tag, name)
                        if language not in inspect_examples or preference < tuple(
                            inspect_examples[language]["preference"]
                        ):
                            inspect_examples[language] = {
                                "preference": preference, "text": result["candidates"][0]["text"],
                            }
                cases[tag] = {"status": "generated", "key": key, "doses": outcomes}
    write(BULK / "euler_dose_examples.json", inspect_examples)
    write(OUT / "euler_dose.json", {
        "start_utc": started, "end_utc": utc(),
        "cpu_seconds": round(time.process_time()-start, 3),
        "tiny": tiny, "cases": cases, "pressure_radii": class_radii(),
    })
    print("Completed directed-Euler support and alias-radius audits.")


def inspect():
    examples = read(BULK / "euler_dose_examples.json")
    for language, example in examples.items():
        print(language, example["preference"])
        for body in example["text"]:
            print(glyph_text(body))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "inspect"))
    {"run": run, "inspect": inspect}[parser.parse_args().stage]()
