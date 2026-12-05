"""Exact training-window availability and complete forced-head stress."""

from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import product
import sys
from time import process_time

import replay
import samples
import selector
from model import (
    ALPHABET, BULK, CELLS, LENGTHS, MIN_CORRECT, OUT, PACKET_DRAWS, PALETTES, RADIX, TAPS,
    TRAIN, encrypt, hamming, rng_for, utc, write,
)


def earliest(pools, lengths):
    state = {0: ((0, 0), [])}
    for subset in range(1, 1 << len(lengths)):
        options = []
        for i, size in enumerate(lengths):
            prior = subset ^ (1 << i)
            if subset & (1 << i) and prior in state:
                position, rows = state[prior]
                index = bisect_left(pools[i], position)
                if index < len(pools[i]):
                    runo, lo = pools[i][index]
                    options.append(((runo, lo + size), [*rows, (i, runo, lo, lo + size)]))
        if options:
            state[subset] = min(options)
    return state


def latest(pools, lengths):
    ends = [[(n, start + size) for n, start in pool]
            for size, pool in zip(lengths, pools)]
    state = {0: ((51, 0), [])}
    for subset in range(1, 1 << len(lengths)):
        options = []
        for i, size in enumerate(lengths):
            prior = subset ^ (1 << i)
            if subset & (1 << i) and prior in state:
                position, rows = state[prior]
                index = bisect_right(ends[i], position) - 1
                if index >= 0:
                    runo, hi = ends[i][index]
                    options.append(((runo, hi - size), [(i, runo, hi - size, hi), *rows]))
        if options:
            state[subset] = max(options)
    return state


def exact_source(starts):
    rows = []
    full = (1 << len(LENGTHS)) - 1
    for head, symbol in enumerate(ALPHABET):
        pools = [starts.eligible(head, length) for length in LENGTHS]
        left, right = earliest(pools, LENGTHS), latest(pools, LENGTHS)
        assert left.keys() == right.keys()
        witnesses = []
        if full in left:
            for _, intervals in (left[full], right[full]):
                assert sorted(i for i, _, _, _ in intervals) == list(range(len(LENGTHS)))
                for pos, (slot, runo, lo, hi) in enumerate(intervals):
                    assert (runo, lo) in pools[slot] and hi - lo == LENGTHS[slot]
                    assert starts.runos[runo][lo] == head
                    assert all(runo != n or hi <= a or lo >= b for _, n, a, b in intervals[:pos])
                witnesses.append(intervals)
        rows.append({"letter": symbol, "available_length_136": min(map(len, pools)),
                     "starts_by_length": list(map(len, pools)), "ranks_in_training": len(starts.source[head]),
                     "feasible_subsets": len(left), "complete": full in left,
                     "witnesses": witnesses})
    return rows


def miniature():
    checked = 0
    lengths = (1, 2, 3)
    starts = [(1, 0), (1, 1), (2, 0)]
    subsets = [[start for bit, start in enumerate(starts) if mask & (1 << bit)] for mask in range(8)]
    for pools in product(subsets, repeat=3):
        left, right = earliest(pools, lengths), latest(pools, lengths)
        assert left.keys() == right.keys()
        for subset in range(1, 8):
            slots = [slot for slot in range(3) if subset & (1 << slot)]
            positions = []
            for chosen in product(*(pools[slot] for slot in slots)):
                slices = [(n, lo, lo + lengths[slot]) for (n, lo), slot in zip(chosen, slots)]
                if all(n != m or hi <= start or lo >= end
                       for i, (n, lo, hi) in enumerate(slices) for m, start, end in slices[:i]):
                    positions.append((min((n, lo) for n, lo, _ in slices),
                                      max((n, hi) for n, _, hi in slices)))
            if positions:
                assert left[subset][0] == min(pos[1] for pos in positions)
                assert right[subset][0] == max(pos[0] for pos in positions)
            else:
                assert subset not in left
            checked += 1
    return checked


class KnownHead:
    def __init__(self, starts, head):
        self.band = starts.band
        self.window = starts.window
        self.first = head

    def head(self, _random):
        return self.first


def adjusted_parent(parent, base, head, starts, seed):
    for proposal in range(1, PACKET_DRAWS + 1):
        parent_key = [*base, head]
        text = [[head, *body[1:]] for body in parent["plain"]]
        wire = [encrypt(body, parent_key) for body in text]
        if samples.full(wire):
            return {"plain": text, "wire": wire, "key": parent_key, "proposal": proposal,
                    "parent_head": parent["key"][-1], "windows": parent["windows"]}
        if proposal < PACKET_DRAWS:
            parent = samples.plant(starts, (*seed, "retry", head, proposal), base=base)
    raise samples.Exhausted("Artificial-head full-palette proposal cap")


def scan(language):
    begin = process_time()
    books = samples.load_books()
    counts = samples.counts_for(books)
    tables, models = selector.tables_for(counts), replay.model_for(counts)
    starts = samples.Starts(books[language], TRAIN)
    availability = exact_source(starts)
    bank = [(a, b, rng_for("head-bank", language, a, b).sample(range(RADIX), 12))
            for a, b in TAPS]
    strata = {arm: {head: {"counts": Counter(), "classes": Counter(), "distances": Counter()}
                    for head in range(len(ALPHABET))} for arm in ("artificial", "natural")}
    exceptions = []
    selector_cpu = 0.0

    def score(arm, trial, key, head, capture_error):
        nonlocal selector_cpu
        row = strata[arm][head]
        counts = row["counts"]
        counts["attempted"] += 1
        if capture_error is not None:
            counts["source_cap"] += 1
            exceptions.append([arm, key, head, capture_error])
            return
        if arm == "natural":
            samples.check_source(trial, books[language], language)
        else:
            assert all(body[0] == head for body in trial["plain"])
            for i, (runo, start, end) in enumerate(trial["windows"]):
                source = books[language][runo][start:end]
                assert list(source[1:]) == trial["plain"][i][1:]
        actual = selector.solve(trial["wire"], tables)
        selector_cpu += actual["cpu_seconds"]
        if actual["decision"] == "cap":
            counts["solve_cap"] += 1
            exceptions.append([arm, key, head, "solve cap"])
            return
        census = replay.check(trial["wire"], actual, models)
        assert census[tuple(trial["key"])] == trial["plain"]
        counts[actual["decision"]] += 1
        row["classes"][actual["classes"]] += 1
        offer = actual["offer"]
        if offer is not None:
            distance = hamming(trial["plain"], offer["text"])
            assert 0 <= distance <= CELLS
            counts["exact"] += int(distance == 0)
            counts["qualifies_accuracy"] += int(CELLS - distance >= MIN_CORRECT)
            counts["wrong_head"] += int(offer["key"][-1] != head)
            counts["selected_" + offer["language"]] += 1
            row["distances"][distance] += 1
            if distance:
                exceptions.append([arm, key, head, distance, offer["key"], offer["scores"],
                                   trial["windows"]])

    for a, b, offsets in bank:
        for index, k in enumerate(offsets):
            base = (k, a, b)
            seed = ("head-perturbation", language, a, b, k)
            parent = None
            try:
                parent = samples.plant(starts, seed, base=base)
            except samples.Exhausted:
                pass
            for head, source_status in enumerate(availability):
                try:
                    if parent is None:
                        raise samples.Exhausted("Natural parent cap")
                    trial = adjusted_parent(parent, base, head, starts, seed)
                except samples.Exhausted as exc:
                    score("artificial", None, base, head, str(exc))
                else:
                    score("artificial", trial, base, head, None)
                if index < 2 and source_status["complete"]:
                    try:
                        sample = samples.plant(KnownHead(starts, head), (*seed, "natural", head), base)
                    except samples.Exhausted as exc:
                        score("natural", None, base, head, str(exc))
                    else:
                        score("natural", sample, base, head, None)
        print(f"{language}: taps {a},{b} complete", flush=True)

    for heads in strata.values():
        for row in heads.values():
            for field in ("classes", "distances"):
                row[field] = sorted(row[field].items())
    write(BULK / f"head_exceptions_{language}.json", exceptions)
    write(OUT / f"head_pressure_{language}.json", {
        "utc": utc(), "cpu_seconds": process_time() - begin, "selector_cpu_seconds": selector_cpu,
        "tiny_window_subsets": miniature(), "availability": availability, "bank": bank,
        "strata": strata, "exception_count": len(exceptions),
    })


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PALETTES:
        raise SystemExit("Supply EN or FI.")
    scan(sys.argv[1])


if __name__ == "__main__":
    main()
