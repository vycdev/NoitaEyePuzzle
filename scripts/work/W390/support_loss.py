"""Recount equality constraints after deleting the registered seam neighborhoods."""

import random
from collections import Counter
from itertools import combinations
from time import perf_counter

import replay
import screen
from shape_controls import no_doubles, summarize


def keep_counts(word, removed):
    remaining = [label for i, label in enumerate(word) if i not in removed]
    labels = Counter(remaining)
    return dict(columns=len(remaining), rank=len(remaining) - len(labels),
                equal_pairs=sum(n * (n - 1) // 2 for n in labels.values()))


def direct_support(word, removed):
    retained = [i for i in range(len(word)) if i not in removed]
    pairs = [(a, b) for a, b in combinations(retained, 2) if word[a] == word[b]]
    returns = {b for _, b in pairs}
    return dict(columns=len(retained), rank=len(returns), equal_pairs=len(pairs))


def orbit(word, removed):
    original_rank = len(word) - len(set(word))
    result = []
    for offset in range(len(word)):
        rotated = word[-offset:] + word[:-offset]
        result.append(original_rank - keep_counts(rotated, removed)["rank"]
                      if no_doubles(rotated) else None)
    return result


def orbit_replay(word, removed):
    n = len(word)
    classes = [{i for i in range(n) if word[i] == value} for value in set(word)]
    return [
        None if any(word[(i - offset) % n] == word[(i + 1 - offset) % n] for i in range(n - 1))
        else sum(min(len(group) - 1, sum((i + offset) % n in removed for i in group))
                 for group in classes)
        for offset in range(n)
    ]


def evaluate(catalogue, group):
    vectors = []
    losses = []
    rank = 0
    for pid in group:
        row = catalogue[pid]
        vectors.append([value for value in row["orbit"] if value is not None])
        losses.append(row["orbit"][0])
        rank += row["original"]["rank"]
    result = summarize(list(map(Counter, vectors)), losses)
    assert replay.integer_histogram(vectors) == result["spectrum"]
    result["conditional_call"] = result.pop("calls")
    total = sum(losses)
    called = result["conditional_call"] and 2 * total > rank
    return dict(group=group, original_rank=rank, retained_rank=rank - total,
                lost_rank=total, calls=called, **result)


def support(word, union, joint):
    original = keep_counts(word, set())
    retained = keep_counts(word, union)
    both_only = keep_counts(word, joint)
    for cuts, result in [(set(), original), (union, retained), (joint, both_only)]:
        assert direct_support(word, cuts) == result
    phases = orbit(word, union)
    assert phases == orbit_replay(word, union)
    assert phases[0] == original["rank"] - retained["rank"]
    return dict(original=original, remaining_after_union=retained, remaining_after_joint=both_only,
                orbit=phases, union=sorted(union), joint=sorted(joint))


def sample_pairs(rng, n, k, region):
    word = list(range(n))
    used = set()
    for first in rng.sample(sorted(region), k):
        second = rng.choice([i for i in range(n) if i not in used
                             and i not in region and abs(i - first) >= 2])
        word[second] = first
        used.add(second)
    assert no_doubles(word)
    assert len(set(word)) == n - k
    assert keep_counts(word, region)["rank"] == 0
    return word


def calibrate(group, geometry):
    packets = []
    for i in range(1, 17):
        plant_seed, uniform_seed = 3907100 + i, 3907200 + i
        plant_rng, uniform_rng = random.Random(plant_seed), random.Random(uniform_seed)
        plant_data, uniform_data = {}, {}
        words, offsets = {}, {}
        for pid in group:
            row = geometry[pid]
            union = set(row["exposed"]["left"]) | set(row["exposed"]["right"])
            joint = set(row["exposed"]["joint"])
            word = sample_pairs(plant_rng, row["length"], row["repeats"], union)
            actual = support(word, union, joint)
            shift = uniform_rng.choice([i for i, value in enumerate(actual["orbit"])
                                        if value is not None])
            uniform = support(word[-shift:] + word[:-shift], union, joint)
            assert uniform["orbit"] == actual["orbit"][shift:] + actual["orbit"][:shift]
            assert actual["orbit"][0] == row["repeats"]
            plant_data[pid], uniform_data[pid] = actual, uniform
            words[pid], offsets[pid] = word, shift
        packets.append(dict(
            plant_seed=plant_seed, uniform_seed=uniform_seed, words=words, offsets=offsets,
            plant=evaluate(plant_data, group), uniform=evaluate(uniform_data, group),
        ))
    plants = sum(packet["plant"]["calls"] for packet in packets)
    uniforms = sum(packet["uniform"]["calls"] for packet in packets)
    return dict(cases=packets, plant_calls=plants, uniform_calls=uniforms,
                qualified=plants >= 12 and uniforms <= 1)


def run():
    began = perf_counter()
    geometry = screen.load("geometry.json")
    calibration = calibrate(geometry["primary"], geometry["passages"])
    eyes = screen.load("eye.json")
    raw, _ = replay.rebuild_panels(geometry["geometry"])
    details = {}
    for pid, row in geometry["passages"].items():
        union = set(row["exposed"]["left"]) | set(row["exposed"]["right"])
        joint = set(row["exposed"]["joint"])
        anonymous = eyes["passages"][pid]["partition"]
        row_details = support(anonymous, union, joint)
        assert len(anonymous) == row["length"] and row_details["original"]["rank"] == row["repeats"]
        for panel, start, end in row["legs"]:
            glyphs = raw[panel][start:end]
            for cuts, key in [(set(), "original"), (union, "remaining_after_union"),
                              (joint, "remaining_after_joint")]:
                assert direct_support(glyphs, cuts) == row_details[key]
        details[pid] = row_details
    sets = [evaluate(details, group) for group in geometry["max_sets"]]
    screen.dump("support_loss.json", dict(
        calibration=calibration, rows=details, max_sets=sets,
        mainly=sets[0]["calls"] and calibration["qualified"],
    ), began)
    print("Primary rank retained:", sets[0]["retained_rank"], "of", sets[0]["original_rank"],
          "p =", sets[0]["p"])
    print("Controls:", calibration["plant_calls"], calibration["uniform_calls"])


if __name__ == "__main__":
    run()
