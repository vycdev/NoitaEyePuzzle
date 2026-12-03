"""Measure conditions in which source dependence imitates ciphertext feedback."""

from fractions import Fraction
import json
from pathlib import Path
import time

from phase_lag import (
    BODY_CAP, BODY_COUNT, LAGS, LENGTHS, MODULUS, N, NOTE, PERIODS, RESULTS,
    Unavailable, audited_menu, chart_book, count_menu, no_doubles, rng_for, sha,
    utc, verify_body,
)
from source_null import REFERENCE, REFERENCE_COUNT

M = 26
CLOCK = 4
DOSES = (0, 10, 20, 25, 30, 40)
PACKETS = 48
ARMS = ("uniform_charts", "parity_separated")
OUTPUT = RESULTS / "SOURCE_MEMORY.json"


def separate_charts(number, namespace):
    rng = rng_for("parity-chart", CLOCK, number, namespace)
    deck = rng.sample(range(N), N)
    palettes = deck[:M], deck[M:2 * M]
    books = []
    for phase in range(CLOCK):
        palette = palettes[phase % 2]
        rest = sorted(set(deck) - set(palette))
        books.append(rng.sample(palette, M) + rng.sample(rest, N - M))
    assert all(sorted(book) == list(range(N)) for book in books)
    assert not (set(books[0][:M]) | set(books[2][:M])) & (set(books[1][:M]) | set(books[3][:M]))
    return books


def source_body(length, lag, dose, rng):
    text = bytearray()
    for pos in range(length):
        if pos >= lag and rng.randrange(100) < dose:
            text.append(text[pos - lag])
        else:
            text.append(rng.randrange(M))
    return text


def make_pair(memory, dose, number, namespace):
    charts = {
        "uniform_charts": chart_book("phase", CLOCK, number, namespace),
        "parity_separated": separate_charts(number, namespace),
    }
    rng = rng_for("letters", CLOCK, number, namespace)
    outputs = {arm: [] for arm in ARMS}
    sources = {arm: [] for arm in ARMS}
    caps = []
    attempts = 0
    shared = 0
    for body, length in enumerate(LENGTHS, 1):
        for proposal in range(1, BODY_CAP + 1):
            attempts += 1
            text = source_body(length, memory, dose, rng)
            if proposal == 1:
                parity = bytes(charts["parity_separated"][t % CLOCK][x] for t, x in enumerate(text))
                assert no_doubles(parity)
                verify_body("phase", text, parity, charts["parity_separated"], CLOCK, ())
                outputs["parity_separated"].append(parity)
                sources["parity_separated"].append(text)
            raw = bytes(charts["uniform_charts"][t % CLOCK][x] for t, x in enumerate(text))
            if no_doubles(raw):
                verify_body("phase", text, raw, charts["uniform_charts"], CLOCK, ())
                outputs["uniform_charts"].append(raw)
                sources["uniform_charts"].append(text)
                shared += proposal == 1
                break
        else:
            caps.append(body)
    return outputs, sources, caps, attempts, shared


def expected_scores(memory, dose):
    base = Fraction(1, M)
    values = {}
    for lag in LAGS:
        carry = Fraction(dose, 100) ** (lag // memory) if lag % memory == 0 else Fraction(0)
        pairs = [
            [(1 - carry) / M + carry * (a == b) for b in range(M)]
            for a in range(M)
        ]
        brute = sum(sum(x * x for x in row) for row in pairs) / M - base
        formula = carry ** 2 * (1 - base)
        assert brute == formula
        values[lag] = str(formula)
    return values


def bounds(threshold, pools):
    certain = max(sum(x >= threshold for x in pool) for pool in pools)
    possible = max(sum(x >= threshold for x in pool) + REFERENCE_COUNT - len(pool)
                   for pool in pools)
    return [certain, possible]


def measure(packet, text, memory, pools):
    counts, scores = audited_menu(packet, MODULUS)
    assert counts == count_menu(text, MODULUS)
    threshold = max(scores.values())
    top = [lag for lag, value in scores.items() if value == threshold]
    lower, upper = bounds(threshold, pools)
    return {
        "maximum": str(threshold), "memory_score": str(scores[memory]),
        "top": top, "tail_exceedances": [lower, upper],
        "definite_flag": upper <= 9, "possible_flag": lower <= 9,
        "definite_call": upper <= 9 and top == [memory],
        "possible_call": lower <= 9 and top == [memory],
        "cipher_sha256": sha(b"".join(packet)),
    }


def main():
    start = utc()
    clock = time.perf_counter()
    note = NOTE.read_text().split("### Follow-up E — Source memory without output feedback\n", 1)[1]
    protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    ref_bytes = REFERENCE.read_bytes()
    ref = json.loads(ref_bytes)
    pools = [list(map(Fraction, cell["maxima"])) for cell in ref["cells"].values()]
    cells = {}
    for memory in PERIODS:
        for dose in DOSES:
            rows = []
            namespace = f"W062-source-memory-lag-{memory}-dose-{dose}"
            totals = {arm: {"complete": 0, "flags": [0, 0], "calls": [0, 0]} for arm in ARMS}
            for number in range(1, PACKETS + 1):
                outputs, sources, caps, attempts, shared = make_pair(memory, dose, number, namespace)
                row = {"number": number, "capped_bodies": caps,
                       "source_proposals": attempts, "accepted_shared_windows": shared}
                for arm in ARMS:
                    if len(outputs[arm]) != BODY_COUNT:
                        continue
                    try:
                        result = measure(outputs[arm], sources[arm], memory, pools)
                    except Unavailable as issue:
                        row[arm] = {"incomplete": str(issue)}
                        continue
                    row[arm] = result
                    totals[arm]["complete"] += 1
                    for plural, singular in (("flags", "flag"), ("calls", "call")):
                        totals[arm][plural][0] += result["definite_" + singular]
                        totals[arm][plural][1] += result["possible_" + singular]
                rows.append(row)
            cell = f"{memory}/{dose}"
            cells[cell] = {"expected_parity_scores": expected_scores(memory, dose),
                           "totals": totals, "rows": rows}
            print("source memory", cell, totals, flush=True)
    threshold_doses = {}
    for arm in ARMS:
        threshold_doses[arm] = {}
        for memory in PERIODS:
            qualified = []
            for dose in DOSES:
                row = cells[f"{memory}/{dose}"]["totals"][arm]
                if row["complete"] == PACKETS and row["calls"][0] >= 36:
                    qualified.append(dose)
            threshold_doses[arm][memory] = min(qualified) if qualified else None
    data = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "protocol_sha256": sha(protocol.encode()),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "verse_reference_sha256": sha(ref_bytes),
        "cells": cells, "lowest_qualifying_dose_percent": threshold_doses,
    }
    OUTPUT.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(json.dumps(threshold_doses), flush=True)


if __name__ == "__main__":
    main()
