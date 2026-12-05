"""Check which omitted catalogued action links survive by implication."""

from collections import Counter
from itertools import combinations
from time import process_time

from classify import (Columns, Independent, RESULTS, difference, load, project, store,
                      transitions, words_from_audit)
from frontier_replay import link_set
from repair_audit import archive_eye
from split_start import build_integers, literal_prefix


def chart_queries(menu, kept, omitted, deadline):
    words, _, action_forms, _ = project(menu, kept, 83, deadline)
    observed = {a for word in words for a in word[1:]}
    for a in set(action_forms) - observed:
        action_forms[a] = {-1 - a: 1}
    glyph_index = {card: i for i, card in enumerate(menu.cards, 1)}
    equations, _ = transitions(words, menu.rows, menu.cards, retag=True)
    basis = build_integers(equations, deadline)

    adjacent = {}
    for p, (row, word) in enumerate(zip(menu.rows, words)):
        for t in range(1, len(row)):
            a = word[t]
            current, prev = glyph_index[p, row[t]], glyph_index[p, row[t - 1]]
            eq = {current: 1, prev: -1} if current != prev else {}
            adjacent.setdefault(a, eq)
    out = []
    for left, right in omitted:
        a, b = [words[p][t - 1] for p, t in (left, right)]
        if a == b:
            out.append((left, right, "incidence"))
        elif a not in observed or b not in observed:
            out.append((left, right, "open"))
        else:
            eq = Counter(adjacent[a])
            eq.subtract(adjacent[b])
            integer, _ = basis.reduce({v: c for v, c in eq.items() if c})
            field = not difference(action_forms[a], action_forms[b], 83)
            assert not integer or field
            out.append((left, right, "integer" if integer else "field" if field else "open"))
    return out


def prefix_queries(audit, kept, result, deadline):
    words = words_from_audit(audit, kept)
    named = tuple(tuple((p, glyph) for glyph in row) for p, row in enumerate(audit.rows))
    cards = sorted(set().union(*named))
    prefix, _, _ = literal_prefix(words, named, cards, 83, deadline)
    actions = sorted(set().union(*words))
    by_action = {a: i for i, a in enumerate(actions, 1)}
    offset = len(cards) + len(words)
    equations = []
    for row, word in zip(audit.rows, words):
        segment = Counter()
        first = {}
        for glyph, action in zip(row, word):
            segment[by_action[action]] += 1
            observed = first.setdefault(glyph, segment.copy())
            eq = {v: segment[v] - observed[v] for v in segment.keys() | observed.keys()
                  if segment[v] != observed[v]}
            if eq:
                equations.append(eq)
    basis = build_integers(equations, deadline)
    for left, right, kind in result:
        a, b = [words[p][t - 1] for p, t in (left, right)]
        i, j = by_action[a], by_action[b]
        if a == b:
            assert kind == "incidence"
            continue
        field, _ = prefix.reduce({offset + i: 1, offset + j: 82})
        assert bool(field) == (kind == "open")
        integer, _ = basis.reduce({i: 1, j: -1})
        assert integer == (kind == "integer")
    return len(result)


def qualify():
    row = ((0, 1, 0), (0, 1, 0))
    columns = {0: ((0, 2), (1, 2)), 1: ((0, 3), (1, 3)),
               2: ((0, 2), (0, 3)), 3: ((0, 2), (1, 2)), 4: ((0, 1), (1, 1))}
    kept = {0}
    menu, audit = Columns(row, columns, ()), Independent(row, columns, ())
    deadline = process_time() + 2
    query = sorted({((0, 2), (1, 2)), ((0, 3), (1, 3)), ((0, 2), (0, 3)), ((0, 1), (1, 1))})
    result = chart_queries(menu, kept, query, deadline)
    assert Counter(status for _, _, status in result) == {"incidence": 1, "integer": 1, "open": 2}
    assert prefix_queries(audit, kept, result, deadline) == 4
    return len(result)


def run():
    began = process_time()
    controls = qualify()
    audit, _ = archive_eye()
    menu = Columns(audit.rows, audit.columns, audit.anchors)
    masks = load(RESULTS / "frontier.json")["combined_masks"]
    universe = link_set(audit, ())
    fitted = {tuple(row["deletions"]): row for row in load(RESULTS / "classification.json")["decisions"]
              if row["status"] == "FEASIBLE"}
    cases = []
    for mask in masks:
        remaining = link_set(audit, mask)
        kept = set(audit.columns) - set(mask)
        missed = sorted(universe - remaining)
        rows = chart_queries(menu, kept, missed, began + 100)
        report = {"mask": mask, "direct": len(remaining), "omitted": rows}
        solution = fitted.get(tuple(mask))
        if solution is not None:
            labels = audit.labels(kept)
            shifts = dict(solution["witness"]["action_scalars"])
            equal, unequal = [], []
            for left, right, kind in rows:
                same = shifts[labels[left]] == shifts[labels[right]]
                assert same or kind == "open"
                (equal if same else unequal).append((left, right))
            perfect = remaining | set(equal)
            assert len(perfect) == len(universe) - len(unequal)
            assert all(not set(combinations(sorted(audit.columns[c]), 2)) <= perfect
                       for c in mask)
            report.update(witness_equal=equal, witness_unequal=unequal)
        cases.append(report)
    search_cpu = process_time() - began
    deadline = process_time() + 80
    replayed = sum(prefix_queries(audit, set(audit.columns) - set(row["mask"]), row["omitted"], deadline)
                   for row in cases)
    store(RESULTS / "link_implications.json", {"cases": cases, "controls": controls,
                                              "replayed": replayed, "search_cpu": search_cpu,
                                              "replay_cpu": process_time() - began - search_cpu})


if __name__ == "__main__":
    run()
