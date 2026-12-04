"""Rank every W297 key and prune only certified palette misses."""

import argparse
import math
import signal
import time

from protocol import (
    BASE, BODIES, BULK, CPU_SECONDS, DOSE, HALF, LENGTHS, MOD, PALETTES,
    PERIOD, SIZE, SUBSETS, read, text, utc, write,
)
from rotation import half_pairs, transfer_score
from selector import models, score, select  # unchanged W273 score and ties


def unclock(packet):
    return [[(value - BASE[t % HALF]) % MOD for t, value in enumerate(body)]
            for body in packet]


def palette_domains(baseline, palette, half=HALF, modulus=MOD):
    """Intersect the shift masks that make each observed rank legal."""
    masks = [sum(1 << ((rank - letter) % modulus) for letter in palette)
             for rank in range(modulus)]
    shifts = [(1 << modulus) - 1] * (2 * half)
    for body in baseline:
        for t, rank in enumerate(body):
            shifts[t % (2 * half)] &= masks[rank]
    return shifts


def phase_masks(domains, half=HALF, modulus=MOD):
    """Compress individual palette domains to required and permitted sites."""
    if any(not bits & 1 for bits in domains[:half]):
        return None
    tail = domains[half:]
    must_change = sum(1 << phase for phase, bits in enumerate(tail) if not bits & 1)
    can_change = [
        sum(1 << phase for phase, bits in enumerate(tail) if bits & (1 << delta))
        for delta in range(modulus)
    ]
    return must_change, can_change


def permitted(mask, delta, bounds):
    if bounds is None:
        return False
    must_change, can_change = bounds
    return not (must_change & ~mask or mask & ~can_change[delta])


def ranking(packet):
    train = half_pairs(packet[:6], HALF, MOD)
    held = half_pairs(packet[6:], HALF, MOD)
    assert set(train) == set(held) == set(range(HALF))
    denominator = math.lcm(*(exposure for _, exposure in train.values()))
    gain = {
        phase: [max(0, n - counts[0]) * (denominator // exposure) for n in counts]
        for phase, (counts, exposure) in train.items()
    }
    rows = []
    for delta in range(1, MOD):
        per_phase = [gain[phase][delta] for phase in range(HALF)]
        rows.extend(
            (-sum(per_phase[phase] for phase in phases), delta, phases, mask)
            for phases, mask in SUBSETS
        )
    rows.sort()
    assert len(rows) == SIZE
    return rows


def solve(packet, tables, cutoffs):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(isinstance(value, int) and 0 <= value < MOD
               for body in packet for value in body)
    baseline = unclock(packet)
    bounds = {
        language: phase_masks(palette_domains(baseline, palette))
        for language, palette in PALETTES.items()
    }
    census = []
    for rank, (_, delta, phases, mask) in enumerate(ranking(packet), 1):
        for language in PALETTES:
            if not permitted(mask, delta, bounds[language]):
                continue
            plain = [
                [(value - delta) % MOD if t % PERIOD >= HALF and mask & (1 << (t % HALF))
                 else value for t, value in enumerate(body)]
                for body in baseline
            ]
            census.append({
                "language": language, "key": [delta, list(phases)], "text": plain,
                "score": score(plain, tables[language]), "rotation_rank": rank,
            })
    held_score, rotation, phases = transfer_score(packet, HALF, MOD, 6, DOSE)
    return {
        "census": census, "offer": select(census, cutoffs),
        "rotation": {"delta": rotation, "phases": list(phases),
                     "held": [held_score.numerator, held_score.denominator]},
        "accounted_keys": SIZE, "accounted_key_palette_cells": len(PALETTES) * SIZE,
    }


class BudgetExpired(Exception):
    pass


def expire(_signal, _frame):
    raise BudgetExpired


def solve_ticket(packet, tables, cutoffs, seconds=CPU_SECONDS):
    started = time.process_time()
    previous = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, seconds)
        if packet is None:
            result = {"status": "incomplete", "census": [], "offer": None}
        else:
            result = {"status": "complete", **solve(packet, tables, cutoffs)}
    except BudgetExpired:
        result = {"status": "capped", "census": [], "offer": None}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    return {**result, "cpu_seconds": time.process_time() - started}


def run(input_path, output_path):
    challenge = read(input_path)
    assert set(challenge) == {"counts", "cutoffs", "packets"}
    started = utc()
    tables = models(challenge["counts"])
    rows = {ticket: solve_ticket(packet, tables, challenge["cutoffs"])
            for ticket, packet in challenge["packets"].items()}
    output = {"started": started, "finished": utc(), "rows": rows}
    write(output_path, output)


def review(path):
    payload = read(path)
    for ticket, result in payload["rows"].items():
        offer = result["offer"]
        print(f"{ticket} | {result['status']} | {len(result['census'])} legal cells")
        if offer is None:
            print("  no offer")
            continue
        print(f"  {offer['language']} {offer['key']} | {offer['score']:.16f}")
        for name, body in zip(BODIES, offer["text"]):
            print(f"  {name}  {text(body)}")
        print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "review-fresh", "review-development"))
    args = parser.parse_args()
    if args.command == "run":
        run(BULK / "fresh_input.json", BULK / "fresh_solved.json")
    else:
        stem = "fresh" if args.command == "review-fresh" else "development"
        review(BULK / f"{stem}_solved.json")


if __name__ == "__main__":
    main()
