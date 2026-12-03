"""Recognize and transfer W181's fixed six-cell equality pattern."""

from collections import defaultdict
from dataclasses import dataclass

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRAIN = NAMES[:6]
HOLD = NAMES[6:]
CUT = 24
WIDTH = 6


@dataclass
class Score:
    hits: dict
    support: dict
    nominated: tuple
    literal: set
    cross_cut: set
    replay: set

    def pairs(self):
        pairs = {middle: set() for middle in self.nominated}
        for _, left, _, right, _, middle, _ in self.replay:
            pairs[middle].add(tuple(sorted((left, right))))
        return pairs

    @property
    def statistic(self):
        return max(map(len, self.pairs().values()), default=0)

    @property
    def passing(self):
        return tuple(sorted(middle for middle, pairs in self.pairs().items() if len(pairs) >= 2))


def motif(window):
    x, t, i, v, second_i, second_x = window
    return x == second_x and i == second_i and len({x, t, i, v}) == 4


def arrows(left, right, omit=-WIDTH):
    forward, inverse = {}, {}
    for at, (source, target) in enumerate(zip(left, right)):
        if omit <= at < omit + WIDTH:
            continue
        if forward.setdefault(source, target) != target or inverse.setdefault(target, source) != source:
            return None
    return forward, inverse


def predict(source, target, kept_map):
    if kept_map is None:
        return False
    forward, inverse = kept_map
    return (
        tuple(forward.get(value) for value in source) == target
        and tuple(inverse.get(value) for value in target) == source
    )


def score(bodies, atlas):
    hits = {name: {} for name in NAMES}
    for name in NAMES:
        body = bodies[name]
        for start in range(CUT, len(body) - WIDTH + 1):
            window = tuple(body[start:start + WIDTH])
            if motif(window):
                hits[name][start] = window

    support = defaultdict(set)
    for name in TRAIN:
        for window in hits[name].values():
            support[window[1:5]].add(window[0])
    nominated = tuple(sorted(middle for middle, flanks in support.items() if len(flanks) >= 3))
    nominated_set = set(nominated)

    literal = set()
    licensed = defaultdict(set)
    for name in HOLD:
        for start, window in hits[name].items():
            middle = window[1:5]
            if middle in nominated_set:
                literal.add((name, start, middle))
                licensed[name, start].add(middle)

    cross_cut = set()
    for pid, source, start, target, other, width in atlas:
        if source not in TRAIN or target not in HOLD:
            continue
        left, right = bodies[source][start:start + width], bodies[target][other:other + width]
        if arrows(left, right) is None:
            continue
        for at, window in hits[source].items():
            offset = at - start
            target_at = other + offset
            middle = window[1:5]
            if middle not in nominated_set or not 0 <= offset <= width - WIDTH:
                continue
            observed = hits[target].get(target_at)
            if observed and predict(window, observed, arrows(left, right, offset)):
                proof = (pid, source, at, target, target_at, middle, "mapped")
                cross_cut.add(proof)
                licensed[target, target_at].add(middle)

    replay = set()
    for pid, source, start, target, other, width in atlas:
        if source not in HOLD or target not in HOLD:
            continue
        left, right = bodies[source][start:start + width], bodies[target][other:other + width]
        if arrows(left, right) is None:
            continue
        for offset in range(width - WIDTH + 1):
            source_at, target_at = start + offset, other + offset
            first = hits[source].get(source_at)
            second = hits[target].get(target_at)
            if not first or not second:
                continue
            chart = arrows(left, right, offset)
            backwards = (chart[1], chart[0]) if chart else None
            directions = (
                (source, source_at, target, target_at, first, second, chart),
                (target, target_at, source, source_at, second, first, backwards),
            )
            for left_name, left_at, right_name, right_at, a, b, local in directions:
                for middle in licensed[left_name, left_at]:
                    proof = (pid, left_name, left_at, right_name, right_at, middle)
                    if a == b:
                        replay.add((*proof, "literal"))
                    if predict(a, b, local):
                        replay.add((*proof, "mapped"))

    return Score(hits, dict(support), nominated, literal, cross_cut, replay)


def summarize(result, details=False):
    report = {
        "hits": {name: len(result.hits[name]) for name in NAMES},
        "training_middle_count": len(result.support),
        "max_flanks": max(map(len, result.support.values()), default=0),
        "nominated": result.nominated,
        "literal_count": len(result.literal),
        "cross_cut_count": len(result.cross_cut),
        "cross_cut_pairs": sorted({(x[1], x[3]) for x in result.cross_cut}),
        "replay_count": len(result.replay),
        "statistic": result.statistic,
        "passing": result.passing,
    }
    if details:
        report.update(
            windows={name: sorted(rows.items()) for name, rows in result.hits.items()},
            support=sorted((middle, sorted(flanks)) for middle, flanks in result.support.items()),
            literal=sorted(result.literal),
            cross_cut=sorted(result.cross_cut),
            replay=sorted(result.replay),
            body_pairs=sorted((middle, sorted(pairs)) for middle, pairs in result.pairs().items()),
        )
    return report
