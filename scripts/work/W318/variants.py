"""Screen the two exact runo XVI question/reply variants and their contexts."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, load_text
from scripts.work.W318 import clocks, replay, screen

SEED = 3186714
NULL_SEED = 3186742
DRAWS = 199
LAWS = ("raw", "minus_index", "raw_phase", "index_phase")


@dataclass(frozen=True)
class Exchange:
    name: str
    question: tuple
    reply: tuple
    head_starts: tuple

    def sources(self):
        return self.question, self.reply


def units(text):
    return tuple(text.split())


A = Exchange("A",
             units("sa no tot ta väi nä möi nen") + screen.HEADS[0],
             units("rau ta mun ma nal le saat toi te räs tem poi tuo ne la han"), (8, 0))
B = Exchange("B",
             units("sa no tark ko ja to si a") + screen.HEADS[0],
             units("tu li toi mun tuo ne la han val ke a ma nal le saat toi"), (8, 8))
EXCHANGES = (A, B)


def source_check(hashes):
    lines = load_text(screen.SOURCE, hashes).splitlines()
    assert lines[6515].strip() == "Kuudestoista runo"
    assert lines[6933].strip() == "Seitsemästoista runo"

    def words_at(line):
        body = lines[line - 1].strip()
        return [word.strip(',.!?:"').lower() for word in body.split()]

    expected = [
        (6713, A.question[:8], (2, 2, 4)), (6714, A.question[8:], (1, 2, 3, 2)),
        (6717, A.reply[:8], (2, 1, 3, 2)), (6718, A.reply[8:], (2, 2, 4)),
        (6741, B.question[:8], (2, 3, 3)), (6742, B.question[8:], (1, 2, 3, 2)),
        (6745, B.reply[:8], (2, 1, 1, 4)), (6746, B.reply[8:], (3, 3, 2)),
    ]
    for line, syllables, boundaries in expected:
        first = 0
        rejoined = []
        for width in boundaries:
            rejoined.append("".join(syllables[first:first + width]))
            first += width
        assert first == 8 and rejoined == words_at(line), (line, rejoined, words_at(line))
    assert [i for i in range(6517, 6934) if words_at(i) == ["mi", "sinun", "manalle", "saattoi"]] == [
        6695, 6714, 6742
    ]
    for exchange in EXCHANGES:
        for leg, start in enumerate(exchange.head_starts):
            assert exchange.sources()[leg][start + 3:start + 8] == units("ma nal le saat toi")
    return [lines[line - 1].strip() for line, _, _ in expected]


def forecasts_available(exchange):
    trained = {token for i, sequence in enumerate(exchange.sources())
               for token in sequence[exchange.head_starts[i]:exchange.head_starts[i] + 8]}
    return tuple((i, j, token) for i, sequence in enumerate(exchange.sources())
                 for j, token in enumerate(sequence)
                 if not exchange.head_starts[i] <= j < exchange.head_starts[i] + 8 and token in trained)


def menu_candidates(windows, exchange):
    indexes = [{mode: defaultdict(list) for mode in ("raw", "minus_index", "phase")} for _ in range(2)]
    for leg, start in enumerate(exchange.head_starts):
        for location, window in windows.items():
            first = start + 3
            stem = window[first:first + 5]
            signatures = stem, tuple((glyph - location[1] - first - j) % 83
                                     for j, glyph in enumerate(stem)), clocks.differences(stem)
            for mode, value in zip(("raw", "minus_index", "phase"), signatures):
                indexes[leg][mode][value].append(location)
    return {
        mode: {(left, right) for key, group in indexes[0][mode].items()
               for left in group for right in indexes[1][mode].get(key, ()) if left[0] != right[0]}
        for mode in ("raw", "minus_index", "phase")
    }


def direct_candidates(windows, exchange):
    counts = {"raw": set(), "minus_index": set(), "phase": set()}
    first, second = (start + 3 for start in exchange.head_starts)
    groups = defaultdict(list)
    for position, window in windows.items():
        groups[position[0]].append((position, window))
    for panel_a, panel_b in product(groups, repeat=2):
        if panel_a == panel_b:
            continue
        for a, raw in groups[panel_a]:
            v0, v1, v2, v3, v4 = raw[first:first + 5]
            for b, other in groups[panel_b]:
                w0, w1, w2, w3, w4 = other[second:second + 5]
                delta = (w0 - v0) % 83
                if (w1 - v1) % 83 != delta or (w2 - v2) % 83 != delta                         or (w3 - v3) % 83 != delta or (w4 - v4) % 83 != delta:
                    continue
                counts["phase"].add((a, b))
                if delta == 0:
                    counts["raw"].add((a, b))
                if delta == (b[1] - a[1] + second - first) % 83:
                    counts["minus_index"].add((a, b))
    return counts


def affines(exchange, pair, windows, law):
    left, right = pair
    i, j = (start + 3 for start in exchange.head_starts)
    delta = (windows[right][j] - windows[left][i]) % 83
    if law == "raw":
        return (0, 0), (0, 0)
    if law == "minus_index":
        return (left[1], 1), (right[1], 1)
    if law == "raw_phase":
        return (0, 0), (delta, 0)
    return (0, 1), ((delta + i - j) % 83, 1)


def grade(exchange, pair, windows, law, verify=False, physical=None):
    clocks_used = affines(exchange, pair, windows, law)
    observations = []
    for leg, (sequence, key, (phase, slope)) in enumerate(zip(exchange.sources(), pair, clocks_used)):
        observations.append(tuple((leg, i, token, glyph, (glyph - phase - slope * i) % 83)
                                  for i, (token, glyph) in enumerate(zip(sequence, windows[key]))))
    heads = tuple(row[i] for row, start in zip(observations, exchange.head_starts)
                  for i in range(start, start + 8))
    context = tuple(row[i] for row, start in zip(observations, exchange.head_starts)
                    for i in range(8 - start, 16 - start))
    forward, inverse = {}, {}
    conflict = screen.first_conflict(heads, forward, inverse)
    if conflict:
        result = "head", conflict, ()
    else:
        forecasts = screen.forecasts(context, forward)
        assert tuple(x[:3] for x in forecasts) == forecasts_available(exchange)
        conflict = screen.first_conflict(context, forward, inverse)
        result = ("context" if conflict else "exact"), conflict, forecasts

    if verify:
        for observations_to_check, should_match in ((heads, result[0] != "head"),
                                                    (heads + context, result[0] == "exact")):
            other = replay.first_obstruction(tuple(cell[:3] + cell[4:] for cell in observations_to_check))
            assert (other is None) == should_match
            if (not should_match and len(observations_to_check) == 16) or                     (result[0] == "context" and len(observations_to_check) == 32):
                assert other == result[1]
        if result[0] != "head":
            expected_forecasts = tuple((leg, i, token, next(anchor[4] for anchor in heads if anchor[2] == token),
                                        observations[leg][i][4]) for leg, i, token in forecasts_available(exchange))
            assert expected_forecasts == result[2]
            for leg, i, token, predicted, seen in expected_forecasts:
                panel, start = pair[leg]
                phase, slope = clocks_used[leg]
                if physical is not None:
                    _, digits, value = physical[panel][start + i]
                    assert value == int(digits, 5) == (seen + phase + slope * i) % 83
                    assert ((predicted + phase + slope * i) % 83 == value) == (predicted == seen)
        if result[0] == "exact":
            for leg, row in enumerate(observations):
                phase, slope = clocks_used[leg]
                panel, start = pair[leg]
                for _, offset, token, observed_raw, _ in row:
                    expected_key = next(item[4] for item in heads + context if item[2] == token)
                    reemission = (expected_key + phase + slope * offset) % 83
                    assert reemission == observed_raw
                    if physical is not None:
                        _, digits, value = physical[panel][start + offset]
                        assert reemission == value == int(digits, 5)
    return result


def census(windows, verify=False, physical=None):
    summaries, witness_edges, witness_rows = {}, {}, []
    for exchange in EXCHANGES:
        indexed = menu_candidates(windows, exchange)
        if verify:
            assert indexed == direct_candidates(windows, exchange)
        witness_edges[exchange.name] = set()
        for law, method in zip(LAWS, ("raw", "minus_index", "phase", "phase")):
            stage_counts = Counter()
            for pair in sorted(indexed[method]):
                result = grade(exchange, pair, windows, law, verify=verify, physical=physical)
                stage_counts[result[0]] += 1
                if result[0] == "exact":
                    assert all(predicted == observed for _, _, _, predicted, observed in result[2])
                    witness_edges[exchange.name].add(tuple(sorted(position[0] for position in pair)))
                if result[0] in ("context", "exact") and verify:
                    witness_rows.append((exchange.name, law, pair, result))
            summaries[exchange.name, law] = dict(stage_counts)
    score = sum(set(a).isdisjoint(b) for a, b in product(witness_edges["A"], witness_edges["B"]))
    return summaries, witness_rows, score


def plant(rng, trial):
    law = LAWS[trial % 4]
    exchange = EXCHANGES[trial // 4 % 2]
    question_first = trial // 8 % 2 == 0
    selected = sorted(rng.sample(ORDER, 2), key=ORDER.index, reverse=not question_first)
    pair = tuple((panel, rng.randrange(1, 10)) for panel in selected)
    raw_phases = (0, rng.randrange(1, 83)) if law.endswith("phase") else (0, 0)
    slope = int(law in ("minus_index", "index_phase"))
    phases = tuple((start * slope + phase) % 83 for (_, start), phase in zip(pair, raw_phases))
    tokens = tuple(dict.fromkeys((*exchange.question, *exchange.reply)))
    for _ in range(4096):
        chart = dict(zip(tokens, rng.sample(range(83), len(tokens))))
        emitted = tuple(tuple((chart[token] + phase + slope * i) % 83 for i, token in enumerate(source))
                        for source, phase in zip(exchange.sources(), phases))
        if all(all(a != b for a, b in zip(body, body[1:])) for body in emitted):
            break
    else:
        raise RuntimeError("Could not build no-double variant plant")

    bodies = {panel: [None] * 26 for panel in ORDER}
    for (panel, start), window in zip(pair, emitted):
        bodies[panel][start:start + 16] = window
    for body in bodies.values():
        for i, glyph in enumerate(body):
            if glyph is None:
                excluded = body[max(0, i - 1):i + 2]
                body[i] = rng.choice([rank for rank in range(83) if rank not in excluded])
    observed = clocks.catalog(bodies)
    leg, offset, _ = rng.choice(forecasts_available(exchange))
    panel, start = pair[leg]
    j = start + offset
    forbidden = bodies[panel][j - 1:j + 2]
    alternate = [(x + phases[leg] + slope * offset) % 83
                 for x in sorted(set(range(83)) - set(chart.values()))]
    bodies[panel][j] = rng.choice([x for x in alternate if x not in forbidden])
    return exchange, pair, law, observed, clocks.catalog(bodies), (leg, offset)


def controls():
    rng = random.Random(SEED)
    controls = []
    for trial in range(24):
        exchange, pair, law, first, second, change = plant(rng, trial)
        yes = grade(exchange, pair, first, law, verify=True)
        no = grade(exchange, pair, second, law, verify=True)
        all_yes, _, _ = census(first)
        all_no, _, _ = census(second)
        counts = [sum(x.get("exact", 0) for x in grades.values()) for grades in (all_yes, all_no)]
        assert no[0] == "context" and no[1][2] == change
        controls.append((exchange.name, pair, law, yes, no, counts))
    got = sum(row[3][0] == "exact" for row in controls)
    missed_negatives = sum(bool(row[5][1]) for row in controls)
    return got, missed_negatives, controls


def compact(summaries):
    return [[*key, value] for key, value in summaries.items()]


def main():
    start, begin = screen.utc(), perf_counter()
    hashes = {}
    source = source_check(hashes)
    assert [len(forecasts_available(exchange)) for exchange in EXCHANGES] == [1, 3]
    positive, false, planted = controls()
    bodies = eye_bodies(hashes)
    windows = clocks.catalog(bodies)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    menu_size = 2 * len(EXCHANGES) * len(LAWS) * sum((len(a) - 15) * (len(b) - 15)
                                                   for a, b in combinations(bodies.values(), 2))
    eye, rows, eye_score = census(windows, verify=True, physical=physical)
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        summaries, _, score = census(clocks.catalog(clocks.relabel(rng, bodies)))
        null.append([compact(summaries), score])
    tail = 1 + sum(score >= eye_score for _, score in null)
    screen.write_receipt("variants.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "source": source, "forecasts_available": {ex.name: forecasts_available(ex) for ex in EXCHANGES},
        "seed": SEED, "positive": positive, "negative_anywhere": false, "planted": planted,
        "menu_size": menu_size, "eye": compact(eye), "witnesses": rows, "eye_score": eye_score,
        "null_seed": NULL_SEED, "nulls": null, "inclusive_tail": [tail, DRAWS + 1],
        "lead": positive >= 22 and false <= 2 and eye_score > 0 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "controls", positive, false,
          "settings", menu_size, "comparison", eye_score, tail, "eye", eye)


if __name__ == "__main__":
    main()
