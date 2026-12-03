"""Frozen W169 directional transfer test and structural calibration."""
import argparse
import csv
import hashlib
import itertools
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W169"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
HELD = {"E4", "W4", "E5"}
CLASSES = ("horizontal", "vertical", "center")
ORIENTATION_CLASSES = (2, 1, 0, 1, 0)
SIGNS = tuple(itertools.product(range(3), (1, -1)))
WIDTH = 6
SCALE = 120
MISSING = Fraction(-2)
DRAWS = 399
EYE_SEEDS = (20261203169201, 20261203169202)
PLANT_SEED = 20261203169100
PLANT_DRAW_SEED = 20261203169300


@dataclass(frozen=True)
class Body:
    labels: tuple
    # Half-open body-coordinate interval of every native row pair.
    pairs: tuple


@dataclass(frozen=True)
class Passage:
    name: str
    left: str
    right: str
    a: int
    b: int
    length: int
    split: str


@dataclass(frozen=True)
class Setting:
    passage: Passage
    x: int
    y: int
    shifts: tuple

    @property
    def key(self):
        return self.passage.name, self.x, self.y

    @property
    def endpoints(self):
        row = self.passage
        return {(row.left, row.a + self.x), (row.right, row.b + self.y)}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write(name, data):
    (RESULTS / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def body_split(left, right):
    count = sum(body in HELD for body in (left, right))
    return ("train", "crossed", "held")[count]


def read_atlas():
    pattern = re.compile(
        r"^\| (P\d\d) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|"
    )
    passages = []
    for line in ATLAS.read_text().splitlines():
        match = pattern.match(line)
        if match:
            name, left, a, end_a, right, b, end_b, offset, length = match.groups()
            a, end_a, b, end_b, offset, length = map(int, (a, end_a, b, end_b, offset, length))
            assert end_a - a == end_b - b == length and b - a == offset
            passages.append(Passage(name, left, right, a, b, length, body_split(left, right)))
    assert [row.name for row in passages] == [f"P{i:02}" for i in range(1, 19)]
    return passages


def load_eye():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import triangles

    data = json.loads(MESSAGES.read_text())
    assert data["orientation_labels"] == ["center", "up", "right", "down", "left"]
    actual_csv = []
    bodies = {}
    for short in NAMES:
        name = {"E": "east", "W": "west"}[short[0]] + short[1:]
        record = data["messages"][name]
        glyphs = triangles(record["rows"])
        assert glyphs == record["trigrams"]
        labels = tuple(glyph["value"] for glyph in glyphs)
        assert list(labels) == record["values"] and labels[1] == 66
        starts = []
        for pair, group in itertools.groupby(glyphs, key=lambda g: g["row_pair"]):
            batch = list(group)
            assert pair == len(starts)
            starts.append((max(0, batch[0]["index"] - 1), batch[-1]["index"]))
        bodies[short] = Body(labels[1:], tuple(starts))
        actual_csv.extend((name, g["index"], g["row_pair"], g["type"],
                           "".join(map(str, g["digits"])), g["value"]) for g in glyphs)
    with CSV.open(newline="") as stream:
        expected_csv = [(row["message"], int(row["index"]), int(row["row_pair"]),
                         row["type"], row["digits_base5"], int(row["value"]))
                        for row in csv.DictReader(stream)]
    assert actual_csv == expected_csv
    assert sum(len(body.labels) for body in bodies.values()) == 1027
    return bodies


def band(remaining):
    return min(remaining // 24, 2)


def geometry(bodies, passages, width=WIDTH, tolerance=1):
    settings = []
    for row in passages:
        left, right = bodies[row.left], bodies[row.right]
        assert row.a + row.length <= len(left.labels) and row.b + row.length <= len(right.labels)
        for (u, u_end), (v, v_end) in itertools.product(left.pairs[1:], right.pairs[1:]):
            x, y = u - row.a, v - row.b
            if (abs(x - y) > tolerance or min(x, y) < width
                    or max(x, y) + width > row.length):
                continue
            shifts = tuple(d for d in range(
                0, min(u_end - u - 1, v_end - v - 1, row.length - width - max(x, y)) + 1
            ) if band(len(left.labels) - u - d) == band(len(left.labels) - u)
                and band(len(right.labels) - v - d) == band(len(right.labels) - v))
            assert shifts and shifts[0] == 0
            settings.append(Setting(row, x, y, shifts))
    return settings


def components(settings):
    # Shared physical starts link even when only one of the two bodies is shared.
    groups = []
    for setting in settings:
        linked = [group for group in groups if any(
            setting.endpoints & previous.endpoints for previous in group)]
        groups = [group for group in groups if group not in linked]
        groups.append([setting, *itertools.chain.from_iterable(linked)])
    return [(tuple(sorted(group, key=lambda s: s.key)),
             tuple(sorted(set.intersection(*(set(setting.shifts) for setting in group)))))
            for group in groups]


def role(label):
    return ORIENTATION_CLASSES[label // 25]


def legs(bodies, row):
    return (bodies[row.left].labels[row.a:row.a + row.length],
            bodies[row.right].labels[row.b:row.b + row.length])


def evidence(left, right, x, y, width=WIDTH, support=2):
    pairs = Counter((a, b) for i, (a, b) in enumerate(zip(left, right))
                    if not (x - width <= i < x + width or y - width <= i < y + width))
    outdegree = Counter(a for a, _ in pairs)
    indegree = Counter(b for _, b in pairs)
    return {a: b for (a, b), count in sorted(pairs.items())
            if count >= support and outdegree[a] == indegree[b] == 1}


def scan(left, right, x, y, chart, width=WIDTH):
    inverse = {b: a for a, b in chart.items()}
    blocks = [
        tuple(mapping[key] for key in labels[start:end] if key in mapping)
        for labels, cut, mapping in ((left, x, chart), (right, y, inverse))
        for start, end in ((cut - width, cut), (cut, cut + width))
    ]
    if any(not block for block in blocks):
        return None, blocks
    counts = [Counter(map(role, block)) for block in blocks]
    values = tuple(sum(
        sign * counts[i][c] * (60 // len(blocks[i]))
        for i, sign in enumerate((-1, 1, -1, 1))
    ) for c in range(3))
    return values, blocks


def row_scores(settings, options):
    rows = defaultdict(list)
    for setting in settings:
        contrasts = options[setting.key]
        if contrasts is not None:
            rows[setting.passage.name].append(contrasts)
    return {name: tuple(Fraction(sum(v[c] for v in values), SCALE * len(values))
                        for c in range(3)) for name, values in rows.items()}


def train(rows):
    if not rows:
        return None, ()
    total = tuple(sum(values[c] for values in rows.values()) / len(rows) for c in range(3))
    return max(SIGNS, key=lambda choice: choice[1] * total[choice[0]]), total


def test(rows, selected):
    if selected is None or len(rows) < 2:
        return MISSING
    c, sign = selected
    return sorted((sign * values[c] for values in rows.values()), reverse=True)[1]


def chart_groups(chart, left):
    counts = Counter(left)
    groups = defaultdict(list)
    for source, target in chart.items():
        groups[counts[source]].append((source, target))
    return tuple(tuple(sorted(items)) for _, items in sorted(groups.items()))


def reroute(groups, priority):
    return {a: b for group in groups
            for (a, _), b in zip(group, sorted((b for _, b in group), key=priority.__getitem__))}


def null_receipt(values, observed):
    tally = Counter(values)
    at_least = sum(count for score, count in tally.items() if score >= observed)
    return {"tail": [1 + at_least, DRAWS + 1], "p": (1 + at_least) / (DRAWS + 1),
            "histogram": {str(score): count for score, count in sorted(tally.items())}}


def evaluate(bodies, passages, seeds, seal=None, width=WIDTH, tolerance=1, support=2):
    all_settings = geometry(bodies, passages, width, tolerance)
    active = [s for s in all_settings if s.passage.split != "crossed"]
    learning = [s for s in active if s.passage.split == "train"]
    testing = [s for s in active if s.passage.split == "held"]
    details = {}
    programs = {}
    anchors = {}
    groups = components(active)

    def prepare(setting):
        left, right = legs(bodies, setting.passage)
        x, y = setting.x, setting.y
        chart = evidence(left, right, x, y, width, support)
        values, blocks = scan(left, right, x, y, chart, width)
        details[setting.key] = {
            "row": setting.passage.name, "split": setting.passage.split,
            "cuts_local": [x, y], "cuts_body": [setting.passage.a + x, setting.passage.b + y],
            "supported_arrows": chart, "scored_counts": list(map(len, blocks)),
            "contrasts": None if values is None else [str(Fraction(v, SCALE)) for v in values],
            "individual_shifts": setting.shifts,
        }
        programs[setting.key] = (left, right, chart_groups(chart, left))
        anchors[setting.key] = values
        return values

    for setting in learning:
        prepare(setting)
    learning_rows = row_scores(learning, anchors)
    selected, selected_totals = train(learning_rows)
    if seal is not None:
        seal(selected, selected_totals, learning_rows)
    for setting in testing:
        prepare(setting)
    testing_rows = row_scores(testing, anchors)
    observed = test(testing_rows, selected)

    shift_tables = {}
    for block, shifts in groups:
        for setting in block:
            left, right, _ = programs[setting.key]
            shift_tables[setting.key] = {}
            for delta in shifts:
                x, y = setting.x + delta, setting.y + delta
                translated_chart = evidence(left, right, x, y, width, support)
                shift_tables[setting.key][delta] = scan(
                    left, right, x, y, translated_chart, width)[0]

    names = defaultdict(set)
    for setting in active:
        _, _, strata = programs[setting.key]
        names[setting.passage.right].update(b for group in strata for _, b in group)
    domains = {name: sorted(values) for name, values in sorted(names.items())}

    def refit(options):
        return test(row_scores(testing, options), train(row_scores(learning, options))[0])

    displacement = random.Random(seeds[0])
    arrows = random.Random(seeds[1])
    shifted_scores = []
    shuffled_scores = []
    for _ in range(DRAWS):
        shifts = {}
        for block, menu in groups:
            delta = displacement.choice(menu)
            shifts.update({setting.key: shift_tables[setting.key][delta] for setting in block})
        shifted_scores.append(refit(shifts))

        priorities = {}
        for name, values in domains.items():
            ordered = values.copy()
            arrows.shuffle(ordered)
            priorities[name] = {letter: rank for rank, letter in enumerate(ordered)}
        options = {}
        for setting in active:
            left, right, strata = programs[setting.key]
            permuted = reroute(strata, priorities[setting.passage.right])
            options[setting.key] = scan(left, right, setting.x, setting.y, permuted, width)[0]
        shuffled_scores.append(refit(options))

    nulls = {"displacement": null_receipt(shifted_scores, observed),
             "arrows": null_receipt(shuffled_scores, observed)}
    return {
        "selection": choice_record(selected),
        "training_means": list(map(str, selected_totals)),
        "training_rows": {k: list(map(str, v)) for k, v in learning_rows.items()},
        "held_rows": {k: list(map(str, v)) for k, v in testing_rows.items()},
        "observed": str(observed), "nulls": nulls,
        "call": observed > 0 and all(n["tail"][0] <= 20 for n in nulls.values()),
        "settings": [details[s.key] for s in active],
        "crossed_settings": [s.key for s in all_settings if s.passage.split == "crossed"],
        "components": [{"settings": [s.key for s in block], "shifts": shifts}
                       for block, shifts in groups],
    }


def choice_record(selected):
    return None if selected is None else [CLASSES[selected[0]], selected[1]]


def plant_layout(length):
    return tuple((start, min(length, end)) for start, end
                 in [(0, 25), (25, 51), (51, 77), (77, 103), (103, 129)] if start < length)


def planted_pattern(rng, length, x, y, known_class, sign):
    # Favor the known class after a positive seam and before a negative one.
    low, high = min(x, y), max(x, y)
    core = [None] * length
    for i in range(low - WIDTH, high + WIDTH):
        side = 0 if i < x else 1
        core[i] = 3 * side + i % 3
    blank = [i for i, value in enumerate(core) if value is None]
    anchors = [key for key in range(6) for _ in range(2)]
    fillers = list(range(6, 6 + len(blank) - len(anchors)))
    while True:
        shuffled = anchors + fillers
        rng.shuffle(shuffled)
        for i, key in zip(blank, shuffled):
            core[i] = key
        if all(a != b for a, b in zip(core, core[1:])):
            break
    other = [c for c in range(3) if c != known_class]
    rng.shuffle(other)
    off = other[:1] * 2 + other[1:]
    rng.shuffle(off)
    on = [known_class] * 3
    classes = (off + on if sign == 1 else on + off)
    classes.extend(rng.randrange(3) for _ in fillers)
    return core, classes


def plant_pair(rng, core, classes):
    by_role = {c: [key for key in range(83) if role(key) == c] for c in range(3)}
    chart = {}
    for c, labels in by_role.items():
        keys = [key for key, observed in enumerate(classes) if observed == c]
        chart.update(zip(keys, rng.sample(labels, len(keys))))
    positive = tuple(chart[key] for key in core)
    shuffled = {}
    frequencies = Counter(core)
    for count in sorted(set(frequencies.values())):
        keys = sorted(key for key, frequency in frequencies.items() if frequency == count)
        images = [chart[key] for key in keys]
        rng.shuffle(images)
        shuffled.update(zip(keys, images))
    negative = tuple(shuffled[key] for key in core)
    assert Counter(positive) == Counter(negative)
    assert all(a != b for a, b in zip(positive, positive[1:]))
    assert all(a != b for a, b in zip(negative, negative[1:]))
    return positive, negative


def calibration_packets():
    rng = random.Random(PLANT_SEED)
    for index in range(16):
        known = SIGNS[index % len(SIGNS)]
        positive, negative, passages = {}, {}, []
        for j in range(7):
            left, right = f"S{j}", f"T{j}"
            t = rng.randrange(11, 15)
            u = t + rng.choice((-1, 0, 1))
            length = 34
            a, b = 51 - t, 51 - u
            core, classes = planted_pattern(rng, length, t, u, *known)
            for name, start in ((left, a), (right, b)):
                with_role, without_role = plant_pair(rng, core, classes)
                prefix = tuple((w + 1 + with_role[0]) % 83 for w in range(-start, 0))
                # Both versions get the same prefix/suffix whenever possible.
                stem = list(prefix)
                if stem[-1] in (with_role[0], without_role[0]):
                    stem[-1] = next(k for k in range(83) if
                                    k not in (stem[-2], with_role[0], without_role[0]))
                suffix0 = next(k for k in range(83) if k not in (with_role[-1], without_role[-1]))
                suffix = tuple((suffix0 + i) % 83 for i in range(105 - start - length))
                for destination, values in ((positive, with_role), (negative, without_role)):
                    labels = tuple(stem) + values + suffix
                    assert len(labels) == 105 and all(a != b for a, b in zip(labels, labels[1:]))
                    destination[name] = Body(labels, plant_layout(len(labels)))
            passages.append(Passage(f"C{j}", left, right, a, b, length,
                                    "train" if j < 3 else "held"))
        yield known, positive, negative, passages


def calibrate():
    start = time.perf_counter()
    reports = []
    positives = false = 0
    for i, (known, positive, negative, passages) in enumerate(calibration_packets()):
        seeds = (PLANT_DRAW_SEED + 4 * i, PLANT_DRAW_SEED + 4 * i + 1)
        yes = evaluate(positive, passages, seeds)
        no = evaluate(negative, passages, tuple(s + 2 for s in seeds))
        positives += yes["call"] and yes["selection"] == choice_record(known)
        false += no["call"]
        reports.append({"case": i, "expected": choice_record(known), "yes": yes, "no": no})
    result = {"finished_utc": utc(), "seconds": time.perf_counter() - start,
              "positives": positives, "false_calls": false,
              "qualified": positives >= 12 and false <= 1, "cases": reports,
              "code_sha256": digest(Path(__file__))}
    write("calibration.json", result)
    print(f"Calibration: {positives}/16 positive, {false}/16 false, {result['seconds']:.3f}s")


def eye():
    start = time.perf_counter()
    calibration = json.loads((RESULTS / "calibration.json").read_text())
    assert calibration["code_sha256"] == digest(Path(__file__))
    bodies = load_eye()
    passages = read_atlas()

    def seal(selected, means, rows):
        write("training_seal.json", {
            "utc": utc(), "selection": choice_record(selected),
            "means": list(map(str, means)),
            "training_rows": {k: list(map(str, v)) for k, v in rows.items()},
            "code_sha256": digest(Path(__file__)),
        })

    result = evaluate(bodies, passages, EYE_SEEDS, seal)
    result["finished_utc"] = utc()
    result["seconds"] = time.perf_counter() - start
    result["qualified"] = calibration["qualified"]
    result["physical"] = {name: {
        "length": len(body.labels), "pairs": body.pairs, "seams": [s for s, _ in body.pairs[1:]],
    } for name, body in bodies.items()}
    result["input_sha256"] = {str(path.relative_to(ROOT)): digest(path)
                              for path in (MESSAGES, CSV, ATLAS)}
    write("eye.json", result)
    print(f"Eye: selection={result['selection']}, held={list(result['held_rows'])}, "
          f"observed={result['observed']}, call={result['call']}, {result['seconds']:.3f}s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "eye"))
    args = parser.parse_args()
    {"calibrate": calibrate, "eye": eye}[args.stage]()
