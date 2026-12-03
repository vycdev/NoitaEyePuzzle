"""Count repertoire constraints for the same periodic reciprocal rows."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
import json
from random import Random
from time import perf_counter, process_time

import physical
from run import (
    ALPHABET, LENGTHS, NAMES, RANKS, RESULT, euler_draw, json_bytes, known_packets,
    load_corpus, map_packet, now, settings,
)


CAPS = (30, 35, 41, 52, 60)


def shift_cells(cipher, shifts):
    return [
        (shifts[clock % len(shifts)], rank)
        for body in cipher for clock, rank in enumerate(body)
    ]


def body_residue_cells(cipher, period):
    return [
        ((index, clock % period), rank)
        for index, body in enumerate(cipher) for clock, rank in enumerate(body)
    ]


def support_bound(cells):
    counts = defaultdict(Counter)
    for clock, rank in cells:
        counts[clock][rank] += 1
    cap_bound = {
        str(cap): sum(sum(tally.values()) - sum(n for _, n in tally.most_common(cap))
                      for tally in counts.values())
        for cap in CAPS
    }
    max_distinct = max(map(len, counts.values()))

    # Independent route using contiguous equality classes with no tally dictionary.
    frequencies = []
    for _, clock_group in groupby(sorted(cells), key=lambda cell: cell[0]):
        classes = [sum(1 for _ in equal) for _, equal in groupby(
            clock_group, key=lambda cell: cell[1]
        )]
        frequencies.append(sorted(classes, reverse=True))
    assert max(map(len, frequencies)) == max_distinct
    for cap in CAPS:
        assert sum(sum(row[cap:]) for row in frequencies) == cap_bound[str(cap)]
    return {
        "cells": len(cells),
        "groups": len(counts),
        "minimum_repertoire_from_one_row": max_distinct,
        "distinct_by_group": [[group, len(tally)] for group, tally in sorted(counts.items())],
        "minimum_cells_outside_cap": cap_bound,
    }


def count_fixed_banks(cipher, config):
    first_bank = set(config.chart[:41])
    second_bank = set(config.chart[41:82])
    stop = config.chart[82]
    assert set(RANKS[:30]) <= first_bank
    emitted_first = sum(label in first_bank for row in cipher for label in row)
    emitted_stop = sum(label == stop for row in cipher for label in row)
    direct = map_packet(cipher, config)
    outside_banked = sum(label not in first_bank for row in direct for label in row)
    assert outside_banked == emitted_first + emitted_stop
    wire = physical.swapped_rows(config.chart)
    assert all(
        {row[label] for label in first_bank} == second_bank
        and {row[label] for label in second_bank} == first_bank
        and row[stop] == stop for row in wire
    )
    return {
        "out_of_first_bank_lower_bound": outside_banked,
        "emitted_first_bank": emitted_first,
        "emitted_stop": emitted_stop,
        "decoded_outside_W060_first_30": sum(label >= 30 for row in direct for label in row),
    }


def rows_report(cipher, menu):
    return {
        "drivers": [{
            "driver": config.driver,
            "shared_shift": support_bound(shift_cells(cipher, config.shifts)),
            "separate_body_residue": support_bound(body_residue_cells(cipher, len(config.shifts))),
        } for config in menu[::2]],
        "fixed_banks": [
            {"setting": config.name, **count_fixed_banks(cipher, config)} for config in menu
        ],
    }


def natural_controls(menu):
    plants, readings = known_packets(menu)
    controls = []
    for record, plaintext in zip(plants, readings):
        config = next(item for item in menu if item.name == record["setting"])
        cipher = physical.encode(plaintext, ALPHABET, config.driver, config.chart)
        assert sha256(b"".join(cipher)).hexdigest() == record["ciphertext_sha256"]
        report = support_bound(shift_cells(cipher, config.shifts))
        assert report["minimum_repertoire_from_one_row"] <= record["plaintext_ranks_used"]
        actual_outside = sum(ALPHABET.index(letter) >= 30 for body in plaintext for letter in body)
        assert report["minimum_cells_outside_cap"]["30"] <= actual_outside
        banks = count_fixed_banks(cipher, config)
        assert banks["decoded_outside_W060_first_30"] == actual_outside
        controls.append({
            **record, "shared_shift": report, "actual_outside_first_30": actual_outside, "bank": banks,
        })
    return controls


def artificial_controls(menu):
    controls = []
    for i in range(12):
        seed = 126600 + i
        rng = Random(seed)
        size = 30 if i < 6 else 60
        config = menu[i % len(menu)]
        symbols = rng.sample(RANKS, size)
        core = set(symbols[:30])
        plaintext = tuple(bytes(rng.choice(symbols) for _ in range(length)) for length in LENGTHS)
        text = ["".join(ALPHABET[rank] for rank in body) for body in plaintext]
        cipher = physical.encode(text, ALPHABET, config.driver, config.chart)
        assert map_packet(cipher, config) == plaintext
        report = support_bound(shift_cells(cipher, config.shifts))
        actual_outside = sum(label not in core for body in plaintext for label in body)
        assert report["minimum_repertoire_from_one_row"] <= size
        assert report["minimum_cells_outside_cap"]["30"] <= actual_outside
        controls.append({
            "seed": seed, "repertoire_size": size, "setting": config.name, "shared_shift": report,
            "actual_outside_chosen_30": actual_outside,
        })
    return controls


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    natural = natural_controls(menu)
    artificial = artificial_controls(menu)
    messages, cipher = load_corpus()
    reconstructed = tuple(
        bytes(triangle[-1] for triangle in list(physical.physical_triangles(messages[name]["rows"]))[1:])
        for name in NAMES
    )
    eye = rows_report(cipher, menu)
    assert eye == rows_report(reconstructed, menu)
    primary = json.loads((RESULT / "primary.json").read_text())
    nulls = []
    for i in range(12):
        seed = 126200 + i
        rng = Random(seed)
        draw = tuple(bytes(euler_draw(body, rng)) for body in cipher)
        assert all(physical.same_trail(a, b) for a, b in zip(cipher, draw))
        assert sha256(b"".join(draw)).hexdigest() == primary["nulls"][i]["ciphertext_sha256"]
        report = rows_report(draw, menu)
        assert [x["out_of_first_bank_lower_bound"] for x in report["fixed_banks"]] == [
            x["out_of_first_bank_lower_bound"] for x in eye["fixed_banks"]
        ]
        nulls.append({"seed": seed, **report})
    result = {
        "start_utc": start, "eye": eye, "natural_controls": natural,
        "artificial_controls": artificial, "euler_controls": nulls,
    }
    result["end_utc"] = now()
    result["wall_seconds"] = perf_counter() - wall
    result["cpu_seconds"] = process_time() - cpu
    (RESULT / "repertoire.json").write_bytes(json_bytes(result))


if __name__ == "__main__":
    main()
