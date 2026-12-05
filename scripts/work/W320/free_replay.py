#!/usr/bin/env python3
"""Recount free locations by reversing the head join and scanning actual tails."""

import itertools
from collections import defaultdict
from math import prod

from replay import relation_ok


def windows(packet, form):
    out = {}
    for body, cells in enumerate(packet):
        for start in range(len(cells) + 1 - len(form)):
            relation = set(zip(form, cells[start:start + len(form)]))
            if relation_ok(relation):
                out[body, start] = relation
    return out


def index_by_cells(records, form, tokens, packet):
    offsets = [form.index(t) for t in tokens]
    answer = defaultdict(list)
    for body, start in records:
        key = tuple(packet[body][start + i] for i in offsets)
        answer[key].append((body, start))
    return answer


def reverse_join(packet, heads, early):
    first_two = tuple(sorted(set(heads[0]).intersection(heads[1])))
    last_two = tuple(sorted(set(heads[1]).intersection(heads[2])))
    first_index = index_by_cells(early[0], heads[0], first_two, packet)
    third_index = index_by_cells(early[2], heads[2], last_two, packet)
    trained = {}
    pairs = 0
    for b, rel_b in early[1].items():
        ruler = dict(rel_b)
        first_key = tuple(ruler[t] for t in first_two)
        last_key = tuple(ruler[t] for t in last_two)
        admissible_first = {a: rel_b | early[0][a] for a in first_index[first_key] if a[0] != b[0]}
        admissible_first = {a: rel for a, rel in admissible_first.items() if relation_ok(rel)}
        pairs += len(admissible_first)
        for c in third_index[last_key]:
            if c[0] == b[0]:
                continue
            joined = rel_b | early[2][c]
            if not relation_ok(joined):
                continue
            for a, rel in admissible_first.items():
                complete = joined | rel
                if a[0] != c[0] and relation_ok(complete):
                    trained[a, b, c] = complete
    return pairs, trained


def verify_free(packet, heads, tails, result, cache=None):
    if cache is None:
        cache = {}, {}
    window_cache, joins = cache
    for form in heads + tails:
        if form not in window_cache:
            window_cache[form] = windows(packet, form)
    early = [window_cache[form] for form in heads]
    late = [window_cache[form] for form in tails]
    assert result["head_hits"] == list(map(len, early))
    assert result["tail_hits"] == list(map(len, late))
    if heads not in joins:
        joins[heads] = reverse_join(packet, heads, early)
    pairs, trained = joins[heads]
    assert result["head_pairs"] == pairs
    assert result["trained"] == sorted(trained)

    orders = tuple(itertools.permutations(range(3)))
    tally = [0] * len(orders)
    hits = [{} for _ in orders]
    for places, head_relation in trained.items():
        known = dict(head_relation)
        legal_counts = []
        for form in tails:
            predicted = [t for t in form if t in known]
            legal_counts.append(len(predicted) >= 3 and len(set(predicted)) >= 2)
        if not (legal_counts[0] and legal_counts[2]):
            continue
        by_rank_and_formula = {}
        for rank, (body, start) in enumerate(places):
            for k, form in enumerate(tails):
                options = {}
                for left in range(start + len(heads[rank]), len(packet[body]) - len(form) + 1):
                    rel = late[k].get((body, left))
                    if rel is not None and all(t not in known or known[t] == v for t, v in rel):
                        options[left] = rel
                by_rank_and_formula[rank, k] = options
        ids, starts = tuple(zip(*places))
        for order_id, order in enumerate(orders):
            options = [by_rank_and_formula[rank, k] for rank, k in enumerate(order)]
            tally[order_id] += prod(map(len, options))
            for ends in itertools.product(*options):
                merged = head_relation.union(*(d[j] for d, j in zip(options, ends)))
                if relation_ok(merged):
                    hits[order_id][ids, starts, ends] = merged
    assert tally == result["locked_layout_counts"]
    for candidates, found, selected in zip(hits, result["layouts"], result["packing"]):
        assert sorted(candidates) == found
        assert compatible_pack(selected, candidates)
        if len(selected) < 3:
            unique_charts = {}
            for (ids, starts, ends), relation in candidates.items():
                unique_charts[ids, frozenset(relation)] = (ids, starts, ends)
            assert not any(compatible_pack(group, candidates) for group in
                           itertools.combinations(unique_charts.values(), len(selected) + 1))


def compatible_pack(group, candidates):
    bodies = {body for ids, _, _ in group for body in ids}
    return len(bodies) == 3 * len(group) and relation_ok(set().union(*(candidates[r] for r in group)))
