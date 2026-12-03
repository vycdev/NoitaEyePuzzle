"""W108's fixed two-window affine join screen. Uses only synthetic trajectories."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
import signal
import sys
from time import perf_counter
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
BOOK_DIR = ROOT / "data/reference_texts"
RESULT_DIR = ROOT / "results/work/W108"
GENERATED_DIR = ROOT / "generated/work_W108"
sys.path.insert(0, str(ROOT / "scripts/work/W017"))
from affine_quote_moves import FIELD, anchor_order  # noqa: E402


TRAIN = 24
LENGTH = 32
MOVES = (0, 1, 2)
LOCAL_CAP = 10_000
ALT_COUNT = 15
PROPOSAL_CAP = 32
BOOKS = {
    "EN": (
        "kalevala_english_pg5186.txt",
        "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    ),
    "FI": (
        "kalevala_finnish_pg7000.txt",
        "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ",
    ),
}
EN_HEADINGS = ("XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI")
FI_HEADINGS = (
    "Yhdestoista", "Kahdestoista", "Kolmastoista", "Neljästoista", "Viidestoista",
    "Kuudestoista", "Seitsemästoista", "Kahdeksastoista", "Yhdeksästoista",
    "Kahdeskymmenes", "Yhdeskolmatta",
)


@dataclass(frozen=True)
class Window:
    rune: int
    start: int
    line: int
    moves: tuple
    path: tuple

    @property
    def edges(self):
        return tuple(zip(self.moves[:TRAIN], self.path[:TRAIN], self.path[1:TRAIN + 1]))

    @property
    def labels(self):
        return anchor_order(self.edges)


@dataclass(frozen=True)
class Model:
    coordinates: dict
    offsets: dict


@dataclass(frozen=True)
class Plant:
    edition: str
    case: int
    proposals: int
    seeds: dict
    chart: tuple
    slopes: tuple
    offsets: tuple
    windows: tuple


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def seed(*parts):
    return int.from_bytes(sha256("/".join(map(str, ("W108", *parts))).encode("ascii")).digest(), "big")


def read_book(edition):
    filename, digest, alphabet = BOOKS[edition]
    raw = (BOOK_DIR / filename).read_bytes()
    assert sha256(raw).hexdigest() == digest
    lines = unicodedata.normalize("NFC", raw.decode("utf-8")).splitlines()
    headings = [f"RUNE {name}." for name in EN_HEADINGS] if edition == "EN" else [
        f"{name} runo" for name in FI_HEADINGS
    ]
    heading_index = [next(i for i, line in enumerate(lines) if line.strip() == heading)
                     for heading in headings]
    assert heading_index == sorted(set(heading_index))
    runes = {}
    for rune, (lo, hi) in enumerate(zip(heading_index, heading_index[1:]), 11):
        lo += 1
        if edition == "EN":
            lo = next(i for i in range(lo, hi) if lines[i].strip()) + 1
        runes[rune] = [
            (alphabet.index(letter) % 3, i + 1)
            for i in range(lo, hi)
            for letter in lines[i].upper() if letter in alphabet
        ]
    return runes


def start_pool(runes):
    return [(rune, start) for rune, letters in runes.items() for start in range(len(letters) - LENGTH + 1)]


def without_overlaps(pool, rune, start):
    return [at for at in pool if at[0] != rune or abs(at[1] - start) >= LENGTH]


def encode_source(runes, at, start, chart, slopes, offsets):
    rune, index = at
    chunk = runes[rune][index:index + LENGTH]
    moves = tuple(move for move, _ in chunk)
    state = start
    path = [chart[state]]
    for move in moves:
        state = (slopes[move] * state + offsets[move]) % FIELD
        path.append(chart[state])
    return Window(rune, index, chunk[0][1], moves, tuple(path))


def draw_case(edition, case, runes, pool, arm="base", proposal_cap=PROPOSAL_CAP):
    seeds = {name: seed(arm, edition, case, name) for name in ("source", "chart", "moves", "reset")}
    rng = {name: random.Random(value) for name, value in seeds.items()}
    for proposal in range(1, proposal_cap + 1):
        left_at = rng["source"].choice(pool)
        right_at = rng["source"].choice(without_overlaps(pool, *left_at))
        chart = list(range(FIELD))
        rng["chart"].shuffle(chart)
        slopes = tuple(rng["moves"].sample(range(1, FIELD), len(MOVES)))
        offsets = tuple(rng["moves"].randrange(FIELD) for _ in MOVES)
        windows = tuple(encode_source(runes, at, rng["reset"].randrange(FIELD), chart, slopes, offsets)
                        for at in (left_at, right_at))
        if len(set(windows[0].labels) & set(windows[1].labels)) >= 3:
            return Plant(edition, case, proposal, seeds, tuple(chart), slopes, offsets, windows)
    return None


def normalize(model, anchors, slopes):
    low, high = map(model.coordinates.__getitem__, anchors)
    scale = pow((high - low) % FIELD, -1, FIELD)
    return transform(model, scale, -scale * low, slopes)


def transform(model, scale, shift, slopes):
    return Model(
        {glyph: (scale * coordinate + shift) % FIELD for glyph, coordinate in model.coordinates.items()},
        {move: (scale * offset + (1 - slopes[move]) * shift) % FIELD
         for move, offset in model.offsets.items()},
    )


def truth_model(plant, window):
    model = Model(
        {glyph: plant.chart.index(glyph) for glyph in window.labels},
        {move: plant.offsets[move] for move in sorted(set(window.moves[:TRAIN]))},
    )
    return normalize(model, window.labels[:2], plant.slopes)


def rref(rows, width):
    """Return one point and the free-column basis, or None for inconsistency."""
    pivots = []
    for column in range(width):
        level = len(pivots)
        pivot_at = next((i for i in range(level, len(rows)) if rows[i][column]), None)
        if pivot_at is None:
            continue
        rows[level], rows[pivot_at] = rows[pivot_at], rows[level]
        inverse = pow(rows[level][column], -1, FIELD)
        pivot = [value * inverse % FIELD for value in rows[level]]
        rows[level] = pivot
        for i, row in enumerate(rows):
            if i != level and row[column]:
                factor = row[column]
                rows[i] = [(x - factor * y) % FIELD for x, y in zip(row, pivot)]
        pivots.append(column)
    if any(row[-1] for row in rows[len(pivots):]):
        return None
    point = [0] * width
    for row, column in zip(rows, pivots):
        point[column] = row[-1]
    basis = []
    for free in (j for j in range(width) if j not in pivots):
        vector = [0] * width
        vector[free] = 1
        for row, column in zip(rows, pivots):
            vector[column] = -row[free] % FIELD
        basis.append(vector)
    return point, basis


def local_space(window, slopes):
    labels = window.labels
    moves = sorted(set(window.moves[:TRAIN]))
    glyph_col = {glyph: index for index, glyph in enumerate(labels)}
    move_col = {move: len(labels) + index for index, move in enumerate(moves)}
    width = len(labels) + len(moves)
    rows = []
    for move, source, target in window.edges:
        row = [0] * (width + 1)
        row[glyph_col[target]] = 1
        row[glyph_col[source]] = (row[glyph_col[source]] - slopes[move]) % FIELD
        row[move_col[move]] = FIELD - 1
        rows.append(row)
    for value, glyph in enumerate(labels[:2]):
        row = [0] * (width + 1)
        row[glyph_col[glyph]], row[-1] = 1, value
        rows.append(row)
    return labels, moves, rref(rows, width)


def coefficient_steps(basis):
    for support_size in range(len(basis) + 1):
        for indices in combinations(range(len(basis)), support_size):
            for scalars in product(range(1, FIELD), repeat=support_size):
                yield tuple((basis[i], scalar) for i, scalar in zip(indices, scalars))


def model_vectors(point, basis):
    for terms in coefficient_steps(basis):
        yield len(terms), [(value + sum(direction[j] * scale for direction, scale in terms)) % FIELD
                           for j, value in enumerate(point)]


def verified(model, window, slopes):
    return (
        len(set(model.coordinates.values())) == len(model.coordinates)
        and all((slopes[move] * model.coordinates[source] + model.offsets[move]) % FIELD
                == model.coordinates[target] for move, source, target in window.edges)
    )


def local_menu(window, slopes, truth):
    labels, moves, space = local_space(window, slopes)
    assert space is not None
    assert verified(truth, window, slopes)
    point, basis = space
    alternate = []
    counts = Counter()
    stop = "exhausted"
    for support, vector in model_vectors(point, basis):
        if support > 1 and len(alternate) == ALT_COUNT:
            stop = "menu_full"
            break
        if counts["examined"] == LOCAL_CAP:
            stop = "cap"
            break
        counts["examined"] += 1
        counts["zero_or_one"] += support <= 1
        if len(set(vector[:len(labels)])) != len(labels):
            continue
        counts["injective_examined"] += 1
        model = Model(dict(zip(labels, vector)), dict(zip(moves, vector[len(labels):])))
        assert verified(model, window, slopes)
        if model != truth and len(alternate) < ALT_COUNT:
            alternate.append(model)
    assert counts["zero_or_one"] == 1 + (FIELD - 1) * len(basis) or stop == "cap"
    return [truth, *alternate], {"nullity": len(basis), "stop": stop, **counts}


def join(left, right, shared, slopes):
    first, second = shared[:2]
    left_first, right_first = left.coordinates[first], right.coordinates[first]
    scale = ((left.coordinates[second] - left_first)
             * pow((right.coordinates[second] - right_first) % FIELD, -1, FIELD)) % FIELD
    shift = (left_first - scale * right_first) % FIELD
    converted = transform(right, scale, shift, slopes)
    if any(left.coordinates[g] != converted.coordinates[g] for g in shared[2:]):
        return "shared", None
    coordinates = {**left.coordinates, **converted.coordinates}
    if len(set(coordinates.values())) != len(coordinates):
        return "collision", None
    if any(left.offsets[m] != converted.offsets[m] for m in left.offsets.keys() & converted.offsets.keys()):
        return "offset", None
    return "survives", Model(coordinates, {**left.offsets, **converted.offsets})


def alias_right(windows, menus, shared):
    victim = shared[-1]
    replacement = min(set(range(FIELD)) - set(windows[0].labels) - set(windows[1].labels))
    right = windows[1]
    changed = Window(right.rune, right.start, right.line, right.moves,
                     tuple(replacement if glyph == victim else glyph for glyph in right.path[:TRAIN + 1]))
    models = [Model({(replacement if g == victim else g): x for g, x in model.coordinates.items()},
                    model.offsets) for model in menus[1]]
    return changed, models, (victim, replacement)


def evaluate_pairs(windows, menus, slopes):
    shared = [glyph for glyph in windows[0].labels if glyph in windows[1].labels]
    counts = Counter()
    decisions = []
    survivors = []
    for i, left in enumerate(menus[0]):
        for j, right in enumerate(menus[1]):
            status, united = join(left, right, shared, slopes)
            decisions.append(status)
            if i or j:
                counts[status] += 1
            if united is not None:
                assert all(verified(united, window, slopes) for window in windows)
                survivors.append(united)
    return survivors, {"shared": shared, "wrong_counts": dict(counts), "decisions": decisions,
                       "true_status": decisions[0]}


def prediction(model, window, slopes):
    state = model.coordinates[window.path[TRAIN]]
    by_coordinate = {coord: glyph for glyph, coord in model.coordinates.items()}
    emitted = []
    for move in window.moves[TRAIN:]:
        if move not in model.offsets:
            emitted.extend([None] * (LENGTH - TRAIN - len(emitted)))
            break
        state = (slopes[move] * state + model.offsets[move]) % FIELD
        emitted.append(by_coordinate.get(state))
    return emitted


def consensus(models, window, slopes):
    if not models:
        return [None] * (LENGTH - TRAIN)
    predictions = [prediction(model, window, slopes) for model in models]
    return [choices[0] if len(set(choices)) == 1 else None for choices in zip(*predictions)]


def oracle(plant, names):
    return Model({glyph: plant.chart.index(glyph) for glyph in names},
                 {move: plant.offsets[move] for window in plant.windows for move in window.moves[:TRAIN]})


def predict_case(plant):
    windows, slopes = plant.windows, plant.slopes
    local = [local_menu(window, slopes, truth_model(plant, window)) for window in windows]
    menus, work = zip(*local)
    survivors, joined = evaluate_pairs(windows, menus, slopes)
    changed, decoy_models, alias = alias_right(windows, menus, joined["shared"])
    assert all(verified(model, changed, slopes) for model in decoy_models)
    # Renaming preserves chronological anchor positions, including when a right anchor is renamed.
    assert all(tuple(model.coordinates[g] for g in changed.labels[:2]) == (0, 1)
               for model in decoy_models)
    _, decoy = evaluate_pairs((windows[0], changed), (menus[0], decoy_models), slopes)
    training_names = set(windows[0].labels) | set(windows[1].labels)
    return {
        "case": plant.case,
        "edition": plant.edition,
        "menus": [[asdict(model) for model in menu] for menu in menus],
        "search": work,
        "joined": joined,
        "decoy": {**decoy, "alias": alias},
        "predictions": [consensus(survivors, window, slopes) for window in windows],
        "training_chart_ceiling": [prediction(oracle(plant, training_names), window, slopes) for window in windows],
        "full_chart_ceiling": [prediction(oracle(plant, plant.chart), window, slopes) for window in windows],
    }


def grade_case(plant, result):
    by_window = []
    for i, (window, predictions) in enumerate(zip(plant.windows, result["predictions"])):
        target = window.path[TRAIN + 1:]
        by_window.append({
            "correct": sum(y == goal for y, goal in zip(predictions, target)),
            "errors": sum(y is not None and y != goal for y, goal in zip(predictions, target)),
            "own_repeats": sum(y in window.labels for y in predictions),
            "cross_window": sum(y in plant.windows[1 - i].labels and y not in window.labels for y in predictions),
            "training_ceiling": sum(y == goal for y, goal in zip(result["training_chart_ceiling"][i], target)),
            "full_ceiling": sum(y == goal for y, goal in zip(result["full_chart_ceiling"][i], target)),
        })
    return {**result, "plant": asdict(plant), "grade": by_window}


def summarize(results, undrawn):
    wrong = Counter()
    for case in results:
        wrong.update(case["joined"]["wrong_counts"])
    total = sum(wrong.values())
    pruned = total - wrong["survives"]
    passes = sum(sum(w["correct"] for w in case["grade"]) >= 4
                 and not any(w["errors"] for w in case["grade"]) for case in results)
    true = sum(case["joined"]["true_status"] == "survives" for case in results)
    missing_wrong = [(case["edition"], case["case"]) for case in results if not case["joined"]["wrong_counts"]]
    caps = [(case["edition"], case["case"]) for case in results
            if any(window["stop"] == "cap" for window in case["search"])]
    verdict = "NOTHING"
    if undrawn or caps or missing_wrong:
        verdict = "UNCLEAR"
    elif true == 8 and 4 * pruned >= 3 * total and passes >= 6:
        verdict = "TOOL"
    return {"true_survived": true, "wrong_pruned": pruned, "wrong_total": total,
            "holdout_passes": passes, "missing_wrong": missing_wrong, "proposal_exhausted": undrawn,
            "local_caps": caps, "verdict": verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    plants = []
    undrawn = []
    for edition in BOOKS:
        runes = read_book(edition)
        pool = start_pool(runes)
        for case in range(4):
            plant = draw_case(edition, case, runes, pool)
            if plant is None:
                undrawn.append((edition, case))
                continue
            plants.append(plant)
            for window in plant.windows:
                pool = without_overlaps(pool, window.rune, window.start)
    predicted = [predict_case(plant) for plant in plants]
    # This file seals the submitted menu predictions before withheld glyphs are graded.
    sealed = GENERATED_DIR / "baseline_predictions.json"
    dump(sealed, [{key: row[key] for key in ("case", "edition", "predictions")} for row in predicted])
    result = [grade_case(plant, prediction) for plant, prediction in zip(plants, predicted)]
    receipt = {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "prediction_sha256": sha256(sealed.read_bytes()).hexdigest(), "python": sys.version.split()[0],
               "runtime_seconds": perf_counter() - started, "field": FIELD, "cases": result,
               "summary": summarize(result, undrawn)}
    path = RESULT_DIR / "baseline.json"
    dump(path, receipt)
    print(json.dumps(receipt["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
