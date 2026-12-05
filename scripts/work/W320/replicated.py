#!/usr/bin/env python3
"""Exhaust replicated Latin field packs under all source-word contraction choices."""

import itertools
import json
import random
import time
from collections import defaultdict
from dataclasses import dataclass

from free import conditional_null, make_free_plant
from petitions import SHARED, STATES, TERMINAL, tail_form
from replay import physical_eyes
from replicated_replay import reference_orders, verify_pack
from screen import BODY_NAMES, HEADS, INPUT, ORDERS, ROOT, SEED, TAILS, extend, load_eyes
from shorter import WORDS, opportunity


OUT = ROOT / "results/work/W320/replicated.json"
PATER = "PATER"
SEED_PLANT = SEED + 8
SEED_NULL = SEED + 9


@dataclass(frozen=True)
class RepeatedField:
    form: object
    places: tuple
    chart: tuple
    mask: int
    keys: dict


def forms_for(fields):
    results = []
    for words in fields:
        long_words = [word for word in words if len(word) >= 4]
        results.append(tuple(tail_form(words, dict(zip(long_words, modes)))
                             for modes in itertools.product(STATES, repeat=len(long_words))))
    return tuple(results)


def repeats(bodies, widths):
    result = {}
    for width in widths:
        locations = defaultdict(dict)
        for b, row in enumerate(bodies):
            body = bytes(row)
            for start in range(len(row) - width + 1):
                part = body[start:start + width]
                first = locations[part].get(b, (start, start))[0]
                locations[part][b] = first, start
        result[width] = {part: tuple(positions.items()) for part, positions in locations.items()
                         if len(positions) >= 2}
    return result


def field_pool(catalogue, forms, tail):
    for form in forms:
        for values, locations in catalogue[len(form.tokens)].items():
            chart = extend(({}, {}), zip(form.tokens, values))
            if chart is None:
                continue
            modes = dict(form.states)
            keys = {word: (modes[word], values[slice(*form.ranges[word])])
                    for word in (PATER, SHARED, TERMINAL) if word in form.ranges}
            slots = [(b, window[tail]) for b, window in locations if not tail or window[1] >= 4]
            for pair in itertools.combinations(slots, 2):
                yield RepeatedField(form, pair, chart, sum(1 << b for b, _ in pair), keys)


def tail_triples(tails):
    cardinal, priest, citizen = tails
    by_vestram = defaultdict(list)
    by_deprecamur = defaultdict(list)
    for c in cardinal:
        by_vestram[c.keys[SHARED]].append(c)
    for p in priest:
        by_deprecamur[p.keys[TERMINAL]].append(p)
    for z in citizen:
        for p in by_deprecamur[z.keys[TERMINAL]]:
            if p.mask & z.mask:
                continue
            early = extend(z.chart, p.chart[0].items())
            if early is None:
                continue
            used = p.mask | z.mask
            for c in by_vestram[z.keys[SHARED]]:
                if c.mask & used:
                    continue
                complete = extend(early, c.chart[0].items())
                if complete is not None:
                    yield (c, p, z), complete


def compatible_heads(index, rank, tail, cache):
    key = rank, id(tail)
    if key not in cache:
        cache[key] = tuple(h for h in index[rank].get(tail.mask, ())
                           if all(h_start + len(h.form.tokens) <= t_start
                                  for (_, h_start), (_, t_start) in zip(h.places, tail.places))
                           and extend(tail.chart, h.chart[0].items()) is not None)
    return cache[key]


def find_heads(tails, tail_chart, head_index, cache):
    options = [compatible_heads(head_index, rank, tail, cache) for rank, tail in enumerate(tails)]
    if not all(options):
        return
    matches_pater = defaultdict(list)
    for h in options[1]:
        matches_pater[h.keys[PATER]].append(h)
    # Keep tail charts for pruning and derive all forecast opportunities from heads alone.
    for c in options[0]:
        first = extend(tail_chart, c.chart[0].items())
        if first is None:
            continue
        for p in matches_pater[c.keys[PATER]]:
            second = extend(first, p.chart[0].items())
            if second is None:
                continue
            for z in options[2]:
                complete = extend(second, z.chart[0].items())
                if complete is None:
                    continue
                yield c, p, z


def as_dict(heads, tails, order):
    selected = []
    for rank, (head, tail) in enumerate(zip(heads, tails)):
        selected.append({
            "rank": rank, "petition": order[rank],
            "head_tokens": head.form.tokens, "head_modes": head.form.states,
            "petition_tokens": tail.form.tokens, "petition_modes": tail.form.states,
            "head_places": head.places, "petition_places": tail.places,
        })
    return selected


def choose_source(rng):
    words = sorted({word for form in WORDS for word in form if len(word) >= 4})
    for _ in range(10000):
        modes = {word: rng.choice(STATES) for word in words}
        group = tuple(tail_form(word_list, {word: modes[word] for word in word_list if word in modes})
                      for word_list in WORDS)
        fields = tuple(f.tokens for f in group)
        if (opportunity(fields)[1] and
                all(a != b for f in fields for a, b in zip(f, f[1:]))):
            return group, fields
    raise RuntimeError("no valid random source after 10,000 source draws")


def eligible_forms(source):
    known = set().union(*HEADS)
    out = list(source[:3])
    for rank, forms in enumerate(source[3:]):
        kept = []
        for form in forms:
            possible = [t for t in form.tokens if t in known]
            if rank == 1 or (len(possible) >= 3 and len(set(possible)) >= 2):
                kept.append(form)
        out.append(tuple(kept))
    return tuple(out)


def screen(bodies, source):
    widths = {len(form.tokens) for menu in source for form in menu}
    catalogue = repeats(bodies, sorted(widths))
    head_pools = [list(field_pool(catalogue, menu, False)) for menu in source[:3]]
    tails = [list(field_pool(catalogue, menu, True)) for menu in source[3:]]
    head_index = [defaultdict(list) for _ in head_pools]
    for index, pool in zip(head_index, head_pools):
        for head in pool:
            index[head.mask].append(head)
    cache = {}
    reached = {}
    tail_count = 0
    for tail_formations, chart in tail_triples(tails):
        tail_count += 1
        for i, order in enumerate(ORDERS):
            if i in reached:
                continue
            by_rank = tuple(tail_formations[j] for j in order)
            for heads in find_heads(by_rank, chart, head_index, cache):
                plain = tuple(h.form.tokens for h in heads) + tuple(t.form.tokens for t in tail_formations)
                if opportunity(plain)[1]:
                    witness = as_dict(heads, by_rank, order)
                    reached[i] = {"roles": witness, "replay": verify_pack(bodies, witness, WORDS, order)}
                    break
        if len(reached) == len(ORDERS):
            break
    calls = tuple(int(i in reached) for i in range(len(ORDERS)))
    alternate = reference_orders(bodies, source, ORDERS)
    assert calls == alternate["orders"]
    return {
        "orders": calls, "first_by_order": reached,
        "repeated_strings_by_length": [(n, len(r)) for n, r in sorted(catalogue.items())],
        "head_entries_by_rank": list(map(len, head_pools)),
        "tail_entries_by_formula": list(map(len, tails)),
        "tail_chart_triples_visited": tail_count,
        "reference": alternate,
    }


def run_controls(source):
    rng = random.Random(SEED_PLANT)
    controls = {}
    for mode, count in (("shared", 24), ("split_shared_labels", 12), ("wrong_order", 24)):
        group = []
        for i in range(count):
            modes, fields = choose_source(rng)
            order_id = 1 + i % (len(ORDERS) - 1) if mode == "wrong_order" else 0
            bodies, locations, cells = make_free_plant(rng, mode, i + 2, ORDERS[order_id],
                                                       fields[:3], fields[3:], min_gap=1)
            tested = screen(bodies, source)
            answers = tested["orders"]
            planted_groups = []
            if mode != "split_shared_labels":
                for rank, formula in enumerate(ORDERS[order_id]):
                    ids = [b for b, (r, _, _) in enumerate(locations) if r == rank][:2]
                    planted_groups.append({
                        "rank": rank, "petition": formula,
                        "head_tokens": fields[rank], "head_modes": modes[rank].states,
                        "petition_tokens": fields[3 + formula], "petition_modes": modes[3 + formula].states,
                        "head_places": [(b, locations[b][1]) for b in ids],
                        "petition_places": [(b, locations[b][2]) for b in ids],
                    })
                assert answers[order_id]
                verify_pack(bodies, planted_groups, WORDS, ORDERS[order_id])
            group.append({"injected_order_id": order_id, "orders": answers,
                          "unique_call": answers.index(1) if sum(answers) == 1 else None,
                          "injected_chart_cells_replayed": cells,
                          "tail_chart_triples_visited": tested["tail_chart_triples_visited"]})
        controls[mode] = group
    return controls


def calibrated(controls):
    return (
        sum(p["unique_call"] == 0 for p in controls["shared"]) >= 18
        and all(p["unique_call"] is None for p in controls["split_shared_labels"])
        and sum(p["unique_call"] == 0 for p in controls["wrong_order"]) <= 2
    )


def case_source():
    full_source = forms_for(WORDS)
    assert tuple(map(len, full_source)) == (81, 81, 27, 243, 9, 81)
    assert tuple(x[0].tokens for x in full_source) == HEADS + TAILS
    return eligible_forms(full_source)


def main():
    begun = time.process_time()
    source = case_source()
    controls = run_controls(source)
    after_control = time.process_time()
    raw = INPUT.read_bytes()
    eyes = tuple(load_eyes(raw).values())
    assert eyes == physical_eyes(raw)
    eye = screen(eyes, source)
    after_eye = time.process_time()
    rng = random.Random(SEED_NULL)
    null = []
    for _ in range(399):
        packet, mobility = conditional_null(eyes, rng)
        tested = screen(packet, source)
        null.append([max(tested["orders"]), tested["tail_chart_triples_visited"], *mobility])
    numerator = 1 + sum(row[0] >= eye["orders"][0] for row in null)
    result = {
        "nominal_word_settings": 3 ** 19,
        "source_field_shapes": list(map(len, source)),
        "synthetic_seed": SEED_PLANT,
        "null_seed": SEED_NULL,
        "eye": eye,
        "controls": controls,
        "calibrated": calibrated(controls),
        "null_columns": ["any_pack", "tail_chart_triples_visited", "changed_cells", "mutable_cells",
                         "fixed_labels"],
        "null": null,
        "p_numerator_denominator": [numerator, 1 + len(null)],
        "cpu_seconds": {
            "controls_and_replay": after_control - begun,
            "eye_and_replay": after_eye - after_control,
            "null_and_replay": time.process_time() - after_eye,
        },
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("eye", "calibrated", "p_numerator_denominator",
                                                  "cpu_seconds")}))


if __name__ == "__main__":
    main()
