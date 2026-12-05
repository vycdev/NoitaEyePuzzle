#!/usr/bin/env python3
"""Verify body-pair recall and join rank-local fields independently."""

import itertools
from collections import defaultdict
from dataclasses import dataclass

from replay import relation_ok


@dataclass(frozen=True)
class LiteralField:
    locations: tuple
    tokens: tuple
    modes: tuple
    pairs: frozenset


@dataclass(frozen=True)
class RolePair:
    bodies: frozenset
    head: tuple
    tail: tuple
    relation: frozenset
    locks: dict


def expand(word, mode):
    if len(word) <= 3:
        return (word,)
    first = word[0] + word[1]
    last = word[-2] + word[-1]
    if mode == "both":
        return first, last
    assert mode in ("first", "last")
    return (first if mode == "first" else last,)


def verify_pack(bodies, roles, words, order):
    known_choices = {}
    used = set()
    for rank, (record, formula) in enumerate(zip(roles, order)):
        assert (rank, formula) == (record["rank"], record["petition"])
        hplaces = record["head_places"]
        tplaces = record["petition_places"]
        assert len(hplaces) == len(tplaces) == 2
        assert all(h[0] == t[0] for h, t in zip(hplaces, tplaces))
        for b, _ in hplaces:
            assert b not in used
            used.add(b)
        for kind, word_field in (("head", words[rank]), ("petition", words[3 + formula])):
            mode = dict(record[kind + "_modes"])
            assert set(mode) == {word for word in word_field if len(word) >= 4}
            restored = tuple(itertools.chain.from_iterable(
                expand(word, mode.get(word)) for word in word_field
            ))
            assert restored == record[kind + "_tokens"]
            for word, setting in mode.items():
                assert known_choices.get(word, setting) == setting
                known_choices[word] = setting
    assert len(used) == 6 and len(known_choices) == 19
    forecasts = []
    outside = []
    encrypted = []
    witnesses = []
    for leg in range(2):
        prefix_equations = set()
        suffix_equations = set()
        positions_after_prefix = 0
        cells = 0
        for record in roles:
            b, start = record["head_places"][leg]
            body_id, end_start = record["petition_places"][leg]
            assert b == body_id
            head = record["head_tokens"]
            tail = record["petition_tokens"]
            assert 0 <= start <= start + len(head) <= end_start <= len(bodies[b]) - len(tail)
            for tokens, left, relation in ((head, start, prefix_equations), (tail, end_start, suffix_equations)):
                for i, t in enumerate(tokens):
                    relation.add((t, bodies[b][left + i]))
                    positions_after_prefix += (left + i >= 25)
                    cells += 1
        assert relation_ok(prefix_equations)
        known = dict(prefix_equations)
        counts = {}
        for record in roles:
            body, left = record["petition_places"][leg]
            lock_hits = [(i, t) for i, t in enumerate(record["petition_tokens"]) if t in known]
            assert all(bodies[body][left + i] == known[t] for i, t in lock_hits)
            if record["petition"] != 1:
                assert len(lock_hits) >= 3 and len({t for _, t in lock_hits}) >= 2
            counts[record["petition"]] = len(lock_hits)
        assert relation_ok(prefix_equations | suffix_equations)
        witnesses.append((prefix_equations, suffix_equations))
        outside.append(positions_after_prefix)
        encrypted.append(cells)
        forecasts.append(counts)
    assert witnesses[0] == witnesses[1]
    return {"field_cells_reencrypted": encrypted, "beyond_prefix_cells": outside, "forecast_cells": forecasts}


def pair_catalogue(bodies, widths):
    data = {}
    for length in widths:
        by_body = []
        latest = []
        for seq in bodies:
            forward = {}
            last = {}
            for i in range(len(seq) - length + 1):
                part = seq[i:i + length]
                forward.setdefault(part, i)
                last[part] = i
            by_body.append(forward)
            latest.append(last)
        choices = []
        for a, b in itertools.combinations(range(len(bodies)), 2):
            common = sorted(by_body[a].keys() & by_body[b].keys())
            for shared in common:
                earliest = (by_body[a][shared], by_body[b][shared])
                latest_places = (latest[a][shared], latest[b][shared])
                choices.append(((a, b), shared, earliest, latest_places))
        data[length] = choices
    return data


def rows(catalogue, forms, phase):
    by_bodies = defaultdict(list)
    for form in forms:
        tokens = form.tokens
        for ids, shared, first, last in catalogue[len(tokens)]:
            if phase == "late" and min(last) < 4:
                continue
            relation = frozenset(zip(tokens, shared))
            if relation_ok(relation):
                by_bodies[ids].append(LiteralField(first if phase == "early" else last,
                                                   tokens, form.states, relation))
    return by_bodies


def role_rows(heads, tails):
    out = []
    for ids in sorted(heads.keys() & tails.keys()):
        bodies = frozenset(ids)
        for head in heads[ids]:
            head_ends = tuple(pos + len(head.tokens) for pos in head.locations)
            for tail in tails[ids]:
                if any(left_end > right_start for left_end, right_start in zip(head_ends, tail.locations)):
                    continue
                full_relation = head.pairs | tail.pairs
                if not relation_ok(full_relation):
                    continue
                emitted = dict(full_relation)
                locks = {}
                for word, mode in head.modes + tail.modes:
                    locks[word] = mode, tuple(emitted[t] for t in expand(word, mode))
                out.append(RolePair(bodies, head.tokens, tail.tokens, full_relation, locks))
    return out


def lock_key(row, words):
    return tuple(row.locks[word] for word in words)


def fits_order(roles, order):
    if not all(roles):
        return False
    ranked = sorted(range(3), key=lambda rank: len(roles[rank]))
    a, b, c = ranked
    shared_ab = sorted(roles[a][0].locks.keys() & roles[b][0].locks.keys())
    shared_ac = sorted(roles[a][0].locks.keys() & roles[c][0].locks.keys())
    shared_bc = sorted(roles[b][0].locks.keys() & roles[c][0].locks.keys())
    second_by_lock = defaultdict(list)
    third_by_lock = defaultdict(list)
    for row in roles[b]:
        second_by_lock[lock_key(row, shared_ab)].append(row)
    for row in roles[c]:
        third_by_lock[lock_key(row, shared_ac + shared_bc)].append(row)
    for head_a in roles[a]:
        for head_b in second_by_lock[lock_key(head_a, shared_ab)]:
            if not head_a.bodies.isdisjoint(head_b.bodies):
                continue
            middle = head_a.relation | head_b.relation
            if not relation_ok(middle):
                continue
            key = lock_key(head_a, shared_ac) + lock_key(head_b, shared_bc)
            for head_c in third_by_lock[key]:
                if not head_c.bodies.isdisjoint(head_a.bodies | head_b.bodies):
                    continue
                if not relation_ok(middle | head_c.relation):
                    continue
                selected = head_a, head_b, head_c
                trainable = set().union(*(row.head for row in selected))
                tails = [row.tail for row, rank in zip(selected, ranked) if order[rank] != 1]
                predicted = [[token for token in tail if token in trainable] for tail in tails]
                if all(len(hits) >= 3 and len(set(hits)) >= 2 for hits in predicted):
                    return True
    return False


def reference_orders(bodies, source, orders):
    widths = {len(form.tokens) for group in source for form in group}
    pairs = pair_catalogue(bodies, sorted(widths))
    heads = [rows(pairs, forms, "early") for forms in source[:3]]
    tails = [rows(pairs, forms, "late") for forms in source[3:]]
    local = [[role_rows(head, tail) for tail in tails] for head in heads]
    decisions = tuple(int(fits_order(tuple(local[rank][k] for rank, k in enumerate(order)), order))
                      for order in orders)
    return {"orders": decisions, "local_head_and_tail_pairs": [[len(row) for row in rank] for rank in local]}
