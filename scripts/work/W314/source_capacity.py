"""Follow-up B. Full-menu repeat-free source capacity on the longest slot."""

import array
import itertools
import math
import signal
import sys
import time
from collections import Counter
from decimal import Decimal, ROUND_CEILING, localcontext

from clock import OUT, frame, gear, gear_audit, rng_for

CPU_SECONDS = 1500
AUDIT_KEYS = 12


class Capped(Exception):
    pass


def expire(_signal, _frame):
    raise Capped


def build_index(book, length, increments, modulus, indicator):
    half = len(increments)
    period = 2 * half
    base = tuple(itertools.accumulate((0, *increments[:-1])))
    steps = [
        (t, t % period, (base[t % half] - base[(t + 1) % half]) % modulus)
        for t in range(length - 1)
    ]
    first = [(t, adjustment) for t, phase, adjustment in steps if phase < half - 1]
    keyed = [(t, phase, adjustment) for t, phase, adjustment in steps if phase >= half - 1]
    starts = []
    total = 0
    for rune, source in book.items():
        total += len(source) - length + 1
        for start in range(len(source) - length + 1):
            if source[start] == indicator:
                continue
            if all((source[start + t] + d) % modulus != source[start + t + 1]
                   for t, d in first):
                starts.append((rune, start))
    width = (len(starts) + 7) // 8
    forbidden = {j: [bytearray(width) for _ in range(modulus)] for j in range(half - 1, period)}
    for index, (rune, start) in enumerate(starts):
        source = book[rune]
        byte, bit = index // 8, 1 << (index % 8)
        for t, j, d in keyed:
            gain = (source[start + t] - source[start + t + 1] + d) % modulus
            forbidden[j][gain][byte] |= bit
    all_starts = (1 << len(starts)) - 1
    allowed = {
        phase: tuple(all_starts ^ int.from_bytes(raw, "little") for raw in rows)
        for phase, rows in forbidden.items()
    }
    return total, starts, width, all_starts, allowed


def offset_masks(phases, allowed, all_starts, half, modulus):
    period = 2 * half
    active = {r + half for r in phases}
    common = all_starts
    tables = []
    for j in range(half - 1, period):
        change = int((j + 1) % period in active) - int(j in active)
        if change:
            rows = allowed[j]
            tables.append(rows if change > 0 else (rows[0], *reversed(rows[1:])))
        else:
            common &= allowed[j][0]
    for delta in range(1, modulus):
        good = common
        for rows in tables:
            good &= rows[delta]
        yield good


def found_starts(starts, width, mask):
    raw = mask.to_bytes(width, "little")
    return [pair for index, pair in enumerate(starts) if raw[index // 8] >> (index % 8) & 1]


def literal_starts(book, length, increments, modulus, indicator, phases, delta):
    adjustment = [
        (shift + (delta if bank and phase in phases else 0)) % modulus
        for bank, phase, shift in gear_audit.clock(length, increments, modulus)
    ]
    found = []
    for rune, source in book.items():
        for start in range(len(source) - length + 1):
            previous = indicator
            for t, shift in enumerate(adjustment):
                current = (int(source[start + t]) + shift) % modulus
                if current == previous:
                    break
                previous = current
            else:
                found.append((rune, start))
    return found


def tiny_checks():
    rows = []
    for q, increments, length, dose in ((3, (1, 2), 5, 1), (5, (2, 1, 3), 7, 2)):
        half = len(increments)
        indicator = q - 1
        book = {rune: bytes(word) for rune, word in
                enumerate(itertools.product(range(q), repeat=length))}
        total, starts, width, full, allowed = build_index(book, length, increments, q, indicator)
        count = 0
        for phases in itertools.combinations(range(half), dose):
            for d, mask in enumerate(offset_masks(phases, allowed, full, half, q), 1):
                assert found_starts(starts, width, mask) == literal_starts(
                    book, length, increments, q, indicator, phases, d
                )
                count += 1
        rows.append({"modulus": q, "starts": total, "keys": count, "start_key_cells": total * count})
    return rows


def source_bounds(book, minimum, previous):
    rows = []
    with localcontext() as ctx:
        ctx.prec = 40
        ctx.rounding = ROUND_CEILING
        for slot, length in enumerate(frame.PAYLOAD):
            prior_lengths = list(frame.PAYLOAD) * previous + list(frame.PAYLOAD[:slot])
            raw = sum(len(body) - length + 1 for body in book.values())
            overlap_loss = sum(length + n - 1 for n in prior_lengths)
            remaining_legal = max(0, minimum - overlap_loss)
            if remaining_legal:
                exhausted = (Decimal(raw - remaining_legal) / Decimal(raw)) ** frame.SOURCE_DRAWS
                inner_raw = Decimal(overlap_loss) / Decimal(raw)
                inner_exhausted = inner_raw ** 10000 * frame.SOURCE_DRAWS
                upper = min(Decimal(1), exhausted + inner_exhausted)
            else:
                upper = Decimal(1)
            rows.append({"body": gear.BODIES[slot], "raw": raw, "overlap_loss_upper": overlap_loss,
                         "legal_remaining_lower": remaining_legal,
                         "source_cap_upper": format(upper, ".12E")})
        # Sum the underlying rounded-up decimals rather than the printed decimal strings.
        grade = Decimal(0)
        for row in rows:
            raw = row["raw"]
            lower, loss = row["legal_remaining_lower"], row["overlap_loss_upper"]
            if lower <= 0:
                grade = Decimal(1)
                break
            grade += ((Decimal(raw - lower) / raw) ** frame.SOURCE_DRAWS
                      + (Decimal(loss) / raw) ** 10000 * frame.SOURCE_DRAWS)
        return rows, str(min(Decimal(1), grade))


def band_report(language, name, book):
    length = max(frame.PAYLOAD)
    total, starts, width, full, allowed = build_index(
        book, length, gear.INCREMENTS, gear.MOD, frame.INDICATOR)
    counts = array.array("I")
    for phases, _ in gear.SUBSETS:
        for valid in offset_masks(phases, allowed, full, gear.HALF, gear.MOD):
            counts.append(bin(valid).count("1"))
    assert len(counts) == gear.SIZE and counts.itemsize == 4
    minimum, maximum = min(counts), max(counts)
    minimum_index = counts.index(minimum)
    audit_rng = rng_for("source-capacity", language, name, "literal-audit")
    audited = sorted({minimum_index, *audit_rng.sample(range(len(counts)), AUDIT_KEYS)})
    audited_keys = []
    for index in audited:
        subset_index, shift_index = divmod(index, gear.MOD - 1)
        phases, _ = gear.SUBSETS[subset_index]
        delta = shift_index + 1
        mask = next(itertools.islice(
            offset_masks(phases, allowed, full, gear.HALF, gear.MOD), shift_index, None))
        direct = literal_starts(book, length, gear.INCREMENTS, gear.MOD, frame.INDICATOR,
                                phases, delta)
        assert direct == found_starts(starts, width, mask) and len(direct) == counts[index]
        audited_keys.append({"phases": phases, "offset": delta, "valid": len(direct)})
    sorted_counts = sorted(counts)
    multiplicities = Counter(counts)
    if sys.byteorder != "little":
        counts.byteswap()
    first, first_upper = source_bounds(book, minimum, 0)
    second, second_upper = source_bounds(book, minimum, 1) if name == "development" else (None, None)
    argmin_phases = gear.SUBSETS[minimum_index // (gear.MOD - 1)][0]
    return {
        "language": language, "band": name, "length": length, "all_longest_starts": total,
        "immutable_pass": len(starts), "keys": gear.SIZE, "start_key_cells": gear.SIZE * total,
        "min": minimum, "max": maximum, "min_ties": multiplicities[minimum],
        "zero_keys": multiplicities[0], "worst_key": [minimum_index % (gear.MOD - 1) + 1, argmin_phases],
        "quantiles": {str(p): sorted_counts[math.floor(p * (len(counts) - 1))]
                      for p in (0.01, 0.1, 0.5, 0.9, 0.99)},
        "little_endian_uint32_subset_then_delta_counts_sha256": gear.digest(counts.tobytes()),
        "first_packet_by_slot": first, "first_packet_cap_upper": first_upper,
        "second_packet_by_slot": second, "second_packet_cap_upper": second_upper,
        "independent_literal_audits": audited_keys,
    }


def main():
    started = gear.utc()
    cpu_start = time.process_time()
    previous = signal.signal(signal.SIGPROF, expire)
    receipts, tiny = [], []
    status = "complete"
    try:
        signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
        tiny = tiny_checks()
        books = gear_audit.independent_books()
        bands = dict(zip(("development", "fresh-1", "fresh-2"), (gear.CALIBRATION, *gear.FRESH)))
        for language, edition in books.items():
            for name, runes in bands.items():
                begin = time.process_time()
                receipt = band_report(language, name, {rune: edition[rune] for rune in runes})
                receipts.append({**receipt, "cpu_seconds": time.process_time() - begin})
                print(language, name, receipt["min"], receipt["max"],
                      receipt["first_packet_cap_upper"], flush=True)
    except Capped:
        status = "capped"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    gear.write(OUT / "source_capacity.json", {
        "started": started, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "cpu_cap": CPU_SECONDS, "status": status, "tiny": tiny, "bands": receipts,
    })


if __name__ == "__main__":
    main()
