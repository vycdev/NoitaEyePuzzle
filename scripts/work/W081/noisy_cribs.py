"""Conservative inference with one potentially misunderstood return crib."""

from collections import Counter
import random
from time import perf_counter

from reader_returns import (
    GENERATED, RESULTS, SCAN_CAP, deck_reads, digest, folded_graph, graph_endpoint, project_rune,
    sample_key, utc, windows, write,
)
from replay import accepts, prefix_congruence, product


COHORTS = {11: range(20261203084101, 20261203084117),
           83: range(20261203084301, 20261203084317)}
DEPTHS = (0, 8, 32)
LENGTHS = range(3, 13)


def changed(word):
    return (*word[:-1], (word[-1] + 1) % 4)


def select(source, emits, start, stop, count, eligible, forbidden, remaining):
    selected = {}
    scanned = 0
    for left, end, word in windows(source, start, stop, LENGTHS):
        if scanned == remaining:
            break
        scanned += 1
        actual = emits[left] == emits[end]
        if (eligible is None or actual == eligible) and word not in forbidden:
            selected.setdefault(word, actual)
            if len(selected) == count:
                break
    return selected, scanned


def membership(words, queries, audit):
    graph = folded_graph(words)
    assert all(graph_endpoint(graph, word) == 0 for word in words)
    accepts_primary = [graph_endpoint(graph, word) == 0 for word in queries]
    if audit:
        replayed = prefix_congruence(words)
        assert accepts_primary == [accepts(replayed, word) for word in queries]
    return accepts_primary


def mask(bits):
    return sum(1 << i for i, bit in enumerate(bits) if bit)


def score(membership_mask, truth):
    return {"correct": bin(membership_mask & truth).count("1"),
            "false": bin(membership_mask & ~truth).count("1")}


def robust(words, negative, holdout, truth, audited, known_removal=None):
    queries = (*negative, *holdout)
    candidates = []
    for i in range(len(words)):
        surviving_words = words[:i] + words[i + 1:]
        outputs = membership(surviving_words, queries, audited or i == known_removal)
        candidates.append((outputs[:len(negative)], mask(outputs[len(negative):])))
    results = {}
    for depth in DEPTHS:
        alive = [i for i, (negatives, _) in enumerate(candidates) if not any(negatives[:depth])]
        unanimous = (1 << len(holdout)) - 1 if alive else 0
        for survivor in alive:
            unanimous &= candidates[survivor][1]
        row = score(unanimous, truth)
        row["survivors"] = len(alive)
        row["no_consistent_deletion"] = int(not alive)
        if known_removal is not None:
            row["kept_true_deletion"] = int(known_removal in alive)
            assert row["kept_true_deletion"]
        results[str(depth)] = row
    return results


def run_packet(source, degree, index, seed):
    start = 896 * (index % 7)
    train_end = start + 2048
    negative_end = train_end + 512
    holdout_end = negative_end + 1536
    key = sample_key(seed, degree)
    emits = deck_reads(source, key)
    positive, train_scan = select(source, emits, start, train_end, 48, True, set(), SCAN_CAP)
    past = set(positive) | {changed(word) for word in positive}
    negative, negative_scan = select(source, emits, train_end, negative_end, 32, False, set(),
                                     SCAN_CAP - train_scan)
    holdout, holdout_scan = select(source, emits, negative_end, holdout_end, 512, None,
                                   past | set(negative), SCAN_CAP - train_scan - negative_scan)
    report = {"seed": seed, "scans": [train_scan, negative_scan, holdout_scan],
              "counts": [len(positive), len(negative), len(holdout)]}
    if report["counts"] != [48, 32, 512]:
        report["status"] = "SHORTAGE"
        return report, {}
    assert all((product(word, key)[0] == 0) == value
               for word, value in {**positive, **negative, **holdout}.items())

    words = list(positive)
    targets = [i for i, word in enumerate(words) if product(changed(word), key)[0] != 0]
    rng = random.Random(seed + 100_000)
    first = rng.choice(targets)
    feasible = [i for i in targets if changed(words[i]) != changed(words[first])]
    second = rng.choice(feasible)

    one = words[:]
    one[first] = changed(words[first])
    two = one[:]
    two[second] = changed(words[second])
    kept = words[:first] + words[first + 1:]
    truth = mask(holdout.values())
    held_words = list(holdout)
    negative_words = list(negative)
    oracle = score(mask(membership(kept, held_words, True)), truth)
    raw = score(mask(membership(one, held_words, True)), truth)
    alleles = {
        "zero": robust(words, negative_words, held_words, truth, index < 2),
        "one": robust(one, negative_words, held_words, truth, index < 2, first),
        "two": robust(two, negative_words, held_words, truth, index < 2),
    }
    for depth in map(str, DEPTHS):
        cell = alleles["one"][depth]
        assert not cell["false"] and not alleles["zero"][depth]["false"]
        cell["qualifies"] = cell["correct"] >= max(2, (oracle["correct"] + 1) // 2)
        assert cell["correct"] <= oracle["correct"]
    report.update({"status": "COMPLETE", "oracle": oracle, "raw_single_error": raw,
                   "stress": alleles, "actual_heldout_returns": bin(truth).count("1"),
                   "candidate_corruptions": len(targets), "changed_ordinals": [first + 1, second + 1]})
    detail = {"positive": words, "negative": negative_words, "holdout": list(holdout.items()), "key": key}
    return report, detail


def main():
    start = perf_counter()
    source = project_rune()
    cohorts = {}
    details = {}
    for degree, seeds in COHORTS.items():
        packets = []
        detail_packets = []
        for i, seed in enumerate(seeds):
            packet, detail = run_packet(source, degree, i, seed)
            packets.append(packet)
            detail_packets.append(detail)
            print(degree, seed, packet["status"], packet.get("oracle"), flush=True)
        completed = [packet for packet in packets if packet["status"] == "COMPLETE"]
        aggregate = {}
        for arm in ("zero", "one", "two"):
            aggregate[arm] = {}
            for depth in map(str, DEPTHS):
                scores = Counter()
                for packet in completed:
                    scores.update(packet["stress"][arm][depth])
                    scores["packets_with_false"] += packet["stress"][arm][depth]["false"] > 0
                aggregate[arm][depth] = dict(scores)
        raw_scores = Counter()
        oracle_scores = Counter()
        for packet in completed:
            raw_scores.update(packet["raw_single_error"])
            raw_scores["packets_with_false"] += packet["raw_single_error"]["false"] > 0
            oracle_scores.update(packet["oracle"])
        cohorts[degree] = {"completed": len(completed), "packets": packets,
                           "aggregate": aggregate, "raw_single_error": dict(raw_scores),
                           "oracle": dict(oracle_scores),
                           "qualifies": aggregate["one"]["32"].get("qualifies", 0) >= 12}
        details[degree] = detail_packets
    bulk = GENERATED / "noisy_cribs_full.json"
    write(bulk, details)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start,
               "detail_sha256": digest(bulk), "cohorts": cohorts}
    write(RESULTS / "noisy_cribs.json", receipt)


if __name__ == "__main__":
    main()
