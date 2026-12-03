"""Compare single, reused and distinct two-pass routes on W125's exact anchors."""

import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from math import factorial
from pathlib import Path
from random import Random
import signal
from time import perf_counter

import rank_transfer as rank


NOTE_SECTION = "## Follow-up 1 as fixed before running"
PACKET = rank.BULK / "competing_packet.json"
PREDICTIONS = rank.BULK / "competing_predictions.json"
SEAL = rank.BULK / "competing_seal.json"
RESULT = rank.RESULT.with_name("competing_orders.json")
NEAR_SEED = 20261203153900
STAGE_CAP = 180
KINDS = ("single", "reused", "distinct")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    text = text.split("\n## ", 1)[0].strip()
    return {
        "protocol": rank.digest_json(text),
        "competing": rank.pin(Path(__file__)),
        "primary": rank.protocol_pins(),
    }


def prepare_packets():
    existing, existing_truth = rank.build_packets()
    records, truth = [], []
    for packet, expected in zip(existing, existing_truth):
        assert packet["case"] == expected["case"] and packet["arm"] == expected["arm"]
        records.append({"id": f'{packet["arm"]}_{packet["case"]}', "anchors": packet["anchors"]})
        truth.append({"orders": expected["orders"], "forward": expected["tapes"][-1]})
    for case, width in enumerate((5,) * 4 + (6,) * 4 + (7,) * 4 + (8,) * 4, start=1):
        seed = NEAR_SEED + 100 * case
        first = Random(seed + 1).sample(range(width), width)
        second = first.copy()
        slot = Random(seed + 2).randrange(width - 1)
        second[slot], second[slot + 1] = second[slot + 1], second[slot]
        orders = (first, second)
        tapes = [rank.literal_forward(length, orders) for length in rank.LENGTHS]
        records.append({
            "id": f"N{case:02d}",
            "anchors": [[tape[site] for site in sites]
                        for tape, sites in zip(tapes, rank.TRAINING_SITES)],
        })
        truth.append({"orders": orders, "forward": tapes[-1]})
    return records, truth


def generate():
    records, truth = prepare_packets()
    rank.write(PACKET, {
        "frozen": frozen(),
        "primary_packet": rank.pin(rank.TRAINING),
        "records": records,
        "truth": rank.digest_json(truth),
    })


def exact_contacts(record, width, sites):
    return [tuple((position, *divmod(source, width)) for position, source in zip(row_sites, row_ranks))
            for row_sites, row_ranks in zip(sites, record["anchors"])]


def constrained_prefixes(width, heights, required):
    all_columns = (1 << width) - 1
    prefix = []

    def visit(remaining, offsets):
        if not remaining:
            yield tuple(prefix)
            return
        for column, required_offsets in enumerate(required):
            bit = 1 << column
            if remaining & bit and all(wanted is None or wanted == offset
                                       for wanted, offset in zip(required_offsets, offsets)):
                prefix.append(column)
                yield from visit(remaining ^ bit, tuple(offset + height[column]
                                                        for offset, height in zip(offsets, heights)))
                prefix.pop()

    yield from visit(all_columns, (0,) * len(heights))


def second_pass_starts(contacts, width, starts):
    required = [[None] * width for _ in contacts]
    for row_contacts, first_starts, second_starts in zip(contacts, starts, required):
        for position, source_row, source_column in row_contacts:
            middle = first_starts[source_column] + source_row
            middle_row, middle_column = divmod(middle, width)
            start = position - middle_row
            previous = second_starts[middle_column]
            if start < 0 or (previous is not None and previous != start):
                return None
            second_starts[middle_column] = start
    return tuple(zip(*required))


def prefix_search(records, widths, lengths, sites):
    survivors = [[] for _ in records]
    for width in widths:
        orders = list(permutations(range(width)))
        heights = [tuple((length + width - 1 - col) // width for col in range(width))
                   for length in lengths]
        contacts = [exact_contacts(record, width, sites) for record in records]
        for first in orders:
            first_starts = [rank.geometry(length, first)[0] for length in lengths]
            for entry, kept in zip(contacts, survivors):
                if all(starts[col] + row == pos for starts, row_contacts in zip(first_starts, entry)
                       for pos, row, col in row_contacts):
                    kept.append((first,))
                required = second_pass_starts(entry, width, first_starts)
                if required is not None:
                    kept.extend((first, second)
                                for second in constrained_prefixes(width, heights, required))
    return [sorted(kept) for kept in survivors]


def start_index(orders, lengths):
    """Map a column's emitted start to a bitset of orders that put it there."""
    tables = [defaultdict(lambda: bytearray((len(orders) + 7) // 8)) for _ in lengths]
    for index, order in enumerate(orders):
        byte, bit = divmod(index, 8)
        for length, table in zip(lengths, tables):
            start = 0
            for column in order:
                table[column, start][byte] |= 1 << bit
                start += (length + len(order) - 1 - column) // len(order)
    return [{key: int.from_bytes(mask, "little") for key, mask in table.items()}
            for table in tables]


def matching_first_orders(contacts, middle_ranks, tables, universe):
    mask = universe
    for row_contacts, row_middle, table in zip(contacts, middle_ranks, tables):
        for (_, row, column), middle_rank in zip(row_contacts, row_middle):
            mask &= table.get((column, middle_rank - row), 0)
            if not mask:
                return
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def reverse_search(records, widths, lengths, sites):
    survivors = [[] for _ in records]
    for width in widths:
        orders = list(permutations(range(width)))
        tables = start_index(orders, lengths)
        universe = (1 << len(orders)) - 1
        contacts = [exact_contacts(record, width, sites) for record in records]
        for entry, kept in zip(contacts, survivors):
            kept.extend((orders[index],)
                        for index in matching_first_orders(entry, sites, tables, universe))
        for second in orders:
            # Traverse literal second-pass columns directly. No first-pass start
            # or prefix state from the other search enters these constraints.
            second_maps = [rank.literal_forward(length, (second,)) for length in lengths]
            middle = [[tape[position] for position in row_sites]
                      for tape, row_sites in zip(second_maps, sites)]
            for entry, kept in zip(contacts, survivors):
                kept.extend((orders[index], second)
                            for index in matching_first_orders(entry, middle, tables, universe))
    return [sorted(kept) for kept in survivors]


def tiny_replay():
    checked = {}
    for width in (2, 3, 4):
        lengths = (2 * width + 1, 3 * width + 2)
        identity = tuple(range(width))
        reverse = identity[::-1]
        plants = [(identity,), (reverse, reverse), (identity, reverse)]
        all_orders = list(permutations(range(width)))
        models = [(order,) for order in all_orders] + list(product(all_orders, repeat=2))
        for label, sites in (
            ("one", ((0,), (0,))),
            ("three", tuple((0, length // 2, length - 1) for length in lengths)),
        ):
            by_disclosure = defaultdict(list)
            for model in models:
                signature = tuple(tuple(rank.literal_forward(length, model)[site] for site in row)
                                  for length, row in zip(lengths, sites))
                by_disclosure[signature].append(model)
            disclosures = [
                tuple(tuple(rank.literal_forward(length, model)[site] for site in row)
                      for length, row in zip(lengths, sites))
                for model in plants
            ]
            records = [{"anchors": disclosure} for disclosure in disclosures]
            expected = [sorted(by_disclosure[disclosure]) for disclosure in disclosures]
            assert prefix_search(records, (width,), lengths, sites) == expected
            assert reverse_search(records, (width,), lengths, sites) == expected
            checked[f"width_{width}_{label}"] = {"models": len(models), "packets": len(records)}
    return checked


def fit():
    packet = rank.read(PACKET)
    assert packet["frozen"] == frozen()
    found = prefix_search(packet["records"], rank.WIDTHS, rank.LENGTHS[:2], rank.TRAINING_SITES)
    fitted = []
    for models in found:
        fitted.append([{
            "orders": model,
            "forward": rank.arithmetic_maps(rank.LENGTHS[-1], model)[0],
        } for model in models])
    rank.write(PREDICTIONS, fitted)
    rank.write(SEAL, {"packet": rank.pin(PACKET), "predictions": rank.pin(PREDICTIONS)})


def model_kind(orders):
    if len(orders) == 1:
        return "single"
    return "reused" if orders[0] == orders[1] else "distinct"


def grade():
    packet = rank.read(PACKET)
    records = packet["records"]
    seal = rank.read(SEAL)
    assert packet["frozen"] == frozen()
    assert packet["primary_packet"] == rank.pin(rank.TRAINING)
    assert seal == {"packet": rank.pin(PACKET), "predictions": rank.pin(PREDICTIONS)}
    fitted = rank.read(PREDICTIONS)
    reverse = reverse_search(records, rank.WIDTHS, rank.LENGTHS[:2], rank.TRAINING_SITES)
    oracle = tiny_replay()
    generated, truth = prepare_packets()
    assert generated == records and rank.digest_json(truth) == packet["truth"]
    original = rank.read(rank.FITTED)["survivors"]
    assert len(records) == len(fitted) == len(reverse) == len(truth) == 64

    rows = []
    for index, (record, models, independently_found, expected) in enumerate(zip(records, fitted, reverse, truth)):
        assert [tuple(map(tuple, model["orders"])) for model in models] == independently_found
        counts = dict.fromkeys(KINDS, 0)
        maps = {kind: set() for kind in KINDS}
        reused = []
        width = len(expected["orders"][0])
        category = model_kind(expected["orders"])
        plant_found = False
        for model in models:
            orders, forward = model["orders"], model["forward"]
            inverse = rank.literal_inverse(rank.LENGTHS[-1], orders)
            assert forward == rank.literal_forward(rank.LENGTHS[-1], orders)
            assert [inverse[source] for source in forward] == list(range(rank.LENGTHS[-1]))
            assert orders != list(expected["orders"]) or forward == expected["forward"]
            plant_found |= orders == list(expected["orders"])
            kind = model_kind(orders)
            counts[kind] += 1
            maps[kind].add(tuple(forward))
            if kind == "reused":
                reused.append({"order": orders[0], "forward": forward})
        if index < len(original):
            direct = sorted((model["order"], model["forward"]) for model in original[index])
            assert direct == [(model["order"], model["forward"]) for model in reused]
        grade_reused = rank.grade_menu(reused, expected["forward"], width,
                                      list(range(rank.LENGTHS[-1] - 1)))
        rows.append({
            "id": record["id"],
            "actual_orders": expected["orders"],
            "generating_class": category,
            "plant_found": plant_found,
            "unambiguous": bool(counts[category] and sum(counts.values()) == counts[category]),
            "model_counts": counts,
            "holdout_maps": {kind: len(routes) for kind, routes in maps.items()},
            "exact_holdout_classes": [kind for kind in KINDS if tuple(expected["forward"]) in maps[kind]],
            "reused_qualified": grade_reused["qualified"],
            "matches": [m["orders"] for m in models],
        })
    order_counts = [factorial(width) for width in rank.WIDTHS]
    arm_counts = {}
    for arm in (*rank.ARMS, "near"):
        arm_rows = [row for row in rows
                    if row["id"].startswith("N" if arm == "near" else arm + "_")]
        assert len(arm_rows) == 16
        arm_counts[arm] = {
            "unambiguous": sum(row["unambiguous"] for row in arm_rows),
            "plant_found": sum(row["plant_found"] for row in arm_rows),
            "reused_qualified": sum(row["reused_qualified"] for row in arm_rows),
            "key_multiplicity": dict(sorted(Counter(sum(row["model_counts"].values())
                                                    for row in arm_rows).items())),
        }
    corroborated = (
        all(values["unambiguous"] >= 12 and values["plant_found"] == 16
            for values in arm_counts.values())
        and arm_counts["near"]["reused_qualified"] <= 1
    )
    rank.write(RESULT, {
        "corroborated": corroborated,
        "counts": arm_counts,
        "single_order_menu": sum(order_counts),
        "two_order_menu_including_reuse": sum(count**2 for count in order_counts),
        "oracles": oracle,
        "seal": seal,
        "pins": packet["frozen"],
        "cases": rows,
    })
    print(json.dumps({"corroborated": corroborated, "counts": arm_counts}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = {"generate": generate, "fit": fit, "grade": grade}
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    stages[args.stage]()
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)


if __name__ == "__main__":
    main()
