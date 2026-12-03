"""Profile same-reader folding across fixed training and holdout budgets."""

from collections import Counter, deque
from math import ceil
from time import perf_counter

from reader_returns import (
    GENERATED, RESULTS, SCAN_CAP, chronological_image, corrupt_words, deck_reads,
    digest, folded_graph, graph_endpoint, project_rune, sample_key, utc, windows, write,
)
from replay import accepts, prefix_congruence, product, verse_codes


TRAIN_COUNTS = (12, 24, 48, 96, 192)
HOLDOUT_COUNTS = (48, 512)
SLOTS = {11: range(20261203081101, 20261203081133),
         83: range(20261203081301, 20261203081333)}


def collect(source, reads, start):
    boundary = start + 4096
    train = {}
    for scanned, (left, end, word) in enumerate(windows(source, start, boundary), 1):
        if reads[left] == reads[end]:
            train.setdefault(word, (left, end))
        if len(train) == max(TRAIN_COUNTS) or scanned == SCAN_CAP:
            break

    heldout = {}
    for checked, (left, end, word) in enumerate(windows(source, boundary, boundary + 1280), 1):
        if word not in train:
            heldout.setdefault(word, (left, end))
        if len(heldout) == max(HOLDOUT_COUNTS):
            break
    return train, heldout, scanned, checked


def graph_shape(graph):
    states = {0} | {state for state, _ in graph}
    transitions = sum(label >= 0 for _, label in graph)
    return {"vertices": len(states), "positive_edges": transitions,
            "complete": transitions == 4 * len(states)}


def orbit_images(graph, actions):
    """Check the graph's locally defined permutation action against the actual key."""
    images = {0: 0}
    queue = deque([0])
    while queue:
        state = queue.popleft()
        for label in range(-4, 4):
            destination = graph.get((state, label))
            if destination is None:
                continue
            image = chronological_image((label,), actions, images[state])
            if destination in images:
                assert images[destination] == image
            else:
                images[destination] = image
                queue.append(destination)
    return len(set(images.values()))


def scores(predictions, truth):
    hits = sum(predicted and correct for predicted, correct in zip(predictions, truth))
    false = sum(predicted and not correct for predicted, correct in zip(predictions, truth))
    positives = sum(truth)
    return {"correct": hits, "false": false, "truth": positives,
            "qualifies": hits >= max(2, ceil(positives / 4)) and false == 0}


def profile_packet(source, degree, index, seed):
    start = 1024 * (index % 6)
    actions = sample_key(seed, degree)
    reads = deck_reads(source, actions)
    train, holdout, scanned, checked = collect(source, reads, start)
    assert all(product(word, actions)[0] == 0 for word in train)
    truth = [reads[left] == reads[end] for left, end in holdout.values()]
    assert truth == [product(word, actions)[0] == 0 for word in holdout]
    menus = {}
    for train_count in TRAIN_COUNTS:
        words = list(train)[:train_count]
        if len(words) < train_count or len(holdout) < max(HOLDOUT_COUNTS):
            continue
        menus[train_count] = {}
        variants = {"true": words, "corrupt": corrupt_words(words),
                    "rotated": [tuple((a + 1) % 4 for a in word) for word in words]}
        for name, training in variants.items():
            graph = folded_graph(training)
            replay_graph = prefix_congruence(training)
            predicted = [graph_endpoint(graph, word) == 0 for word in holdout]
            assert predicted == [accepts(replay_graph, word) for word in holdout]
            shape = graph_shape(graph)
            assert all(graph_endpoint(graph, word) == 0 for word in training)
            heldout_scores = {n: scores(predicted[:n], truth[:n]) for n in HOLDOUT_COUNTS}
            row = {"graph": shape, "holdouts": heldout_scores,
                   "valid_training": sum(product(word, actions)[0] == 0 for word in training)}
            if name == "true":
                images = orbit_images(graph, actions)
                row["distinct_planted_images"] = images
                row["injective"] = shape["vertices"] == images
                assert all(score["false"] == 0 for score in heldout_scores.values())
            menus[train_count][name] = row
        assert menus[train_count]["true"]["graph"] == menus[train_count]["rotated"]["graph"]
    packet = {"seed": seed, "segment_start": start, "training_selected": len(train),
              "holdout_selected": len(holdout), "training_scanned": scanned,
              "holdout_scanned": checked, "menus": menus}
    return packet


def run_degree(degree, source):
    packets = [profile_packet(source, degree, i, seed) for i, seed in enumerate(SLOTS[degree])]
    summary = {}
    for count in TRAIN_COUNTS:
        checked = [packet["menus"][count] for packet in packets if count in packet["menus"]]
        this = {"complete_packets": len(checked)}
        for holdout_count in HOLDOUT_COUNTS:
            by_size = {}
            for method in ("true", "corrupt", "rotated"):
                aggregate = Counter()
                for packet in checked:
                    aggregate.update(packet[method]["holdouts"][holdout_count])
                by_size[method] = dict(aggregate)
            this[str(holdout_count)] = by_size
        this["core"] = {"injective": sum(row["true"]["injective"] for row in checked),
                        "complete": sum(row["true"]["graph"]["complete"] for row in checked)}
        this["replayed_memberships"] = len(checked) * max(HOLDOUT_COUNTS) * 3
        summary[count] = this
    bars = summary[96]["512"]
    qualifies = bars["true"].get("qualifies", 0) >= 24 and all(
        bars[name].get("qualifies", 0) <= 4 for name in ("corrupt", "rotated")
    )
    return {"qualifies": qualifies, "summary": summary, "packets": packets}


def main():
    start = perf_counter()
    source = project_rune()
    assert source == verse_codes()
    cohorts = {}
    for degree in SLOTS:
        cohorts[degree] = run_degree(degree, source)
        print(degree, cohorts[degree]["qualifies"], cohorts[degree]["summary"], flush=True)
    body = {"written_utc": utc(), "seconds": perf_counter() - start, "cohorts": cohorts}
    rows_file = GENERATED / "profile_full.json"
    write(rows_file, body)
    receipt = {"written_utc": body["written_utc"], "seconds": body["seconds"],
               "detail_sha256": digest(rows_file), "cohorts": {
                   degree: {k: v for k, v in rows.items() if k != "packets"}
                   for degree, rows in cohorts.items()
               }}
    write(RESULTS / "profile.json", receipt)


if __name__ == "__main__":
    main()
