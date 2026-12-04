"""Exhaust the generating menu with a 47-cell shared arithmetic opening."""

import argparse
import time
from collections import Counter

from protocol import (
    BULK, KEYS, OUT, PALETTES, PAYLOAD, SOURCE_DRAWS, TRAIN, frame, read, repeats,
    rng_for, utc, validate, write,
)
from cases import Exhausted, draw_window, encrypt, load_books, make_null
from decode_gate import models, print_offer, solve_ticket
from verify import check_null, check_solution, emit
from work.W273.selector import legal


class SourceCap(Exhausted):
    def __init__(self, body_number):
        super().__init__(f"source cap at {'shared opening' if body_number == 0 else body_number}")
        self.body_number = body_number


def make_shared(runes, language, key):
    rng = rng_for("shared-opening", language, *key, "source")
    for head_attempt in range(1, SOURCE_DRAWS + 1):
        head_window, head = draw_window(runes, TRAIN, 47, [], rng)
        if not repeats(frame(encrypt(head, key))):
            break
    else:
        raise SourceCap(0)
    used, plaintext, ciphers, proposals = [head_window], [], [], []
    for index, length in enumerate(PAYLOAD, 1):
        for attempt in range(1, SOURCE_DRAWS + 1):
            window, tail = draw_window(runes, TRAIN, length - len(head), used, rng)
            body = list(head + tail)
            cipher = frame(encrypt(body, key))
            if not repeats(cipher):
                break
        else:
            raise SourceCap(index)
        used.append(window)
        plaintext.append(body)
        ciphers.append(cipher)
        proposals.append(attempt)
    validate(ciphers)
    assert all(body[:48] == ciphers[0][:48] for body in ciphers)
    assert all(set(body) <= PALETTES[language] for body in plaintext)
    assert [emit(body, key) for body in plaintext] == ciphers
    return plaintext, ciphers, [head_attempt, *proposals], used


def summarize_solution(solved, distinct=None):
    offered = solved["offer"]
    return {"status": solved["status"], "legal_cells": len(solved["census"]),
            "offered": [offered["language"], offered["key"]] if offered else None,
            "distinct_plaintexts": distinct,
            "cpu_seconds": solved["cpu_seconds"]}


def run_case(runes, language, key, counts, tables, cutoffs):
    row = {"language": language, "key": key}
    try:
        plaintext, ciphers, proposals, windows = make_shared(runes, language, key)
    except Exhausted as exc:
        return {**row, "source_error": str(exc)}
    head = [ciphers[0][1:48]]
    prefixes = {nomination: len(legal(head, palette)) for nomination, palette in PALETTES.items()}
    independent = dict.fromkeys(PALETTES, 0)
    solved = solve_ticket(ciphers, tables, cutoffs)
    assert solved["status"] in ("complete", "capped")
    distinct = None
    if solved["status"] == "complete":
        census = check_solution(ciphers, solved, counts, cutoffs, independent)
        assert census[language][key] == plaintext and independent == prefixes
        distinct = len({tuple(map(tuple, text)) for branch in census.values() for text in branch.values()})
    offer = solved["offer"]
    row.update(head_survivors=prefixes, proposals=proposals, source_windows=windows,
               plant=summarize_solution(solved, distinct), exact=bool(offer and offer["text"] == plaintext))
    rng = rng_for("shared-opening", language, *key, "euler48tail12")
    try:
        null = make_null(ciphers, "euler48tail12", rng)
    except RuntimeError as exc:
        return {**row, "null_error": str(exc)}
    matched = check_null(ciphers, null["cipher"], "euler48tail12")
    assert matched["changed"] == null["changed"]
    solved_null = solve_ticket(null["cipher"], tables, cutoffs)
    assert solved_null["status"] in ("complete", "capped")
    if solved_null["status"] == "complete":
        check_solution(null["cipher"], solved_null, counts, cutoffs)
    row.update(null=summarize_solution(solved_null), null_draws=null["packet_draws"], **matched)
    if solved_null["offer"]:
        row["full_null_offer"] = solved_null["offer"]
        print_offer(f"shared-opening Euler null {language} {key}", solved_null)
    return row


def rollup(rows):
    valid = [row for row in rows if "plant" in row]
    matched = [row for row in valid if "null" in row]
    return {
        "assigned": len(rows), "plants_generated": len(valid), "nulls_generated": len(matched),
        "exact": sum(row["exact"] for row in valid),
        "source_errors": [row for row in rows if "source_error" in row],
        "null_errors": [row for row in valid if "null_error" in row],
        "plant_solver_caps": sum(row["plant"]["status"] == "capped" for row in valid),
        "null_solver_caps": sum(row["null"]["status"] == "capped" for row in matched),
        "null_legal_packets": sum(row["null"]["legal_cells"] > 0 for row in matched),
        "null_offers": [{"language": row["language"], "key": row["key"]} for row in matched if row["null"]["offered"]],
        "plant_distinct_plaintext_counts": Counter(row["plant"]["distinct_plaintexts"] for row in valid
                                                   if row["plant"]["distinct_plaintexts"] is not None),
        "head_candidate_counts": {branch: Counter(row["head_survivors"][branch] for row in valid)
                                  for branch in PALETTES},
        "body_source_proposals": Counter(attempt for row in valid for attempt in row["proposals"]),
        "null_draw_counts": Counter(row["null_draws"] for row in matched),
        "null_distances": Counter(row["changed"] for row in matched),
        "edited_bodies": Counter(row["moved_bodies"] for row in matched),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", type=int)
    parser.add_argument("stop", type=int)
    args = parser.parse_args()
    assert 1 <= args.start <= args.stop <= 82
    started = utc()
    cpu = time.process_time()
    label = f"shared_opening_{args.start}_{args.stop}"
    calibration = read(OUT / "calibration.json")
    assert calibration["complete"]
    cutoffs = calibration["cutoffs"]
    counts = read(BULK / "development.json")["counts"]
    tables = models(counts)
    books = load_books()
    rows = {language: [] for language in PALETTES}
    keys = [key for key in KEYS if args.start <= key[0] <= args.stop]
    for i, key in enumerate(keys, 1):
        for language, runes in books.items():
            rows[language].append(run_case(runes, language, key, counts, tables, cutoffs))
        if i % 200 == 0:
            print(label, i, "/", len(keys), "pairs across both languages", flush=True)
    results = {language: rollup(tickets) for language, tickets in rows.items()}
    raw_hash = write(BULK / f"{label}.json", rows)
    write(OUT / f"{label}.json", {"started_utc": started, "finished_utc": utc(),
                                 "cpu_seconds": time.process_time() - cpu, "full_row_sha256": raw_hash,
                                 "key_pairs": len(keys), "by_language": results})
    print(label, {lang: (row["exact"], row["plants_generated"], row["nulls_generated"], len(row["null_offers"]))
                  for lang, row in results.items()}, flush=True)


if __name__ == "__main__":
    main()
