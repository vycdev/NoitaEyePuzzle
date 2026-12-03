"""Exhaust reused ragged column orders against sealed synthetic rank disclosures."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import signal
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
W020_SCRIPT = ROOT / "scripts/work/W020/screen.py"
sys.path.insert(0, str(W020_SCRIPT.parent))
from screen import flatten, literal_columns, pin, read, write


BULK = ROOT / "generated/work_W125"
RESULT = ROOT / "results/work/W125/rank_transfer.json"
NOTE = ROOT / "notes/work/WORK_W125.md"
TRAINING = BULK / "training.json"
COMMITMENT = BULK / "commitment.json"
FITTED = BULK / "fitted.json"
SEAL = BULK / "seal.json"
WIDTHS = (5, 6, 7, 8)
ARMS = ("reused", "independent", "single")
LENGTHS = (98, 117, 136)
BASE_SITES = (0, 1, 2, 11, 12, 23, 37, 53)
TRAINING_SITES = tuple(BASE_SITES + (length - 2, length - 1) for length in LENGTHS[:2])
PROBE_SITES = (29, 89)
MENU_SIZE = 46_200
STAGE_CAP = 180
SEED = 20261203153500


def digest_json(value):
    data = (json.dumps(value, indent=2) + "\n").encode("utf-8")
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


def protocol_pins():
    note = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = note.split("\n## What was run\n", 1)[0].strip().encode("utf-8")
    return {
        "protocol": {"bytes": len(protocol), "sha256": sha256(protocol).hexdigest()},
        "rank_transfer": pin(Path(__file__)),
        "w020": pin(W020_SCRIPT),
    }


def rng(case, stream):
    return Random(SEED + 100 * case + stream)


def geometry(length, order):
    full_rows, remainder = divmod(length, len(order))
    starts = [0] * len(order)
    ends = []
    offset = 0
    for column in order:
        starts[column] = offset
        offset += full_rows + (column < remainder)
        ends.append(offset)
    return starts, ends


def input_rank(offset, order, ends):
    slot = bisect_right(ends, offset)
    start = ends[slot - 1] if slot else 0
    return (offset - start) * len(order) + order[slot]


def output_offset(rank, starts):
    row, column = divmod(rank, len(starts))
    return starts[column] + row


def arithmetic_maps(length, orders):
    layouts = [(order, *geometry(length, order)) for order in orders]
    forward, inverse = [], []
    for index in range(length):
        rank = offset = index
        for order, _, ends in reversed(layouts):
            rank = input_rank(rank, order, ends)
        for _, starts, _ in layouts:
            offset = output_offset(offset, starts)
        forward.append(rank)
        inverse.append(offset)
    return forward, inverse


def literal_forward(length, orders):
    tape = range(length)
    for order in orders:
        tape = flatten(literal_columns(tape, order))
    return tape


def undo_literal(tape, order):
    width = len(order)
    rows = [[None] * min(width, len(tape) - start) for start in range(0, len(tape), width)]
    cells = iter(tape)
    for column in order:
        for row in rows:
            if column < len(row):
                row[column] = next(cells)
    return flatten(rows)


def literal_inverse(length, orders):
    tape = range(length)
    for order in reversed(orders):
        tape = undo_literal(tape, order)
    return tape


def build_packets():
    packets, truth = [], []
    for case, width in enumerate((5,) * 4 + (6,) * 4 + (7,) * 4 + (8,) * 4, start=1):
        first = rng(case, 1).sample(range(width), width)
        independent = rng(case, 2).sample(range(width), width)
        for arm_index, (arm, orders) in enumerate(zip(ARMS, ((first, first), (first, independent), (first,)))):
            tapes = [literal_forward(length, orders) for length in LENGTHS]
            probes = []
            for probe, position in enumerate(PROBE_SITES):
                target = tapes[-1][position]
                other_ranks = list(range(target)) + list(range(target + 1, LENGTHS[-1]))
                decoys = rng(case, 10 + 2 * arm_index + probe).sample(other_ranks, 2)
                probes.append([position, sorted([target, *decoys])])
            packets.append({
                "case": case,
                "arm": arm,
                "anchors": [[tape[site] for site in sites]
                            for tape, sites in zip(tapes, TRAINING_SITES)],
                "probes": probes,
            })
            truth.append({"case": case, "arm": arm, "orders": orders, "tapes": tapes})
    return packets, truth


def generate():
    packets, truth = build_packets()
    write(TRAINING, packets)
    write(COMMITMENT, {
        "frozen": protocol_pins(),
        "training": pin(TRAINING),
        "truth": digest_json(truth),
    })


def orders_menu():
    for width in WIDTHS:
        yield from permutations(range(width))


def training_ranks(order, length, sites):
    _, ends = geometry(length, order)
    middle_ranks = (input_rank(site, order, ends) for site in sites)
    return [input_rank(rank, order, ends) for rank in middle_ranks]


def fit():
    commitment = read(COMMITMENT)
    assert commitment["frozen"] == protocol_pins()
    assert commitment["training"] == pin(TRAINING)
    packets = read(TRAINING)
    survivors = [[] for _ in packets]
    first_rank_index = defaultdict(list)
    for packet_index, packet in enumerate(packets):
        first_rank_index[packet["anchors"][0][0]].append(packet_index)
    scanned = 0
    for order in orders_menu():
        scanned += 1
        first_ranks = training_ranks(order, LENGTHS[0], TRAINING_SITES[0])
        first_matches = [index for index in first_rank_index[first_ranks[0]]
                         if packets[index]["anchors"][0] == first_ranks]
        if first_matches:
            second_ranks = training_ranks(order, LENGTHS[1], TRAINING_SITES[1])
            for index in first_matches:
                packet = packets[index]
                if packet["anchors"][1] == second_ranks:
                    forward, inverse = arithmetic_maps(LENGTHS[-1], (order, order))
                    probe_match = all(forward[site] in ranks for site, ranks in packet["probes"])
                    survivors[index].append({
                        "order": order,
                        "forward": forward,
                        "inverse": inverse,
                        "probe_match": probe_match,
                    })
    assert scanned == MENU_SIZE
    write(FITTED, {"candidate_count_per_packet": scanned, "survivors": survivors})
    write(SEAL, {"training": pin(TRAINING), "fitted": pin(FITTED)})


def tiny_oracle():
    checks = Counter()
    for width in (2, 3, 4):
        orders = list(permutations(range(width)))
        for length in range(4 * width + 2):
            for steps in (1, 2):
                for chosen in product(orders, repeat=steps):
                    forward, inverse = arithmetic_maps(length, chosen)
                    assert forward == literal_forward(length, chosen)
                    assert inverse == literal_inverse(length, chosen)
                    assert [inverse[rank] for rank in forward] == list(range(length))
                    checks[f"width_{width}_passes_{steps}"] += 1
    return dict(checks)


def replay_menu(packets):
    targets = defaultdict(list)
    for index, packet in enumerate(packets):
        targets[tuple(map(tuple, packet["anchors"]))].append(index)
    survivor_orders = [[] for _ in packets]
    for order in orders_menu():
        first = literal_forward(LENGTHS[0], (order, order))
        first_disclosure = tuple(first[site] for site in TRAINING_SITES[0])
        second = literal_forward(LENGTHS[1], (order, order))
        second_disclosure = tuple(second[site] for site in TRAINING_SITES[1])
        for index in targets.get((first_disclosure, second_disclosure), ()):
            survivor_orders[index].append(list(order))
    return survivor_orders


def score_consensus(predictions, target, edges):
    correct, wrong, undecided_edges = [], [], []
    for edge in edges:
        options = {prediction[edge] for prediction in predictions}
        if len(options) != 1:
            undecided_edges.append(edge)
        elif options.pop() == target[edge]:
            correct.append(edge)
        else:
            wrong.append(edge)
    return correct, wrong, undecided_edges


def edge_pairs(tape):
    return list(zip(tape, tape[1:]))


def differences(tape):
    return [after - before for before, after in edge_pairs(tape)]


def grade_menu(models, truth, width, edges):
    truth_differences = differences(truth)
    true_break = [diff != width**2 for diff in truth_differences]
    diffs = [differences(model["forward"]) for model in models]
    indicators = [[diff != len(model["order"])**2 for diff in row]
                  for model, row in zip(models, diffs)]
    pairs_correct, pairs_wrong, _ = score_consensus(
        [edge_pairs(model["forward"]) for model in models], edge_pairs(truth), edges
    )
    diffs_correct, diffs_wrong, _ = score_consensus(diffs, truth_differences, edges)
    breaks_correct, breaks_wrong, unclear = score_consensus(indicators, true_break, edges)
    true_break_locations = [edge for edge in edges if true_break[edge]]
    correct_break_locations = [edge for edge in breaks_correct if true_break[edge]]
    qualified = bool(models and not breaks_wrong
                     and 10 * len(correct_break_locations) >= 9 * len(true_break_locations))
    return {
        "survivors": [model["order"] for model in models],
        "exact_maps": sum(model["forward"] == truth for model in models),
        "edges": len(edges),
        "correct_rank_pairs": len(pairs_correct),
        "wrong_rank_pairs": len(pairs_wrong),
        "correct_signed_differences": len(diffs_correct),
        "wrong_signed_differences": len(diffs_wrong),
        "true_breaks": true_break_locations,
        "correct_breaks": correct_break_locations,
        "correct_non_breaks": len(breaks_correct) - len(correct_break_locations),
        "wrong_break_calls": breaks_wrong,
        "undecided_edges": unclear,
        "qualified": qualified,
    }


def grade():
    commitment = read(COMMITMENT)
    seal = read(SEAL)
    assert commitment["frozen"] == protocol_pins()
    assert seal["training"] == commitment["training"] == pin(TRAINING)
    assert seal["fitted"] == pin(FITTED)
    packets, truth = build_packets()
    assert digest_json(packets) == seal["training"] and digest_json(truth) == commitment["truth"]
    fitted = read(FITTED)
    assert fitted["candidate_count_per_packet"] == MENU_SIZE
    survivors = fitted["survivors"]
    literal_survivors = replay_menu(packets)
    assert len(packets) == len(survivors) == len(truth) == 48
    oracles = tiny_oracle()

    all_edges = list(range(LENGTHS[-1] - 1))
    probe_edges = [edge for edge in all_edges if edge not in PROBE_SITES
                   and edge + 1 not in PROBE_SITES]
    cases = []
    for packet, expected, models, physical in zip(packets, truth, survivors, literal_survivors):
        assert [model["order"] for model in models] == physical
        for model in models:
            order = model["order"]
            assert model["forward"] == literal_forward(LENGTHS[-1], (order, order))
            assert model["inverse"] == literal_inverse(LENGTHS[-1], (order, order))
            assert all(model["inverse"][rank] == offset for offset, rank in enumerate(model["forward"]))
            assert model["probe_match"] == all(model["forward"][site] in options
                                                for site, options in packet["probes"])
        width = len(expected["orders"][0])
        heldout = expected["tapes"][-1]
        assert len(set(heldout)) == LENGTHS[-1]
        assert all(heldout[site] in options and len(set(options)) == 3
                   for site, options in packet["probes"])
        assert all(arithmetic_maps(length, expected["orders"])[0] == tape
                   for length, tape in zip(LENGTHS, expected["tapes"]))
        exact = grade_menu(models, heldout, width, all_edges)
        masked = grade_menu([model for model in models if model["probe_match"]], heldout,
                            width, probe_edges)
        arm = expected["arm"]
        assert len(exact["true_breaks"]) == (135 if arm == "single" else width**2 - 1)
        if arm == "reused":
            assert expected["orders"][0] in exact["survivors"]
            assert expected["orders"][0] in masked["survivors"]
        cases.append({
            "case": expected["case"],
            "arm": arm,
            "width": width,
            "orders": expected["orders"],
            "consecutive_source_ranks_adjacent": sum(abs(diff) == 1 for diff in differences(heldout)),
            "primary": exact,
            "masked_holdout": masked,
        })

    counts = {
        menu: {arm: sum(case[menu]["qualified"] for case in cases if case["arm"] == arm)
               for arm in ARMS}
        for menu in ("primary", "masked_holdout")
    }
    main = counts["primary"]
    verdict = "UNCLEAR" if max(main[arm] for arm in ARMS[1:]) > 1 else (
        "TOOL" if main["reused"] >= 12 else "NOTHING"
    )
    write(RESULT, {
        "verdict": verdict,
        "training_and_literal_enumeration_per_packet": MENU_SIZE,
        "counts": counts,
        "tiny_oracle_checks": oracles,
        "pins": commitment,
        "prediction_seal": seal,
        "cases": cases,
    })
    print(json.dumps({"verdict": verdict, "counts": counts, "tiny_oracle_checks": oracles}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"generate": generate, "fit": fit, "grade": grade}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    BULK.mkdir(parents=True, exist_ok=True)
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)


if __name__ == "__main__":
    main()
