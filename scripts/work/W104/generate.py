"""Generate synthetic tree-related triplet packets and exact-histogram controls."""

import argparse
import bisect
import itertools
import random
from collections import Counter
from dataclasses import dataclass
from time import perf_counter

import common as c


CLASSES = (0, 1, 2)


@dataclass(frozen=True)
class Prefix:
    labels: tuple = ()
    classes: tuple = ()
    missing: int | None = None


class Source:
    def __init__(self, seeds, exponent):
        chart_rng = random.Random(seeds[0])
        labels = list(range(sum(c.SIZES)))
        chart_rng.shuffle(labels)
        starts = list(itertools.accumulate((0, *c.SIZES)))
        self.groups = tuple(labels[a:b] for a, b in zip(starts, starts[1:]))
        self.chart = [None] * len(labels)
        for cls, group in enumerate(self.groups):
            for label in group:
                self.chart[label] = cls
        self.phase = chart_rng.randrange(3)
        self.trace_rng = random.Random(seeds[1])
        self.label_rng = random.Random(seeds[2])
        self.weights = tuple(tuple((r + 1) ** -exponent for r in range(n)) for n in c.SIZES)

    def draw(self, cls, excluded):
        eligible, weights = zip(*(item for item in zip(self.groups[cls], self.weights[cls])
                                  if item[0] not in excluded))
        ends = tuple(itertools.accumulate(weights))
        return eligible[bisect.bisect(ends, self.label_rng.random() * ends[-1], 0, len(ends) - 1)]

    def extend(self, prefix, length, siblings=()):
        missing = prefix.missing
        classes = list(prefix.classes)
        while len(classes) < self.phase and len(classes) < length:
            classes.append(self.trace_rng.randrange(3))
        while len(classes) + 3 <= length:
            if self.trace_rng.randrange(3) == 0:
                doubled = self.trace_rng.randrange(3) if missing is None else missing
                missing = self.trace_rng.choice([cls for cls in CLASSES if cls != doubled])
                triple = [doubled, doubled, 3 - doubled - missing]
            else:
                triple = list(CLASSES)
            self.trace_rng.shuffle(triple)
            classes.extend(triple)
        while len(classes) < length:
            classes.append(self.trace_rng.randrange(3))
        stream = list(prefix.labels)
        for pos, cls in enumerate(classes[len(stream):], start=len(stream)):
            excluded = {stream[-1]} if stream else set()
            if pos == len(prefix.labels):
                excluded.update(siblings)
            stream.append(self.draw(cls, excluded))
        return Prefix(tuple(stream), tuple(classes), missing)

    def nested(self):
        phase = self.phase
        root = self.extend(Prefix(), phase + 6)
        mids, bodies = [], [None] * len(c.LENGTHS)
        states = {"root": root.missing, "medium": [], "long": []}
        for first, second, held in c.GROUPS:
            medium = self.extend(root, phase + 12, [old.labels[phase + 6] for old in mids])
            mids.append(medium)
            long = self.extend(medium, phase + 18)
            bodies[second] = self.extend(medium, c.LENGTHS[second], [long.labels[phase + 12]])
            bodies[first] = self.extend(long, c.LENGTHS[first])
            bodies[held] = self.extend(long, c.LENGTHS[held], [bodies[first].labels[phase + 18]])
            states["medium"].append(medium.missing)
            states["long"].append(long.missing)
        return bodies, states


def shape(triple):
    """Return the doubled/missing roles and the mask of doubled cell slots."""
    counts = tuple(triple.count(cls) for cls in CLASSES)
    if max(counts) != 2:
        return None, None, max(counts)
    doubled = counts.index(2)
    return doubled, counts.index(0), tuple(cls == doubled for cls in triple)


def adjacent_double(body):
    return any(a == b for a, b in zip(body, body[1:]))


def swap_neighborhood(holdout, chart, phase, protect):
    """Enumerate all eligible transpositions, minimizing only broken link count."""
    best, candidates, eligible = None, [], Counter()
    for body_index, body in enumerate(holdout):
        stop = phase + 3 * ((len(body) - phase) // 3)
        slots = {i: i - ((i - phase) % 3) for i in range(phase, stop)}
        roles = {i: shape(tuple(chart[x] for x in body[i:i + 3])) for i in range(phase, stop, 3)}
        imperfect = [i for i in roles if roles[i][0] is not None]
        links = tuple(zip(imperfect, imperfect[1:]))
        incident = {start: set() for start in roles}
        for a, b in links:
            incident[a].add((a, b))
            incident[b].add((a, b))
        for i, j in itertools.combinations(range(protect, len(body)), 2):
            if chart[body[i]] == chart[body[j]]:
                continue
            replaced = {i: body[j], j: body[i]}
            edges = {p for p in (i - 1, i, j - 1, j) if p < len(body) - 1}
            if any(replaced.get(p, body[p]) == replaced.get(p + 1, body[p + 1]) for p in edges):
                continue
            starts = {slots[p] for p in replaced if p in slots}
            changed = {}
            for start in starts:
                triple = tuple(chart[replaced.get(p, body[p])] for p in range(start, start + 3))
                changed[start] = shape(triple)
            if any(changed[start][2] != roles[start][2] for start in starts):
                continue
            check = set().union(*(incident[start] for start in starts))
            broken = sum(changed.get(a, roles[a])[1] != changed.get(b, roles[b])[0] for a, b in check)
            if not broken:
                continue
            eligible[broken] += 1
            if best is None or broken < best:
                best, candidates = broken, []
            if broken == best:
                candidates.append((body_index, i, j))
    return best, candidates, dict(eligible)


def swap_control(holdout, chart, phase, rng):
    best, candidates, eligible = swap_neighborhood(holdout, chart, phase, phase + 19)
    assert candidates, "No eligible recurrence-breaking single transpose"
    k, i, j = rng.choice(candidates)
    changed = [list(body) for body in holdout]
    changed[k][i], changed[k][j] = changed[k][j], changed[k][i]
    return changed, {"edit": (k, i, j), "broken_links": best, "eligible_by_links": eligible}


def rotation_control(holdout, phase, rng):
    protect = phase + 19
    changed, starts, offsets, menu_sizes = [], [], [], []
    for body in holdout:
        candidates = []
        for start in range(protect, len(body) - 1):
            head, suffix = body[:start], body[start:]
            for offset in range(1, len(suffix)):
                rotated = suffix[offset:] + suffix[:offset]
                if offset % 3 and rotated != suffix and not adjacent_double(head + rotated):
                    candidates.append((offset, head + rotated))
            if candidates:
                break
        assert candidates, "No admissible phase-scrambling rotation"
        offset, result = rng.choice(candidates)
        changed.append(result)
        starts.append(start)
        offsets.append(offset)
        menu_sizes.append(len(candidates))
    return changed, {"starts": starts, "offsets": offsets, "eligible_per_body": menu_sizes}


def profile_answers(bodies, chart, phase):
    normalized = c.prior.canonical(chart)
    return [[(start, *(tuple(normalized[label] for label in body[start:start + 3]).count(cls)
                       for cls in CLASSES)) for start in range(phase, len(body) - 2, 3)]
            for body in bodies]


def build_packet(seeds, exponent=0.6):
    source = Source(seeds, exponent)
    bodies, states = source.nested()
    train, holdout = (list(b.labels) for b in bodies[:6]), (list(b.labels) for b in bodies[6:])
    holdout = list(holdout)
    swap, swap_audit = swap_control(holdout, source.chart, source.phase, random.Random(seeds[3]))
    rotation, rotation_audit = rotation_control(holdout, source.phase, random.Random(seeds[4]))
    arms = dict(zip(c.ARMS, (holdout, swap, rotation)))
    answers = {
        "seeds": seeds, "chart": source.chart, "phase": source.phase, "ranks": source.groups,
        "states": states, "plant_classes": [body.classes for body in bodies],
        "profiles": {arm: profile_answers(data, source.chart, source.phase) for arm, data in arms.items()},
        "swap": swap_audit, "rotation": rotation_audit,
    }
    return list(train), arms, answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("main",))
    args = parser.parse_args()
    fixed = c.load(c.receipt(args.cohort, "freeze"))
    for name, metadata in fixed["sources"].items():
        c.verify(c.ROOT / name, metadata)
    assert fixed["protocol"] == c.record(c.NOTE)
    began, wall = c.utc(), perf_counter()
    training, holdout, answers = {}, {}, {}
    for packet in range(c.PACKETS):
        key = f"p{packet:02d}"
        seeds = [104001000 + 16 * packet + role for role in range(5)]
        training[key], holdout[key], answers[key] = build_packet(seeds)
    assert len({seed for ans in answers.values() for seed in ans["seeds"]}) == c.PACKETS * 5
    inputs = {"training": training, "holdout": holdout, "answers": answers}
    for stage, data in inputs.items():
        c.save(c.datafile(args.cohort, stage), data)
    c.save(c.receipt(args.cohort, "inputs"), {
        "began_utc": began, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "freeze": c.record(c.receipt(args.cohort, "freeze")),
        "files": {stage: c.record(c.datafile(args.cohort, stage)) for stage in inputs},
    })
    print(f"Generated {len(training)} matched packets", flush=True)


if __name__ == "__main__":
    main()
