"""Follow-up G. Enumerate palette-legal Euler trails and certify their maximum edit."""

import itertools
import math
import time
from collections import Counter, defaultdict
from functools import lru_cache

from audit import check_null, check_solution, independent_books
from audit import independent_counts, independent_scores, inverse, physical
from clock_search import models, solve_ticket
from legal_controls import shifts
from protocol import (
    BULK, CALIBRATION, MOD, OUT, PALETTES, PREFIX, TRAIN, difference,
    read, rng_for, utc, write,
)
from sampling import encode, load_books, sample_key, sample_text, train

STATES = 250_000
SECONDS = 10
PACKETS_PER_LANGUAGE = 4


class Exhausted(RuntimeError):
    pass


class Budget:
    def __init__(self):
        self.started = time.process_time()
        self.states = 0

    def track(self, n=1):
        self.states += n
        if self.states > STATES:
            raise Exhausted("state cap")
        if time.process_time() - self.started >= SECONDS:
            raise Exhausted("CPU cap")

    def elapsed(self):
        return time.process_time() - self.started


def inventory(row):
    return Counter(zip(row, row[1:]))


def forward(original, allows):
    budget = Budget()
    outgoing = defaultdict(list)
    full_code, place = 0, 1
    for (a, b), multiplicity in sorted(inventory(original).items()):
        outgoing[a].append((b, place, multiplicity + 1))
        full_code += place * multiplicity
        place *= multiplicity + 1
    begin, end = original[0], original[-1]

    @lru_cache(maxsize=None)
    def value(t, here, code):
        budget.track()
        if t == len(original):
            return (1, 0) if not code and here == end else (0, -1)
        total, best = 0, -1
        for to, digit, radix in outgoing[here]:
            if to not in allows[t] or not (code // digit) % radix:
                continue
            n, merit = value(t + 1, to, code - digit)
            total += n
            if n:
                best = max(best, merit + (to != original[t]))
        return total, best

    try:
        count, best = value(1, begin, full_code)
        assert count >= 1 and best >= 0
        here, code = begin, full_code
        trail = [begin]
        for t in range(1, len(original)):
            need = value(t, here, code)[1]
            for to, digit, radix in outgoing[here]:
                if to not in allows[t] or not (code // digit) % radix:
                    continue
                n, merit = value(t + 1, to, code - digit)
                if n and merit + (to != original[t]) == need:
                    trail.append(to)
                    here, code = to, code - digit
                    break
            else:
                raise RuntimeError("maximum witness missing")
        assert code == 0 and trail[-1] == end and len(trail) == len(original)
        outcome = {"status": "complete", "trails": count, "max": best, "witness": trail}
    except Exhausted as exc:
        outcome = {"status": "capped", "reason": str(exc)}
    finally:
        value.cache_clear()
    return {**outcome, "states": budget.states, "seconds": budget.elapsed()}


def backward(original, allows):
    budget = Budget()
    reversed_row = original[::-1]
    incidences = inventory(reversed_row)
    edges = list(incidences)
    counters = tuple(incidences[e] for e in edges)
    possible = defaultdict(list)
    for index, (a, b) in enumerate(edges):
        possible[a].append((index, b))
    frontier = {(reversed_row[0], counters): (1, 0)}
    try:
        budget.track()
        for t, palette in enumerate(allows[-2::-1], 1):
            following = {}
            for (here, rem), (parent_count, parent_best) in frontier.items():
                for index, to in possible[here]:
                    if to not in palette or not rem[index]:
                        continue
                    if t == len(reversed_row) - 1 and to != reversed_row[-1]:
                        continue
                    new = rem[:index] + (rem[index] - 1,) + rem[index + 1:]
                    dest = to, new
                    if dest not in following:
                        budget.track()
                    n, merit = following.get(dest, (0, -1))
                    following[dest] = (
                        n + parent_count, max(merit, parent_best + (to != reversed_row[t]))
                    )
            frontier = following
        assert set(frontier) == {(reversed_row[-1], (0,) * len(edges))}
        count, best = next(iter(frontier.values()))
        outcome = {"status": "complete", "trails": count, "max": best}
    except Exhausted as exc:
        outcome = {"status": "capped", "reason": str(exc)}
    return {**outcome, "states": budget.states, "seconds": budget.elapsed()}


def exhaustive_tiny():
    n = 0
    for original in itertools.product(range(3), repeat=6):
        for arm in (0, 1):
            allows = [
                {orig, (orig + 1 + ((i + arm) % 2)) % 3}
                for i, orig in enumerate(original)
            ]
            counter = inventory(original)
            count, best = 0, -1
            for middle in set(itertools.permutations(original[1:-1])):
                trial = (original[0], *middle, original[-1])
                if inventory(trial) != counter or not all(a in p for a, p in zip(trial, allows)):
                    continue
                count += 1
                best = max(best, sum(a != b for a, b in zip(original, trial)))
            left, right = forward(original, allows), backward(original, allows)
            assert all(row["status"] == "complete" and row["trails"] == count and row["max"] == best
                       for row in (left, right))
            witness = left["witness"]
            assert inventory(witness) == counter
            assert sum(a != b for a, b in zip(original, witness)) == best
            n += 1
    return n


def analyze_packet(text, second, palette):
    cipher = [encode(body, second) for body in text]
    assert physical(text, second) == cipher
    results, alternative = [], []
    for body in cipher:
        offsets = shifts(len(body), second)
        possible = [{(value + offset) % MOD for value in palette} for offset in offsets]
        left, right = forward(body[PREFIX:], possible[PREFIX:]), backward(
            body[PREFIX:], possible[PREFIX:]
        )
        certified = left["status"] == right["status"] == "complete"
        if certified:
            assert left["trails"] == right["trails"] and left["max"] == right["max"]
        trail = left.pop("witness", None)
        rival = body if trail is None else body[:PREFIX] + trail
        if trail is not None:
            assert sum(a != b for a, b in zip(rival, body)) == left["max"]
            assert inventory(rival) == inventory(body)
            assert rival[:PREFIX + 1] == body[:PREFIX + 1] and rival[-1] == body[-1]
        assert all(value in ranks for value, ranks in zip(rival, possible))
        alternative.append(rival)
        results.append({
            "length": len(body), "certified": certified,
            "forward": left, "backward": right,
        })
    lower = difference(alternative, cipher)
    plateau = sum(r["forward"]["max"] if r["certified"] else r["length"] - PREFIX - 2
                  for r in results)
    if lower:
        assert check_null(cipher, alternative, "euler") == lower
    decoded = inverse(alternative, second)
    assert physical(decoded, second) == alternative and difference(decoded, text) == lower
    assert all(value in palette for row in decoded for value in row)
    done = all(row["certified"] for row in results)
    assert not done or lower == plateau
    return {
        "certified": done, "distance_lower": lower, "distance_upper": plateau,
        "max": lower if done else None,
        "all_legal_trails": math.prod(r["forward"]["trails"] for r in results) if done else None,
        "bodies": results,
    }, alternative


def main():
    started = utc()
    cpu_start = time.process_time()
    tiny = exhaustive_tiny()
    books = load_books()
    counts = train(books, TRAIN)
    assert independent_books() == books and independent_counts(books) == counts
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    result, best = {}, {}
    for language, palette in PALETTES.items():
        for ordinal in range(1, PACKETS_PER_LANGUAGE + 1):
            seed = ("legal-controls", language, ordinal)
            case = sample_text(books[language], CALIBRATION, [], rng_for(*seed, "source"))
            key = sample_key(rng_for(*seed, "key"))
            delta, phases = key
            rows, alternative = analyze_packet(case["text"], dict.fromkeys(phases, delta), palette)
            ticket = f"{language}-{ordinal:02d}"
            rows |= {"language": language, "ordinal": ordinal, "windows": case["windows"], "key": key}
            if rows["certified"]:
                solution = solve_ticket(alternative, tables, cutoffs)
                check_solution(alternative, solution, audit_tables, cutoffs, truth=key)
                offer = solution["offer"]
                rows["selection"] = {
                    "offered": bool(offer), "key": offer["key"] if offer else None,
                    "distance_from_plant": difference(offer["text"], case["text"]) if offer else None,
                }
                if language not in best or rows["max"] > best[language][0]:
                    best[language] = rows["max"], ticket, solution
            result[ticket] = rows
            print(ticket, "distance", rows["distance_lower"], rows["distance_upper"], flush=True)
    review = {ticket: solution for _, ticket, solution in best.values()}
    write(OUT / "euler_exact.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "state_cap": STATES, "cpu_seconds_per_body_arm": SECONDS, "tiny_checks": tiny,
        "review_sha256": write(BULK / "euler_exact_review.json", {"rows": review}),
        "rows": result,
    })


if __name__ == "__main__":
    main()
