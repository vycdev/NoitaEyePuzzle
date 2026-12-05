"""Minimum alternate distance in a legal rectangle union and sharp controls."""

from itertools import product
from time import process_time

import audit
from common import OUT, forward, model, replay
import factor

THRESHOLD = model.CELLS - model.MIN_CORRECT


def distance(left, right):
    assert len(left) == len(right)
    return sum(a != b for a, b in zip(left, right))


def clipped_neighbors(rectangles, reference, threshold=THRESHOLD):
    """Two legal heads at one base disagree everywhere within a body."""
    assert all(2 * threshold < len(body) for body in reference)
    found = set()
    for _, panels in rectangles:
        text, total = [], 0
        for expected, panel in zip(reference, panels):
            near = [(distance(expected, body), body) for body in panel]
            near = [(cost, body) for cost, body in near if cost <= threshold]
            assert len(near) <= 1
            if not near:
                break
            cost, body = near[0]
            text.append(body)
            total += cost
        else:
            if 0 < total <= threshold:
                found.add(tuple(text))
    return len(found)


def closest(rectangles, reference):
    candidate = None
    for base, panels in rectangles:
        costs = [sorted((distance(ref, text), text) for text in panel)
                 for ref, panel in zip(reference, panels)]
        total = sum(chosen[0][0] for chosen in costs)
        best = [chosen[0][1] for chosen in costs]
        if total == 0:
            changes = [(chosen[1][0], index, chosen[1][1]) for index, chosen in enumerate(costs)
                       if len(chosen) > 1]
            if not changes:
                continue
            total, panel, body = min(changes)
            best[panel] = body
        entry = (total, base, tuple(best))
        if candidate is None or entry < candidate:
            candidate = entry
    return candidate


def independent_distance(rectangles, reference):
    best = None
    for _, panels in rectangles:
        reachable = 1
        for ref, panel in zip(reference, panels):
            next_set = 0
            for body in panel:
                next_set |= reachable << sum(p != q for p, q in zip(ref, body))
            reachable = next_set
        positive = reachable & ~1
        if positive:
            least = (positive & -positive).bit_length() - 1
            best = least if best is None else min(best, least)
    return best


def tiny_control():
    reference = (bytes([0, 0]), bytes([1, 1]))
    cells = tuple(bytes(pair) for pair in product(range(2), repeat=2))
    options = [tuple(body for rank, body in enumerate(cells) if (1 << rank) & subset)
               for subset in range(1, 16)]
    cases = 0
    for left, right in product(options, repeat=2):
        rectangles = [((0, 1, 1), (left, right))]
        offered = closest(rectangles, reference)
        truth = min((sum(distance(p, q) for p, q in zip(reference, row))
                     for row in product(left, right) if row != reference), default=None)
        assert independent_distance(rectangles, reference) == truth
        assert (offered[0] if offered else None) == truth
        cases += 1
    return cases


def choose_last(core_wires, base, core, charts):
    missing = set(range(model.RADIX + 1)).difference(*map(set, core_wires))
    if len(missing) > len(core_wires):
        return None
    k, a, b = base
    finals = []
    for wire in core_wires:
        offset = (k + a * core + b * wire[-2] + wire[-1]**2) % model.RADIX
        finals.append({charts[wire[-1]][(offset + plain) % model.RADIX]: plain
                       for plain in range(len(model.ALPHABET))})
    owners = {}

    def augment(label, visited):
        for index, lookup in enumerate(finals):
            if index not in visited and label in lookup:
                visited.add(index)
                if index not in owners or augment(owners[index], visited):
                    owners[index] = label
                    return True
        return False

    for label in sorted(missing):
        if not augment(label, set()):
            return None
    return [lookup[owners[index]] if index in owners else 0
            for index, lookup in enumerate(finals)]


def certificate():
    start = process_time()
    charts = replay.charts_for(model.RADIX)
    feasible, found = 0, None
    for core, offset, b in product(range(1, 28), range(model.RADIX), model.B_VALUES):
        heads = [core] * len(model.LENGTHS)
        longer, next_longest = sorted(range(len(model.LENGTHS)), key=model.LENGTHS.__getitem__)[-2:]
        heads[longer], heads[next_longest] = core - 1, core + 1
        base = (offset, 1, b)
        incomplete = [[initial] + [core] * (length - 2)
                      for initial, length in zip(heads, model.LENGTHS)]
        wires = [model.encrypt(body, (*base, body[0])) for body in incomplete]
        endings = choose_last(wires, base, core, charts)
        if endings is None:
            continue
        feasible += 1
        if found is not None:
            continue
        actual = [body + [final] for body, final in zip(incomplete, endings)]
        alternative = [[2 * core - body[0], *body[1:]] for body in actual]
        wire = [model.encrypt(body, (*base, body[0])) for body in actual]
        other = ((offset + 2 * core) % model.RADIX, -1, b)
        model.packet_shape(wire)
        forward(wire, actual, (*base, *heads))
        forward(wire, alternative, (*other, *(body[0] for body in alternative)))
        reference = tuple(map(bytes, actual))
        rows = factor.rectangle_rows(wire, model.RADIX, len(model.ALPHABET), model.BASE_KEYS)
        literal = list(audit.rectangles(wire, model.RADIX, len(model.ALPHABET),
                                       model.BASE_KEYS, model.HEAD, reemit=True))
        assert rows == literal
        nearest, rival, text = closest(rows, reference)
        assert nearest == independent_distance(literal, reference) == 2
        threshold_classes = clipped_neighbors(rows, reference)
        forward(wire, list(map(list, text)), (*rival, *(body[0] for body in text)))
        found = {"key": [*base, *heads], "alternate_key": [*other, *(body[0] for body in alternative)],
                 "references": [actual, alternative], "wire": wire, "closest": nearest,
                 "nearby_distinct_alternatives": threshold_classes, "classes": factor.distinct_count(rows)}
    assert found is not None
    model.write(OUT / "equivalence.json", {"utc": model.utc(), "witness": found, "settings": 6642,
                                         "feasible": feasible, "tiny_checks": tiny_control(),
                                         "cpu_seconds": process_time() - start})


if __name__ == "__main__":
    certificate()
