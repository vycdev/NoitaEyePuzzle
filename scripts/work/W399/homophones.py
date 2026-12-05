"""W399 follow-up: stationary homophonic consistency and exact edit distance."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399 import screen as run


class Window(NamedTuple):
    key: tuple
    spans: tuple
    core: tuple


def geometry(atlas, lengths):
    for place in run.placements(atlas):
        width = place.legs[0][2] - place.legs[0][1]
        if place.legs[1][2] - place.legs[1][1] != width:
            raise ValueError("An atlas core has unequal lengths")
        for move in range(width - len(run.STEM) + 1):
            spans = tuple((panel, start + move, start + move + 39) for panel, start, _ in place.legs)
            if all(end <= lengths[panel] for panel, _, end in spans):
                yield Window((*place.key, move), spans, place.legs)


def tapes(window, bodies):
    return tuple(bodies[panel][begin:end] for panel, begin, end in window.spans)


def ordered_quotes(quotes):
    return {order: run.split_quotes(quotes, order) for order in run.ORDERS}


def inverse(tape, text):
    chart = {}
    for glyph, letter in zip(tape, text):
        if chart.setdefault(glyph, letter) != letter:
            return None
    return chart


def exact_shift(glyphs, heads, tails, delta):
    snake, net = glyphs[0], [(b - delta) % 83 for b in glyphs[1]]
    teacher_cells = snake[:len(heads[0])] + net[:len(heads[1])]
    teacher = inverse(teacher_cells, "".join(heads))
    if teacher is None:
        return "teacher", ()
    predictions = tuple(sum(teacher.get(glyph) == letter for glyph, letter in zip(leg[len(head):], tail))
                        for leg, head, tail in zip((snake, net), heads, tails))
    if inverse(snake + net, heads[0] + tails[0] + heads[1] + tails[1]) is None:
        return "continuation", predictions
    return ("hit" if min(predictions) >= 5 else "fit_below_transfer"), predictions


def local_maps(glyphs, heads, tails):
    left, right = (inverse(leg, head + tail) for leg, head, tail in zip(glyphs, heads, tails))
    if left is None or right is None:
        return left, right, None
    forbidden = 0
    for a, first in left.items():
        for b, second in right.items():
            if first != second:
                forbidden |= 1 << ((b - a) % 83)
    return left, right, forbidden


def hits_for_window(window, glyphs, heads, tails):
    _, _, forbidden = local_maps(glyphs, heads, tails)
    if forbidden is None:
        return []
    fits = []
    for delta in range(83):
        if not (forbidden >> delta) & 1:
            state, forecasts = exact_shift(glyphs, heads, tails, delta)
            if state not in ("hit", "fit_below_transfer"):
                raise ValueError("Cross-leg forbidden mask disagrees with exact matcher")
            fits.append((delta, forecasts, state))
    return fits


def score(hits, index):
    scores = {}
    for order in run.ORDERS:
        for law in run.LAWS:
            keys = sorted({key for key, d in hits if key[2] == order and (d == 0 or law == "shift")})
            pair = next(([a, b] for a, b in combinations(keys, 2)
                         if run.disjoint(index[a].spans, index[b].spans)), None)
            scores[f"{order}/{law}"] = {"score": int(bool(keys)) + int(bool(pair)), "pairs": pair, "windows": len(keys)}
    return scores


def grouped_tape(glyphs, text, stem_width=len(run.STEM)):
    counts = defaultdict(Counter)
    pin = {}
    for i, (glyph, letter) in enumerate(zip(glyphs, text)):
        counts[glyph][letter] += 1
        if i < stem_width and pin.setdefault(glyph, letter) != letter:
            return None
    return counts, pin


def cost(counts, fixed):
    return sum(counts.values()) - (counts.get(fixed, 0) if fixed is not None else max(counts.values()))


def paired_costs(grouped, modulus=83):
    if any(leg is None for leg in grouped):
        return None, [None] * modulus
    (left, left_pin), (right, right_pin) = grouped
    left_cost = {glyph: cost(counts, left_pin.get(glyph)) for glyph, counts in left.items()}
    right_cost = {glyph: cost(counts, right_pin.get(glyph)) for glyph, counts in right.items()}
    separate = sum(left_cost.values()) + sum(right_cost.values())
    coupled = []
    for d in range(modulus):
        if any((glyph + d) % modulus in right_pin and right_pin[(glyph + d) % modulus] != letter
               for glyph, letter in left_pin.items()):
            coupled.append(None)
            continue
        minimum = separate
        for glyph, counts in left.items():
            target = (glyph + d) % modulus
            if target in right:
                fixed = left_pin.get(glyph, right_pin.get(target))
                minimum += cost(counts + right[target], fixed) - left_cost[glyph] - right_cost[target]
        coupled.append(minimum)
    return separate, coupled


def census(quotes, window_index, carrier, include_distances=False):
    cribs = ordered_quotes(quotes)
    hits = []
    fit_hist = Counter()
    distances = []
    for key, window in window_index.items():
        glyphs = tapes(window, carrier)
        heads, tails = cribs[key[2]]
        fits = hits_for_window(window, glyphs, heads, tails)
        for delta, forecasts, state in fits:
            fit_hist[(key[2], "common" if delta == 0 else "nonzero", state)] += 1
            if state == "hit":
                hits.append((key, delta))
        if include_distances:
            grouped = [grouped_tape(leg, head + tail) for leg, head, tail in zip(glyphs, heads, tails)]
            separate, coupled = paired_costs(grouped)
            if [d for d, minimum in enumerate(coupled) if minimum == 0] != [d for d, _, _ in fits]:
                raise ValueError(f"Edit-distance zero disagrees with exact matcher at {key}")
            possible = [(value, delta) for delta, value in enumerate(coupled) if value is not None]
            best, delta = min(possible) if possible else (None, None)
            distances.append({"key": key, "independent": separate, "common": coupled[0], "shift": best,
                              "delta": delta, "stem_feasible_shifts": len(possible)})
    return {"scores": score(hits, window_index), "fit_hist": [[*k, n] for k, n in sorted(fit_hist.items())],
            "distances": distances}


def envelope(window):
    return tuple((first[0], first[1], second[2]) for first, second in zip(window.core, window.spans))


def teacher_after_core(window, heads, tails):
    known = set("".join(heads))
    return min(sum(letter in known and (i == 0 or tail[i - 1] != letter)
                   for i, letter in enumerate(tail)
                   if leg[1] + len(head) + i >= bounds[2])
               for leg, bounds, head, tail in zip(window.spans, window.core, heads, tails))


def plant(window, heads, tails, bodies, rng, delta, damaged):
    words = [head + tail for head, tail in zip(heads, tails)]
    shift = (0, delta)
    unused = rng.sample(range(83), 83)
    learned = defaultdict(set)
    pools = defaultdict(set)
    inverse_chart = {}

    def allocate(letter):
        glyph = unused.pop()
        inverse_chart[glyph] = letter
        pools[letter].add(glyph)
        return glyph

    move = window.key[3]
    relative_core_end = window.core[0][2] - window.spans[0][1]
    anonymous = [((None, None), i) for i in range(-move, 0)]
    tokens = []
    previous, tag = None, 0
    for pair in zip(*(word[:relative_core_end] for word in words)):
        tag = 1 - tag if previous == pair else 0
        tokens.append((pair, tag))
        previous = pair
    ranges = [[], []]
    table = {}
    for token in anonymous + tokens:
        if token not in table:
            a, b = token[0]
            first = allocate(a)
            table[token] = (first, first if a == b else allocate(b))
        for side, glyph in enumerate(table[token]):
            ranges[side].append(glyph)
    for leg, head, word in zip(ranges, heads, words):
        for letter, glyph in zip(word, leg[move:move + min(len(head), relative_core_end)]):
            learned[letter].add(glyph)
    for side, (leg, head, word) in enumerate(zip(ranges, heads, words)):
        for i in range(relative_core_end, len(word)):
            letter = word[i]
            excluded = {leg[-1]}
            choices = (learned[letter] - excluded) or (pools[letter] - excluded)
            glyph = rng.choice(sorted(choices)) if choices else allocate(letter)
            leg.append(glyph)
            if i < len(head):
                learned[letter].add(glyph)
    if not damaged:
        changed = []
    else:
        changed = []
        for side, leg in enumerate(ranges):
            for i in range(max(relative_core_end, len(heads[side])), len(words[side])):
                index = move + i
                letter = words[side][i]
                prev = leg[index - 1]
                following = leg[index + 1] if index + 1 < len(leg) else None
                choices = sorted(glyph for other, vals in learned.items() if other != letter for glyph in vals
                                 if glyph not in (prev, following))
                if leg[index] in learned[letter] and choices:
                    old = leg[index]
                    leg[index] = rng.choice(choices)
                    changed.append((side, i, old, leg[index]))
                    break
            else:
                raise ValueError("No post-core forecast to perturb")
    for side, ((panel, begin, end), leg) in enumerate(zip(envelope(window), ranges)):
        if len(leg) != end - begin or any(a == b for a, b in zip(leg, leg[1:])):
            raise ValueError("Control has a length mismatch or adjacent repeat")
        bodies[panel][begin:end] = [(glyph + shift[side]) % 83 for glyph in leg]
    return {"key": window.key, "delta": delta, "chart": inverse_chart, "changed": changed}


def fill_unplanted(bodies, rng):
    for body in bodies.values():
        for i, value in enumerate(body):
            if value is None:
                prior = body[i - 1] if i else None
                next_glyph = body[i + 1] if i + 1 < len(body) else None
                choices = [glyph for glyph in range(83) if glyph not in (prior, next_glyph)]
                body[i] = rng.choice(choices)


def controls(quotes, window_index, lengths):
    rng = random.Random(39920261207)
    for order, (heads, tails) in ordered_quotes(quotes).items():
        eligible = [window for key, window in window_index.items() if key[2] == order
                    and teacher_after_core(window, heads, tails) >= 7]
        disjoint = {a: [b for b in eligible if run.disjoint(envelope(a), envelope(b))] for a in eligible}
        eligible = [a for a in eligible if disjoint[a]]
        for law in run.LAWS:
            for i in range(30):
                damaged = i >= 24
                first = rng.choice(eligible)
                second = rng.choice(disjoint[first])
                bodies = {panel: [None] * length for panel, length in lengths.items()}
                truth = []
                for window in (first, second):
                    delta = 0 if law == "common" else rng.randrange(1, 83)
                    truth.append(plant(window, heads, tails, bodies, rng, delta, damaged))
                fill_unplanted(bodies, rng)
                for item in truth:
                    observed = tapes(window_index[item["key"]], bodies)
                    state, forecasts = exact_shift(observed, heads, tails, item["delta"])
                    expected = "continuation" if damaged else "hit"
                    if state != expected:
                        raise ValueError(f"Control did not give {expected}: {item['key']}, got {state}, {forecasts}")
                computed = census(quotes, window_index, bodies)
                if not damaged and computed["scores"][f"{order}/{law}"]["score"] != 2:
                    raise ValueError("Failed to replicate a synthetic chart")
                yield {"order": order, "law": law, "negative": damaged, "truth": truth,
                       "bodies": bodies, "summary": computed["scores"]}


def main():
    start = perf_counter()
    quotes, atlas, bodies = run.read_quotes(), run.read_atlas(), run.read_csv()
    lengths = {panel: len(body) for panel, body in bodies.items()}
    window_index = {window.key: window for window in geometry(atlas, lengths)}
    examples = list(controls(quotes, window_index, lengths))
    examples_path = run.GENERATED / "homophone_controls.json"
    run.write_json(examples_path, examples)
    null_inputs = json.loads((run.OUT / "PRIMARY.json").read_text(encoding="utf-8"))["nulls"]
    nulls = []
    for item in null_inputs:
        summary = census(tuple(item["quotes"]), window_index, bodies)
        nulls.append(run.menu_score(summary["scores"]))
    result = census(quotes, window_index, bodies, include_distances=True)
    max_attested = max(result["scores"][f"matched/{law}"]["score"] for law in run.LAWS)
    result.update(eligible_windows=len(window_index), null_scores=nulls,
                  matched_inclusive_tail_numerator=1 + sum(score >= max_attested for score in nulls),
                  matched_inclusive_tail_denominator=400,
                  control_scores=[[negative, [[s, n] for s, n in sorted(Counter(run.menu_score(case["summary"])
                                 for case in examples if case["negative"] == negative).items())]]
                                  for negative in (False, True)],
                  controls_checksum=run.digest(examples_path), runtime_seconds=perf_counter() - start)
    run.write_json(run.OUT / "HOMOPHONES.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in ("distances", "null_scores")}))
    for law in ("independent", "common", "shift"):
        print(law, sorted(Counter(row[law] for row in result["distances"] if row[law] is not None).items()),
              "infeasible", sum(row[law] is None for row in result["distances"]))


if __name__ == "__main__":
    main()
