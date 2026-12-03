"""Reproduce the two matched-shuffle ensembles from physical inputs."""

import hashlib
import json
import random
from itertools import accumulate
from statistics import median
from time import perf_counter, process_time

import screen
import verify

CPU_CAP = 60


def resample(body, bins, rng, cutoff):
    length = len(body) - cutoff
    bounds = [cutoff + length * i // bins for i in range(bins + 1)]
    for tries in range(1, 10_001):
        trial = body.copy()
        for i in range(bins):
            left, right = bounds[i:i + 2]
            region = trial[left:right]
            rng.shuffle(region)
            trial[left:right] = region
        if all(a != b for a, b in zip(trial[:-1], trial[1:])):
            assert trial[:cutoff] == body[:cutoff]
            assert all(sorted(trial[a:b]) == sorted(body[a:b]) for a, b in zip(bounds, bounds[1:]))
            return trial, tries
    raise TimeoutError


def greedy_size(edges, labels):
    neighbors = dict.fromkeys(labels, 0)
    degree = dict.fromkeys(labels, 0)
    for a, b in edges:
        neighbors[a] |= 1 << b
        neighbors[b] |= 1 << a
        degree[a] += 1
        degree[b] += 1
    order = sorted(labels, key=lambda a: (-degree[a], a))
    best = 0
    for first in order:
        compatible = neighbors[first]
        count = 1
        for label in order:
            if compatible & (1 << label):
                compatible &= neighbors[label]
                count += 1
        best = max(best, count)
    return best


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    nulls = json.loads((screen.OUTPUT / "matched_nulls.json").read_text())
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    bodies, _ = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    cutoff = eye["cutoff"]
    labels = sorted({glyph for body in bodies for glyph in body})
    eyes_edges = set().union(*(verify.position_faults(body, cutoff) for body in bodies))
    assert greedy_size(eyes_edges, labels) == nulls["observed_clique"]

    receipt = {"arms": {}, "observed_clique": nulls["observed_clique"], "cpu_cap": CPU_CAP}
    for name, arm in nulls["arms"].items():
        replayed = []
        for row in arm["packets"]:
            if process_time() >= deadline:
                break
            rng = random.Random(row["seed"])
            shuffled, tries = zip(*(resample(body, arm["bins"], rng, cutoff) for body in bodies))
            lengths = list(accumulate(len(body) for body in shuffled))
            flat = bytes(glyph for body in shuffled for glyph in body)
            joined = b"\xff".join(flat[left:right] for left, right in zip([0, *lengths], lengths))
            assert hashlib.sha256(joined).hexdigest() == row["body_signature"]
            assert list(tries) == row["body_attempts"]
            edges = set().union(*(verify.position_faults(body, cutoff) for body in shuffled))
            score = greedy_size(edges, labels)
            assert len(edges) == row["strict_edges"] and score == row["clique_size"]
            replayed.append(score)
        verified = len(replayed) == len(arm["packets"]) and arm["status"] == "complete"
        result = {
            "packets": len(replayed), "verified_complete": verified,
            "histograms_and_no_doubles_replayed": len(replayed) * len(bodies),
        }
        if verified:
            threshold_count = sum(score - len(bodies) > 30 for score in replayed)
            observed_tail = sum(score >= nulls["observed_clique"] for score in replayed)
            rank = (observed_tail + 1) / (len(replayed) + 1)
            assert [min(replayed), max(replayed)] == arm["clique_range"]
            assert median(replayed) == arm["clique_median"]
            assert threshold_count == arm["passing_structural_threshold"]
            assert rank == arm["upper_tail_rank"] and min(1, rank * 2) == arm["bonferroni_rank"]
            result.update({
                "at_least_observed": observed_tail, "upper_tail_rank": rank,
                "passing_structural_threshold": threshold_count,
            })
        receipt["arms"][name] = result
    receipt["wall_seconds"] = perf_counter() - wall_start
    receipt["cpu_seconds"] = process_time() - cpu_start
    screen.write_receipt("matched_nulls_verification.json", receipt)
    print("Physical null replay: " + str({name: row["packets"] for name, row in receipt["arms"].items()}))


if __name__ == "__main__":
    main()
