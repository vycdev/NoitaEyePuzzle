"""Score literal closing agreement against a fixed middle window."""

import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W048/windows.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTHS = (8, 12, 16)
PRIMARY = 12
SUFFIX_START = 24
DRAWS = 399
PAIRS = tuple(combinations(range(len(NAMES)), 2))


def repeat_free(body):
    return all(left != right for left, right in zip(body, body[1:]))


def read_eye_bodies():
    rows = {name: [] for name in NAMES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            rows[row["message"]].append((int(row["index"]), int(row["value"])))
    bodies = []
    for name, length in zip(NAMES, LENGTHS):
        indexed = sorted(rows[name])
        assert [index for index, _ in indexed] == list(range(length + 1)), name
        body = [value for _, value in indexed[1:]]
        assert body[0] == 66 and repeat_free(body), name
        bodies.append(body)
    assert len({value for body in bodies for value in body}) == 83
    return bodies


def synthetic_body(rng, length):
    body = [rng.randrange(83)]
    for _ in range(length - 1):
        value = rng.randrange(82)
        body.append(value + int(value >= body[-1]))
    return body


def window_start(body, width, anchor):
    if anchor == "end":
        return len(body) - width
    return len(body) // 2 - width // 2


def build_controls():
    rng = Random(48001)
    block = rng.sample(range(83), PRIMARY)
    for attempt in range(1, 1001):
        base = [synthetic_body(rng, length) for length in LENGTHS]
        planted = {}
        for anchor in ("end", "middle"):
            planted[anchor] = []
            for body in base:
                start = window_start(body, PRIMARY, anchor)
                planted[anchor].append(body[:start] + block + body[start + PRIMARY:])
        if all(repeat_free(body) and body[SUFFIX_START] != body[-1]
               for packet in planted.values() for body in packet):
            return block, attempt, planted
    raise RuntimeError("could not generate the paired controls in 1000 attempts")


def match_coordinates(bodies, width, anchor):
    starts = [window_start(body, width, anchor) for body in bodies]
    windows = [body[start:start + width] for body, start in zip(bodies, starts)]
    return [[left, right, offset, starts[left] + offset, starts[right] + offset, a]
            for left, right in PAIRS
            for offset, (a, b) in enumerate(zip(windows[left], windows[right])) if a == b]


def rotate(body, shift):
    cut = SUFFIX_START + shift
    return body[:SUFFIX_START] + body[cut:] + body[SUFFIX_START:cut]


def score(bodies, seed):
    rng = Random(seed)
    legal = []
    for body in bodies:
        suffix = body[SUFFIX_START:]
        allowed = {k for k, label in enumerate(suffix)
                   if label != body[SUFFIX_START - 1] and (k == 0 or suffix[-1] != suffix[0])}
        assert 0 in allowed
        legal.append(allowed)

    widths = {}
    for width in WIDTHS:
        end = match_coordinates(bodies, width, "end")
        middle = match_coordinates(bodies, width, "middle")
        widths[str(width)] = {"end_hits": end, "middle_hits": middle,
                              "difference": len(end) - len(middle), "null_differences": []}

    shift_vectors = []
    rejections = [0] * len(bodies)
    for _ in range(DRAWS):
        shifts = []
        for index, (body, allowed) in enumerate(zip(bodies, legal)):
            while True:
                shift = rng.randrange(len(body) - SUFFIX_START)
                if shift in allowed:
                    shifts.append(shift)
                    break
                rejections[index] += 1
        shift_vectors.append(shifts)
        shifted = [rotate(body, shift) for body, shift in zip(bodies, shifts)]
        for width in WIDTHS:
            end = len(match_coordinates(shifted, width, "end"))
            middle = len(match_coordinates(shifted, width, "middle"))
            widths[str(width)]["null_differences"].append(end - middle)

    for result in widths.values():
        null = result["null_differences"]
        result["null_histogram"] = dict(sorted(Counter(null).items()))
        result["inclusive_exceedances"] = sum(value >= result["difference"] for value in null)
        result["inclusive_tail"] = (1 + result["inclusive_exceedances"]) / (1 + DRAWS)
    return {"seed": seed, "widths": widths, "shift_vectors": shift_vectors,
            "legal_shift_counts": [len(allowed) for allowed in legal],
            "rejected_offsets": rejections}


def verdict(primary):
    if primary["difference"] <= 0:
        return "NOTHING"
    return "SIGNAL" if primary["inclusive_tail"] <= 0.05 else "UNCLEAR"


def main():
    started = perf_counter()
    block, attempts, controls = build_controls()
    closing = score(controls["end"], 48002)
    middle_only = score(controls["middle"], 48003)
    closing_primary = closing["widths"][str(PRIMARY)]
    middle_primary = middle_only["widths"][str(PRIMARY)]
    assert len(closing_primary["end_hits"]) == len(PAIRS) * PRIMARY
    assert verdict(closing_primary) == "SIGNAL"
    assert len(middle_primary["middle_hits"]) == len(PAIRS) * PRIMARY
    assert middle_primary["difference"] < 0

    eye = score(read_eye_bodies(), 48004)
    eye["verdict"] = verdict(eye["widths"][str(PRIMARY)])
    payload = {"names": NAMES, "lengths": LENGTHS, "widths": WIDTHS, "primary_width": PRIMARY,
               "suffix_start": SUFFIX_START, "null_draws": DRAWS, "pair_count": len(PAIRS),
               "hit_columns": ["left_body", "right_body", "window_offset", "left_body_index",
                               "right_body_index", "glyph_value"],
               "control_seed": 48001, "control_block": block, "control_generation_attempts": attempts,
               "control_bodies": controls, "closing_control": closing, "middle_only_control": middle_only,
               "eye": eye}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Eye verdict {eye['verdict']}; scoring and writing took {perf_counter() - started:.3f} s")


if __name__ == "__main__":
    main()
