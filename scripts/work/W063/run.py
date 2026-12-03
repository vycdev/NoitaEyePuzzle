"""Primary W063 run and its frozen controls."""

import itertools
import json
import math
import random
import sys
import time
from collections import Counter

import blocks
import replay

sys.path.insert(0, str(replay.ROOT / "scripts/work/W005"))
import monic_blocks as w005


PASSAGES = (8, 10, 14, 17)
TINY_SEED = 20261203063
PLANT_SEED = 20261203163
NULL_SEED = 20261203263


def assess(order, packet, rows=None, want_witness=False):
    cells, witnesses = blocks.solve(order, packet, want_witness)
    audit, audit_witnesses = replay.solve(order, packet, want_witness)
    assert cells == audit
    assert witnesses.keys() == audit_witnesses.keys()
    if want_witness:
        for (zero, mode), count in cells.items():
            if count[1]:
                assert count[1] % 2 == 0
                for source in (witnesses, audit_witnesses):
                    blocks.check_witness(order, rows or packet, zero, mode, set(source[zero, mode]))
    return cells, witnesses, audit_witnesses


def tiny_packet(rng, order, plant):
    chart = rng.sample(range(order), order)
    first, second = chart[1:order // 2 + 1], chart[order // 2 + 1:]
    packet = []
    for _ in range(4):
        if plant:
            destinations = (first, second)[::rng.choice((-1, 1))]
            image = dict(zip(chart, [chart[0]] + [
                y for side in destinations for y in rng.sample(side, len(side))
            ]))
        else:
            image = dict(enumerate(rng.sample(range(order), order)))
        support = rng.sample(range(order), rng.randrange(order + 1))
        packet.append(tuple((x, image[x]) for x in support))
    return tuple(packet)


def all_partial_permutations(order):
    for support_size in range(order + 1):
        for support in itertools.combinations(range(order), support_size):
            for image in itertools.permutations(range(order), support_size):
                yield tuple(zip(support, image))


def tiny_controls():
    rng = random.Random(TINY_SEED)
    checks = Counter()
    outcomes = Counter()

    def check(order, packet, cohort):
        cells, _, _ = assess(order, packet)
        brute = replay.brute_namings(order, packet)
        assert {k: v[1] for k, v in cells.items() if v[1]} == brute
        checks[cohort] += 1
        outcomes[f"{cohort}_compatible"] += bool(brute)
        return cells

    for order in (5, 7):
        for is_plant in (True, False):
            cohort = f"order{order}_{'plants' if is_plant else 'unrestricted'}"
            for _ in range(256):
                packet = tiny_packet(rng, order, is_plant)
                cells = check(order, packet, cohort)
                if is_plant:
                    assert any(count for _, count in cells.values())
    for arrow in all_partial_permutations(5):
        check(5, (arrow,), "order5_all_single_partial_arrows")
    for image in itertools.permutations(range(7)):
        check(7, (tuple(enumerate(image)),), "order7_all_single_full_arrows")

    forced = (((0, 0), (1, 3), (2, 4), (3, 1), (4, 2)),)
    cells = check(5, forced, "forced_singleton")
    assert {zero for (zero, _), (_, count) in cells.items() if count} == {0}
    parity = (((1, 1),),)
    assert check(5, parity, "parity_only")[0, (1,)] == ("parity", 0)
    balance = (((1, 2), (2, 3), (3, 4)),)
    assert check(7, balance, "balance_only")[0, (0,)] == ("balance", 0)
    return {"packets": checks, "outcomes": outcomes}


def input_packet():
    bodies, ranks, record = w005.load_bodies()
    packets = [w005.eye_arrow(window, bodies, ranks) for window in w005.PASSAGES]
    assert tuple(p["passage"] for p in packets) == PASSAGES
    rows = tuple(
        tuple(zip((ranks[x] for x in bodies[left][start:stop]),
                  (ranks[y] for y in bodies[right][dest:dest_stop])))
        for _, left, start, stop, right, dest, dest_stop in w005.PASSAGES
    )
    primary = tuple(tuple(entry["distinct_pairs"]) for entry in packets)
    audit, audit_rows, csv_sha256 = replay.extract(record["chart_in_rank_order"])
    assert primary == audit and rows == audit_rows
    record["csv_path"] = str(replay.CSV_PATH.relative_to(replay.ROOT))
    record["csv_sha256"] = csv_sha256
    return primary, rows, record


def summarize(order, results, compact=False):
    cells, witnesses, audit = results
    counts = Counter(stage for stage, _ in cells.values())
    accepted = []
    for (zero, mode), (_, labelled) in cells.items():
        if not labelled:
            continue
        accepted.append({
            "zero": zero, "mode": mode, "unnamed_partitions": labelled // 2,
            "side": witnesses.get((zero, mode)),
            "independent_side": audit.get((zero, mode)),
        })
    output = {
        "order": order,
        "stages": counts,
        "feasible_cells": len(accepted),
        "compatibility": bool(accepted),
        "unnamed_partitions_with_modes": sum(cell["unnamed_partitions"] for cell in accepted),
    }
    if not compact:
        output["witness_cells"] = accepted
        output["replay_cells"] = [[zero, mode, stage, value] for (zero, mode), (stage, value) in cells.items()
                                  if stage != "singleton"]
    return output


def positive_controls(supports, keys, images, seed=PLANT_SEED):
    rng = random.Random(seed)
    outputs = []
    for index in range(8):
        rename = rng.sample(range(83), 83)
        inverse = {label: rank for rank, label in enumerate(rename)}
        zero = rename[0]
        side = {rename[x] for x in w005.SQUARES}
        arrows, planted_modes, factors = [], [], []
        for i, support in enumerate(supports):
            choices = [rng.randrange(len(images)) for _ in range(2 + (index + i) % 4)]
            current = tuple(range(83))
            for choice in choices:
                current = tuple(images[choice][y] for y in current)
            assert current[0] == 0 and len(set(current)) == 83
            planted_modes.append(int(current[1] not in w005.SQUARES))
            full = tuple((x, rename[current[inverse[x]]]) for x in range(83))
            blocks.check_witness(83, (full,), zero, (planted_modes[-1],), side)
            arrows.append(tuple(full[x] for x in support))
            factors.append([keys[choice] for choice in choices])
        mode = tuple(planted_modes)
        blocks.check_witness(83, arrows, zero, mode, side)
        results = assess(83, arrows, want_witness=True)
        assert results[0][zero, mode][0] == "pass"
        outputs.append({
            **summarize(83, results, compact=True),
            "factors": factors, "planted_zero": zero, "planted_mode": mode,
            "planted_side": sorted(side), "arrows": arrows,
        })
    return outputs


def unrestricted(rng, supports, order=83):
    packet = []
    for support in supports:
        image = rng.sample(range(order), order)
        packet.append(tuple((x, image[x]) for x in support))
    return tuple(packet)


def run():
    started = time.perf_counter()
    checks = tiny_controls()
    tiny_seconds = time.perf_counter() - started
    keys, images, census = w005.census()
    packet, rows, record = input_packet()
    supports = [tuple(sorted(x for x, _ in arrow)) for arrow in packet]
    plants = positive_controls(supports, keys, images)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(8):
        null_packet = unrestricted(rng, supports)
        nulls.append({
            **summarize(83, assess(83, null_packet), compact=True),
            "arrows": null_packet,
        })
    eye = summarize(83, assess(83, packet, rows, want_witness=True))
    null_passes = sum(row["compatibility"] for row in nulls)
    receipt = {
        "work": "W063",
        "python": sys.version.split()[0],
        "seeds": {"tiny": TINY_SEED, "plants": PLANT_SEED, "nulls": NULL_SEED},
        "input": record,
        "controls": checks,
        "census": census,
        "plants": plants,
        "nulls": nulls,
        "eye": {
            **eye,
            "passages": PASSAGES,
            "arrows": packet,
            "rows": rows,
            "eligible_singletons": blocks.zero_candidates(83, packet),
            "exact_chart_assignments_with_modes": eye["unnamed_partitions_with_modes"]
            * 2 * math.factorial(41) ** 2,
        },
        "binary_upper_add_one_tail": (1 + null_passes) / 9 if eye["compatibility"] else 1,
        "tiny_seconds": tiny_seconds,
        "runtime_seconds": time.perf_counter() - started,
    }
    path = replay.ROOT / "results/work/W063/block_invariant.json"
    path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("controls", "binary_upper_add_one_tail", "runtime_seconds")}))
    print(json.dumps({key: value for key, value in receipt["eye"].items()
                      if key not in ("arrows", "rows", "witness_cells", "replay_cells")}))


if __name__ == "__main__":
    run()
