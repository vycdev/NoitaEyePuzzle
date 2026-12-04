"""Follow-up G companion. Find independently certified far Euler witnesses."""

import time
from collections import defaultdict

from audit import check_null, check_solution, independent_books
from audit import independent_counts, independent_scores, inverse, physical
from clock_search import models, solve_ticket
from euler_exact import PACKETS_PER_LANGUAGE, inventory
from legal_controls import shifts
from protocol import (
    BULK, CALIBRATION, MOD, OUT, PALETTES, PREFIX, TRAIN, difference,
    read, rng_for, utc, write,
)
from sampling import encode, load_books, sample_key, sample_text, train

STATES = 100_000
SECONDS = 4
DISTANCE = 206


class StopSearch(RuntimeError):
    pass


def distant(original, possible):
    started = time.process_time()
    counts = inventory(original)
    outgoing = defaultdict(list)
    for left, right in counts:
        outgoing[left].append(right)
    right_order = {left: tuple(sorted(neighbors)) for left, neighbors in outgoing.items()}
    incoming = [original[0]]
    witness = list(original)
    best = 0
    visits = 0

    def visit(t, here, changed):
        nonlocal visits, best, witness
        visits += 1
        if visits > STATES:
            raise StopSearch("state cap")
        if time.process_time() - started >= SECONDS:
            raise StopSearch("CPU cap")
        if changed + len(original) - t <= best:
            return
        if t == len(original):
            if here == original[-1] and changed > best:
                best = changed
                witness = incoming[:]
            return
        ordered = sorted(right_order.get(here, ()), key=lambda rank: (rank == original[t], rank))
        for right in ordered:
            edge = (here, right)
            if right not in possible[t] or not counts[edge]:
                continue
            if t == len(original) - 1 and right != original[-1]:
                continue
            counts[edge] -= 1
            incoming.append(right)
            visit(t + 1, right, changed + (right != original[t]))
            incoming.pop()
            counts[edge] += 1

    try:
        visit(1, original[0], 0)
        status = "complete"
    except StopSearch as exc:
        status = str(exc)
    assert witness[0] == original[0] and witness[-1] == original[-1]
    assert inventory(witness) == inventory(original)
    assert all(value in ranks for value, ranks in zip(witness, possible))
    assert sum(a != b for a, b in zip(original, witness)) == best
    return witness, {"distance": best, "status": status, "visits": visits,
                     "seconds": time.process_time() - started}


def main():
    started = utc()
    first = time.process_time()
    books = load_books()
    counts = train(books, TRAIN)
    assert books == independent_books() and counts == independent_counts(books)
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    result, review = {}, {}
    for language, palette in PALETTES.items():
        for ordinal in range(1, PACKETS_PER_LANGUAGE + 1):
            seed = ("legal-controls", language, ordinal)
            case = sample_text(books[language], CALIBRATION, [], rng_for(*seed, "source"))
            key = sample_key(rng_for(*seed, "key"))
            delta, phases = key
            second = dict.fromkeys(phases, delta)
            original = [encode(body, second) for body in case["text"]]
            assert physical(case["text"], second) == original
            trial, members = [], []
            for body in original:
                possible = [{(a + phase_shift) % MOD for a in palette}
                            for phase_shift in shifts(len(body), second)]
                suffix, row = distant(body[PREFIX:], possible[PREFIX:])
                trial.append(body[:PREFIX] + suffix)
                members.append(row)
            moved = difference(original, trial)
            if moved:
                assert check_null(original, trial, "euler") == moved
            plaintext = inverse(trial, second)
            assert physical(plaintext, second) == trial
            assert difference(case["text"], plaintext) == moved
            selected = solve_ticket(trial, tables, cutoffs)
            check_solution(trial, selected, audit_tables, cutoffs, truth=key)
            ticket = f"{language}-{ordinal:02d}"
            offer = selected["offer"]
            assert offer is None or any(c["language"] == language and c["key"] == key
                                       for c in selected["census"])
            result[ticket] = {
                "distance": moved, "meets_distance": moved >= DISTANCE,
                "sources": case["windows"], "planted_key": key, "bodies": members,
                "offered": bool(offer), "offer_key": offer["key"] if offer else None,
                "offer_score": offer["score"] if offer else None,
            }
            review[ticket] = selected
            print(ticket, "certified distance", moved, flush=True)
    write(OUT / "euler_witness.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - first,
        "state_cap": STATES, "cpu_seconds_per_body": SECONDS, "distance_threshold": DISTANCE,
        "review_sha256": write(BULK / "euler_witness_review.json", {"rows": review}),
        "rows": result,
    })


if __name__ == "__main__":
    main()
