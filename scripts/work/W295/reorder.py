"""Check a deliberately readable clause swap against all three control invariants."""

import argparse
import time
from collections import Counter

from protocol import BULK, KEYS, MUTABLE, OUT, PAYLOAD, frame, hamming, read, utc, validate, write
from cases import encrypt
from decode_gate import models, print_offer, solve_ticket
from verify import check_null, check_solution, edge_counts, emit, no_double
from spec import ALPHABET

OPENING = "THE WIND WAS LOW WHEN OUR CAMP REACHED THE SEA "
FIRST = "WE SANG BY THE SEA "
SECOND = "WE RAN TO THE SEA "
TAILS = (
    "THE SKY SHONE",
    "WE WATCHED A BOAT",
    "WE WATCHED THE WAVES UNTIL NIGHT",
    "THE SKY WAS BLUE",
    "THE SOUND OF THE OCEAN FOLLOWED US ALL THE WAY HOME",
    "THE CAMP WAS QUIET UNTIL THE DAWN ROSE",
    "A BRIGHT MOON ROSE OVER THE COAST",
    "THE LAST BOAT CAME HOME AFTER DARK",
    "WE SAW THE LIGHT DIE AT DUSK",
)


def rank(text):
    return [ALPHABET.index(letter) for letter in text]


def qualifies(original, exchanged):
    return (
        all(before != after and no_double(before) and no_double(after)
            for before, after in zip(original, exchanged))
        and 4 * hamming(original, exchanged) >= max(MUTABLE.values())
    )


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    started = utc()
    cpu = time.process_time()
    assert len(OPENING) == 47 and OPENING[-2:] == FIRST[-2:] == SECOND[-2:]
    assert FIRST[0] == SECOND[0] and FIRST[-3:] == SECOND[-3:]
    original = [rank(OPENING + FIRST + SECOND + end) for end in TAILS]
    reordered = [rank(OPENING + SECOND + FIRST + end) for end in TAILS]
    assert tuple(map(len, original)) == tuple(map(len, reordered)) == PAYLOAD
    eligible, first, distances = [], None, Counter()
    for key in KEYS:
        left = [frame(encrypt(body, key)) for body in original]
        right = [frame(encrypt(body, key)) for body in reordered]
        assert all(a[:48] == b[:48] and a[-12:] == b[-12:] for a, b in zip(left, right))
        assert all(edge_counts(a) == edge_counts(b) for a, b in zip(left, right))
        if qualifies(left, right):
            eligible.append(key)
            distances[hamming(left, right)] += 1
            if first is None:
                first = left, right
    result = {"started_utc": started, "generating_keys": len(KEYS), "qualifying_keys": len(eligible),
              "distance_histogram": distances, "thresholds": {kind: (n + 3) // 4 for kind, n in MUTABLE.items()}}
    if first is not None:
        key = eligible[0]
        left, right = first
        validate(left)
        validate(right)
        independent = [emit(body, key) for body in original], [emit(body, key) for body in reordered]
        assert independent == first
        controls = {kind: check_null(left, right, kind) for kind in MUTABLE}
        development = read(BULK / "development.json")
        calibration = read(OUT / "calibration.json")
        assert calibration["complete"]
        solved = solve_ticket(right, models(development["counts"]), calibration["cutoffs"])
        check_solution(right, solved, development["counts"], calibration["cutoffs"])
        write(BULK / "reorder_selected.json", solved)
        print_offer("authored clause reorder", solved)
        offer = solved["offer"]
        result.update(first_key=key, matched_controls=controls,
                      exact=bool(offer and offer["text"] == reordered),
                      selected_key=offer["key"] if offer else None)
    result.update(finished_utc=utc(), cpu_seconds=time.process_time() - cpu)
    write(OUT / "reorder.json", result)
    print("Qualifying keys", len(eligible), "/", len(KEYS), flush=True)


if __name__ == "__main__":
    main()
