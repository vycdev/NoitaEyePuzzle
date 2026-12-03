"""Calibrate W178's locked forecast under independent homophone selection."""

import json
import random
from collections import Counter
from fractions import Fraction
from itertools import product
from time import perf_counter

import independent
import screen


COUNT = 128
OUTPUT = screen.OUTPUT.with_name("alias_power.json")


def occupancy_dp(n, weights):
    states = Counter({0: 1})
    for _ in range(n):
        next_states = Counter()
        for mask, prior in states.items():
            for slot, weight in enumerate(weights):
                next_states[mask | (1 << slot)] += prior * weight
        states = next_states
    return states


def occupancy_inclusion_exclusion(n, weights):
    states = Counter()
    for mask in range(1 << len(weights)):
        occupied = {i for i in range(len(weights)) if mask & (1 << i)}
        total = 0
        for sub in range(1 << len(weights)):
            if sub & ~mask:
                continue
            slots = {i for i in occupied if sub & (1 << i)}
            total += (-1)**(len(occupied) - len(slots)) * sum(weights[i] for i in slots)**n
        if total:
            states[mask] = total
    return states


def predicted_distribution(weights, occupancy):
    letters = sorted(set("".join(screen.FIELDS)))
    categories = [Counter("".join(screen.FIELDS[:2])), Counter(screen.FIELDS[2]),
                  Counter(screen.FIELDS[3])]
    joint = Counter({(0, False, False): 1})
    for c in letters:
        masks = [occupancy(counter[c], weights) for counter in categories]
        one_letter = Counter()
        for (head, a), (long, b), (short, d) in product(*(dist.items() for dist in masks)):
            left = head & long
            right = head & short
            one_letter[bin(left | right).count("1"), bool(left), bool(right)] += a * b * d
        merged = Counter()
        for (n, have_long, have_short), left_count in joint.items():
            for (m, new_long, new_short), right_count in one_letter.items():
                merged[n + m, have_long or new_long, have_short or new_short] += left_count * right_count
        joint = merged
    assert sum(joint.values()) == sum(weights)**sum(map(len, screen.FIELDS))
    return joint


def exact_rates():
    cases = []
    for weights in ((1,), (1, 1), (1, 1, 1), (4, 2, 1)):
        direct = predicted_distribution(weights, occupancy_dp)
        assert direct == predicted_distribution(weights, occupancy_inclusion_exclusion)
        p = Fraction(sum(n for (size, long, short), n in direct.items()
                         if size >= 4 and long and short), sum(direct.values()))
        cases.append({"weights": weights, "pass_probability": float(p),
                      "exact_fraction": [p.numerator, p.denominator],
                      "distribution": [[*key, n] for key, n in sorted(direct.items())]})
    return cases


def encode(body, slots, chart):
    return tuple(chart[c][j] for c, j in zip(body, slots))


def plaintext(packet, chart):
    inverse = {g: c for c, spellings in chart.items() for g in spellings}
    return tuple("".join(inverse[g] for g in row) for row in packet)


def alias_separation():
    layout, _, packet, _, chart, _ = screen.make_plant(1000)
    text = plaintext(packet, chart)
    tail = layout[3]
    zero = [tuple(encode(body, [int(i == tail)] * len(body), chart)) for i, body in enumerate(text)]
    trial = screen.checked(zero)
    designated = trial[2][layout]
    assert designated == (2, 0, 0, 0)
    independent.literal_replay(zero, screen.FIELDS, layout, 2)
    return {"layout": layout, "exact_designated": designated, "whole_menu_score": screen.score(trial)}


def synthetic(case):
    layout, cap, mapped, _, shared_chart, split_chart = screen.make_plant(1000 + case)
    assert cap == 3
    text = plaintext(mapped, shared_chart)
    rng = random.Random(178410000 + case)
    slots = [tuple(rng.randrange(3) for _ in row) for row in text]
    shared = tuple(encode(body, choice, shared_chart) for body, choice in zip(text, slots))
    changed = layout[3]
    split = shared[:changed] + (encode(text[changed], slots[changed], split_chart),) + shared[changed + 1:]
    assert all(screen.SUFFIX_SAMPLER.no_doubles(row) for row in shared + split)
    check_full = case < 8 or case >= COUNT - 8
    run = screen.checked if check_full else screen.scan
    planted, foil = run(shared), run(split)
    for packet, use_split in ((shared, False), (split, True)):
        raw = independent.literal_replay(packet, screen.FIELDS, layout, 3, split=use_split)
        for j, field in enumerate(raw):
            chart = split_chart if use_split and j >= 2 else shared_chart
            assert all(g in chart[c] for g, c in zip(field["glyphs"], field["letters"]))
    designated = planted[2][layout]
    places = screen.field_coordinates(layout)
    sampled = [set(zip(word, slots[b][start:start + len(word)]))
               for (b, start), word in zip(places, screen.FIELDS)]
    long = (sampled[0] | sampled[1]) & sampled[2]
    short = (sampled[0] | sampled[1]) & sampled[3]
    assert designated[1:] == (len(long), len(short), len(long | short))
    return {"case": case, "layout": layout, "full_replay": check_full,
            "designated": designated, "forecast_floor": bool(long and short and len(long | short) >= 4),
            "menu_scores": [screen.score(planted), screen.score(foil)]}


def main():
    start_utc, started = screen.utc_now(), perf_counter()
    rates = exact_rates()
    separator = alias_separation()
    rows = [synthetic(k) for k in range(COUNT)]
    empirical = {"designated_exact": len(rows),
                 "designated_floor": sum(case["forecast_floor"] for case in rows),
                 "planted_menu_pass": sum(case["menu_scores"][0] > 0 for case in rows),
                 "split_menu_pass": sum(case["menu_scores"][1] > 0 for case in rows)}
    receipt = {"start_utc": start_utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "analytic": rates,
               "alias_separated": separator, "simulation": empirical, "synthetic": rows}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print({"elapsed_seconds": receipt["elapsed_seconds"],
           "analytic": [(r["weights"], r["pass_probability"]) for r in rates],
           "simulation": empirical, "alias_separated": separator})


if __name__ == "__main__":
    main()
