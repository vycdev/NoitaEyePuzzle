"""Synthetic ragged-column transfer screen with separate training and grading."""

import argparse
from hashlib import sha256
from itertools import accumulate, cycle, permutations
import json
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W020"
RESULT = ROOT / "results/work/W020/result.json"
WIDTHS = (5,) * 4 + (7,) * 4
ARMS = ("positive", "permuted", "sign_reversed")


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def literal_columns(source, order):
    width = len(order)
    rows = [source[start:start + width] for start in range(0, len(source), width)]
    return [[row[col] for row in rows if col < len(row)] for col in order]


def flatten(columns):
    return [cell for column in columns for cell in column]


def literal_observation(columns):
    tape = flatten(columns)
    cuts = [(offset, tape[offset - 1][1], tape[offset][1])
            for offset in list(accumulate(map(len, columns)))[:-1]]
    return tape, cuts


def tag_links(left, right):
    right_offsets = {tag: offset for offset, (tag, _) in enumerate(right)}
    return [(offset, right_offsets[tag]) for offset, (tag, _) in enumerate(left)
            if tag in right_offsets]


def generate():
    training = []
    holdouts = []
    for case, width in enumerate(WIDTHS, start=1):
        lengths = [4 * width + remainder for remainder in (1, 2, 3)]
        suffix_len = 2 * width + 1
        prefix_lengths = [length - suffix_len for length in lengths]
        order = Random(202612030820 + case).sample(range(width), width)
        shuffled = Random(202612030920 + case).sample(range(width), width)
        tags = Random(202612031020 + case).sample(range(83), sum(prefix_lengths) + suffix_len)
        suffix = tags[-suffix_len:]
        sources = []
        start = 0
        for size in prefix_lengths:
            sources.append(list(zip(tags[start:start + size] + suffix, cycle((1, -1)))))
            start += size
        first = flatten(literal_columns(sources[0], order))
        second = flatten(literal_columns(sources[1], order))
        links = tag_links(first, second)
        assert len(links) == suffix_len
        training.append({"case": case, "width": width, "lengths": lengths[:2], "links": links})

        reversed_roles = [(tag, -role) for tag, role in sources[2]]
        holdout = {"case": case, "planted_order": order, "permuted_order": shuffled, "arms": {}}
        for name, source, read_order in zip(
            ARMS, (sources[2], sources[2], reversed_roles), (order, shuffled, order)
        ):
            tape, cuts = literal_observation(literal_columns(source, read_order))
            pairs = tag_links(first, tape)
            assert len(pairs) == suffix_len and len(cuts) == width - 1
            holdout["arms"][name] = {"links": pairs, "cuts": cuts}
        holdouts.append(holdout)
    write(GENERATED / "training.json", training)
    write(GENERATED / "holdouts.json", holdouts)


def column_geometry(length, order):
    width = len(order)
    full_rows, remainder = divmod(length, width)
    heights = [full_rows + (col < remainder) for col in range(width)]
    starts = [0] * width
    offset = 0
    for col in order:
        starts[col] = offset
        offset += heights[col]
    return heights, starts


def emitted_coordinates(order, heights):
    return [(row, col) for col in order for row in range(heights[col])]


def advance(row, col, width, displacement):
    carry, next_col = divmod(col + displacement, width)
    return row + carry, next_col


def supports_training(order, lengths, links):
    left = emitted_coordinates(order, column_geometry(lengths[0], order)[0])
    right = emitted_coordinates(order, column_geometry(lengths[1], order)[0])
    width = len(order)
    return all(advance(*left[a], width, 1) == right[b] for a, b in links)


def predict_holdout(order, first_length):
    width = len(order)
    _, first_starts = column_geometry(first_length, order)
    heights, starts = column_geometry(first_length + 2, order)
    pairs = []
    for source_index in range(first_length - (2 * width + 1), first_length):
        row, col = divmod(source_index, width)
        next_row, next_col = advance(row, col, width, 2)
        assert next_row < heights[next_col]
        pairs.append((first_starts[col] + row, starts[next_col] + next_row))

    cuts = []
    for left, right in zip(order, order[1:]):
        last_role = (-1) ** (heights[left] - 1 + left)
        first_role = (-1) ** right
        cuts.append((starts[right], last_role, first_role))
    return {"order": order, "links": sorted(pairs), "cuts": cuts}


def train():
    training_path = GENERATED / "training.json"
    predictions = []
    for entry in read(training_path):
        scanned = 0
        survivors = []
        for order in permutations(range(entry["width"])):
            scanned += 1
            if supports_training(order, entry["lengths"], entry["links"]):
                survivors.append(predict_holdout(order, entry["lengths"][0]))
        predictions.append({"case": entry["case"], "scanned": scanned, "survivors": survivors})
    write(GENERATED / "predictions.json", {"training": pin(training_path), "cases": predictions})


def literal_survivors(entry):
    first, second = map(range, entry["lengths"])
    survivors = []
    for order in permutations(range(entry["width"])):
        left = flatten(literal_columns(first, order))
        right = flatten(literal_columns(second, order))
        if all(right[b] - left[a] == 1 for a, b in entry["links"]):
            survivors.append(list(order))
    return survivors


def score(survivors, target):
    links = bool(survivors) and all(model["links"] == target["links"] for model in survivors)
    cuts = bool(survivors) and all(model["cuts"] == target["cuts"] for model in survivors)
    cut_offsets = [cut[0] for cut in target["cuts"]]
    offsets = bool(survivors) and all(
        [cut[0] for cut in model["cuts"]] == cut_offsets for model in survivors
    )
    return {"pass": links and cuts, "links": links, "cut_offsets": offsets, "signed_cuts": cuts}


def grade():
    training_path = GENERATED / "training.json"
    prediction_path = GENERATED / "predictions.json"
    holdout_path = GENERATED / "holdouts.json"
    training = read(training_path)
    predictions = read(prediction_path)
    assert predictions["training"] == pin(training_path)
    holdouts = read(holdout_path)
    assert len(training) == len(predictions["cases"]) == len(holdouts) == len(WIDTHS)

    cases = []
    for entry, fitted, held in zip(training, predictions["cases"], holdouts):
        assert entry["case"] == fitted["case"] == held["case"]
        survivors = fitted["survivors"]
        orders = [model["order"] for model in survivors]
        arms = {name: score(survivors, held["arms"][name]) for name in ARMS}
        cases.append({
            "case": entry["case"], "width": entry["width"], "scanned": fitted["scanned"],
            "surviving_orders": orders, "planted_order": held["planted_order"],
            "permuted_order": held["permuted_order"],
            "literal_sieve_agrees": orders == literal_survivors(entry),
            "training_links": len(entry["links"]),
            "holdout_links": len(held["arms"]["positive"]["links"]),
            "holdout_cuts": held["arms"]["positive"]["cuts"],
            "arms": arms,
        })

    counts = {name: {metric: sum(case["arms"][name][metric] for case in cases)
                     for metric in ("pass", "links", "cut_offsets", "signed_cuts")} for name in ARMS}
    total_scanned = sum(case["scanned"] for case in cases)
    replay_ok = total_scanned == 20640 and all(
        case["literal_sieve_agrees"] and case["planted_order"] in case["surviving_orders"]
        for case in cases
    )
    controls_ok = all(counts[name]["pass"] <= 1 for name in ARMS[1:])
    verdict = "UNCLEAR"
    if replay_ok and controls_ok:
        verdict = "SIGNAL" if counts["positive"]["pass"] >= 6 else "NOTHING"
    return {
        "verdict": verdict, "cases": cases, "counts": counts, "orders_scanned": total_scanned,
        "literal_sieve_pass": replay_ok,
        "pins": {str(path.relative_to(ROOT)): pin(path) for path in (
            Path(__file__).resolve(), GENERATED / "protocol.md", training_path,
            prediction_path, holdout_path,
        )},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "train", "grade"))
    args = parser.parse_args()
    GENERATED.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    if args.stage == "generate":
        generate()
    elif args.stage == "train":
        train()
    else:
        result = grade()
        result["grade_seconds"] = perf_counter() - started
        RESULT.parent.mkdir(parents=True, exist_ok=True)
        write(RESULT, result)
        print(json.dumps(result["counts"]))
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")


if __name__ == "__main__":
    main()
