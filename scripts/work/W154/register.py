"""Generate W103-format packets, select ciphertext registrations, and seal closure."""

import argparse
import hashlib
import json
import random
import signal
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W103"))
import registration as prior
from chart_free import LAYOUT


ROOT = prior.ROOT
WORK = ROOT / "generated/work_W154"
NOTE = ROOT / "notes/work/WORK_W154.md"
SEEDS = range(2026120315400, 2026120315424)
ORDER_SEED = 2026120315499
SETTINGS = ((3, 5, 7), (3, 7, 5), (5, 3, 7))
EMPTY = (0, 0, 0)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, separators=(",", ":"), allow_nan=False)
        stream.write("\n")


def protocol_pin():
    section = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    section = section.split("\n## What was run\n", 1)[0]
    return hashlib.sha256(section.encode()).hexdigest()


def equal_pairs(tract):
    return sum(count * (count - 1) // 2 for count in Counter(tract).values())


def ciphertext(source, periods, cube, rng):
    woven = [prior.weave(row, period) for row, period in zip(source, periods)]
    used = set().union(*map(set, woven))
    chart = sorted(used) + rng.sample([cell for cell in cube if cell not in used], 83 - len(used))
    rng.shuffle(chart)
    labels = {cell: label for label, cell in enumerate(chart)}
    rows = [[labels[cell] for cell in row] for row in woven]
    return rows, chart


def match_tract(anchor, bank, seed):
    rng = random.Random(seed + 100000)
    target = equal_pairs(anchor)
    best = None
    for attempt in range(1, 65):
        trial = [rng.choice(bank) for _ in anchor]
        if trial == anchor:
            continue
        distance = abs(equal_pairs(trial) - target)
        if best is None or distance < best[0]:
            best = (distance, trial)
        if distance <= 1:
            return trial, {"draws": attempt, "target_pairs": target, "actual_pairs": equal_pairs(trial)}
    assert best is not None
    return best[1], {"draws": 64, "target_pairs": target, "actual_pairs": equal_pairs(best[1])}


def generate():
    declared = read(LAYOUT)["layout"]["selected"]
    tracts = declared["tracts"]
    assert tracts == [[0, 1, 25], [0, 4, 22]]
    cube = list(product(range(5), repeat=3))
    packed = []
    for index, seed in enumerate(SEEDS):
        rng = random.Random(seed)
        bank = rng.sample(cube, 27)
        base = [[rng.choice(bank) for _ in range(prior.SIZE)] for _ in SETTINGS[0]]
        state = rng.getstate()
        for arm in ("two", "one"):
            source = [row.copy() for row in base]
            absent = 2 - index % 2 if arm == "one" else None
            matching = None
            for row, (left, right, width) in enumerate(tracts, 1):
                anchor = source[0][left:left + width]
                inserted = anchor
                if row == absent:
                    inserted, matching = match_tract(anchor, bank, seed)
                source[row][right:right + width] = inserted
            rng.setstate(state)
            rows, chart = ciphertext(source, SETTINGS[0], cube, rng)
            packed.append((rows, {"seed": seed, "arm": arm, "noncopy_row": absent,
                                  "match": matching, "periods": SETTINGS[0], "source": source,
                                  "bank": bank, "chart": chart}))
    random.Random(ORDER_SEED).shuffle(packed)
    public = [{"id": n, "rows": rows} for n, (rows, _) in enumerate(packed)]
    private = [{"id": n, **truth} for n, (_, truth) in enumerate(packed)]
    write(WORK / "public.json", public)
    write(WORK / "answers.json", private)
    return {"packets": len(public), "layout_sha256": digest(LAYOUT)}


def signature_metrics(window):
    seen = {}
    counts = Counter(window)
    signature = tuple(seen.setdefault(token, len(seen)) for token in window)
    return signature, sum(count > 1 for count in counts.values())


def candidates(anchor, receiver, windows, min_types=2):
    rows = [{(start, width): signature_metrics(row[start:start + width])
             for start, width in positions}
            for row, positions in ((anchor, {(a, n) for a, _, n in windows}),
                                   (receiver, {(b, n) for _, b, n in windows}))]
    for a, b, width in windows:
        signature, repeated = rows[0][a, width]
        if repeated >= min_types and signature == rows[1][b, width][0]:
            yield repeated, (a, b, width)


def ranked(matches):
    return sorted(matches, key=lambda match: (-match[0], -match[1][-1], match[1]))


def select():
    path = WORK / "public.json"
    windows = prior.windows()
    packets = []
    for packet in read(path):
        anchor, *receivers = packet["rows"]
        selections = []
        for receiver in receivers:
            hits = ranked(candidates(anchor, receiver, windows))
            selections.append({"count": len(hits), "best": hits[0] if hits else None})
        packets.append({"id": packet["id"], "rows": selections})
    write(WORK / "registrations.json", {"protocol_sha256": protocol_pin(),
                                       "public_sha256": digest(path), "menu_per_row": len(windows),
                                       "packets": packets})
    return {"window_comparisons": len(packets) * 2 * len(windows)}


def score_windows(rows, windows, menu=SETTINGS):
    spans = tuple(window if window else EMPTY for window in windows)
    scores = []
    for periods in menu:
        stages = prior.stages(rows, periods, spans, 0)
        row2 = prior.stages(rows, periods, (EMPTY, spans[1]), 0)["combined"]
        scores.append((stages["training"], row2, stages["combined"]))
    return scores


def score():
    data_path = WORK / "public.json"
    selection_path = WORK / "registrations.json"
    frozen = read(selection_path)
    assert frozen["protocol_sha256"] == protocol_pin()
    assert frozen["public_sha256"] == digest(data_path)
    reports = []
    for public, proposal in zip(read(data_path), frozen["packets"]):
        assert public["id"] == proposal["id"]
        windows = [row["best"][1] if row["best"] else None for row in proposal["rows"]]
        reports.append({"id": public["id"], "stages": score_windows(public["rows"], windows)})
    assert len(reports) == len(frozen["packets"]) == 2 * len(SEEDS)
    write(WORK / "closure.json", {"protocol_sha256": protocol_pin(),
                                 "registrations_sha256": digest(selection_path),
                                 "period_menu": SETTINGS, "packets": reports})
    return {"closure_stages": len(reports) * len(SETTINGS) * 3}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "score"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    task = {"generate": generate, "select": select, "score": score}[args.stage]
    print(json.dumps({**task(), "seconds": perf_counter() - started}))


if __name__ == "__main__":
    main()
