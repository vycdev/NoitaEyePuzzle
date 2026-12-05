#!/usr/bin/env python3
"""Use the common DEPRECAMUR ending to bound all petition-only witnesses."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass

from free import conditional_null
from replay import physical_eyes, relation_ok
from screen import BODY_NAMES, INPUT, LENGTHS, ROOT, SEED, TAILS, extend, load_eyes
from shorter import WORDS


OUT = ROOT / "results/work/W320/petitions.json"
STATES = ("both", "first", "last")
GAPS = (0, 8, 1, 16, 24, 40, 65, 80)
TERMINAL = "DEPRECAMUR"
SHARED = "VESTRAM"


@dataclass(frozen=True)
class Form:
    words: tuple
    states: tuple
    tokens: tuple
    ranges: dict


@dataclass(frozen=True)
class Entry:
    body: int
    form: Form
    values: tuple
    chart: tuple
    keys: dict


def word_tokens(word, state):
    if len(word) <= 3:
        return (word,)
    if state == "both":
        return word[:2], word[-2:]
    return (word[:2],) if state == "first" else (word[-2:],)


def tail_form(words, modes):
    tokens = []
    ranges = {}
    for word in words:
        form = word_tokens(word, modes.get(word, "both"))
        ranges[word] = len(tokens), len(tokens) + len(form)
        tokens.extend(form)
    return Form(words, tuple(sorted(modes.items())), tuple(tokens), ranges)


def menus(word_fields):
    return tuple(tuple(tail_form(words, dict(zip(words, states)))
                       for states in itertools.product(STATES, repeat=len(words)))
                 for words in word_fields)


def terminal_groups(bodies, gap):
    values = defaultdict(list)
    for b, cells in enumerate(bodies):
        if gap < len(cells):
            values[cells[len(cells) - gap - 1]].append(b)
    return values


def verify_endpoint_groups(bodies, gap, groups):
    ends = {i: body[-gap - 1] for i, body in enumerate(bodies) if len(body) > gap}
    for count in (2, 4, 6):
        found = {q for q in itertools.combinations(ends, count) if len({ends[b] for b in q}) == 1}
        expected = {q for by_value in groups.values() for q in itertools.combinations(by_value, count)}
        assert found == expected


def fit_tails(bodies, gap, forms, active_bodies):
    for b in active_bodies:
        body = bodies[b]
        end = len(body) - gap
        for form in forms:
            if len(form.tokens) > end:
                continue
            values = body[end - len(form.tokens):end]
            chart = extend(({}, {}), zip(form.tokens, values))
            if chart is None:
                continue
            modes = dict(form.states)
            keys = {word: (modes[word], values[slice(*form.ranges[word])])
                    for word in (SHARED, TERMINAL) if word in form.ranges}
            yield Entry(b, form, values, chart, keys)


def joined(primary):
    cardinal, priest, citizen = primary
    by_ending = defaultdict(list)
    by_middle = defaultdict(list)
    for row in priest:
        by_ending[row.keys[TERMINAL]].append(row)
    for row in cardinal:
        by_middle[row.keys[SHARED]].append(row)
    for z in citizen:
        for p in by_ending[z.keys[TERMINAL]]:
            if z.body == p.body:
                continue
            chart = extend(z.chart, p.chart[0].items())
            if chart is None:
                continue
            for c in by_middle[z.keys[SHARED]]:
                if c.body in (p.body, z.body):
                    continue
                complete = extend(chart, c.chart[0].items())
                if complete is not None:
                    yield (c, p, z), complete


def alternative_rows(bodies, gap, source, allowed):
    for b in allowed:
        cells = bodies[b][:-gap] if gap else bodies[b]
        for form in source:
            if len(cells) >= len(form.tokens):
                tail = cells[-len(form.tokens):]
                relation = set(zip(form.tokens, tail))
                if relation_ok(relation):
                    yield b, form, relation


def alternative_key(row, word):
    _, form, relation = row
    mapping = dict(relation)
    state = dict(form.states)[word]
    return state, tuple(mapping[t] for t in word_tokens(word, state))


def alternative_join(bodies, gap, forms, shared_bodies):
    """Verify using the VESTRAM join first and literal relation cardinalities."""
    cardinal = list(alternative_rows(bodies, gap, forms[0], range(len(bodies))))
    priest = defaultdict(list)
    citizen = defaultdict(list)
    for p in alternative_rows(bodies, gap, forms[1], shared_bodies):
        priest[alternative_key(p, TERMINAL)].append(p)
    for z in alternative_rows(bodies, gap, forms[2], shared_bodies):
        citizen[alternative_key(z, SHARED)].append(z)
    for c in cardinal:
        for z in citizen[alternative_key(c, SHARED)]:
            early = c[2] | z[2]
            if c[0] == z[0] or not relation_ok(early):
                continue
            for p in priest[alternative_key(z, TERMINAL)]:
                relation = early | p[2]
                if p[0] not in (c[0], z[0]) and relation_ok(relation):
                    yield (c, p, z), relation


def candidate_id(bodies, forms):
    agreement = {}
    for form in forms:
        for word, mode in form.states:
            assert agreement.get(word, mode) == mode
            agreement[word] = mode
    return tuple(bodies), tuple(sorted(agreement.items()))


def count_primary(bodies, gap, forms, allowed, limit_two):
    rows = [fit_tails(bodies, gap, source, use) for source, use in zip(
        forms, (range(len(bodies)), allowed, allowed)
    )]
    seen = defaultdict(list)
    singles = set()
    for triplet, chart in joined(rows):
        ids, modes = candidate_id((part.body for part in triplet), (part.form for part in triplet))
        if not limit_two:
            assert (ids, modes) not in singles
            singles.add((ids, modes))
        else:
            mask = sum(1 << b for b in ids)
            for previous, other in seen[modes]:
                if not (mask & previous) and extend(chart, other[0].items()) is not None:
                    return True, None
            seen[modes].append((mask, chart))
    return False, singles


def count_alternative(bodies, gap, forms, allowed, limit_two):
    seen = defaultdict(list)
    singles = set()
    for triplet, relation in alternative_join(bodies, gap, forms, allowed):
        ids, modes = candidate_id((part[0] for part in triplet), (part[1] for part in triplet))
        if not limit_two:
            assert (ids, modes) not in singles
            singles.add((ids, modes))
        else:
            for previous, other in seen[modes]:
                if set(ids).isdisjoint(previous) and relation_ok(relation | other):
                    return True, None
            seen[modes].append((ids, relation))
    return False, singles


def scan(bodies, forms, exact_singles=False, gaps=None):
    if gaps is None:
        gaps = range(max(map(len, bodies)))
    records = []
    for gap in gaps:
        groups = terminal_groups(bodies, gap)
        verify_endpoint_groups(bodies, gap, groups)
        width = max(map(len, groups.values()), default=0)
        enough_for_pair = [b for values in groups.values() if len(values) >= 4 for b in values]
        pair = False
        if enough_for_pair:
            pair_a, _ = count_primary(bodies, gap, forms, enough_for_pair, True)
            pair_b, _ = count_alternative(bodies, gap, forms, enough_for_pair, True)
            assert pair_a == pair_b
            pair = pair_a
        row = {"gap": gap, "largest_equal_end_group": width, "two_shared_chart_witnesses": pair}
        if exact_singles:
            enough_for_single = [b for values in groups.values() if len(values) >= 2 for b in values]
            _, singles_a = count_primary(bodies, gap, forms, enough_for_single, False)
            _, singles_b = count_alternative(bodies, gap, forms, enough_for_single, False)
            assert singles_a == singles_b
            by_omissions = Counter(sum(mode != "both" for _, mode in m) for _, m in singles_a)
            row["single_witnesses_by_omissions"] = sorted(by_omissions.items())
            if singles_a:
                row["first_single"] = min(singles_a, key=lambda x: (sum(s != "both" for _, s in x[1]), x))
        records.append(row)
    return records


def planted_forms(rng):
    words = sorted(set().union(*WORDS[3:]))
    while True:
        modes = {word: rng.choice(STATES) for word in words}
        forms = tuple(tail_form(field, {word: modes[word] for word in field}) for field in WORDS[3:])
        if all(all(a != b for a, b in zip(f.tokens, f.tokens[1:])) for f in forms):
            return forms


def plant(rng, forms, gap, alias):
    common = set(word_tokens(TERMINAL, dict(forms[1].states)[TERMINAL]))
    available = [g for g in range(83) if g != 66]
    rng.shuffle(available)

    def assign(tokens):
        chart = dict(zip(sorted(tokens), available[:len(tokens)]))
        del available[:len(tokens)]
        return chart

    if alias:
        ending = assign(common)
        charts = [assign(set(f.tokens) - common) | ending for f in forms]
    else:
        charts = [assign(set().union(*(set(f.tokens) for f in forms)))] * 3
    ranks = list(range(3)) * 3
    rng.shuffle(ranks)
    bodies = []
    checked = 0
    for rank, length in zip(ranks, LENGTHS):
        body = [66]
        for _ in range(1, length):
            body.append(rng.choice([g for g in available if g != body[-1]]))
        end = length - gap
        text = forms[rank].tokens
        begin = end - len(text)
        chart = charts[rank]
        body[begin:end] = [chart[t] for t in text]
        inverse = {v: t for t, v in chart.items()}
        assert tuple(inverse[v] for v in body[begin:end]) == text
        assert all(g != h for g, h in zip(body, body[1:]))
        checked += len(text)
        bodies.append(tuple(body))
    return tuple(bodies), checked


def main():
    begun = time.process_time()
    forms = menus(WORDS[3:])
    assert tuple(map(len, forms)) == (243, 9, 81)
    assert tuple(options[0].tokens for options in forms) == TAILS
    assert len(set().union(*WORDS[3:])) == 9
    rng = random.Random(SEED + 6)
    controls = []
    for alias, count in ((False, 24), (True, 12)):
        for i in range(count):
            gap = GAPS[i % len(GAPS)]
            actual_forms = planted_forms(rng)
            bodies, checked = plant(rng, actual_forms, gap, alias)
            rows = scan(bodies, forms)
            controls.append({
                "alias": alias, "injected_gap": gap,
                "injected_form_states": [f.states for f in actual_forms],
                "chart_cells_replayed": checked,
                "at_injected_gap": rows[gap],
                "passed_full_menu": any(r["two_shared_chart_witnesses"] for r in rows),
            })
    after_control = time.process_time()
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = scan(eyes, forms, exact_singles=True)
    after_eye = time.process_time()
    rng = random.Random(SEED + 7)
    null = []
    for _ in range(399):
        packet, mobility = conditional_null(eyes, rng)
        rows = scan(packet, forms)
        null.append([max(r["largest_equal_end_group"] for r in rows),
                     any(r["two_shared_chart_witnesses"] for r in rows), *mobility])
    target = any(r["two_shared_chart_witnesses"] for r in eye)
    numerator = 1 + sum(call >= target for _, call, *_ in null)
    result = {
        "body_names": BODY_NAMES,
        "source_settings": 3 ** 9,
        "forms_per_rank": list(map(len, forms)),
        "synthetic_seed": SEED + 6,
        "null_seed": SEED + 7,
        "controls": controls,
        "calibrated": sum(p["passed_full_menu"] for p in controls if not p["alias"]) >= 18,
        "eye_by_gap": eye,
        "null_columns": ["max_ending_multiplicity", "exists_pack_of_two", "changed_cells",
                         "mutable_cells", "fixed_labels"],
        "null": null,
        "p_numerator_denominator": [numerator, 1 + len(null)],
        "cpu_seconds": {
            "controls_and_replay": after_control - begun,
            "eye_and_replay": after_eye - after_control,
            "null_and_replay": time.process_time() - after_eye,
        },
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "maximum_eye_end_group": max(r["largest_equal_end_group"] for r in eye),
        "eye_tail_pair": target, "p_numerator_denominator": result["p_numerator_denominator"],
        "calibrated": result["calibrated"], "cpu_seconds": result["cpu_seconds"],
    }))


if __name__ == "__main__":
    main()
