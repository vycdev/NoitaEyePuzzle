"""Exhaustive residual-first selector. Inputs contain glyph ranks only."""

import math
import signal
import time
from collections import Counter

from core import BUDGET, MOD, PALETTES, TAPS, validate_packet

SIZE = max(map(len, PALETTES.values()))


class Capped(Exception):
    pass


def term_index(x, y, z):
    return (x * SIZE + y) * SIZE + z


def compile_models(models):
    result = {}
    for language, rows in models.items():
        counts = {(x, y, z): count for x, y, z, count in rows}
        prefixes = Counter()
        for (x, y, _), n in counts.items():
            prefixes[x, y] += n
        vocabulary = len(PALETTES[language])
        result[language] = [
            math.log((counts.get((x, y, z), 0) + 1) / (prefixes[x, y] + vocabulary))
            for x in range(SIZE) for y in range(SIZE) for z in range(SIZE)
        ]
    return result


def score_text(text, model):
    terms = [model[term_index(x, y, z)]
             for body in text for x, y, z in zip(body, body[1:], body[2:])]
    return round(math.fsum(terms) / len(terms), 12)


def residuals(packet, taps):
    i, j, u, v = taps
    tails, support = [], set()
    for body in packet:
        tail = bytes((x - u * past_i - v * past_j) % MOD
                     for x, past_i, past_j in zip(body[j:], body[j-i:], body))
        tails.append(tail)
        support.update(tail)
        if len(support) > SIZE:
            return None
    pieces = [
        (bytes(body[:i]), bytes((body[t] - u * body[t-i]) % MOD for t in range(i, j)), tail)
        for body, tail in zip(packet, tails)
    ]
    early_first = set(value for part in pieces for value in part[0])
    early_second = set(value for part in pieces for value in part[1])
    return pieces, (early_first, early_second, support), (1, 1-u, 1-u-v)


def candidates_for_taps(packet, taps, models, tail_counts):
    result = residuals(packet, taps)
    if result is None:
        return
    pieces, supports, eras = result
    for language, palette in PALETTES.items():
        if len(supports[2]) > len(palette):
            continue
        tail_counts[language] += 1
        for a in range(1, MOD):
            A = pow(a, -1, MOD)
            scaled = tuple(tuple(A * r % MOD for r in support) for support in supports)
            for initial_p in sorted(palette):
                B = (initial_p - A * packet[0][0]) % MOD
                shifts = tuple(B * k % MOD for k in eras)
                if not all(all((value + shifts[phase]) % MOD in palette
                               for value in scaled[phase]) for phase in (2, 0, 1)):
                    continue
                text = [
                    [(A * r + shifts[phase]) % MOD for phase, part in enumerate(body) for r in part]
                    for body in pieces
                ]
                b = -a * B % MOD
                yield {
                    "language": language, "key": [*taps, a, b], "text": text,
                    "score": score_text(text, models[language]),
                }


def candidate_order(candidate):
    return (-candidate["score"], *candidate["key"], candidate["language"])


def offer(candidates, cutoff):
    return bool(candidates and candidates[0]["score"] >= cutoff)


def solve_packet(packet, models, cutoff):
    validate_packet(packet)
    tail_counts = dict.fromkeys(PALETTES, 0)
    candidates = sorted(
        (candidate for taps in TAPS
         for candidate in candidates_for_taps(packet, taps, models, tail_counts)),
        key=candidate_order,
    )
    return {"status": "complete", "tail_survivors": tail_counts, "candidates": candidates,
            "offered": offer(candidates, cutoff)}


def budgeted_solve(packet, models, cutoff):
    def interrupt(_signum, _frame):
        raise Capped(f"{BUDGET} CPU seconds exhausted")

    start = time.process_time()
    previous = signal.signal(signal.SIGPROF, interrupt)
    signal.setitimer(signal.ITIMER_PROF, BUDGET)
    try:
        result = solve_packet(packet, models, cutoff)
    except Capped:
        result = {"status": "cap", "tail_survivors": None, "candidates": [], "offered": False}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    result["cpu_seconds"] = round(time.process_time() - start, 6)
    return result
