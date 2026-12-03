"""Paired marker and ordinary-rejoin controls with the public Eye fork depths."""

import itertools
import json
import random
import time
from collections import Counter

import replay
import screen

SEED = 185005
FIRST_GROUP = (0, 1, 2)
FORK_EDITS = ((3, 5), (5, 5), (4, 9), (7, 20), (8, 20), (1, 24), (2, 24))


def expected_depth(left, right):
    if left in FIRST_GROUP:
        return 24 if right in FIRST_GROUP else 2
    if left in (3, 5) or right in (3, 5):
        return 5
    return 9 if left == 4 else 20


def draw_roles(rng, alphabet, start, width):
    fixed = {0: alphabet - 1, 1: alphabet - 2, **{start + index: index for index in range(width)}}
    roles = []
    for pos in range(64):
        if pos in fixed:
            roles.append(fixed[pos])
        else:
            blocked = {roles[-1], fixed.get(pos + 1)}
            if pos == 2:
                blocked.update(range(width))
                blocked.update((alphabet - 1, alphabet - 2))
            if pos == start - 1:
                blocked.add(width)
            if pos == start + width:
                blocked.add(2 * width - 1)
            roles.append(rng.choice([role for role in range(alphabet) if role not in blocked]))
    assert screen.nondouble(roles)
    return roles


def paired(rng, start, width, alphabet):
    draw = rng.sample(screen.ALPHABET, 2 * alphabet + len(FORK_EDITS))
    left = draw[:alphabet]
    right = draw[alphabet:2 * alphabet]
    right[-2:] = left[-2:]
    marker = tuple(left[:width])
    ordinary = left[:width] + right[width:]
    inserted = right[:width] + left[:width] + right[2 * width:]
    roles = draw_roles(rng, alphabet, start, width)
    edits = {site: label for site, label in zip(FORK_EDITS, draw[2 * alphabet:])}
    packets = []
    for plant, second_chart in ((True, inserted), (False, ordinary)):
        packet = []
        for panel in range(9):
            chart = left if panel in FIRST_GROUP else second_chart
            assert len(chart) == len(set(chart)) == alphabet
            body = [chart[role] for role in roles]
            if plant:
                body[start:start + width] = marker
            for (p, pos), label in edits.items():
                if p == panel:
                    body[pos] = label
            for pos, role in enumerate(roles):
                wanted = edits.get((panel, pos), chart[role])
                if plant and start <= pos < start + width and (panel, pos) not in edits:
                    wanted = marker[pos - start]
                assert body[pos] == wanted
            assert screen.nondouble(body)
            packet.append(tuple(body))
        packets.append(tuple(packet))
    return packets, marker


def frozen_slot(packet, slot):
    forks = screen.pairs_by_fork(packet)
    t = screen.fork_eligible(forks, screen.TEST_PAIRS, slot)
    train = screen.fork_eligible(forks, screen.TRAIN_PAIRS, slot)
    held = screen.predict(packet, t, slot, detail=False)
    alternatives = [(0, 0), *((start, slot[1]) for start in range(1, 5) if start != slot[0])]
    other = [screen.predict(packet, t, other_slot, detail=False) for other_slot in alternatives]
    margin = held["correct"] - max(x["correct"] for x in other)
    repeats = screen.matching_size(screen.reuse_edges(packet, t, slot))
    tr = len(screen.reuse_edges(packet, train, slot))
    call = tr > 0 and repeats >= 2 and held["correct"] >= 3 and held["conflicts"] == 0 and margin > 0
    independent = replay.transfer(packet, t, slot)
    assert (independent["correct"], independent["conflicts"]) == (held["correct"], held["conflicts"])
    assert margin == independent["correct"] - max(replay.transfer(packet, t, x)["correct"] for x in alternatives)
    return {"correct": held["correct"], "conflicts": held["conflicts"], "matching": repeats, "train_reuse": tr,
            "margin": margin, "call": call}


def main():
    started = time.monotonic()
    rng = random.Random(SEED)
    archive, summaries = [], []
    for start, width, alphabet, repeat in itertools.product((3, 4), (1, 2, 3), (13, 27), (1, 2)):
        slot = start, width
        pair, marker = paired(rng, start, width, alphabet)
        archive.append(pair)
        for arm, packet in zip(("marker", "ordinary_rejoin"), pair):
            for left, right in itertools.combinations(range(9), 2):
                assert replay.first_difference(packet[left], packet[right]) == expected_depth(left, right)
            for panel in (0, 1, 2, 4, 6, 7, 8):
                assert tuple(packet[panel][pos] for pos in range(start, start + width)) == marker
            primary = screen.selector(packet)
            independent = replay.evaluate(packet)
            assert all(primary[field] == independent[field] for field in ("slot", "score", "call", "matching"))
            summaries.append({"arm": arm, "slot": slot, "alphabet_roles": alphabet, "replicate": repeat,
                              "selected": primary["slot"], "structure": primary["call"],
                              "score": primary["score"], "supplied_slot": frozen_slot(packet, slot)})
    bulk = screen.BULK / "stress_packets.json"
    bulk.write_text(json.dumps(archive, separators=(",", ":")) + "\n", encoding="utf-8")
    counts = Counter()
    for row in summaries:
        arm = row["arm"]
        counts[arm, "retrieved_slot"] += int(row["slot"] == row["selected"])
        counts[arm, "accepted"] += int(row["structure"] and (arm != "marker" or row["slot"] == row["selected"]))
        counts[arm, "oracle_accept"] += int(row["supplied_slot"]["call"])
        counts[arm, "oracle_three_arrows"] += int(row["supplied_slot"]["correct"] >= 3)
        counts[arm, "oracle_zero_conflicts"] += int(row["supplied_slot"]["conflicts"] == 0)
        counts[arm, "oracle_positive_gain"] += int(row["supplied_slot"]["margin"] > 0)
    results = [{"arm": arm, "metric": metric, "count": n} for (arm, metric), n in counts.items()]
    screen.as_json(screen.RESULTS / "stress.json", {"seed": SEED, "pairs": 24, "cases": summaries,
                   "counts": results, "packet_bytes": bulk.stat().st_size, "packet_sha256": screen.sha256(bulk),
                   "elapsed_seconds": round(time.monotonic() - started, 3)})
    print(results, flush=True)


if __name__ == "__main__":
    main()
