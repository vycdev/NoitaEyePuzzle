"""Use the printed context to test separate, injective syllable charts."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, load_text
from scripts.work.W306 import distance, sampling
from scripts.work.W318 import replay, screen

SEED = 3186443
NULL_SEED = 318644199
DRAWS = 199
QUESTION_BEFORE = (
    (6429, "il man äi tit tä pa hat ta", (2, 3, 3)),
    (6430, "ka ta lat ta kan ta jat ta", (4, 4)),
    (6431, "sa no nyt poi ka ni po loi nen", (2, 1, 3, 3)),
    (6432, "ker ro kor vin kuul lak se ni", (2, 2, 4)),
)
REPLY_BEFORE = (
    (6435, "sa noi lie to lem min käi nen", (2, 2, 4)),
    (6436, "vas ta e li äi til len sä", (4, 4)),
    (6437, "mär kä hat tu kar jan pai men", (4, 4)),
    (6438, "un ta mo lan um pi sil mä", (4, 4)),
)
REPLY_AFTER = (
    (6441, "ve si kyyn ve es tä nos ti", (3, 3, 2)),
    (6442, "la po kyyn on lai ne hes ta", (3, 1, 4)),
    (6443, "vas ten vai vais ta mi nu a", (2, 3, 3)),
)


@dataclass(frozen=True)
class Shape:
    depth: int
    leg: int
    syllables: tuple
    origin: int

    def forecast_positions(self):
        names = set(self.syllables[self.origin:self.origin + 16])
        return tuple(j for j, token in enumerate(self.syllables) if token in names
                     and not self.origin <= j < self.origin + 16)


def assemble(lines):
    return tuple(token for _, line, _ in lines for token in line.split())


def shapes():
    for depth in (2, 4):
        for leg, before in enumerate((QUESTION_BEFORE, REPLY_BEFORE)):
            prefix = assemble(before[-depth:])
            ending = assemble(REPLY_AFTER) if leg == 1 else ()
            yield Shape(depth, leg, prefix + tuple(replay.SOURCES[leg]) + ending, len(prefix))


def source_check(hashes):
    lines = load_text(screen.SOURCE, hashes).splitlines()
    for line, writing, boundaries in QUESTION_BEFORE + REPLY_BEFORE + REPLY_AFTER:
        letters = lines[line - 1].strip().lower().replace("'", "")
        words = [word.strip(',.;!?:"') for word in letters.split()]
        tokens = writing.split()
        i = 0
        restored = []
        for n in boundaries:
            restored.append("".join(tokens[i:i + n]))
            i += n
        assert restored == words and i == len(tokens), (line, restored, words)
    for shape in shapes():
        forecast_types = [shape.syllables[j] for j in shape.forecast_positions()]
        assert forecast_types == (["lan", "ti", "ne", "mi"] if shape.leg else [])


def verdict(shape, observed):
    i = shape.origin
    core = observed[i:i + 16]
    if len(set(core)) < 16:
        return "core", ()
    known = dict(zip(shape.syllables[i:i + 16], core))
    predictions = tuple((j, token, known[token], observed[j])
                        for j, token in enumerate(shape.syllables) if token in known
                        and not i <= j < i + 16)
    cells = set(zip(shape.syllables, observed))
    forward = len(cells) == len(set(shape.syllables))
    inverse = len(cells) == len(set(observed))
    if not forward:
        return "forward", predictions
    if not inverse:
        return "inverse", predictions
    return "exact", predictions


def signature(sequence):
    first = {}
    return tuple(first.setdefault(x, i) for i, x in enumerate(sequence))


def independent(shape, observed, result, physical=None, law=None, location=None):
    stage, predictions = result
    i = shape.origin
    if stage == "core":
        assert signature(observed[i:i + 16]) != tuple(range(16))
        return
    assert len(set(observed[i:i + 16])) == 16
    expected = signature(shape.syllables)
    actual = signature(observed)
    assert (expected == actual) == (stage == "exact")
    groups = defaultdict(list)
    for t, rank in zip(shape.syllables, observed):
        groups[t].append(rank)
    assert (stage == "forward") == any(len(set(group)) != 1 for group in groups.values())
    oracle = tuple((j, shape.syllables[j], observed[i + replay.SOURCES[shape.leg].index(shape.syllables[j])], observed[j])
                   for j in shape.forecast_positions())
    assert oracle == predictions
    if physical is not None:
        panel, start = location
        for j, _, expected_rank, seen in oracle:
            index = start + j
            _, digits, value = physical[panel][index]
            predicted_glyph = (expected_rank + index) % 83 if law == "minus_index" else expected_rank
            assert value == int(digits, 5)
            assert (predicted_glyph == value) == (expected_rank == seen)
    if stage == "exact":
        for j, anchor in enumerate(expected):
            assert observed[j] == observed[anchor]
            if physical is not None:
                panel, start = location
                index = start + j
                _, digits, value = physical[panel][index]
                chart_rank = observed[anchor]
                raw = (chart_rank + index) % 83 if law == "minus_index" else chart_rank
                assert value == raw == int(digits, 5)


def context_menu(bodies, verify=False, physical=None, compute_distance=False):
    summaries, exact, nearest = {}, {}, {}
    for law in screen.LAWS:
        normalized = {
            panel: tuple((rank - j) % 83 if law == "minus_index" else rank for j, rank in enumerate(body))
            for panel, body in bodies.items()
        }
        for shape in shapes():
            key = law, shape.depth, shape.leg
            counts = Counter()
            exact[key] = []
            all_windows = []
            for panel, sequence in normalized.items():
                for j in range(len(sequence) - len(shape.syllables) + 1):
                    location = panel, j
                    observed = sequence[j:j + len(shape.syllables)]
                    result = verdict(shape, observed)
                    if verify:
                        independent(shape, observed, result, physical, law, location)
                    stage, forecasts = result
                    counts["windows"] += 1
                    counts[stage] += 1
                    if stage != "core" and forecasts:
                        counts[f"forecasts_matched_{sum(x == y for _, _, x, y in forecasts)}"] += 1
                    if stage == "exact":
                        exact[key].append(location)
                    if compute_distance:
                        all_windows.append((location, observed))
            summaries[key] = counts
            if compute_distance:
                nearest[key] = min_edits(shape, all_windows)

    pairs, witnesses = set(), []
    for law, depth in product(screen.LAWS, (2, 4)):
        for question, reply in product(exact[law, depth, 0], exact[law, depth, 1]):
            if question[0] != reply[0]:
                pairs.add(tuple(sorted((question[0], reply[0]))))
                witnesses.append((law, depth, question, reply))
    cardinality = screen.matched_pairs(pairs)
    assert cardinality == replay.matching(pairs)
    return summaries, exact, nearest, witnesses, cardinality


def min_edits(shape, windows):
    ids = {token: i for i, token in enumerate(dict.fromkeys(shape.syllables))}
    n = len(ids)
    labels = tuple(ids[token] for token in shape.syllables)
    length = len(labels)
    bounds = defaultdict(list)
    for location, observed in windows:
        counts = Counter(zip(labels, observed))
        best_per_tag, best_per_rank = [0] * n, [0] * 83
        for (tag, rank), weight in counts.items():
            best_per_tag[tag] = max(weight, best_per_tag[tag])
            best_per_rank[rank] = max(weight, best_per_rank[rank])
        bound = length - min(sum(best_per_tag), sum(best_per_rank))
        bounds[bound].append((location, counts, observed))
    best = length
    optima, evaluated = [], 0
    for bound in sorted(bounds):
        if bound > best:
            break
        for location, counts, observed in bounds[bound]:
            retained, chart = distance.match(n, counts)
            assert retained == distance.independent_match(counts, n)
            found = length - retained
            assert found >= bound
            edits = tuple(j for j, tag in enumerate(labels) if chart[tag] != observed[j])
            assert len(edits) == found
            evaluated += 1
            if found < best:
                optima.clear()
                best = found
            if found == best:
                optima.append(location)
    assert evaluated == sum(len(group) for lower, group in bounds.items() if lower <= best)
    return {"minimum": best, "locations": optima, "solved": evaluated,
            "lower_bound_distribution": {k: len(v) for k, v in sorted(bounds.items())}}


def plants():
    rng = random.Random(SEED)
    by_role = {(shape.depth, shape.leg): shape for shape in shapes()}
    results = []
    for trial in range(24):
        depth = 2 if trial % 2 == 0 else 4
        law = screen.LAWS[trial // 2 % 2]
        carriers = {panel: [None] * 115 for panel in ORDER}
        locations, sizes = [], []
        for leg, panel in enumerate(rng.sample(ORDER, 2)):
            shape = by_role[depth, leg]
            start = rng.randint(1, 115 - len(shape.syllables) - 1)
            tokens = tuple(dict.fromkeys(shape.syllables))
            for _ in range(4096):
                chart = dict(zip(tokens, rng.sample(range(83), len(tokens))))
                ranks = [((chart[token] + start + j) % 83 if law == "minus_index" else chart[token])
                         for j, token in enumerate(shape.syllables)]
                if all(a != b for a, b in zip(ranks, ranks[1:])):
                    break
            else:
                raise RuntimeError("Could not build a context plant")
            carriers[panel][start:start + len(ranks)] = ranks
            locations.append((panel, start))
            sizes.append(len(tokens))
        for body in carriers.values():
            for i, raw in enumerate(body):
                if raw is None:
                    forbidden = body[max(0, i - 1):i + 2]
                    body[i] = rng.choice([rank for rank in range(83) if rank not in forbidden])
        positive = {panel: tuple(body) for panel, body in carriers.items()}
        reply, start = locations[1]
        shape = by_role[depth, 1]
        j = shape.forecast_positions()[(trial // 4 + trial % 4) % 4]
        i = start + j

        def normal(location):
            panel, anchor = location
            width = len(shape.syllables)
            return tuple((glyph - anchor - k) % 83 if law == "minus_index" else glyph
                         for k, glyph in enumerate(carriers[panel][anchor:anchor + width]))

        normalized = normal(locations[1])
        unused = sorted(set(range(83)) - set(normalized))
        assert len(set(normalized)) == sizes[1]
        candidates = [((glyph + i) % 83 if law == "minus_index" else glyph) for glyph in unused]
        carriers[reply][i] = rng.choice([glyph for glyph in candidates
                                        if glyph not in carriers[reply][i - 1:i + 2]])
        altered = normal(locations[1])
        changed_grade = verdict(shape, altered)
        independent(shape, altered, changed_grade)
        assert changed_grade[0] == "forward"
        assert sum(p != a for _, _, p, a in changed_grade[1]) == 1
        assert min_edits(shape, [(locations[1], altered)])["minimum"] == 1
        negative = {panel: tuple(body) for panel, body in carriers.items()}
        for packet in (positive, negative):
            assert all(all(a != b for a, b in zip(body, body[1:])) for body in packet.values())
        _, _, _, yes, _ = context_menu(positive)
        _, _, _, no, _ = context_menu(negative)
        nominated = (law, depth, *locations)
        assert nominated in yes and not no
        results.append((nominated, j, shape.syllables[j], changed_grade[1], len(yes), len(no)))
    return results


def main():
    start, begin = screen.utc(), perf_counter()
    hashes = {}
    source_check(hashes)
    planted = plants()
    bodies = eye_bodies(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    eye, exact, nearest, witnesses, score = context_menu(
        bodies, verify=True, physical=physical, compute_distance=True
    )
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        packets = {panel: sampling.euler_reorder(body, rng) for panel, body in bodies.items()}
        stats, _, _, _, value = context_menu(packets)
        null.append([value, [[*key, info["exact"]] for key, info in stats.items()]])
    inclusive = 1 + sum(value >= score for value, _ in null)
    screen.write_receipt("context.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "plant_seed": SEED, "plants": planted, "laws": screen.LAWS,
        "windows": [[*key, counts] for key, counts in eye.items()],
        "exact": [[*key, values] for key, values in exact.items()],
        "nearest": [[*key, result] for key, result in nearest.items()],
        "eye_witnesses": witnesses, "eye_score": score, "null_seed": NULL_SEED, "nulls": null,
        "inclusive_tail": [inclusive, DRAWS + 1],
        "lead": score >= 2 and inclusive / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "eye", eye,
          "edit", {key: value["minimum"] for key, value in nearest.items()}, "tail", inclusive)


if __name__ == "__main__":
    main()
