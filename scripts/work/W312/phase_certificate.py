#!/usr/bin/env python3
"""Certify a ciphertext-only palette obstruction in the frozen second half."""

import time

from frozen_eye import (
    BODIES, CSV, HALF, INPUT, KEYS, LENGTHS, MOD, OUT, PANELS, PALETTES, PERIOD,
    STARTED, TICKET, audit, fingerprint, parse_csv, read, utc, write,
)

HEAD = 24
WIDTH = max(PALETTES["FI"]) + 1


def cyclic_windows(values, modulus, width):
    ordered = sorted(values)
    if not ordered:
        return 0, 0
    wrapped = [r + modulus for r in ordered]
    largest_gap = max(right - left for left, right in zip(ordered, ordered[1:] + wrapped[:1]))
    covering_width = modulus - largest_gap + 1
    doubled = ordered + wrapped
    end = best = 0
    for start, rank in enumerate(ordered):
        while end < start + len(ordered) and doubled[end] - rank < width:
            end += 1
        best = max(best, end - start)
    return covering_width, best


def direct_windows(values, modulus, width):
    covering_width, best = modulus + 1, 0
    for origin in range(modulus):
        distances = [(r - origin) % modulus for r in values]
        covering_width = min(covering_width, max(distances, default=-1) + 1)
        best = max(best, sum(distance < width for distance in distances))
    return covering_width, best


def checked_windows(values, modulus=MOD, width=WIDTH):
    result = cyclic_windows(values, modulus, width)
    assert result == direct_windows(values, modulus, width)
    return result


def controls():
    for mask in range(1, 1 << 9):
        ranks = [rank for rank in range(9) if mask & (1 << rank)]
        for width in range(1, 10):
            checked_windows(ranks, 9, width)

    delta, phases = KEYS[0]
    assert 0 in phases
    locations = [(b, t) for b, length in enumerate(LENGTHS) for t in range(HALF, length, PERIOD)]
    # This is the phase-zero stream of the first Finnish supplied-key control.
    positive = [((7 * t + 11 * b) % WIDTH + delta) % MOD for b, t in locations]
    triplet = {(0, 17): 0, (1, 17): 27, (2, 17): 54}
    negative = [triplet.get(location, rank) for location, rank in zip(locations, positive)]
    good = checked_windows(positive)
    bad = checked_windows(negative)
    assert good[1] == len(positive) and bad[1] < len(negative)
    return {
        "tiny_checks": ((1 << 9) - 1) * 9, "cells_per_full_size_control": len(positive),
        "plant_width_and_occupancy": good, "clash_width_and_occupancy": bad,
    }


def group_phases(packet, csv_cells, chart):
    rank = {value: index for index, value in enumerate(chart)}
    grouped = []
    for panel, body in zip(PANELS, packet):
        clock_bins = [[] for _ in range(HALF)]
        csv_bins = [[] for _ in range(HALF)]
        for t, (value, (half, phase, _)) in enumerate(zip(body, audit.clock(len(body)))):
            if t >= HEAD and half:
                clock_bins[phase].append(value)
        for raw_index, (_, _, _, glyph) in enumerate(csv_cells[panel]):
            t = raw_index - 1
            phase = t % PERIOD - HALF
            if t >= HEAD and phase >= 0:
                csv_bins[phase].append(rank[glyph])
        assert clock_bins == csv_bins, panel
        grouped.append(clock_bins)
    return grouped


def report(groups):
    rows = []
    for phase, values in enumerate(groups):
        minimum, occupancy = checked_windows(values)
        rows.append({
            "phase": phase, "cells": len(values), "minimum_width": minimum,
            "max_30_rank_occupancy": occupancy, "shortfall": len(values) - occupancy,
        })
    return {
        "phases": rows, "shortfall": sum(row["shortfall"] for row in rows),
        "infeasible_phases": sum(row["shortfall"] > 0 for row in rows),
    }


def main():
    started, timer = utc(), time.process_time()
    control_receipt = controls()
    prior = read(OUT / "receipt.json")
    assert prior["solver"]["status"] == "complete"
    csv_raw = CSV.read_bytes()
    input_raw = INPUT.read_bytes()
    launch = read(STARTED)
    assert fingerprint(input_raw)["sha256"] == launch["input_sha256"]
    assert fingerprint(csv_raw) == launch["sources"]["data/derived/trigrams.csv"]
    packet = read(INPUT)["packets"][TICKET]
    grouped = group_phases(packet, parse_csv(csv_raw), prior["chart"])
    pooled = report([[rank for body in grouped for rank in body[p]] for p in range(HALF)])
    by_body = {name: report(groups) for name, groups in zip(BODIES, grouped)}
    write(OUT / "second_half.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - timer,
        "minimum_cell_index": HEAD, "input_sha256": launch["input_sha256"],
        "controls": control_receipt, "pooled": pooled,
        "by_body": by_body,
        "combined_shortfall": {
            lang: summary["t_ge_24"] + pooled["shortfall"]
            for lang, summary in prior["fixed_half_violations"].items()
        },
    })
    print(f"{pooled['infeasible_phases']}/{HALF} pooled phases require repairs "
          f"with at least {pooled['shortfall']} second-half suffix edits.")


if __name__ == "__main__":
    main()
