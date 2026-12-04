"""Follow-up H. Hold out key-conditioned nulls for a diagnostic score cutoff."""

import math
import time

from audit import check_null, check_solution, check_source, independent_books
from audit import independent_counts, independent_scores, physical
from clock_search import models, select, solve_ticket
from euler_witness import distant
from legal_controls import scramble, shifts
from protocol import (
    BULK, CALIBRATION, LENGTHS, MOD, OUT, PALETTES, PREFIX, TRAIN, difference,
    pin, read, rng_for, utc, write,
)
from sampling import encode, load_books, sample_key, sample_text, train

GROUPS = 8
DISTANCES = {"histogram": 617, "euler": 206}


def calibrate():
    hist_path = BULK / "legal_control_review.json"
    euler_path = BULK / "euler_witness_review.json"
    histogram = read(hist_path)["rows"]
    euler = read(euler_path)["rows"]
    witness = read(OUT / "euler_witness.json")["rows"]
    hist_cases = {ticket: row for ticket, row in histogram.items() if "-histogram-" in ticket}
    euler_cases = {ticket: row for ticket, row in euler.items() if witness[ticket]["meets_distance"]}
    inputs = {**hist_cases, **euler_cases}
    assert len(hist_cases) == 6 and all(row["status"] == "complete" for row in inputs.values())
    maxima = {}
    for language in PALETTES:
        scores = [item["score"] for row in inputs.values() for item in row["census"]
                  if item["language"] == language]
        assert scores
        maxima[language] = max(scores)
    cutoffs = {language: math.nextafter(score, math.inf) for language, score in maxima.items()}
    write(OUT / "scored_controls_cutoff.json", {
        "fixed_utc": utc(), "calibration_histogram_tickets": sorted(hist_cases),
        "calibration_euler_tickets": sorted(euler_cases), "maxima": maxima, "cutoffs": cutoffs,
        "calibration_output_hashes": {path.name: pin(path)["sha256"] for path in (hist_path, euler_path)},
    })
    return cutoffs


def control_packet(original, palette, key, kind, seed):
    test, caps = [], 0
    for slot, body in enumerate(original):
        if kind == "histogram":
            edited, _ = scramble(body, key, palette, kind, rng_for(*seed, kind, slot))
        else:
            assert kind == "euler"
            possible = [{(a + phase_shift) % MOD for a in palette}
                        for phase_shift in shifts(len(body), key)]
            suffix, bound = distant(body[PREFIX:], possible[PREFIX:])
            edited = body[:PREFIX] + suffix
            caps += bound["status"] != "complete"
        test.append(edited)
    return test, caps


def main():
    started = utc()
    start = time.process_time()
    cutoffs = calibrate()
    original_cutoffs = read(OUT / "freeze.json")["cutoffs"]
    books = load_books()
    audit_books = independent_books()
    counts = train(books, TRAIN)
    assert books == audit_books and counts == independent_counts(books)
    tables, audit_tables = models(counts), independent_scores(counts)
    earlier = read(OUT / "legal_controls.json")["rows"]
    used = {
        language: [window for key, row in earlier.items()
                   if row["language"] == language and row["kind"] == "histogram"
                   for window in row["window"]]
        for language in PALETTES
    }
    audited = {language: windows[:] for language, windows in used.items()}
    records, review = {}, {}
    for language, palette in PALETTES.items():
        for ordinal in range(1, GROUPS + 1):
            seed = ("scored-controls", language, ordinal)
            case = sample_text(books[language], CALIBRATION, used[language], rng_for(*seed, "source"))
            check_source({**case, "runes": CALIBRATION, "language": language}, audit_books, audited)
            key = sample_key(rng_for(*seed, "key"))
            delta, phases = key
            second = dict.fromkeys(phases, delta)
            original = [encode(body, second) for body in case["text"]]
            assert physical(case["text"], second) == original
            for kind in ("plant", "histogram", "euler"):
                trial, caps = original, 0
                if kind != "plant":
                    trial, caps = control_packet(original, palette, second, kind, seed)
                moved = difference(original, trial)
                if moved:
                    assert check_null(original, trial, kind) == moved
                full = solve_ticket(trial, tables, original_cutoffs)
                check_solution(trial, full, audit_tables, original_cutoffs, truth=key)
                proposed = select(full["census"], cutoffs)
                ranked = sorted(
                    (c for c in full["census"] if c["score"] > math.nextafter(
                        cutoffs[c["language"]], -math.inf)),
                    key=lambda c: (-c["score"], c["key"][0], tuple(c["key"][1]), c["language"]),
                )
                assert proposed == (ranked[0] if ranked else None)
                ticket = f"{language}-{kind}-{ordinal:02d}"
                correct = (sum(LENGTHS) - difference(case["text"], proposed["text"])
                           if kind == "plant" and proposed is not None else None)
                records[ticket] = {
                    "language": language, "ordinal": ordinal, "kind": kind, "status": full["status"],
                    "known_key": key, "windows": case["windows"], "distance": moved,
                    "meets_distance": kind != "plant" and moved >= DISTANCES[kind],
                    "capped_witness_bodies": caps,
                    "frozen_offer": full["offer"] is not None,
                    "diagnostic_offer": proposed is not None,
                    "score": proposed["score"] if proposed else None, "plant_correct": correct,
                }
                if proposed and (kind != "plant" or correct != sum(LENGTHS)):
                    review[ticket] = {**full, "offer": proposed}
        print(language, "completed", flush=True)

    def totals(kind):
        relevant = [row for row in records.values() if row["kind"] == kind
                    and row["meets_distance"] and row["status"] == "complete"]
        return {"qualifying": len(relevant), "abstentions": sum(not row["diagnostic_offer"]
                                                              for row in relevant)}

    diagnostics = {kind: totals(kind) for kind in DISTANCES}
    exact = sum(row["plant_correct"] == sum(LENGTHS) for row in records.values())
    passed = exact >= 14 and all(
        d["qualifying"] >= 14 and d["abstentions"] * 10 >= d["qualifying"] * 9
        for d in diagnostics.values()
    )
    write(OUT / "scored_controls.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - start,
        "qualified": passed, "exact_plant_offers": exact, "diagnostics": diagnostics, "rows": records,
        "review_sha256": write(BULK / "scored_control_review.json", {"rows": review}),
    })


if __name__ == "__main__":
    main()
