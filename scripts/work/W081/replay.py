"""Audit the W081 packet and replay its predictions via prefix congruence."""

from itertools import chain, islice
from time import perf_counter

from reader_returns import BOOK, GENERATED, RESULTS, SEEDS, digest, read, utc, write


def prefix_congruence(words):
    """Build a signed prefix trie, then impose closure of the stated equalities."""
    edges = set()
    prefixes = {()}
    for word in words:
        for i, label in enumerate(word):
            left, right = word[:i], word[:i + 1]
            edges.add((left, label, right))
            edges.add((right, -1 - label, left))
            prefixes.add(right)
    root_class = {(), *words}
    classes = [root_class] + [{prefix} for prefix in sorted(prefixes - root_class)]
    while True:
        class_of = {prefix: i for i, group in enumerate(classes) for prefix in group}
        targets = {}
        for left, label, right in edges:
            targets.setdefault((class_of[left], label), set()).add(class_of[right])
        conflict = next((split for split in targets.values() if len(split) > 1), None)
        if conflict is None:
            return {key: next(iter(target)) for key, target in targets.items()}
        first = min(conflict)
        classes[first].update(chain.from_iterable(classes[i] for i in conflict - {first}))
        classes = [group for i, group in enumerate(classes) if i == first or i not in conflict]


def accepts(graph, word):
    state = 0
    for label in word:
        key = state, label
        if key not in graph:
            return False
        state = graph[key]
    return state == 0


def verse_codes():
    raw = BOOK.read_bytes().decode("utf-8")
    verse = raw.split("WAINAMOINEN’S SOWING.\r\n", 1)[1].split("\r\nRUNE III.\r\n", 1)[0]
    return tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ".index(letter) % 4
                 for letter in verse.upper() if "A" <= letter <= "Z")


def product(word, actions):
    """Compute the chronological product by updating every position in parallel."""
    images = tuple(range(len(actions[0])))
    for label in word:
        images = tuple(actions[label][old] for old in images)
    return images


def candidates(source, left=0):
    return ((start, start + size, source[start:start + size])
            for start in range(left, len(source) - 2)
            for size in (3, 4, 5, 6, 7, 8)
            if start + size <= len(source))


def as_rows(rows):
    return [(left, right, tuple(word)) for left, right, word in rows]


def audit_primary():
    start = perf_counter()
    source = verse_codes()
    inputs = read(GENERATED / "primary_inputs.json")
    predictions = read(GENERATED / "primary_predictions.json")
    answers = read(GENERATED / "primary_answers.json")
    counts = {"source_windows": 0, "prediction_memberships": 0, "positive_edges": 0,
              "endpoint_images": 0, "literal_memberships": 0}
    assert [row["seed"] for row in inputs] == list(SEEDS)
    for packet, predicted, answer in zip(inputs, predictions["rows"], answers):
        assert packet["seed"] == predicted["seed"] == answer["seed"]
        actions = answer["actions"]
        assert len(actions) == 4 and all(sorted(p) == list(range(11)) for p in actions)
        training = {}
        frontier = 0
        for scanned, (left, right, word) in enumerate(islice(candidates(source), 50_000), 1):
            frontier = max(frontier, right)
            if product(word, actions)[0] == 0:
                training.setdefault(word, (left, right, word))
                if len(training) == 12:
                    break
        assert list(training.values()) == as_rows(packet["training"])
        assert (frontier, scanned) == (packet["holdout_start"], packet["scanned"][0])
        holdout = {}
        for count, (left, right, word) in enumerate(
                islice(candidates(source, frontier), 50_000 - scanned), 1):
            if word not in training:
                holdout.setdefault(word, (left, right, word))
                if len(holdout) == 48:
                    break
        assert list(holdout.values()) == as_rows(packet["holdout"])
        assert count == packet["scanned"][1]
        counts["source_windows"] += scanned + count
        literal = [i for i, word in enumerate(holdout) if word in training]
        assert literal == predicted["menus"]["literal"]
        counts["literal_memberships"] += len(holdout)
        for (x, y), word in zip(answer["withheld_endpoints"], holdout):
            assert (x == y) == (product(word, actions)[0] == 0)
            counts["endpoint_images"] += 1
        modified = [word[:-1] + ((word[-1] + 1) % 4,) if index in range(0, 12, 2) else word
                    for index, word in enumerate(training)]
        for menu, words in (("true", list(training)), ("corrupt", modified)):
            graph = prefix_congruence(words)
            assert all(accepts(graph, word) for word in words)
            counts["positive_edges"] += len(words)
            accepted = [i for i, word in enumerate(holdout) if accepts(graph, word)]
            assert accepted == predicted["menus"][menu]
            counts["prediction_memberships"] += len(holdout)
    receipt = {"written_utc": utc(), "source_letters": len(source), "comparisons": counts,
               "primary_predictions_sha256": digest(GENERATED / "primary_predictions.json"),
               "seconds": perf_counter() - start}
    write(RESULTS / "primary_replay.json", receipt)
    print(receipt)


if __name__ == "__main__":
    audit_primary()
