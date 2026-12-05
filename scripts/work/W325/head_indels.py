"""Exhaust minor raw-parity alignment slips in the two formula lines."""

import json
import random
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from scripts.work.W325 import replay, screen


NODE_CAP = 1_000_000
TIME_CAP = 180
SEED = 32511000


class Capped(Exception):
    pass


class Budget:
    def __init__(self):
        self.expiry = perf_counter() + TIME_CAP
        self.nodes = 0
        self.aggregate = 0

    def reset_start(self):
        self.nodes = 0

    def step(self):
        self.nodes += 1
        self.aggregate += 1
        if self.nodes > NODE_CAP or (self.nodes % 128 == 1 and perf_counter() > self.expiry):
            raise Capped


def direct(text, body, start, remaining, nodes):
    forward, inverse = {}, {}
    path = []

    def visit(i, j, edits):
        nodes.step()
        if i == len(text):
            return tuple(path) if path else None
        if len(text) - i > len(body) - j + edits:
            return None
        if j < len(body):
            letter, glyph = text[i], body[j]
            key, other = (j % 2, letter), (j % 2, glyph)
            if forward.get(key, glyph) == glyph and inverse.get(other, letter) == letter:
                new = key not in forward
                if new:
                    forward[key], inverse[other] = glyph, letter
                path.append((i, j))
                answer = visit(i + 1, j + 1, edits)
                path.pop()
                if new:
                    del forward[key]
                    del inverse[other]
                if answer is not None:
                    return answer
        if edits:
            answer = visit(i + 1, j, edits - 1)
            if answer is not None:
                return answer
            if path and j < len(body):
                return visit(i, j + 1, edits - 1)
        return None

    return visit(0, start, remaining)


def jump(text, body, start, remaining, nodes):
    """Choose the next retained source offset and physical cell directly."""
    path = []
    by_phase = ([], [])

    def visit(i, j, edits):
        nodes.step()
        if len(text) - i <= edits and path:
            return tuple(path)
        if len(text) - i > len(body) - j + edits:
            return None
        for si in range(i, min(i + edits + 1, len(text))):
            left = edits - (si - i)
            last = min(len(body), j + left + 1) if path else min(len(body), j + 1)
            for gj in range(j, last):
                phase = by_phase[gj % 2]
                if any((letter == text[si]) != (glyph == body[gj]) for letter, glyph in phase):
                    continue
                path.append((si, gj))
                phase.append((text[si], body[gj]))
                answer = visit(si + 1, gj + 1, left - (gj - j))
                phase.pop()
                path.pop()
                if answer is not None:
                    return answer
        return None

    return visit(0, start, remaining)


def verified_path(text, body, start, cap, path):
    if path is None:
        return None
    src, dst = zip(*path)
    assert dst[0] == start
    assert list(src) == sorted(set(src)) and list(dst) == sorted(set(dst))
    edits = len(text) - len(src) + dst[-1] - dst[0] + 1 - len(dst)
    assert edits <= cap
    for phase in (0, 1):
        letters = "".join(text[i] for i, j in path if j % 2 == phase)
        glyphs = [body[j] for _, j in path if j % 2 == phase]
        replay.read_exact(letters, glyphs, 1, 0)
    return edits


def subset_truth(text, body, start, cap):
    for length in range(1, min(len(text), len(body) - start) + 1):
        for a in combinations(range(len(text)), length):
            for tail in combinations(range(start + 1, len(body)), length - 1):
                b = (start,) + tail
                if len(text) - length + b[-1] - start + 1 - length > cap:
                    continue
                if all((text[a[i]] == text[a[j]]) == (body[b[i]] == body[b[j]])
                       for i, j in combinations(range(length), 2) if (b[i] - b[j]) % 2 == 0):
                    return True
    return False


def tiny():
    patterns = [p for n in range(1, 5) for p in product((0, 1), repeat=n)]
    nodes = (Budget(), Budget())
    comparisons = 0
    for text, body in product(patterns, repeat=2):
        text = "".join(map(str, text))
        for start, cap in product(range(len(body)), range(3)):
            expected = subset_truth(text, body, start, cap)
            for engine, tracker in zip((direct, jump), nodes):
                tracker.reset_start()
                path = engine(text, body, start, cap, tracker)
                assert (path is not None) == expected
                verified_path(text, body, start, cap, path)
            comparisons += 1
    return comparisons


def minimum(text, body, start, cap, engine, tracker):
    tracker.reset_start()
    for limit in range(max(0, len(text) - len(body) + start), cap + 1):
        path = engine(text, body, start, limit, tracker)
        if path is not None:
            assert verified_path(text, body, start, limit, path) == limit
            return limit, path
    return None, None


def controls(head):
    rng = random.Random(SEED)
    rows = []
    trackers = (Budget(), Budget())
    for case in range(24):
        cost = 1 + case // 6
        deleted = case % (cost + 1)
        skipped = cost - deleted
        start = rng.randrange(1, 60)
        omit = set(rng.sample(range(1, len(head) - 1), deleted))
        retained = sorted(set(range(len(head))) - omit)
        sparse_len = len(retained) + skipped
        gap = set(rng.sample(range(1, sparse_len - 1), skipped))
        observed_indices = sorted(set(range(sparse_len)) - gap)
        path = tuple((k, start + t) for k, t in zip(retained, observed_indices))
        alphabet = sorted(set(head))
        charts = [dict(zip(alphabet, rng.sample(screen.LABELS, len(alphabet)))) for _ in range(2)]
        body = [rng.randrange(83) for _ in range(start + sparse_len)]
        for i, j in path:
            body[j] = charts[j % 2][head[i]]
        assert verified_path(head, body, start, cost, path) == cost
        outcomes = [minimum(head, body, start, cost, engine, tracker)
                    for engine, tracker in zip((direct, jump), trackers)]
        assert outcomes[0][0] == outcomes[1][0] and outcomes[0][0] is not None
        rows.append((case, cost, deleted, skipped, start, outcomes[0][0]))
    return rows


def main():
    begun = perf_counter()
    truth = tiny()
    primary = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    head, _, _ = replay.book_text(primary["source"])
    controlled = controls(head)
    bodies, frames = replay.physical_data()
    trackers = (Budget(), Budget())
    survivors, unknown = [], []
    rejected = Counter()
    for panel, body in bodies.items():
        for start in range(len(body) - len(head) + 5):
            results = []
            for engine, tracker in zip((direct, jump), trackers):
                try:
                    results.append(minimum(head, body, start, 4, engine, tracker))
                except Capped:
                    results.append(("UNKNOWN", None))
            a, b = results
            if "UNKNOWN" in (a[0], b[0]):
                unknown.append((panel, start, a[0], b[0]))
                continue
            assert a[0] == b[0]
            if a[0] is None:
                rejected[panel] += 1
                continue
            for result, path in results:
                assert verified_path(head, body, start, 4, path) == result
                assert all(body[j] == frames[panel][j + 1]["value"] for _, j in path)
            survivors.append((panel, start, a[0], a[1], b[1]))
    result = dict(tiny_subset_truth_checks=truth, controls=controlled, rejected=dict(rejected),
                  survivors=survivors, unknown=unknown,
                  nodes=[tracker.aggregate for tracker in trackers],
                  wall_seconds=perf_counter() - begun)
    screen.dump(screen.OUT / "HEAD_INDELS.json", result)
    print({"rejected": sum(rejected.values()), "survivors": len(survivors),
           "unknown": len(unknown), "seconds": result["wall_seconds"]})


if __name__ == "__main__":
    main()
