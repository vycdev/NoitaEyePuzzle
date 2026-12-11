"""W449 follow-up 4: exact next-shelf tails under independently rotated rows."""

import math
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

import audit
from screen import KEEP, RESULTS, utc, write

SIZE = 83
WIDTH = 25
MASKS = ("excluded", "admitted")
PLANT_SEED = 4492026121115
EYE_SEED = 4492026121116
CASES = 24
REPLAYS = 9999


def geometry():
    panels = audit.physical_geometry()
    result = []
    for panel in panels:
        word, labels = panel["word"], panel["row_ids"]
        starts = [0] + [i for i in range(1, len(labels)) if labels[i] != labels[i-1]]
        bounds = tuple(zip(starts, starts[1:] + [len(word)]))
        assert bounds[0][1] == 25 and starts[1] > KEEP-1
        sites = [{i for i, join in audit.eligible(panel, include_atlas=mask == "admitted") if join}
                 for mask in MASKS]
        result.append(dict(word=word, bounds=bounds, joins=sites))
    return result


def success(before, after, size=SIZE, width=WIDTH):
    shelves = (size + width - 1) // width
    return (before // width + 1) % shelves == after // width


def row_distribution(first_end, plans, size=SIZE, width=WIDTH):
    """Count legal phase assignments by match count and final rank."""
    count = [[0] * size]
    count[0][first_end] = 1
    shelves = (size + width - 1) // width
    for shift, measured in plans:
        advanced = [[0] * size for _ in range(len(count)+measured)]
        for matches, ranks in enumerate(count):
            total = sum(ranks)
            bins = [sum(ranks[i:i+width]) for i in range(0, size, width)]
            for start in range(size):
                end = (start + shift) % size
                hits = bins[(start // width - 1) % shelves] if measured else 0
                advanced[matches][end] += total - ranks[start] - hits
                if measured:
                    advanced[matches+1][end] += hits
        count = advanced
    ordered = tuple(map(sum, count))
    assert sum(ordered) == (size - 1)**len(plans)
    return ordered


def explicit_distribution(first_end, plans, size=SIZE, width=WIDTH):
    states = {(first_end, 0): 1}
    for shift, measured in plans:
        next_states = defaultdict(int)
        for (previous, hits), ways in states.items():
            for start in range(size):
                if start != previous:
                    end = (start + shift) % size
                    next_states[end, hits + int(measured and success(previous, start, size, width))] += ways
        states = next_states
    out = [0] * (1 + sum(measured for _, measured in plans))
    for (_, hits), ways in states.items():
        out[hits] += ways
    return tuple(out)


def tiny_check():
    rng = random.Random(4491516)
    max_words = 0
    for i in range(72):
        size = 3 + i % 4
        width = 2 if size < 5 else 3
        first = rng.randrange(size)
        plans = [(rng.randrange(size), rng.randrange(2)) for _ in range(1 + i % 4)]
        out = [0] * (sum(score for _, score in plans) + 1)
        for starts in product(range(size), repeat=len(plans)):
            previous, hits = first, 0
            for start, (shift, score) in zip(starts, plans):
                if start == previous:
                    break
                hits += int(score and success(previous, start, size, width))
                previous = (start+shift) % size
            else:
                out[hits] += 1
        assert tuple(out) == row_distribution(first, plans, size, width)
        assert tuple(out) == explicit_distribution(first, plans, size, width)
        max_words = max(max_words, sum(out))
    return dict(cases=72, max_support=max_words)


def combine(a, b):
    out = [0] * (len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def evaluate(packet, layouts, independent=False):
    results = []
    for m in range(2):
        splits = [dict(distribution=[1], matches=0, low_matches=0, seams=0) for _ in range(2)]
        for i, (word, geom) in enumerate(zip(packet, layouts)):
            first = geom["bounds"][0][1]
            prepared = [((word[end-1]-word[left]) % SIZE, left in geom["joins"][m])
                        for left, end in geom["bounds"][1:]]
            ends = word[first-1]
            dist = row_distribution(ends, prepared)
            if independent:
                assert dist == explicit_distribution(ends, prepared)
            split = splits[i >= 6]
            split["distribution"] = combine(split["distribution"], dist)
            for right in geom["joins"][m]:
                a, b = word[right-1:right+1]
                following = success(a, b)
                split["matches"] += following
                if following:
                    start = 25 * (b // 25)
                    split["low_matches"] += (b-start == (a % 25) % min(83-start, 25))
                split["seams"] += 1
        for split in splits:
            dist = split["distribution"]
            numerator = sum(dist[split["matches"]:])
            den = sum(dist)
            ex = Fraction(sum(k * n for k, n in enumerate(dist)), den)
            split.update(tail_numerator=numerator, tail_denominator=den,
                         p=numerator / den, expectation=float(ex), above_mean=split["matches"] > ex)
        transfer = splits[1]
        called = (splits[0]["above_mean"] and transfer["seams"] >= 5
                  and Fraction(transfer["tail_numerator"], transfer["tail_denominator"]) <= Fraction(1, 40))
        results.append(dict(mask=MASKS[m], train=splits[0], held=transfer, call=called))
    return results


def draw_rows(word, geom, rng):
    first = geom["bounds"][0][1]
    result = word[:first].copy()
    for left, end in geom["bounds"][1:]:
        start = rng.randrange(SIZE - 1)
        if start >= result[-1]:
            start += 1
        for i in range(left, end):
            result.append((start + word[i] - word[left]) % SIZE)
    return result


def mc_replay(packet, layouts, exact):
    rng = random.Random(EYE_SEED)
    thresholds = [row["held"]["matches"] for row in exact]
    exceed = [0, 0]
    for _ in range(REPLAYS):
        held_counts = [0, 0]
        for i, (word, geom) in enumerate(zip(packet, layouts)):
            result = draw_rows(word, geom, rng)
            first_end = geom["bounds"][0][1]
            assert result[:first_end] == word[:first_end]
            for left, end in geom["bounds"][1:]:
                assert result[left-1] != result[left]
                assert all((result[j]-result[j-1]) % SIZE == (word[j]-word[j-1]) % SIZE
                           for j in range(left+1, end))
            if i >= 6:
                for m, sites in enumerate(geom["joins"]):
                    held_counts[m] += sum(success(result[j-1], result[j]) for j in sites)
        for m in range(2):
            exceed[m] += held_counts[m] >= thresholds[m]
    for m, row in enumerate(exact):
        p = row["held"]["p"]
        stderr = math.sqrt(p * (1-p) / REPLAYS)
        assert abs(exceed[m] / REPLAYS - p) <= 5 * stderr + .002
    return dict(draws=REPLAYS, at_least=exceed, simulated_p=[n / REPLAYS for n in exceed])


def plants(layouts, ticket):
    rng = random.Random(ticket)
    packets = [[], [], []]
    for geom in layouts:
        current = [[66] for _ in packets]
        for left, end in geom["bounds"]:
            if left:
                delta = rng.randrange(1, SIZE)
                switch = rng.randrange(2)
                for i, word in enumerate(current):
                    previous = word[-1]
                    if i == 0 or (i == 1 and switch):
                        prior, tail = divmod(previous, WIDTH)
                        base = ((prior + 1) % 4) * WIDTH
                        word.append(base + tail % min(WIDTH, SIZE-base))
                    else:
                        word.append((previous + delta) % SIZE)
            for _ in range(left+1, end):
                step = rng.randrange(1, 9) * rng.choice((-1, 1))
                for word in current:
                    word.append((word[-1] + step) % SIZE)
        for p, word in zip(packets, current):
            assert len(word) == len(geom["word"])
            assert all(a != b for a, b in zip(word, word[1:]))
            p.append(word)
    return packets


def main():
    start, tick = utc(), time.monotonic()
    layouts = geometry()
    eye_packet = [g["word"] for g in layouts]
    eye = evaluate(eye_packet, layouts, independent=True)
    check = tiny_check()
    replay = mc_replay(eye_packet, layouts, eye)
    rng = random.Random(PLANT_SEED)
    arms = ("full", "half", "phase_null")
    calls = Counter()
    cases = []
    for i in range(CASES):
        ticket = rng.getrandbits(64)
        measurements = {}
        for arm, packet in zip(arms, plants(layouts, ticket)):
            readings = evaluate(packet, layouts)
            calls[arm] += any(row["call"] for row in readings)
            measurements[arm] = [dict(mask=r["mask"], call=r["call"], p=r["held"]["p"],
                                      train_matches=r["train"]["matches"], held_matches=r["held"]["matches"])
                                 for r in readings]
        cases.append(dict(index=i+1, ticket=ticket, measurements=measurements))
    calibrated = calls["full"] >= 18 and calls["phase_null"] <= 2
    write(RESULTS / "row_phase.json",
          dict(start_utc=start, end_utc=utc(), wall_seconds=time.monotonic()-tick, eye=eye,
               mc_replay=replay, tiny=check, calls=calls, calibrated=calibrated, cases=cases))
    print(f"row phase: {time.monotonic()-tick:.2f}s", flush=True)


if __name__ == "__main__":
    main()
