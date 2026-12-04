"""Generate W227 distance packets, qualify the native recurrence, and retain scalar scores."""

import itertools
import json
import subprocess
from collections import Counter
from time import perf_counter

import oriented
import replay
import screen

BINARY = screen.ROOT / "generated/work_W227/distance"


def native(args, text):
    return subprocess.run([str(BINARY), *args], input=text, text=True, stdout=subprocess.PIPE,
                          check=True, timeout=600).stdout.splitlines()


def short_word_oracle():
    alphabet = [name for name in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if name != "J"]
    encoded = {}
    for a, b in itertools.permutations(alphabet, 2):
        wire = replay.write_morse(a + b)
        encoded.setdefault(len(wire), []).append(wire)
    for length in range(4, 8):
        for observed in itertools.product(".-/", repeat=length):
            wire = "".join(observed)
            candidates = encoded[length]
            exact = min(sum(a != b for a, b in zip(wire, item)) for item in candidates)
            yield wire, exact


def qualify():
    tests = list(short_word_oracle())
    exhaustive_count = len(tests)
    tests += [("././", 1), ("./.---/", 1), ("-/./", 0), ("-----", 2), ("////", 2)]
    cases = json.loads((screen.RESULTS / "qualification.json").read_text(encoding="utf-8"))["cases"]
    for case in cases:
        for record in case["records"]:
            tests.append((screen.morse_stream(record["inner"]), 0))
    wires = [wire for wire, _ in tests]
    result = native(["wires"], f"{len(wires)}\n" + "\n".join(wires) + "\n")
    for row, (wire, expected) in zip(result, tests):
        exact, bound = map(int, row.split())
        assert bound <= exact == expected, (wire, exact, bound, expected)
    assert len(result) == len(tests)
    return {"exhaustive_wires": exhaustive_count, "additional_edge_wires": 5, "clean_body_wires": 216}


def serialize(kind, bodies, orientations):
    yield kind
    for body, flags in zip(bodies, orientations):
        side = "".join("1" if flag else "0" for flag in flags)
        yield side + " " + " ".join(map(str, body))


def parse_native(row, kind):
    score, bound, groups, exact_settings, count, *rest = map(int, row.split())
    assert len(rest) == 10 * count and count
    winners = sorted((rest[i], rest[i + 1:i + 10]) for i in range(0, len(rest), 10))
    assert all(sum(costs) == score for _, costs in winners)
    return {"min_edits": score, "min_divider_bound": bound if kind == "O" else None,
            "expanded_divider_groups": groups if kind == "O" else None,
            "settings_visited": exact_settings, "tied_witness_counts_by_body": winners}


def cohort(kind, eye_body, orientations, seed):
    conditioned = orientations if kind == "O" else None
    packets = [(eye_body, None), *screen.shuffles(eye_body, seed, screen.NULL_COUNT, conditioned)]
    serialized = itertools.chain.from_iterable(serialize(kind, bodies, orientations) for bodies, _ in packets)
    result = native([], f"{len(packets)}\n" + "\n".join(serialized) + "\n")
    assert len(result) == len(packets)
    parsed = [parse_native(row, kind) for row in result]
    target, controls = parsed[0], parsed[1:]
    nulls = [{"minimum": case["min_edits"], "settings_visited": case["settings_visited"], "draws": draws,
              "packet_sha256": screen.compact_sha([list(body) for body in pack])}
             for case, (pack, draws) in zip(controls, packets[1:])]
    p = 1 + sum(row["minimum"] <= target["min_edits"] for row in nulls)
    histogram = Counter(record["minimum"] for record in nulls)
    return {"target": target, "nulls": nulls, "tail": [p, len(parsed)], "null_histogram": dict(histogram)}


def main():
    before = perf_counter()
    qualification = qualify()
    data, orientations = screen.eye_input()
    received = {"qualification": qualification}
    for menu, kind, seed in (("primary", "P", screen.NULL_SEED), ("oriented", "O", oriented.ORIENTED_NULL_SEED)):
        start = perf_counter()
        received[menu] = cohort(kind, data, orientations, seed)
        received[menu]["seconds"] = perf_counter() - start
        # The primary receipt survives a cap in the second cohort.
        screen.dump(screen.RESULTS / "distance.json", received)
        row = received[menu]
        print(menu, row["target"], row["tail"], row["seconds"], flush=True)
    received["seconds"] = perf_counter() - before
    screen.dump(screen.RESULTS / "distance.json", received)


if __name__ == "__main__":
    main()
