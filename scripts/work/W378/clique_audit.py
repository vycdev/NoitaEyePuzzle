"""Check whether aligned chart shifts force more than 83 distinct coordinates."""

from collections import Counter
from itertools import combinations
from time import process_time

from covers import pair_forms
from model import Columns, RESULTS, normalize, projection
from repair_audit import archive_eye
from solve import load, store
from split_start import BudgetReached, literal_prefix

PRIME = 83


def add(a, b, scale=1):
    result = Counter(a)
    for key, coefficient in b.items():
        updated = (result.get(key, 0) + scale * coefficient) % PRIME
        if updated:
            result[key] = updated
        else:
            result.pop(key, None)
    return dict(result)


def relative_coefficients(rows, card):
    p, glyph = card
    if glyph == rows[p][0]:
        return {}
    return {card: 1, (p, rows[p][0]): PRIME - 1}


def align(forms, panels, root):
    center = panels[root]
    offsets = [[] for _ in panels]
    for p, panel in enumerate(panels):
        if p == root:
            continue
        differences, example = Counter(), {}
        for a in center:
            for b in panel:
                delta = tuple(sorted(add(forms[a], forms[b], -1).items()))
                differences[delta] += 1
                example.setdefault(delta, (a, b))
        chosen = min(differences, key=lambda row: (-differences[row], row))
        offsets[p] = [example[chosen]]
    return offsets


def shifted(forms, rows, offsets):
    entries = {}
    for card, base in forms.items():
        position = base
        formula = relative_coefficients(rows, card)
        for a, b in offsets[card[0]]:
            position = add(add(position, forms[a]), forms[b], -1)
            formula = add(add(formula, relative_coefficients(rows, a)),
                          relative_coefficients(rows, b), -1)
        entries.setdefault(tuple(sorted(position.items())), formula)
    return [(dict(form), formula) for form, formula in entries.items()]


def graph(vertices, known, deadline):
    adjacency = [set() for _ in vertices]
    evidence = {}
    for i, (left, _) in enumerate(vertices):
        if process_time() >= deadline:
            raise BudgetReached
        for j in range(i):
            right, _ = vertices[j]
            difference = add(left, right, -1)
            pair = known.get(normalize(sorted(difference.items()), PRIME))
            if pair is not None:
                adjacency[i].add(j)
                adjacency[j].add(i)
                evidence[j, i] = pair
    return adjacency, evidence


def k_core(adjacency, minimum_degree):
    """Any clique of size minimum_degree + 1 survives all these removals."""
    alive = set(range(len(adjacency)))
    while low := {vertex for vertex in alive if len(adjacency[vertex] & alive) < minimum_degree}:
        alive.difference_update(low)
    return alive


def largest_greedy(adjacency, allowed):
    best = []
    for first in sorted(allowed, key=lambda v: (-len(adjacency[v] & allowed), v)):
        found, domain = [first], adjacency[first] & allowed
        while domain:
            vertex = min(domain, key=lambda v: (-len(adjacency[v] & domain), v))
            found.append(vertex)
            domain.intersection_update(adjacency[vertex])
        if len(found) > len(best):
            best = found
    return sorted(best)


def verify(audit, kept, formulas, pairs, deadline):
    labels = audit.labels(kept)
    words = tuple(tuple(labels[p, t] for t in range(1, len(row) + 1))
                  for p, row in enumerate(audit.rows))
    tagged = tuple(tuple((p, glyph) for glyph in row) for p, row in enumerate(audit.rows))
    cards = sorted(set().union(*tagged))
    index = {card: i for i, card in enumerate(cards, 1)}
    system, _, _ = literal_prefix(words, tagged, cards, PRIME, deadline)
    vectors = []
    for formula in formulas:
        vector, _ = system.reduce({index[card]: coefficient for card, coefficient in formula.items()})
        vectors.append(vector)
    for (a, b), (u, v) in zip(combinations(range(len(vectors)), 2), pairs):
        assert u[0] == v[0] and u[1] != v[1]
        comparison, _ = system.reduce({index[u]: 1, index[v]: PRIME - 1})
        difference = add(vectors[b], vectors[a], -1)
        assert comparison and difference
        assert normalize(sorted(comparison.items()), PRIME) == normalize(sorted(difference.items()), PRIME)
    assert len(pairs) == len(formulas) * (len(formulas) - 1) // 2


def control():
    chart = [{}, {0: 1}, {1: 1}, {2: 1}]
    known = {}
    for i, j in combinations(range(len(chart)), 2):
        difference = add(chart[i], chart[j], -1)
        known[normalize(sorted(difference.items()), PRIME)] = ((0, i), (0, j))
    assert len(known) == 6
    vertices = [(point, {}) for point in chart]
    adjacency, evidence = graph(vertices, known, process_time() + 2)
    assert len(largest_greedy(adjacency, k_core(adjacency, 3))) == 4 and len(evidence) == 6
    del known[next(iter(known))]
    adjacency, evidence = graph(vertices, known, process_time() + 2)
    assert not k_core(adjacency, 3) and len(largest_greedy(adjacency, set(range(4)))) == 3
    return 2


def main():
    began = process_time()
    limit = began + 150
    checks = control()
    audit, _ = archive_eye()
    frontier = load(RESULTS / "frontier_field.json")
    menu = Columns(audit.rows, audit.columns, audit.anchors)
    panels = [[(p, glyph) for glyph in sorted(set(row))] for p, row in enumerate(audit.rows)]
    report = {"controls": checks, "attempts": [], "capped": False}
    for candidate in frontier["open"]:
        deletions = candidate["deletions"]
        kept = set(menu.columns) - set(deletions)
        try:
            _, forms, proof = projection(menu, kept, PRIME, limit)
            assert proof is None
            known = pair_forms(forms, PRIME)
            alignments = [[[] for _ in panels], *(align(forms, panels, p) for p in (0, 4, 7))]
            for arm, offsets in enumerate(alignments):
                vertices = shifted(forms, audit.rows, offsets)
                adjacency, evidence = graph(vertices, known, limit)
                core = k_core(adjacency, PRIME)
                clique = largest_greedy(adjacency, core)
                outcome = {"deletions": deletions, "alignment": arm, "vertices": len(vertices),
                           "edges": len(evidence), "degree_83_core": len(core),
                           "largest_greedy_in_core": len(clique)}
                report["attempts"].append(outcome)
                if len(clique) > PRIME:
                    keep = clique[:PRIME + 1]
                    formulas = [vertices[i][1] for i in keep]
                    pairs = [evidence[a, b] for a, b in combinations(keep, 2)]
                    verify(audit, kept, formulas, pairs, limit)
                    outcome.update(status="EXCLUDED", pairs=pairs,
                                   vertices_formulas=[sorted(formula.items()) for formula in formulas])
                    break
        except BudgetReached:
            report["capped"] = True
            break
    report["cpu_seconds"] = process_time() - began
    store(RESULTS / "cliques.json", report)
    print("clique charts", len(report["attempts"]), "max core",
          max((row["degree_83_core"] for row in report["attempts"]), default=0),
          "exclusions", sum(row.get("status") == "EXCLUDED" for row in report["attempts"]),
          "CPU", report["cpu_seconds"], "capped", report["capped"], flush=True)


if __name__ == "__main__":
    main()
