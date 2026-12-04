"""Follow-up E. Exact support and source-cap bounds for all slots in a weak band."""

import argparse
import array
import itertools
import signal
import sys
import time
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_CEILING, localcontext

from clock import OUT, frame, gear, gear_audit, rng_for
from source_capacity import Capped, build_index, expire, found_starts, literal_starts, offset_masks

CPU_SECONDS = 900
TRIGGER = Decimal("0.01")
BYTE_COUNTS = bytes(sum(byte >> bit & 1 for bit in range(8)) for byte in range(256))
BANDS = dict(zip(("development", "fresh-1", "fresh-2"), (gear.CALIBRATION, *gear.FRESH)))


def peak_occupancy(starts_by_rune, width):
    """Count the largest number of starts in any same-rune half-open span."""
    maximum = 0
    for starts in starts_by_rune.values():
        first = 0
        for last, coordinate in enumerate(starts):
            while coordinate - starts[first] >= width:
                first += 1
            maximum = max(maximum, last - first + 1)
    return maximum


def occupancy_oracle():
    rng = rng_for("source-risk", "occupancy")
    for _ in range(512):
        support = {r: sorted(rng.sample(range(21), rng.randrange(22))) for r in range(3)}
        width = rng.randrange(1, 23)
        expected = max(sum(start <= i < start + width for i in ranks)
                       for ranks in support.values() for start in range(21))
        assert peak_occupancy(support, width) == expected
    return 512


def overlap_loss(support, length, prior_lengths):
    widths = Counter(length + other - 1 for other in prior_lengths)
    raw = sum(span * count for span, count in widths.items())
    immutable = sum(peak_occupancy(support, span) * count for span, count in widths.items())
    return immutable, raw


def slot_bounds(histogram, raw, immutable_overlap, raw_overlap):
    nkeys = sum(histogram.values())
    minimum = max(0, min(histogram) - immutable_overlap)
    with localcontext() as ctx:
        ctx.prec = 40
        ctx.rounding = ROUND_CEILING
        inner_cap = ((Decimal(min(raw, raw_overlap)) / raw) ** 10000
                     * frame.SOURCE_DRAWS)
        worst = Decimal(0)
        mean = Decimal(0)
        for count, multiplicity in histogram.items():
            lower = max(0, count - immutable_overlap)
            outer = (Decimal(raw - lower) / raw) ** frame.SOURCE_DRAWS
            upper = min(Decimal(1), outer + inner_cap)
            mean += multiplicity * upper
            worst = max(worst, upper)
        return {
            "legal_starts_remaining_min_lower": minimum,
            "immutable_overlap_upper": immutable_overlap, "raw_overlap_upper": raw_overlap,
            "raw_inner_cap_upper": str(min(Decimal(1), inner_cap)), "worst_key": str(worst),
            "uniform_key_mean": str(min(Decimal(1), mean / nkeys)),
        }


def keys_to_audit(language, band, length, minimum_index):
    audit_rng = rng_for("source-risk", language, band, length, "audit")
    return sorted({minimum_index, *audit_rng.sample(range(gear.SIZE), 4)})


def measure_slot(book, language, band, slot):
    length = frame.PAYLOAD[slot]
    raw, starts, width, full, allowed = build_index(
        book, length, gear.INCREMENTS, gear.MOD, frame.INDICATOR)
    counts = array.array("I", (
        sum(mask.to_bytes(width, "little").translate(BYTE_COUNTS))
        for phases, _ in gear.SUBSETS
        for mask in offset_masks(phases, allowed, full, gear.HALF, gear.MOD)
    ))
    assert len(counts) == gear.SIZE and counts.itemsize == 4
    histogram = Counter(counts)
    minimum, maximum = min(histogram), max(histogram)
    audited = []
    for index in keys_to_audit(language, band, length, counts.index(minimum)):
        p, d_index = divmod(index, gear.MOD - 1)
        phases = gear.SUBSETS[p][0]
        delta = d_index + 1
        fast = next(itertools.islice(
            offset_masks(phases, allowed, full, gear.HALF, gear.MOD), d_index, None))
        direct = literal_starts(book, length, gear.INCREMENTS, gear.MOD, frame.INDICATOR,
                                phases, delta)
        assert direct == found_starts(starts, width, fast) and len(direct) == counts[index]
        audited.append({"key": [delta, phases], "eligible": len(direct)})
    if sys.byteorder != "little":
        counts.byteswap()
    by_rune = defaultdict(list)
    for rune, start in starts:
        by_rune[rune].append(start)
    bounds = {}
    starts_used = list(frame.PAYLOAD[:slot])
    for packet, prior in (("first", starts_used), ("second", [*frame.PAYLOAD, *starts_used])):
        if packet == "second" and band != "development":
            continue
        overlap, all_overlap = overlap_loss(by_rune, length, prior)
        bounds[packet] = slot_bounds(histogram, raw, overlap, all_overlap)
    return {
        "slot": gear.BODIES[slot], "length": length, "candidate_starts": raw,
        "immutable_pass": len(starts), "tested_keys": len(counts), "min": minimum, "max": maximum,
        "keys_at_min": histogram[minimum], "zero_keys": histogram[0],
        "count_digest": gear.digest(counts.tobytes()), "independent_literal_audits": audited,
        "bounds": bounds,
    }


def packet_bounds(rows, band):
    if len(rows) != len(frame.PAYLOAD):
        return None
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 40, ROUND_CEILING
        return {
            stage: {
                metric: str(min(Decimal(1), sum(Decimal(row["bounds"][stage][metric])
                                               for row in rows)))
                for metric in ("worst_key", "uniform_key_mean")
            }
            for stage in (("first", "second") if band == "development" else ("first",))
        }


def original_band(language, band):
    source = OUT / "source_capacity.json"
    if not source.exists() and (language, band) == ("EN", "development"):
        # Follow-up E was recorded after the completed B band appeared in the live transcript.
        return None
    band_rows = gear.read(source)["bands"]
    row = next(r for r in band_rows if (r["language"], r["band"]) == (language, band))
    values = (row["first_packet_cap_upper"], row["second_packet_cap_upper"])
    if all(value is None or Decimal(value) < TRIGGER for value in values):
        raise SystemExit("B already certified a bound below the fixed refinement trigger")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(gear.PALETTES))
    parser.add_argument("band", choices=tuple(BANDS))
    args = parser.parse_args()
    band, language = args.band, args.language
    baseline = original_band(language, band)
    started = gear.utc()
    cpu_start = time.process_time()
    previous = signal.signal(signal.SIGPROF, expire)
    receipts = []
    toy_count = 0
    status = "complete"
    try:
        signal.setitimer(signal.ITIMER_PROF, CPU_SECONDS)
        toy_count = occupancy_oracle()
        edition = gear_audit.independent_books()[language]
        book = {rune: edition[rune] for rune in BANDS[band]}
        # Longest first gives a cross-checkable result even on a later cap.
        for slot in sorted(range(len(frame.PAYLOAD)), key=lambda i: -frame.PAYLOAD[i]):
            since = time.process_time()
            row = measure_slot(book, language, band, slot)
            if baseline is not None and row["length"] == baseline["length"]:
                assert row["count_digest"] == baseline[
                    "little_endian_uint32_subset_then_delta_counts_sha256"]
            receipts.append({**row, "cpu_seconds": time.process_time() - since})
            print(language, band, row["slot"], row["length"], row["min"],
                  row["bounds"]["first"]["uniform_key_mean"], flush=True)
    except Capped:
        status = "cpu-cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)
    gear.write(OUT / f"source_risk_{language}_{band}.json", {
        "language": language, "band": band, "started": started, "finished": gear.utc(),
        "cpu_seconds": time.process_time() - cpu_start, "cpu_cap": CPU_SECONDS,
        "status": status, "occupancy_checks": toy_count,
        "slot_results": receipts, "packet_bounds": packet_bounds(receipts, band),
    })


if __name__ == "__main__":
    main()
