"""W346 fixed Type-2-node screen and calibrated Euler references."""

import argparse
from functools import lru_cache
from hashlib import sha256
import json
from math import prod
from random import Random
from statistics import median
from time import monotonic

from controls import (CUT, PANELS, ROOT, EulerReference, ProtectionReplay, equality_kernel,
                      finite_trail_checks, load_atlas, load_corpus, protected_positions)
from plants import paired_packet
from trie import END, compressed_membership, finite_membership_checks, literal_membership, previous_encoding

OUT = ROOT / "results/work/W346"
EYE_DRAWS = 399
POWER_DRAWS = 99
POWER_CASES = 24
EYE_SEEDS = {"opening": 3462026120501, "atlas": 3462026120502}
PLANT_SEED = 3462026120503
POWER_SEED = 3462026120504


def store(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, indent=None if compact else 2) + "\n")
    temporary.replace(path)


def source_checks():
    static = {"$": END, "a": -2, "b": -3}
    parameters = {c: i for i, c in enumerate("uvxyzw")}

    def raw(text):
        return tuple(static[c] if c in static else parameters[c] for c in text)

    def encoded(text):
        return tuple(static[c] if c in static else int(c) for c in text)

    for example in ("uvvvauuvb", "xyyyaxxyb"):
        assert previous_encoding(raw(example)) == encoded("0011a514b")
    assert previous_encoding(raw("xyabzwabzxbz$")) == encoded("00ab00ab49b3$")
    cases = (
        ("abaabaa", 13, ("b", "ba", "aabaa")),
        ("xyabzwabzxbz", 21, ("a", "b", "ab0", "0b0", "00ab00", "00ab40", "b00ab")),
    )
    for example, size, secondary in cases:
        t1, t2 = literal_membership(raw(example))
        assert (t1, t2) == compressed_membership(raw(example))
        assert len(t1) == size and t2 == set(map(encoded, secondary))

    # Table 1 counts include the terminal symbol in its reported lengths.
    earlier, later = "b", "a"
    fibonacci = {}
    by_length = {89: ((178, 12), (177, 12)),
                 144: ((285, 12), (285, 13)),
                 233: ((466, 15), (465, 15))}
    while len(later) <= max(by_length):
        if len(later) in by_length:
            for name, word, expected in zip(("static", "parameter"),
                                             (raw(later), tuple(0 if ch == "a" else 1 for ch in later)),
                                             by_length[len(later)]):
                result = literal_membership(word)
                assert result == compressed_membership(word)
                counts = tuple(map(len, result))
                assert counts == expected, (len(later), name, counts)
                fibonacci[f"{len(later) + 1}_{name}"] = counts
        earlier, later = later, later + earlier
    assert len(fibonacci) == 6
    return {"prev_examples": 3, "figure_1_3": {s: [t1, len(t2)] for s, t1, t2 in cases},
            "fibonacci_table": fibonacci}


def qualify():
    then = monotonic()
    result = {"source": source_checks(), "exact_membership": finite_membership_checks(),
              "trail_counts_by_length": finite_trail_checks()}
    result["seconds"] = monotonic() - then
    store(OUT / "qualification.json", result)
    return result


@lru_cache(maxsize=2048)
def replay_counts(row):
    literal = literal_membership(row)
    assert literal == compressed_membership(row)
    return tuple(map(len, literal))


@lru_cache(maxsize=8192)
def compressed_count(row):
    return len(compressed_membership(row)[1])


def packet_scores(packet, replay=True):
    if replay:
        return tuple(replay_counts(body[CUT:])[1] for body in packet)
    return tuple(compressed_count(body[CUT:]) for body in packet)


def rank(observed, references):
    below = sum(value < observed for value in references)
    ties = references.count(observed)
    return {"strictly_below": below, "ties": ties, "n": len(references),
            "median": median(references), "min": min(references), "max": max(references),
            "lower_tail": (1 + below + ties) / (1 + len(references))}


def hash_packet(packet):
    return sha256(b"".join(bytes(row) for row in packet)).hexdigest()


def eye_reference(bodies, atlas, atlas_replay, seed, observed):
    then = monotonic()
    masks = protected_positions(bodies, atlas)
    reference = EulerReference(bodies, masks, support=True)
    check = ProtectionReplay(bodies, atlas_replay)
    rng = Random(seed)
    seen = [set() for _ in bodies]
    panel_draws = []
    hamming = []
    hashes = []
    fixed_checks = 0
    for _ in range(EYE_DRAWS):
        shuffled = reference.draw(rng)
        fixed_checks += check.verify(shuffled)
        distances = [{i for i, (a, b) in enumerate(zip(old, new)) if a != b}
                     for old, new in zip(bodies, shuffled)]
        for ever, changed in zip(seen, distances):
            ever.update(changed)
        hamming.append(list(map(len, distances)))
        hashes.append(hash_packet(shuffled))
        panel_draws.append(packet_scores(shuffled))

    total = sum(observed)
    totals = list(map(sum, panel_draws))
    panel_ranks = []
    for i, score in enumerate(observed):
        scores = [row[i] for row in panel_draws]
        without = [value - excluded for value, excluded in zip(totals, scores)]
        panel_ranks.append({"panel": PANELS[i], "observed": score, "rank": rank(score, scores),
                            "leave_one_out": rank(total - score, without),
                            "ever_moved": sorted(seen[i]), "inventory": reference.inventory[i],
                            "unchanged_draws": sum(row[i] == 0 for row in hamming),
                            "hamming_median": median(row[i] for row in hamming)})
    exact_support = prod(interval["distinct_trails"] for row in reference.inventory for interval in row["intervals"])
    return {"seed": seed, "seconds": monotonic() - then, "pooled_rank": rank(total, totals),
            "strictly_below_matched_median": sum(row["observed"] < row["rank"]["median"] for row in panel_ranks),
            "panel_ranks": panel_ranks, "identity_draws": sum(not any(row) for row in hamming),
            "unique_packets": len(set(hashes)), "unique_scores": len(set(totals)),
            "exact_support": exact_support, "hamming_median": median(map(sum, hamming)),
            "hamming_max": max(map(sum, hamming)), "independent_fixed_cell_checks": fixed_checks,
            "draws": panel_draws, "hamming": hamming, "hashes": hashes}


def power_reference(packet, rng):
    masks = protected_positions(packet, {})
    reference = EulerReference(packet, masks)
    check = ProtectionReplay(packet, {})
    observed = packet_scores(packet)
    scores = []
    identities = 0
    for ordinal in range(POWER_DRAWS):
        shuffled = reference.draw(rng)
        check.verify(shuffled)
        identities += shuffled == packet
        scores.append(packet_scores(shuffled, replay=ordinal < 2))
    return {"observed": observed, "rank": rank(sum(observed), list(map(sum, scores))),
            "scores": scores, "identity_draws": identities, "sha256": hash_packet(packet)}


def power_controls(bodies):
    then = monotonic()
    rng = Random(PLANT_SEED)
    rows = []
    for i in range(POWER_CASES):
        positive, negative, geometry = paired_packet(bodies, rng)
        rows.append({"copy": power_reference(positive, Random(POWER_SEED + 2 * i)),
                     "no_copy": power_reference(negative, Random(POWER_SEED + 2 * i + 1)),
                     "geometry": geometry})
    return {"seconds": monotonic() - then, "seed": PLANT_SEED,
            "positive_calls": sum(row["copy"]["rank"]["lower_tail"] <= .05 for row in rows),
            "negative_calls": sum(row["no_copy"]["rank"]["lower_tail"] <= .05 for row in rows),
            "rows": rows}


def run_primary():
    then = monotonic()
    assert (OUT / "qualification.json").is_file(), "run the frozen qualification first"
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    for left, right in atlas.values():
        a, start, stop = left
        b, lo, hi = right
        assert stop - start == hi - lo
        assert equality_kernel(bodies[a][start:stop]) == equality_kernel(bodies[b][lo:hi])

    power = power_controls(bodies)
    store(OUT / "power.json", power, compact=True)
    print("Power calls and seconds:", power["positive_calls"], power["negative_calls"], power["seconds"], flush=True)

    observed = packet_scores(bodies)
    lengths = [len(body) - CUT for body in bodies]
    eye = {"panels": PANELS, "score_lengths": lengths, "observed": observed,
           "observed_type_one": [replay_counts(row[CUT:])[0] for row in bodies],
           "observed_pooled": sum(observed) / sum(lengths), "arms": {}}
    for name, seed in EYE_SEEDS.items():
        arm = eye_reference(bodies, atlas if name == "atlas" else {},
                            independently_parsed if name == "atlas" else {}, seed, observed)
        eye["arms"][name] = arm
        print(name, arm["pooled_rank"], arm["strictly_below_matched_median"], arm["seconds"], flush=True)
    eye["seconds_including_power"] = monotonic() - then
    arm_gate = all(arm["exact_support"] > 1 and arm["unique_scores"] > 1 for arm in eye["arms"].values())
    power_gate = power["positive_calls"] >= 18 and power["negative_calls"] <= 2
    eye_gate = all(arm["pooled_rank"]["lower_tail"] <= .05 and arm["strictly_below_matched_median"] >= 6
                   for arm in eye["arms"].values())
    eye["decision"] = {"movement_pass": arm_gate, "power_pass": power_gate, "eye_pass": eye_gate,
                       "verdict": ("SIGNAL" if eye_gate else "NOTHING") if arm_gate and power_gate else "UNCLEAR"}
    store(OUT / "primary.json", eye, compact=True)
    print("Eye Type-2 counts:", observed, "pooled score:", eye["observed_pooled"], eye["decision"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "primary"))
    stage = parser.parse_args().stage
    if stage == "qualify":
        print(json.dumps(qualify(), indent=2))
    else:
        run_primary()
