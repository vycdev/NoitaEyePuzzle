"""Calibrate the fixed strict-clique certificate against matched Eye shuffles."""

import argparse
import json
import random
from itertools import permutations, product
from statistics import median
from time import perf_counter, process_time

import screen

CPU_CAP = 75
ATTEMPT_CAP = 10_000
ARMS = {"whole_suffix": (1, 61_701), "suffix_thirds": (3, 62_701)}
PACKETS = 199


def shuffle_body(body, bins, rng, cutoff=screen.CUTOFF, limit=ATTEMPT_CAP):
    head = list(body[:cutoff])
    size = len(body) - cutoff
    bounds = [cutoff + (index * size) // bins for index in range(bins + 1)]
    segments = [list(body[left:right]) for left, right in zip(bounds, bounds[1:])]
    for attempt in range(1, limit + 1):
        trial = head.copy()
        for segment in segments:
            copy = segment.copy()
            rng.shuffle(copy)
            trial.extend(copy)
        if screen.strict.no_doubles(trial):
            return trial, attempt
    raise TimeoutError


def controls():
    body = (3, 0, 1, 0, 2, 1, 2)
    counts = {}
    for bins, seed in ARMS.values():
        width = len(body) - 1
        cuts = [1 + (width * i) // bins for i in range(bins + 1)]
        segment_permutations = [set(permutations(body[a:b])) for a, b in zip(cuts, cuts[1:])]
        support = {
            word for segments in product(*segment_permutations)
            for word in [(body[0],) + sum(segments, ())]
            if all(word[i] != word[i + 1] for i in range(len(word) - 1))
        }
        obtained = {
            tuple(shuffle_body(body, bins, random.Random(seed + i), cutoff=1)[0])
            for i in range(64)
        }
        assert 1 < len(obtained) <= len(support)
        assert obtained <= support
        counts[str(bins)] = {"valid_tiny_support": len(support), "distinct_sampled_words": len(obtained)}
    for bins, seed in ARMS.values():
        try:
            shuffle_body((1, 0, 0), bins, random.Random(seed), cutoff=1, limit=3)
        except TimeoutError:
            pass
        else:
            raise AssertionError("an all-zero suffix unexpectedly passed")
    screen.write_receipt("null_controls.json", {"tiny_sampler_support": counts, "impossible_suffix": "capped"})
    print("Both samplers passed the tiny support and failure controls")


def signature(bodies):
    return screen.sha256(bytes([255]).join(bytes(body) for body in bodies))


def analyze():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, digest = screen.strict.load_csv()
    assert digest == eye["csv_sha256"]
    observed = len(eye["clique"])
    assert observed == 47
    receipt = {"observed_clique": observed, "cpu_cap": CPU_CAP, "arms": {}}
    for name, (bins, first_seed) in ARMS.items():
        rows = []
        status = "complete"
        for seed in range(first_seed, first_seed + PACKETS):
            if process_time() >= deadline:
                status = "cpu_cap"
                break
            rng = random.Random(seed)
            try:
                shuffled, attempts = zip(*(shuffle_body(body, bins, rng) for body in bodies))
            except TimeoutError:
                status = "rejection_cap"
                break
            graph, witnesses = screen.strict.incompatibility_graph(shuffled, screen.LABELS, screen.CUTOFF)
            clique = screen.strict.greedy_clique(graph, screen.strict.degree_order(graph))
            rows.append({
                "seed": seed, "body_attempts": attempts, "body_signature": signature(shuffled),
                "strict_edges": len(witnesses), "clique_size": len(clique),
            })
        arm = {"bins": bins, "status": status, "packets": rows}
        if status == "complete":
            sizes = [row["clique_size"] for row in rows]
            tail = sum(size >= observed for size in sizes)
            p = (1 + tail) / (1 + PACKETS)
            arm.update({
                "clique_range": [min(sizes), max(sizes)], "clique_median": median(sizes),
                "passing_structural_threshold": sum(size >= 31 + len(bodies) for size in sizes),
                "at_least_observed": tail, "upper_tail_rank": p, "bonferroni_rank": min(1.0, len(ARMS) * p),
            })
        receipt["arms"][name] = arm
        print(f"Matched shuffle {name}: {status}, {len(rows)} packets", flush=True)
    receipt["wall_seconds"] = perf_counter() - wall_start
    receipt["cpu_seconds"] = process_time() - cpu_start
    screen.write_receipt("matched_nulls.json", receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    args = parser.parse_args()
    (controls if args.phase == "controls" else analyze)()
