"""Generate W177 packets and seal selections made without synthetic truth."""

import argparse
import hashlib
import json
import random
import signal
import sys
from itertools import permutations
from pathlib import Path
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts/work/W154"), str(ROOT)]
import aliases
import register as prior
from phase import CUBE, encode, physical_wires

WORK = ROOT / "generated/work_W177"
RESULTS = ROOT / "results/work/W177"
NOTE = ROOT / "notes/work/WORK_W177.md"
PUBLIC = WORK / "public.json"
TRUTH = WORK / "truth.json"
SEALED = WORK / "selection.json"
CPU_LOG = WORK / "cpu.jsonl"
MAX_CPU = 2400
SIZE = 26
PERIODS = tuple(permutations((3, 5, 7)))
GEOMETRIES = tuple(aliases.LAYOUTS)
ARMS = ("two", "one", "renamed")
MODES = ("original", "hinted", "shifted")
SEAMS = {"hinted": (0, 8, 18, SIZE), "shifted": (0, 11, 21, SIZE)}
SEED_BASE = 202612031770000
ORDER_SEED = 202612031779999
DRAW_CAP = 256
N_PER_TUPLE = 8


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    with path.open("x") as handle:
        json.dump(value, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def append(path, value):
    with path.open("a") as handle:
        handle.write(json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n")


def protocol_pin():
    section = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    return hashlib.sha256(section.split("\n## What was run\n", 1)[0].encode()).hexdigest()


def run_stage(name, task, reserve_cpu=0):
    used = sum(json.loads(line)["cpu_seconds"] for line in CPU_LOG.read_text().splitlines()) if CPU_LOG.exists() else 0
    remaining = MAX_CPU - used - reserve_cpu
    if remaining <= 1:
        raise SystemExit("Cumulative CPU cap exhausted")

    def capped(_signum, _frame):
        raise SystemExit("Cumulative CPU cap reached")

    signal.signal(signal.SIGPROF, capped)
    timer = perf_counter()
    signal.setitimer(signal.ITIMER_PROF, remaining - 0.5)
    status = "incomplete"
    try:
        result = task()
        status = "done"
        print(json.dumps(result, indent=2))
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        receipt = {"stage": name, "status": status, "cpu_seconds": process_time(),
                   "wall_seconds": perf_counter() - timer}
        append(CPU_LOG, receipt)
        print(json.dumps(receipt))


def accepts(window, mode):
    if mode == "original":
        return True
    a, b, width = window
    return all(any(abs(value - seam) <= 2 for seam in SEAMS[mode])
               for value in (a, a + width, b, b + width))


def plant_menu():
    return tuple(span for span in GEOMETRIES if span[2] <= 18 and accepts(span, "hinted"))


def draw(geometry, seed, absent, tracts=None):
    if tracts is None:
        geom_rng = random.Random(seed + 500000)
        tracts = [geom_rng.choice(geometry) for _ in range(2)]
    rng = random.Random(seed)
    bank = rng.sample(CUBE, 27)
    original = [[rng.choice(bank) for _ in range(SIZE)] for _ in range(3)]
    a, _, width = tracts[absent - 1]
    target = original[0][a:a + width]
    pairs = prior.equal_pairs(target)
    null_rng = random.Random(seed + 100000)
    for count in range(1, 65):
        null = [null_rng.choice(bank) for _ in target]
        if null != target and prior.equal_pairs(null) == pairs:
            break
    else:
        return None

    order = random.Random(seed + 400000).sample(bank, len(bank))
    cycle = dict(zip(order, order[1:] + order[:1]))
    sources = {}
    for arm in ARMS:
        source = [row.copy() for row in original]
        for receiver, (a, b, width) in enumerate(tracts, 1):
            template = source[0][a:a + width]
            if receiver == absent and arm != "two":
                template = null if arm == "one" else [cycle[cell] for cell in template]
            source[receiver][b:b + width] = template
        sources[arm] = source
    return tracts, bank, sources, {"pairs": pairs, "draws": count}


def generate():
    geometry = plant_menu()
    packets = []
    counts = []
    for index, periods in enumerate(PERIODS):
        kept = 0
        for num in range(DRAW_CAP):
            seed = SEED_BASE + index * DRAW_CAP + num
            absent = 2 - kept % 2
            sample = draw(geometry, seed, absent)
            if sample is None:
                continue
            tracts, bank, sources, match = sample
            for arm, source in sources.items():
                rows, chart = encode(source, periods, (0, 0, 0), seed)
                packets.append((rows, {"arm": arm, "seed": seed, "tuple_index": index,
                                       "absent": None if arm == "two" else absent,
                                       "tracts": tracts, "source": source, "bank": bank,
                                       "chart": chart, "match": match}))
            kept += 1
            if kept == N_PER_TUPLE:
                break
        counts.append({"tuple": periods, "attempts": num + 1, "kept": kept,
                       "failed_match": num + 1 - kept})
    random.Random(ORDER_SEED).shuffle(packets)
    write(PUBLIC, [{"id": n, "rows": rows} for n, (rows, _) in enumerate(packets)])
    write(TRUTH, {"protocol": protocol_pin(), "counts": counts, "packets": [
        {"id": n, **truth} for n, (_, truth) in enumerate(packets)]})
    return {"plant_geometries_per_leg": len(geometry), "packets": len(packets), "draws": counts}


def compile_index():
    index = ([], [])
    for setting, periods in enumerate(PERIODS):
        wires = [physical_wires(period, 0) for period in periods]
        for receiver in (1, 2):
            hints = aliases.alias_conditions(wires[0], wires[receiver])
            for a, b, width in GEOMETRIES:
                forced = tuple((i, j) for i, j, lo, hi in hints[b - a]
                               if a <= lo and hi < a + width)
                index[receiver - 1].append((setting, (a, b, width), forced))
    return index


def score_packet(packet, indexes):
    rows = packet["rows"]
    options = [aliases.matching_candidates(rows[0], row, idx)
               for row, idx in zip(rows[1:], indexes)]
    decisions = {}
    for mode in MODES:
        choices = [aliases.propose([item for item in leg if accepts(item[2], mode)], "narrow")
                   for leg in options]
        windows = [choice[2] if choice else None for choice in choices]
        decisions[mode] = {"choices": choices, "closure": prior.score_windows(rows, windows, PERIODS)}
    return {"id": packet["id"], "options": options, "modes": decisions}


def select():
    indexes = compile_index()
    packets = read(PUBLIC)
    write(SEALED, {"protocol": protocol_pin(), "public": digest(PUBLIC),
                   "packets": [score_packet(packet, indexes) for packet in packets]})
    menu_sizes = {mode: sum(accepts(window, mode) for window in GEOMETRIES) for mode in MODES}
    return {"packets": len(packets), "menu_per_leg_and_tuple": menu_sizes,
            "alias_index_checks": len(packets) * sum(map(len, indexes)),
            "closure_stages": len(packets) * len(PERIODS) * len(MODES) * 3,
            "sealed_sha256": digest(SEALED)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select"))
    args = parser.parse_args()
    run_stage(args.stage, {"generate": generate, "select": select}[args.stage])


if __name__ == "__main__":
    main()
