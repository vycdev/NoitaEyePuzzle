"""Local compatibility for disjoint pools and occurrence-driven cyclic reads."""

from collections import Counter, defaultdict
from itertools import product
import json
from random import Random
from time import perf_counter

import screen
import replay

MOD = 83
H = 21
SIZES = tuple(range(2, 7))
SEED = 2990106


def first_pool_size(series):
    seen = set()
    for i, glyph in enumerate(series):
        if glyph in seen:
            if all(g == series[j % i] for j, g in enumerate(series)):
                return i
            return None
        seen.add(glyph)
    return len(series)


def pools(word, corrected):
    pieces = defaultdict(list)
    owner = defaultdict(set)
    for c, obs in zip(word, corrected):
        pieces[c].append(obs)
        owner[obs].add(c)
    disjoint = all(len(names) == 1 for names in owner.values())
    assert disjoint == (sum(len(set(s)) for s in pieces.values()) == len(set(corrected)))
    cycle_sizes = {}
    for c, series in pieces.items():
        selected = first_pool_size(series)
        candidates = [m for m in range(1, len(series) + 1)
                      if len(set(series[:m])) == m and tuple(series) == tuple((series[:m] * len(series))[:len(series)])]
        assert selected == (min(candidates) if candidates else None)
        cycle_sizes[c] = selected
    variable = disjoint and all(m is not None for m in cycle_sizes.values())
    if variable:
        assert sum(cycle_sizes.values()) == len(owner) <= MOD
        chart = bind(types(word, cycle_sizes), corrected)
        assert chart is not None and len(chart) == len(owner)
    return disjoint, variable, cycle_sizes


def types(word, sizes):
    seen = Counter()
    result = []
    for c in word:
        result.append((c, seen[c] % (sizes if isinstance(sizes, int) else sizes[c])))
        seen[c] += 1
    return tuple(result)


def bind(labels, glyphs):
    chart, reverse = {}, {}
    for key, glyph in zip(labels, glyphs):
        if (key in chart and chart[key] != glyph) or (glyph in reverse and reverse[glyph] != key):
            return None
        chart[key] = glyph
        reverse[glyph] = key
    return chart


def forced(head, held, other, size, chart):
    true = types(head + held, size)[len(head):]
    alt = types(head + other, size)[len(head):]
    predictions = [(j, lab[0], chart[lab]) for j, lab in enumerate(true) if lab in chart]
    differences = [j for j, (a, b) in enumerate(zip(true, alt)) if a in chart and b in chart and chart[a] != chart[b]]
    viable = len(predictions) >= 4 and len({c for _, c, _ in predictions}) >= 3
    return viable, differences, predictions


def roster(atlas, bodies):
    stages = {}
    lines = {}
    for row, offset, spelling, arm, order in product(atlas, (0, 4), screen.SPELLINGS, (0, 1), screen.ORDERS):
        keys = []
        for (panel, begin, _), v in zip(atlas[row], order):
            start = begin + offset
            head = screen.HEADS[spelling][v]
            word = head + screen.HOLDS[v]
            stop = start + len(word)
            if stop > len(bodies[panel]):
                break
            key = (panel, start, spelling, arm, v)
            keys.append(key)
            if key not in lines:
                corrected = tuple((g - arm * i) % MOD for i, g in enumerate(bodies[panel][start:stop], start))
                lines[key] = (head, corrected)
        if len(keys) == 2:
            stages[row, offset, spelling, arm, order] = tuple(keys)
    return stages, lines


def fixed_training(stages, lines):
    prepared = {}
    for (panel, start, spelling, arm, v), (head, raw) in lines.items():
        for size in SIZES:
            if size * len(set(head + screen.HOLDS[v])) > MOD:
                continue
            labels = types(head, size)
            chart = bind(labels, raw[:H])
            assert (chart is not None) == (replay.kernel(labels) == replay.kernel(raw[:H]))
            if chart is not None:
                prepared[(panel, start, spelling, arm, v), size] = chart
    active = [(ident, legs, size) for ident, legs in stages.items() for size in SIZES
              if all((leg, size) in prepared for leg in legs)]
    return active, prepared


def complete_fixed(bodies, active, training, holds):
    edges, exact, qualified = [], [], []
    for ident, legs, size in active:
        flags = []
        for key in legs:
            head, raw = bodies[key]
            v = key[-1]
            held = holds[v]
            typed = types(head + held, size)
            chart = bind(typed, raw)
            assert (chart is not None) == (replay.kernel(typed) == replay.kernel(raw))
            if chart is None:
                break
            viable, diffs, preds = forced(head, held, holds[screen.OTHER[v]], size, training[key, size])
            assert all(raw[H + i] == glyph for i, c, glyph in preds)
            flags.append((viable, bool(diffs)))
        if len(flags) != 2:
            continue
        exact.append((ident, size))
        if ident[-1] in screen.MIXED and all(a for a, _ in flags) and any(b for _, b in flags):
            qualified.append((ident, size))
            edges.append(tuple(leg[0] for leg in legs))
    return {"score": replay.matching(edges), "exact": exact, "qualified": qualified}


def rerender_and_read(word, corrected, chart, sizes, start, arm):
    rendered = [(g + arm * i) % MOD for i, g in enumerate(corrected, start)]
    frame = replay.reverse_build({"T": [0] * start + rendered})["T"]
    inverse = {glyph: label for label, glyph in chart.items()}
    read = [inverse[(replay.read_observed(frame[i + 1]) - arm * i) % MOD] for i in range(start, start + len(word))]
    assert tuple(read) == types(word, sizes)


def control_bank():
    rng = Random(SEED)
    controls = []
    for schedule, repeat in product((*SIZES, None), range(4)):
        spelling = screen.SPELLINGS[repeat % 2]
        arm = repeat // 2
        order = screen.MIXED[(repeat + repeat // 2) % 2]
        record = []
        for leg, v in enumerate(order):
            head = screen.HEADS[spelling][v]
            word = head + screen.HOLDS[v]
            alphabet = sorted(set(word))
            start = rng.randrange(24, 75)
            capacity = schedule is None or schedule * len(alphabet) <= MOD
            if schedule is None:
                sizes = {c: rng.randrange(2 if c == "L" else 1, 5) for c in alphabet}
            else:
                # A size-six B pool would exceed the alphabet. Preserve the A
                # control and exercise the maximal legal B case separately.
                sizes = {c: schedule if capacity else 5 for c in alphabet}
            labels = [(c, phase) for c in alphabet for phase in range(sizes[c])]
            assert len(labels) <= MOD
            chart = dict(zip(labels, rng.sample(range(MOD), len(labels))))
            typed = types(word, sizes)
            observed = tuple(chart[v] for v in typed)
            disjoint, variable, minimal = pools(word, observed)
            assert disjoint and variable
            rerender_and_read(word, observed, chart, sizes, start, arm)
            wrong = None
            if leg == 0:
                candidates = [(i, j) for i in range(H, len(word)) for j in range(len(word)) if word[i] != word[j]]
                clean = [(i, j) for i, j in candidates if all((observed[j] + arm * i) % MOD != (observed[k] + arm * k) % MOD
                                                              for k in (i - 1, i + 1) if 0 <= k < len(word))]
                i, j = min(clean or candidates)
                modified = list(observed)
                modified[i] = observed[j]
                assert not pools(word, modified)[0]
                wrong = (i, j, bool(clean))
            record.append({"version": v, "capacity": capacity, "sizes": sizes, "minimum": minimal, "mutant": wrong,
                           "no_double_span": all((a - b) % MOD != arm for a, b in zip(observed, observed[1:]))})
        controls.append({"requested_size": schedule, "spelling": spelling, "arm": arm, "order": order, "legs": record})
    return {"seed": SEED, "cases": controls}


def target():
    atlas, bodies, frames = replay.physical.load_frames()
    stages, lines = roster(atlas, bodies)
    active, training = fixed_training(stages, lines)
    exact, statuses = defaultdict(list), {}
    cells = 0
    for leg, (head, corrected) in lines.items():
        panel, start, _, arm, v = leg
        word = head + screen.HOLDS[v]
        frame_read = tuple(replay.read_observed(x) for x in frames[panel][start + 1:start + 1 + len(word)])
        assert corrected == tuple((g - arm * i) % MOD for i, g in enumerate(frame_read, start))
        cells += len(word)
        disjoint, variable, sizes = pools(word, corrected)
        if variable:
            chart = bind(types(word, sizes), corrected)
            inverse = {glyph: label for label, glyph in chart.items()}
            obtained = tuple(inverse[(g - arm * i) % MOD] for i, g in enumerate(frame_read, start))
            assert obtained == types(word, sizes)
        statuses[leg] = (disjoint, variable)
    for identity, pair in stages.items():
        for index, name in enumerate(("pools", "variable")):
            if all(statuses[leg][index] for leg in pair):
                exact[name].append(identity)
    observed = complete_fixed(lines, active, training, screen.HOLDS)
    nulls = [complete_fixed(lines, active, training, draw) for draw in replay.null_words(screen.HOLDS)]
    tail = [1 + sum(r["score"] >= observed["score"] for r in nulls), 1 + len(nulls)]
    return {"exact_envelopes": exact, "fixed": observed, "shuffled": [r["score"] for r in nulls],
            "tail": tail, "bounded_base_assignments": len(stages), "unique_legs": len(lines),
            "disjoint_pool_legs": sum(status[0] for status in statuses.values()),
            "variable_cycle_legs": sum(status[1] for status in statuses.values()),
            "mixed_fixed_training": sum(identity[-1] in screen.MIXED for identity, _, _ in active),
            "same_fixed_training": sum(identity[-1] not in screen.MIXED for identity, _, _ in active),
            "checked_physical_cells": cells}


def main():
    started = perf_counter()
    bank = control_bank()
    eyes = target()
    receipt = {"controls": bank, "eyes": eyes, "wall_seconds": perf_counter() - started}
    (replay.OUT / "cyclic_homophones.json").write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"exact_envelopes": {name: Counter(k[-1] for k in hits) for name, hits in eyes["exact_envelopes"].items()},
           "fixed": eyes["fixed"], "tail": eyes["tail"], "mixed_fixed_training": eyes["mixed_fixed_training"],
           "same_fixed_training": eyes["same_fixed_training"], "seconds": receipt["wall_seconds"]})


if __name__ == "__main__":
    main()
