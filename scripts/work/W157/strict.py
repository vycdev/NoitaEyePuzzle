"""Full-size physical calibration for strict three-occupant overlap gaps."""

import hashlib
from pathlib import Path
import random
import resource
import time

import review
import screen
from screen import BODY_NAMES, GROUPS, Offsets, SUFFIX_LENGTHS, grouped, physical_step

CPU_CAP = 120
SEED = 15720261207


def key(rng):
    size = 83
    hold = rng.randrange(size)
    positions = [pos for pos in range(size) if pos != hold]
    rng.shuffle(positions)
    base = list(range(size))
    owner = {}
    supports, targets = [], []
    offset = 0
    for group, (length, copies, budget) in enumerate(GROUPS):
        support = set()
        for copy in range(copies):
            cycle = positions[offset:offset + length]
            offset += length
            for src, dst in zip(cycle, cycle[1:] + cycle[:1]):
                base[src] = dst
                owner[src] = group
            if length == 2:
                support.update(cycle[:2 if copy < copies - 1 else 1])
            else:
                support.update(cycle[:budget])
                targets.append((length, tuple(cycle[:3])))
        supports.append(support)
    return hold, base, owner, supports, targets


def sources(base, supports, targets, rng):
    allowed = set().union(*supports)
    target_labels = {x for _, labels in targets for x in labels}
    observed = [set() for _ in base]
    p = list(range(len(base)))
    lead = rng.choice(sorted(allowed))
    plain = [[lead] for _ in BODY_NAMES]
    for tick in range(max(SUFFIX_LENGTHS)):
        active = [i for i, size in enumerate(SUFFIX_LENGTHS) if tick < size]
        rng.shuffle(active)
        selected = [x for length, labels in targets if tick % length < 6 for x in labels]
        if len(selected) > len(active):
            raise ValueError("Reserved triple exceeded the number of active bodies")
        fillers = [x for x in range(len(base)) if p[x] in allowed and x not in target_labels]
        rng.shuffle(fillers)
        fillers.sort(key=lambda x: len(observed[x]))
        selected += fillers[:len(active) - len(selected)]
        for body, label in zip(active, selected, strict=True):
            pos = p[label]
            if pos not in allowed:
                raise ValueError("Synthetic event left its supplied support")
            plain[body].append(pos)
            observed[label].add(tick)
        p = [base[x] for x in p]
    return lead, plain, observed


def trial(rng, index):
    hold, base, owner, supports, targets = key(rng)
    lead, plain, observed = sources(base, supports, targets, rng)
    initial = base.copy()
    initial[lead], initial[hold] = initial[hold], initial[lead]
    inverse = [base.index(pos) for pos in range(len(base))]
    packets = []
    for name, body in zip(BODY_NAMES, plain):
        deck = initial.copy()
        encrypted = []
        for pos in body:
            encrypted.append(deck[pos])
            deck[hold], deck[pos] = deck[pos], deck[hold]
            deck = [deck[j] for j in inverse]
        packets.append([name, encrypted])

    confirmed_hold, times, frames = review.frame(packets, len(base))
    if confirmed_hold != hold or times != {x: observed[x] for x in owner}:
        raise ValueError("Strict planted frame mismatch")
    for (_, encrypted), (_, frame), body in zip(packets, frames, plain):
        deck = initial.copy()
        for pos, expected in zip(body, encrypted):
            actual, deck = physical_step(deck, pos, base, hold)
            if actual != expected:
                raise ValueError("Independent strict physical replay disagrees")
        for tick, (x, expected) in enumerate(zip(frame, body[1:])):
            for _ in range(tick):
                x = base[x]
            if x != expected:
                raise ValueError("Independent strict address recurrence disagrees")

    _, cells, meta = grouped.tables(times, 8)
    designated = meta["designated"]
    allocation = tuple(owner[x] for x in designated)
    masks = screen.allocation_masks(allocation, 3)
    fixed = dict(zip(designated, allocation))
    if screen.matching(times, GROUPS, fixed, times)["cut"] is not None:
        raise ValueError("Strict physical plant failed Hall")

    triples = []
    for length, labels in targets:
        group = owner[labels[0]]
        members = tuple(x for x in designated if owner[x] == group)
        if not set(labels) <= set(members) or any({t % length for t in times[x]} != set(range(6)) for x in labels):
            raise ValueError("The complete strict triple was not designated")
        model = Offsets(times, times, length, designated)
        exact = model.joint(tuple(sorted(labels)))
        pair_floor = grouped.moment(18, exact["pair_sum"])
        joint_floor = grouped.moment(18, exact["joint_max"])
        expect = (15, 14, 7, 8, 8)
        seen = (exact["pair_sum"], exact["joint_max"], pair_floor, joint_floor, exact["minimum_union"])
        if seen != expect:
            raise ValueError(("Strict full-size moment control disagrees", seen))
        old_floor = cells[length][1][masks[group]]
        new_floor = max(old_floor, model.correction(members)["corrected_moment"])
        if new_floor > 8:
            raise ValueError("Strict physical plant rejected")
        triples.append({"length": length, "designated_pair_floor": pair_floor, "designated_joint_floor": joint_floor,
                        "old_group_floor": old_floor, "new_group_floor": new_floor, **exact})
    return {"case": index, "hold": hold, "designated": designated, "allocation": allocation,
            "body_reencryptions": sum(map(len, plain)), "triples": triples}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    screen.write("strict_started", {"utc": screen.stamp(), "process_cpu_cap_seconds": CPU_CAP, "seed": SEED,
                                    "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    rng = random.Random(SEED)
    controls = [trial(rng, index) for index in range(8)]
    screen.write("strict", {"utc": screen.stamp(), "controls": controls,
                            "cpu_seconds": time.process_time() - start_cpu,
                            "wall_seconds": time.monotonic() - start_wall})
    print("full-size strict triple checks:", sum(len(x["triples"]) for x in controls))


if __name__ == "__main__":
    main()
