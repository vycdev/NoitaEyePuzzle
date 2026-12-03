"""Recheck the literal outputs against stronger prefix-preserving controls."""

import argparse
import json
import random
import sys
import time
from collections import Counter

from trial import (
    CSV, GENERATED, JSON, LENGTHS, MENU, NOTE, NULL_COUNT, PREFIX, RESULTS, SEED, SHORT,
    evaluate, letter_count, load_eyes, no_doubles, pin, utc, write_json,
)

sys.path.append(str(RESULTS.parents[2] / "scripts/work/W060"))
from gate import euler_draw


def directed_pairs(body):
    return Counter(zip(body, body[1:]))


def enumerate_small(start, end, steps):
    """Enumerate all distinct visible Euler trails, with parallel edges collapsed."""
    if not any(steps.values()):
        return {(start,)} if start == end else set()
    paths = set()
    for (a, b), multiplicity in steps.items():
        if a == start and multiplicity:
            steps[a, b] -= 1
            paths.update((start, *tail) for tail in enumerate_small(b, end, steps))
            steps[a, b] += 1
    return paths


def calibration():
    cases = (
        [0, 1, 0, 2, 0, 3],
        [0, 1, 0, 1, 0, 2, 0],
        [0, 1, 2, 0, 2, 1, 0, 3],
        [0, 1, 2, 3, 0],
    )
    supported = []
    for route in cases:
        exact = enumerate_small(route[0], route[-1], directed_pairs(route))
        observed = {tuple(euler_draw(route, random.Random(SEED + i))) for i in range(256)}
        assert observed == exact
        supported.append(len(exact))
    return supported


def draw(eyes, seed):
    rng = random.Random(seed)
    packets = []
    for raw in eyes:
        tail = euler_draw(raw[PREFIX:], rng)
        out = raw[:PREFIX] + tail
        assert len(out) == len(raw) and out[:PREFIX + 1] == raw[:PREFIX + 1]
        assert out[-1] == raw[-1] and Counter(out) == Counter(raw)
        assert directed_pairs(out[1:]) == directed_pairs(raw[1:]) and no_doubles(out[1:])
        packets.append(out)
    return packets


def run():
    start = utc()
    timer = time.perf_counter()
    protocol = NOTE.read_bytes().split(b"### Follow-up protocols\n", 1)[1].split(b"\n## Results\n", 1)[0].strip()
    small_support = calibration()
    csv_bytes, json_bytes = CSV.read_bytes(), JSON.read_bytes()
    eyes, _, glyphs = load_eyes(csv_bytes, json_bytes)
    master = random.Random(SEED)
    seeds = [master.getrandbits(64) for _ in range(NULL_COUNT)]
    packets = [draw(eyes, seed) for seed in seeds]
    primary = json.loads((RESULTS / "review.json").read_bytes())
    assert tuple(primary["panels"]) == SHORT
    selected, all_outputs = [], []
    for setting, main in zip(MENU, primary["settings"]):
        assert tuple(main["setting"]) == setting and main["eye_letters"] == letter_count(main["eye"])
        texts = [[row[0] for row in evaluate(packet, setting, glyphs)[0]] for packet in packets]
        counts = [letter_count(packet) for packet in texts]
        closest = min(range(NULL_COUNT), key=lambda i: (abs(counts[i] - main["eye_letters"]), i))
        selected.append({
            "setting": setting, "eye_letters": main["eye_letters"], "ordinary_letters": counts,
            "closest_id": closest + 1, "closest": texts[closest],
        })
        all_outputs.append({"setting": setting, "texts": texts})
    bulk = write_json(GENERATED / "euler_outputs.json", all_outputs)
    changes = [
        sum(a != b for orig, perm in zip(eyes, packet) for a, b in zip(orig, perm)) for packet in packets
    ]
    result = {
        "command": "python3 -B scripts/work/W135/euler_controls.py run",
        "start": start, "end": utc(), "elapsed_seconds": time.perf_counter() - timer,
        "protocol": pin(protocol), "panels": SHORT,
        "tiny_support_sizes": small_support, "draws_per_tiny_case": 256, "body_roundtrips":
        len(MENU) * len(packets) * len(SHORT), "seeds": seeds, "changed_cells_per_packet": changes,
        "unique_packets": len({tuple(map(tuple, packet)) for packet in packets}),
        "bulk": bulk, "settings": selected,
    }
    print(json.dumps(write_json(RESULTS / "euler_controls.json", result), indent=2))


def show(index):
    saved = json.loads((RESULTS / "euler_controls.json").read_bytes())
    entry = saved["settings"][index - 1]
    replicate = entry["closest_id"]
    count = entry["ordinary_letters"][replicate - 1]
    print(f"{index}: {entry['setting']} | Euler control #{replicate}: {count}/{sum(LENGTHS)} letters")
    for panel, body in zip(saved["panels"], entry["closest"]):
        print(f"{panel}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run")
    view = commands.add_parser("show")
    view.add_argument("index", type=int, choices=range(1, 9))
    args = parser.parse_args()
    if args.command == "run":
        run()
    else:
        show(args.index)
