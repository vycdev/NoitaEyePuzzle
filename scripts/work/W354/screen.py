"""Screen the W354 fixed chart without recovering source ranks or keys."""

import csv
import gzip
import hashlib
import io
import json
import random
import resource
import signal
import subprocess
import sys
import time
from collections import Counter
from itertools import chain, product
from pathlib import Path

from envelopes import decide, envelopes, exact_minimum, width
from replay import buckets, occupied, verify_producer, verify_reverse

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from work.W180.replay import all_starts, physical_bodies

RESULTS = ROOT / "results/work/W354"
BULK = ROOT / "generated/work_W354"
PERIODS = range(2, 11)
CAPS = (27, 30)
LENGTHS = (97, 101, 116, 100, 135, 122, 117, 118, 112)
ARMS = ("common", "independent")
PALETTE = 83
MASTER_SEED = 20261205354
CPU_BUDGET = 1500


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def fingerprint(payload):
    return {"bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}


def no_doubles(tape):
    return all(left != right for left, right in zip(tape, tape[1:]))


def inputs():
    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    csv_data, json_data = csv_path.read_bytes(), json_path.read_bytes()
    stored = {name: [] for name in NAMES}
    for row in csv.DictReader(io.StringIO(csv_data.decode("utf-8"))):
        body = stored[row["message"]]
        assert int(row["index"]) == len(body)
        assert int(row["digits_base5"], 5) == int(row["value"])
        body.append(int(row["value"]))
    csv_raw = list(stored.values())
    physical_raw = physical_bodies(json_data, NAMES)
    assert csv_raw == physical_raw

    def frame(raw):
        canonical = [panel[1:] for panel in raw]
        assert all(panel[0] == 66 and no_doubles(panel) for panel in canonical)
        chart = sorted(set(chain.from_iterable(canonical)))
        assert chart == list(range(PALETTE))
        index = {glyph: rank for rank, glyph in enumerate(chart)}
        tapes = [tuple(index[glyph] for glyph in panel[1:]) for panel in canonical]
        assert tuple(map(len, tapes)) == LENGTHS
        return chart, tapes

    chart, csv_tapes = frame(csv_raw)
    physical_chart, physical_tapes = frame(physical_raw)
    assert chart == physical_chart and csv_tapes == physical_tapes
    hashes = {
        str(path.relative_to(ROOT)): fingerprint(data)
        for path, data in ((csv_path, csv_data), (json_path, json_data))
    }
    return csv_tapes, physical_tapes, chart, hashes, sum(map(len, csv_raw))


def scan(tapes, replay_tapes, proofs=None):
    table = []
    for period in PERIODS:
        primary = envelopes(tapes, period)
        raw_buckets = buckets(replay_tapes, period)
        row = {
            "period": period,
            "panel_local_widths": [max(map(width, panel)) for panel in primary],
        }
        for common, name in zip((True, False), ARMS):
            minimum = exact_minimum(primary, PALETTE, common)
            row[name] = {"minimum": minimum, "checks": {}}
            for cap in sorted(set((*CAPS, minimum - 1, minimum))):
                decision = decide(primary, cap, common)
                keep = "starts" in decision
                assert keep == (cap >= minimum)
                covered = verify_producer(replay_tapes, period, cap, common, decision)
                nodes = verify_reverse(replay_tapes, raw_buckets, cap, common, keep)
                row[name]["checks"][cap] = {
                    "keep": keep, "contradicted_tuples": covered,
                    "endpoint_prefixes": len(decision.get("proof", ())),
                    "reverse_nodes": nodes,
                }
                if proofs is not None:
                    proofs.append({"period": period, "arm": name, "cap": cap, **decision})
                if cap == minimum:
                    row[name]["best_starts"] = decision["starts"]
                    row[name]["best_phases"] = decision["phases"]
        assert row["independent"]["minimum"] <= row["common"]["minimum"]
        table.append(row)
    return table


def literal_fits(phases, cap, palette):
    return all(not values or any(all(start <= rank < start + cap for rank in values)
                                 for start in range(palette - cap + 1))
               for values in phases)


def literal_minima(tapes, period, palette):
    common = independent = palette
    for suffix in product(range(period), repeat=len(tapes) - 1):
        cells = occupied(tapes, period, (0, *suffix))
        phases = [{cell[0] for cell in phase} for phase in cells]
        fitted = next(cap for cap in range(1, palette + 1)
                      if literal_fits(phases, cap, palette))
        if not any(suffix):
            common = fitted
        independent = min(independent, fitted)
    return common, independent


def tiny_controls():
    packet_count = decision_count = 0
    for palette, max_length in ((3, 3), (4, 2)):
        words = list(chain.from_iterable(product(range(palette), repeat=length)
                                         for length in range(1, max_length + 1)))
        for tapes in product(words, repeat=3):
            packet_count += 1
            for period in (2, 3):
                primary = envelopes(tapes, period)
                expected = literal_minima(tapes, period, palette)
                for common, answer in zip((True, False), expected):
                    assert exact_minimum(primary, palette, common) == answer
                    for cap in (answer - 1, answer):
                        decision = decide(primary, cap, common)
                        assert ("starts" in decision) == (cap == answer)
                        verify_producer(tapes, period, cap, common, decision)
                        decision_count += 1

    rng = random.Random(MASTER_SEED)
    replay_checks = 0
    for _ in range(96):
        palette = rng.randrange(3, 8)
        tapes = [tuple(rng.randrange(palette) for _ in range(rng.randrange(1, 7)))
                 for _ in range(rng.randrange(2, 5))]
        for period in (2, 3):
            expected = literal_minima(tapes, period, palette)
            primary = envelopes(tapes, period)
            raw_buckets = buckets(tapes, period)
            for common, answer in zip((True, False), expected):
                assert exact_minimum(primary, palette, common) == answer
                for cap in range(palette + 1):
                    decision = decide(primary, cap, common)
                    assert ("starts" in decision) == (cap >= answer)
                    verify_producer(tapes, period, cap, common, decision)
                    verify_reverse(tapes, raw_buckets, cap, common, cap >= answer)
                    replay_checks += 1
    return {"exhaustive_packets": packet_count, "endpoint_checks": decision_count,
            "extra_packets": 96, "reverse_checks": replay_checks}


def planted_tapes(phase_windows, origins, rng):
    assert len(LENGTHS) == len(origins)
    tapes = []
    for length, start in zip(LENGTHS, origins):
        previous = 66
        tape = []
        for t in range(length):
            phase = (t + start) % len(phase_windows)
            rank = rng.choice([rank for rank in phase_windows[phase] if rank != previous])
            tape.append(rank)
            previous = rank
        tapes.append(tuple(tape))
    return tapes


def plant(period, cap, staggered, seed, wrap_starts=None):
    starts = wrap_starts or [i * (PALETTE - cap) // (period - 1) for i in range(period)]
    windows = [tuple((start + value) % PALETTE for value in range(cap)) for start in starts]
    origins = tuple(panel % period if staggered else 0 for panel in range(len(LENGTHS)))
    rng = random.Random(seed)
    for attempt in range(1, 257):
        tapes = planted_tapes(windows, origins, rng)
        if len(set(chain.from_iterable(tapes))) != PALETTE:
            continue
        if wrap_starts:
            if not {0, 82}.issubset(tapes[0][::period]):
                continue
        else:
            e1 = occupied(tapes[:1], period, (0,))
            if not any(width((min(cells), max(cells))) == cap for cells in e1):
                continue
            if staggered and literal_fits(occupied_ranks(tapes, period, (0,) * len(tapes)),
                                          cap, PALETTE):
                continue
        break
    else:
        raise RuntimeError("planted packet sampler capped")

    assert all(no_doubles((66, *tape)) for tape in tapes)
    supplied = occupied_ranks(tapes, period, origins)
    assert len(supplied) == len(windows)
    for values, window in zip(supplied, windows):
        assert values <= set(window)
        if wrap_starts:
            assert all_starts(values, cap, PALETTE)
    if not wrap_starts:
        assert literal_fits(supplied, cap, PALETTE)
    row = next(item for item in scan(tapes, tapes) if item["period"] == period)
    expected = PALETTE if wrap_starts else cap
    assert row["independent"]["minimum"] == expected
    if staggered:
        assert row["common"]["minimum"] > cap
    else:
        assert row["common"]["minimum"] == expected
    return {
        "kind": "wrapped" if wrap_starts else "unwrapped",
        "period": period, "width": cap, "seed": seed, "attempts": attempt,
        "planted_origins": origins, "planted_window_starts": starts,
        "common": row["common"]["minimum"], "independent": row["independent"]["minimum"],
    }


def occupied_ranks(tapes, period, origins):
    return [{cell[0] for cell in cells} for cells in occupied(tapes, period, origins)]


def matched_packet(arm, tapes, seed):
    rng = random.Random(seed)
    if arm == "rank":
        mutable = [rank for rank in range(PALETTE) if rank != 66]
        shuffled = mutable.copy()
        rng.shuffle(shuffled)
        rank_map = {66: 66, **dict(zip(mutable, shuffled))}
        return [tuple(rank_map[rank] for rank in tape) for tape in tapes], 1
    for attempt in range(1, 101):
        shuffled, _ = constrained_shuffle(tapes, rng.getrandbits(64))
        if all(tape[0] != 66 for tape in shuffled):
            assert list(map(Counter, shuffled)) == list(map(Counter, tapes))
            return shuffled, attempt
    raise RuntimeError("matched packet sampler capped")


def forecast(tapes, eye):
    rows = []
    common = (0,) * len(tapes)
    for row in eye:
        widths = [cap for cap in CAPS if row["independent"]["minimum"] <= cap]
        if not widths:
            continue
        period = row["period"]
        train = occupied_ranks(tapes[:6], period, common[:6])
        held = occupied_ranks(tapes[6:], period, common[6:])
        rows.append({
            "period": period, "surviving_widths": widths,
            "phases": [{
                "training_bounds": [min(fit), max(fit)],
                "inside": all(min(fit) <= rank <= max(fit) for rank in later),
                "minimum_recurs": min(fit) in later,
                "maximum_recurs": max(fit) in later,
            } for fit, later in zip(train, held)],
        })
    return rows


def write_receipt(filename, data):
    payload = (json.dumps(data, separators=(",", ":")) + "\n").encode()
    if len(payload) < 1024**2:
        path = RESULTS / filename
        with path.open("xb") as file:
            file.write(payload)
        return {"path": str(path.relative_to(ROOT)), **fingerprint(payload)}
    path = BULK / (filename + ".gz")
    packed = gzip.compress(payload, mtime=0)
    with path.open("xb") as file:
        file.write(packed)
    return {"path": str(path.relative_to(ROOT)), **fingerprint(packed),
            "uncompressed": fingerprint(payload)}


def set_cpu_limit(seconds):
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (seconds, hard))

    def on_budget(_signum, _frame):
        raise TimeoutError("aggregate CPU budget reached; unfinished claims are UNKNOWN")

    signal.signal(signal.SIGXCPU, on_budget)


def main():
    started_utc = utc()
    started_cpu = time.process_time()
    started_wall = time.monotonic()
    set_cpu_limit(CPU_BUDGET)
    rng = random.Random(MASTER_SEED)
    tiny = tiny_controls()
    plants = [plant(period, cap, staggered, rng.getrandbits(64))
              for cap, periods in ((27, (4, 7, 10)), (30, (3, 6, 9)))
              for period, staggered in zip(periods, (False, True, False))]
    for period, cap, starts in ((4, 27, (76, 19, 43, 59)), (3, 30, (75, 20, 47))):
        plants.append(plant(period, cap, False, rng.getrandbits(64), starts))
    print(f"{utc()} qualified {tiny['exhaustive_packets']} exhaustive packets and {len(plants)} full-size plants",
          flush=True)

    tapes, physical, chart, hashes, raw_cells = inputs()
    nulls = []
    for arm in ("rank", "histogram"):
        for _ in range(19):
            seed = rng.getrandbits(64)
            sample, attempts = matched_packet(arm, tapes, seed)
            assert all(no_doubles((66, *tape)) for tape in sample)
            table = scan(sample, sample)
            nulls.append({
                "arm": arm, "seed": seed, "attempts": attempts,
                "minima": {name: [row[name]["minimum"] for row in table] for name in ARMS},
            })
    print(f"{utc()} verified {len(nulls)} full-menu null packets", flush=True)

    proofs = []
    eye = scan(tapes, physical, proofs)
    certificate = write_receipt("endpoint_certificates.json", proofs)
    receipt = {
        "started_utc": started_utc, "finished_utc": utc(),
        "cpu_seconds": time.process_time() - started_cpu,
        "wall_seconds": time.monotonic() - started_wall, "cpu_budget_seconds": CPU_BUDGET,
        "master_seed": MASTER_SEED, "inputs": hashes, "stored_cells_verified": raw_cells,
        "tape_lengths": LENGTHS, "ascending_chart": chart, "tiny": tiny, "plants": plants,
        "nulls": nulls, "eye": eye, "forecast": forecast(physical, eye),
        "certificate": certificate,
    }
    print(write_receipt("main.json", receipt), flush=True)
    print("period common independent", flush=True)
    for row in eye:
        print(row["period"], row["common"]["minimum"], row["independent"]["minimum"])
    print(f"{receipt['cpu_seconds']:.3f} CPU s / {receipt['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
