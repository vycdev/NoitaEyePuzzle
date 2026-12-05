"""Audit single-link obstructions and exact two- and three-row support."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import process_time

from commute_linear import (
    BudgetReached, checkpoint, independent_collisions, independent_prefix_replay,
    prefix_collisions, prefix_system,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence


def observation(word_rows):
    return tuple((panel, t, glyph) for panel, row in enumerate(word_rows)
                 for t, glyph in enumerate(row, 1))


def single_link(pair, rows, prime):
    """Turn a direct tie into an equal-displacement row and replay by literal cases."""
    transitions = [(rows[p][t - 2] if t > 1 else None, rows[p][t - 1]) for p, t in pair]
    (before, after), (other_before, other_after) = transitions
    assert before != after and other_before != other_after
    difference = Counter((after, other_before))
    difference.subtract((before, other_after))
    residue = {card: coeff % prime for card, coeff in difference.items() if coeff % prime}
    forced = len(residue) == 2 and None not in residue
    literal = (
        (before == other_before and after != other_after)
        or (after == other_after and before != other_before and None not in (before, other_before))
        or (before == other_after and other_before == after)
    )
    assert forced == literal
    if not forced:
        return None
    a, b = sorted(residue)
    scale = pow(residue[a], -1, prime)
    coefficients = Counter()
    for (panel, t), signed in zip(pair, (1, -1)):
        coefficients[panel, t] += scale * signed
        if t > 1:
            coefficients[panel, t - 1] -= scale * signed
    terms = [[p, t, v % prime] for (p, t), v in sorted(coefficients.items()) if v % prime]
    return {"cards": [a, b], "terms": terms, "transitions": transitions}


def count_vectors(words, prime):
    actions = sorted(set().union(*words))
    columns = {action: i for i, action in enumerate(actions)}
    vectors = []
    for word in words:
        prefix = bytearray(len(actions))
        for action in word:
            col = columns[action]
            prefix[col] = (prefix[col] + 1) % prime
            vectors.append(bytes(prefix))
    return vectors, actions


def projections(words, actions, prime):
    rng = Random(33302)
    directions = {action: tuple(rng.randrange(prime) for _ in range(4)) for action in actions}
    vectors = []
    for word in words:
        prefix = (0,) * 4
        for action in word:
            prefix = tuple((a + b) % prime for a, b in zip(prefix, directions[action]))
            vectors.append(prefix)
    return vectors


def group_indices(values):
    by_value = defaultdict(list)
    for i, value in enumerate(values):
        by_value[value].append(i)
    return by_value


def first_pairs(vectors, glyphs):
    return {(i, j) for group in group_indices(vectors).values() for i, j in combinations(group, 2)
            if glyphs[i] != glyphs[j]}


def exact_open_weight(a, b, c, prime):
    col = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
    if col is None:
        return None
    weight = (c[col] - a[col]) * pow(b[col] - a[col], -1, prime) % prime
    if weight in (0, 1):
        return None
    if all((x + weight * (y - x) - z) % prime == 0 for x, y, z in zip(a, b, c)):
        return weight
    return None


def projective_triples(vectors, projected, glyphs, prime, deadline):
    hits = set()
    buckets = group_indices(projected)
    for group in group_indices(glyphs).values():
        checkpoint(deadline)
        for i, j in combinations(group, 2):
            a, b = vectors[i], vectors[j]
            if a == b:
                continue
            pa, pb = projected[i], projected[j]
            if pa == pb:
                candidates = buckets[pa]
            else:
                delta = tuple(y - x for x, y in zip(pa, pb))
                candidates = [k for w in range(2, prime)
                              for k in buckets.get(tuple((x + w * d) % prime
                                                         for x, d in zip(pa, delta)), ())]
            for k in candidates:
                if glyphs[i] != glyphs[k]:
                    weight = exact_open_weight(a, b, vectors[k], prime)
                    if weight is not None:
                        hits.add((i, j, k, weight))
    return hits


def observation_axis_triples(vectors, glyphs, prime, deadline):
    """Use a real action axis to independently enumerate an exhaustive superset."""
    counts_by_action = tuple(group_indices(values) for values in zip(*vectors))
    hits = set()
    for group in group_indices(glyphs).values():
        checkpoint(deadline)
        for i, j in combinations(group, 2):
            a, b = vectors[i], vectors[j]
            best_axis = None
            smallest = len(vectors) + 1
            for col, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    buckets = counts_by_action[col]
                    candidates = len(vectors) - len(buckets[x]) - len(buckets[y])
                    if candidates < smallest:
                        best_axis, smallest = col, candidates
                    if smallest == 0:
                        break
            if not smallest or best_axis is None:
                continue
            col = best_axis
            inverse = pow(b[col] - a[col], -1, prime)
            for value, matches in counts_by_action[col].items():
                if value in (a[col], b[col]):
                    continue
                weight = (value - a[col]) * inverse % prime
                for k in matches:
                    if glyphs[i] == glyphs[k]:
                        continue
                    if all((1 - weight) * x % prime == (z - weight * y) % prime
                           for x, y, z in zip(a, b, vectors[k])):
                        hits.add((i, j, k, weight))
    return hits


def low_support(words, rows, other_words, other_rows, prime, deadline=float("inf")):
    observations = observation(rows)
    glyphs = [glyph for _, _, glyph in observations]
    vectors, actions = count_vectors(words, prime)
    other_vectors = []
    for word in other_words:
        for t in range(1, len(word) + 1):
            counts = Counter(word[:t])
            other_vectors.append(bytes(counts[action] % prime for action in actions))
    assert vectors == other_vectors and observations == observation(other_rows)
    pairs = first_pairs(vectors, glyphs)
    assert pairs == {(i, j) for i in range(len(vectors)) for j in range(i + 1, len(vectors))
                     if glyphs[i] != glyphs[j] and other_vectors[i] == other_vectors[j]}
    triples = projective_triples(vectors, projections(words, actions, prime), glyphs, prime, deadline)
    assert triples == observation_axis_triples(other_vectors, glyphs, prime, deadline)
    certificates = []
    if pairs:
        i, j = min(pairs)
        certificates.append({"cards": [glyphs[i], glyphs[j]],
                             "terms": [[*observations[i][:2], 1], [*observations[j][:2], prime - 1]]})
    if triples:
        i, j, k, weight = min(triples)
        certificates.append({
            "cards": [glyphs[i], glyphs[k]],
            "terms": [[*observations[i][:2], (1 - weight) % prime],
                      [*observations[j][:2], weight], [*observations[k][:2], prime - 1]],
        })
    for certificate in certificates:
        independent_prefix_replay([certificate], other_words, other_rows, prime)
    return {"two_row_certificates": len(pairs), "nondegenerate_three_row_certificates": len(triples),
            "same_glyph_row_pairs": sum(len(ids) * (len(ids) - 1) // 2
                                       for ids in group_indices(glyphs).values()),
            "certificates": certificates}


def controls():
    cases = (
        (((0, 1), (1, 0)), ((0, 1), (0, 2)), (1, 0)),
        (((0, 0, 0),), ((0, 1, 0),), (0, 1)),
        (((0, 0, 0), (0, 0)), ((0, 1, 2), (0, 1)), (0, 0)),
    )
    output = []
    for words, rows, expected in cases:
        result = low_support(words, rows, words, rows, 5)
        assert (result["two_row_certificates"], result["nondegenerate_three_row_certificates"]) == expected
        output.append(result)
    reversed_rows = ((0, 1), (1, 0))
    words = ((0, 1), (2, 1))
    reversed_link = single_link(((0, 2), (1, 2)), reversed_rows, 5)
    assert reversed_link["cards"] == [0, 1]
    assert independent_prefix_replay([reversed_link], words, reversed_rows, 5) == 4
    assert single_link(((0, 1), (1, 2)), reversed_rows, 5) is None
    return {"short_support": output, "reversed_arrow": reversed_link}


def run_scope(framed, csv, patterns, scope, deadline):
    primary = build_graph(framed, patterns, scope, TARGET, False)
    incidence = replay_incidence(csv, patterns, scope, TARGET, False)
    assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
    assert set(primary.edges) == {pair for cells in incidence.columns.values()
                                  for pair in combinations(sorted(cells), 2)}
    words = action_words(framed, primary.labels)
    other_words = action_words(csv, incidence.labels)
    assert words == other_words
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    link_certificates = []
    for pair, origins in sorted(primary.edges.items()):
        assert incidence.origins(*pair) == origins
        if any(t == 0 for _, t in pair):
            continue
        certificate = single_link(pair, rows, PRIME)
        if certificate:
            independent_prefix_replay([certificate], other_words, other_rows, PRIME)
            link_certificates.append({"cells": pair, "origins": sorted(origins), **certificate})
    result = {
        "direct_links": len(primary.edges),
        "direct_body_links": sum(all(t > 0 for _, t in pair) for pair in primary.edges),
        "single_link_collisions": len(link_certificates),
        "single_link_distinct_forced_pairs": len({tuple(cert["cards"]) for cert in link_certificates}),
        "single_link_certificates": link_certificates,
        "short_support": low_support(words, rows, other_words, other_rows, PRIME, deadline),
    }
    if scope == "anchor":
        system, cards, actions = prefix_system(words, rows, PRIME, deadline)
        pairs, certificates, groups = prefix_collisions(system, cards)
        other_pairs, rank = independent_collisions(other_words, other_rows, cards, PRIME)
        assert pairs == other_pairs == {pair for group in groups for pair in combinations(group, 2)}
        assert len(system.pivots) == rank + len(actions)
        terms = independent_prefix_replay(certificates, other_words, other_rows, PRIME)
        result.update({"operation_classes": len(actions), "difference_rank": rank,
                       "forced_pairs": len(pairs), "forced_equalities": groups,
                       "certificates": certificates, "replayed_original_row_terms": terms})
    short = result["short_support"]
    if short["two_row_certificates"]:
        result["minimum_prefix_rows"] = 2
    elif short["nondegenerate_three_row_certificates"]:
        result["minimum_prefix_rows"] = 3
    elif any(len(cert["terms"]) == 4 for cert in link_certificates):
        result["minimum_prefix_rows"] = 4
    else:
        result["minimum_prefix_rows_lower_bound"] = 4
    return result


def run_catalogue(catalogue):
    start = process_time()
    original = json.loads((RESULTS / f"{catalogue}.json").read_text())
    remaining = math.floor(CATALOGUE_CPU - original["cpu_seconds"])
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "scopes": {}, "capped": False}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        for scope in ("all", "anchor"):
            data["scopes"][scope] = run_scope(framed, csv, patterns, scope, deadline)
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_short", data)
    print(catalogue, {key: (val["single_link_collisions"], val.get("forced_pairs"),
                            val.get("minimum_prefix_rows")) for key, val in data["scopes"].items()},
          data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("short_controls", controls())
    else:
        run_catalogue(stage)
