"""Run the frozen W224 directed-bigram null under the complete literal menu."""

import argparse
import json
import random
import sys
import time
from collections import Counter

from screen import (GENERATED, MENU, MODES, read_protocol, NULL_COUNT, PREFIX, RESULTS, ROOT, SHORT,
                    dump, evaluate, menu_maxima, pin, read_inputs, utc)

sys.path.append(str(ROOT / "scripts/work/W060"))
from gate import euler_draw

MASTER_SEED = 20262203224


def pairs(body):
    return Counter(zip(body, body[1:]))


def enumerate_small(start, end, remaining):
    if not any(remaining.values()):
        return {(start,)} if start == end else set()
    trails = set()
    for (a, b), count in remaining.items():
        if a == start and count:
            remaining[a, b] -= 1
            trails.update((start, *path) for path in enumerate_small(b, end, remaining))
            remaining[a, b] += 1
    return trails


def qualify_sampler():
    fixtures = ([0, 1, 0, 2, 0, 3], [0, 1, 0, 1, 0, 2, 0], [0, 1, 2, 0, 2, 1, 0, 3],
                [0, 1, 2, 3, 0])
    supported = []
    for word in fixtures:
        exact = enumerate_small(word[0], word[-1], pairs(word))
        actual = {tuple(euler_draw(word, random.Random(MASTER_SEED + i))) for i in range(256)}
        assert exact == actual
        supported.append(len(exact))
    return supported


def draw(eyes, seed):
    rng = random.Random(seed)
    results = []
    for raw in eyes:
        shuffled = raw[:PREFIX] + euler_draw(raw[PREFIX:], rng)
        assert shuffled[:PREFIX + 1] == raw[:PREFIX + 1] and shuffled[-1] == raw[-1]
        assert len(shuffled) == len(raw) and Counter(shuffled) == Counter(raw)
        assert pairs(shuffled[1:]) == pairs(raw[1:])
        assert all(a != b for a, b in zip(shuffled[1:], shuffled[2:]))
        results.append(shuffled)
    return results


def summary(scores):
    maxima = menu_maxima(scores)
    return {**maxima, "all": max(scores), "tandem_minus_single": maxima["tandem"] - max(
        maxima["hitt"], maxima["kryha"])}


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 1 ")
    supported = qualify_sampler()
    chart, raw, _, inputs = read_inputs()
    baseline = json.loads((RESULTS / "screen.json").read_bytes())
    assert baseline["inputs"] == inputs
    assert [tuple(setting) for setting in baseline["menu"]] == list(MENU)
    rng = random.Random(MASTER_SEED)
    nulls, metrics, packets = [], [], set()
    for rep in range(1, NULL_COUNT + 1):
        seed = rng.getrandbits(64)
        packet = draw(raw, seed)
        packets.add(tuple(map(tuple, packet)))
        changed_by_body = [sum(a != b for a, b in zip(left, right)) for left, right in zip(raw, packet)]
        assert sum(changed_by_body) > 0
        outputs, _ = evaluate(packet, chart)
        scores = [item["score"] for item in outputs]
        nulls.append(outputs)
        metrics.append({"replicate": rep, "seed": seed, "changed_by_body": changed_by_body,
                        "scores": scores, "metrics": summary(scores)})
    strongest = {}
    for mode in MODES:
        i, j = max(((i, j) for i in range(len(nulls)) for j, setting in enumerate(MENU)
                    if setting[0] == mode), key=lambda point: nulls[point[0]][point[1]]["score"])
        strongest[mode] = {"replicate": i + 1, "setting_index": j + 1,
                           "score": nulls[i][j]["score"], "texts": nulls[i][j]["texts"]}
    bulk = dump(GENERATED / "euler_outputs.json", nulls)
    receipt = {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "inputs": inputs, "master_seed": MASTER_SEED,
               "tiny_trial_support": supported, "tiny_draws_per_fixture": 256,
               "unique_packets": len(packets), "roundtrips": len(MENU) * len(raw) * len(nulls),
               "eye": summary(baseline["eye_scores"]), "histogram_nulls": [summary(row["scores"])
                   for row in baseline["null_packets"]], "euler_nulls": metrics,
               "highest_scoring": strongest, "outputs": bulk}
    print(json.dumps(dump(RESULTS / "euler.json", receipt), indent=2))


def show():
    result = json.loads((RESULTS / "euler.json").read_bytes())
    for mode, record in result["highest_scoring"].items():
        print(f"\n{mode} | null {record['replicate']} | setting {record['setting_index']} | {record['score']}")
        for name, body in zip(SHORT, record["texts"]):
            print(f"{name}  {body}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "show"))
    args = parser.parse_args()
    if args.action == "run":
        run()
    else:
        show()
