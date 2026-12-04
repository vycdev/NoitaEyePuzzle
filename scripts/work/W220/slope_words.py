"""Harvest replayable necessary multiplier constraints from observed paths."""

from collections import defaultdict
from itertools import combinations
from math import gcd

from certificates import partial_orbits, path
from cores import actions_for
from inputs import IDS


def signature(word):
    return tuple(word.count(i) - word.count(-i) for i in IDS)


def rule_signature(record, p):
    first = signature(record["first"])
    if record["kind"] == "equality":
        second = signature(record["second"])
        raw = tuple(a - b for a, b in zip(first, second))
        orders = (0,)
    elif record["kind"] == "fixed":
        raw, orders = first, (0,)
    else:
        raw = first
        d = len(record["starts"])
        if d == p:
            orders = (0,)
        elif (p - 1) % d:
            orders = ()
        else:
            orders = tuple(j * ((p - 1) // d) for j in range(1, d) if gcd(j, d) == 1)
    reduced = tuple(a % (p - 1) for a in raw)
    negated = tuple(-a % (p - 1) for a in raw)
    return min(reduced, negated), orders


def census(packet, retained, deadline, depth=6):
    actions, clash = actions_for(packet.types, sorted(retained))
    assert clash is None
    labels = sorted({x for j in retained for x in packet.types[j][1:]})
    identity = {x: (x, 0) for x in labels}
    agenda = [((), identity)]
    images = {tuple((x, x) for x in labels)}
    double = defaultdict(dict)
    for x, y in combinations(labels, 2):
        double[x, x, y, y][(0, 0, 0, 0)] = [(((), 0))]
    constraints = {}

    def add(rule, mask):
        key = rule_signature(rule, packet.p)
        if not any(key[0]) and 0 in key[1]:
            return
        current = constraints.setdefault(key, [])
        if any(prior["mask"] & mask == prior["mask"] for prior in current):
            return
        current[:] = [prior for prior in current if prior["mask"] & mask != mask]
        current.append({**rule, "mask": mask})
        current.sort(key=lambda r: (bin(r["mask"]).count("1"), r["mask"]))
        del current[16:]

    visited = 0
    for _ in range(depth):
        children = []
        for parent, observations in agenda:
            deadline()
            for move, action in sorted(actions.items()):
                if parent and move == -parent[-1]:
                    continue
                word = parent + (move,)
                image = {}
                for start, (x, used) in observations.items():
                    if x in action:
                        y, j = action[x]
                        image[start] = (y, used | (1 << j))
                if len(image) < 2:
                    continue
                visited += 1
                sig = signature(word)
                for x, y in combinations(image, 2):
                    a, ma = image[x]
                    b, mb = image[y]
                    footprint = ma | mb
                    readers = double[x, a, y, b]
                    for old_sig, exemplars in readers.items():
                        if sig == old_sig:
                            continue
                        for before, old_mask in exemplars:
                            add({"kind": "equality", "first": before, "second": word,
                                 "starts": [x, y]}, footprint | old_mask)
                    previous = readers.setdefault(sig, [])
                    if not any(old_mask & footprint == old_mask for _, old_mask in previous):
                        previous.append((word, footprint))
                        previous.sort(key=lambda r: (bin(r[1]).count("1"), r[1]))
                        del previous[4:]
                    if x == a and y == b:
                        add({"kind": "fixed", "first": word,
                             "starts": [x, y]}, footprint)
                checked = set()
                for x in image:
                    step, trail = x, []
                    while step in image and step not in checked and step not in trail:
                        trail.append(step)
                        step = image[step][0]
                    if step in trail:
                        cycle = trail[trail.index(step):]
                        if len(cycle) > 1:
                            mask = 0
                            for q in cycle:
                                mask |= image[q][1]
                            add({"kind": "cycle", "first": word, "starts": cycle}, mask)
                    checked.update(trail)
                key = tuple((x, y) for x, (y, _) in image.items())
                if key not in images:
                    images.add(key)
                    children.append((word, image))
        agenda = children
    return constraints, visited


def audit_rule(packet, rule, constraint):
    allowed = set(j for j in range(len(packet.types)) if rule["mask"] & (1 << j))
    used = set()
    ends = {}
    for key in ("first", "second"):
        if key in rule:
            ends[key] = []
            for x in rule["starts"]:
                y, trace = path(packet, allowed, rule[key], x)
                used.update(trace)
                ends[key].append(y)
    assert used == allowed
    starts = rule["starts"]
    assert len(starts) == len(set(starts))
    if rule["kind"] == "equality":
        assert len(starts) == 2 and ends["first"] == ends["second"]
    elif rule["kind"] == "fixed":
        assert len(starts) == 2 and ends["first"] == starts
    else:
        assert len(starts) > 1 and len(starts) in partial_orbits(
            dict(zip(starts, ends["first"])))[0]
    assert rule_signature(rule, packet.p) == constraint


def primitive(p):
    for candidate in range(2, p):
        values = tuple(pow(candidate, e, p) for e in range(p - 1))
        if len(set(values)) == p - 1:
            return candidate, values
    raise AssertionError("no primitive root")


def rule_passes(p, primitive_powers, slopes, constraint):
    coeffs, exponents = constraint
    direct = 1
    logarithm = 0
    for a, k in zip(slopes, coeffs):
        direct = direct * pow(a, k, p) % p
        logarithm += primitive_powers.index(a) * k
    agree = logarithm % (p - 1) in exponents
    assert agree == (direct in {primitive_powers[k] for k in exponents})
    return agree
