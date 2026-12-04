"""Exhaust the W285 coordinate-deletion menu by parity union-find."""

import csv
import hashlib
import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W285"
sys.path.insert(0, str(ROOT / "scripts/work/W259"))

import disjoint
import screen
import signed


PANEL_PAIRS = (("E4", "W4"), ("E4", "E5"), ("W4", "E5"))
SIGN_MENU = tuple((0, w, e) for w, e in itertools.product((0, 1), repeat=2))
TRIMS = (0, 4)


@dataclass(frozen=True)
class Comparison:
    coordinates: tuple
    labels: tuple
    origins: tuple


def register(rows, cells):
    """Keep row incidences as provenance; only exact coordinates are deduplicated."""
    occurrences = defaultdict(set)
    for row_id, row in rows.items():
        for offset, pair in enumerate(row):
            ordered = tuple(sorted(pair, key=screen.coordinate_key))
            occurrences[ordered].add((row_id, offset))
    buckets = []
    for left, right in PANEL_PAIRS:
        selected = sorted(pair for pair in occurrences if (pair[0][0], pair[1][0]) == (left, right))
        buckets.append(tuple(Comparison(pair, tuple(cells[x] for x in pair), tuple(sorted(occurrences[pair])))
                             for pair in selected))
    assert sum(map(len, buckets)) == len(occurrences)
    return tuple(buckets)


def csv_cells():
    names = {("east" if name[0] == "E" else "west") + name[1:]: name for name in screen.BODIES}
    pieces = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for line in csv.DictReader(handle):
            body = names[line["message"]]
            assert int(line["index"]) == len(pieces[body])
            value = int(line["value"])
            assert value == int(line["digits_base5"], 5)
            pieces[body].append(value)
    assert list(pieces) == list(screen.BODIES)
    assert all(values[1] == 66 for values in pieces.values())
    cells = {(body, pos): value for body, values in pieces.items() for pos, value in enumerate(values[1:])}
    assert len(cells) == 1027 and set(cells.values()) == set(range(83))
    return cells


def eye_buckets(trim, cells, legs):
    _, held = disjoint.arms(legs)
    # Preserve offsets in the original atlas row in the receipt.
    row_incidences = held[TRIMS.index(trim)]
    buckets = register(row_incidences, cells)
    return tuple(tuple(Comparison(edge.coordinates, edge.labels,
                                  tuple((row, offset + trim) for row, offset in edge.origins))
                       for edge in bucket) for bucket in buckets)


def signed_arrows(buckets, signs):
    _, w, e = signs
    return tuple(tuple((*edge.labels, parity) for edge in bucket)
                 for bucket, parity in zip(buckets, (w, e, w ^ e)))


def capacity_bits(arrows, n):
    weights = signed.union_groups(arrows, n)
    if weights is None:
        return 0
    bits = 1
    for a, b in weights:
        bits = bits << a | bits << b
    return bits


def policy_arrows(arrows, local_indices):
    for bucket, erased in zip(arrows, local_indices):
        if erased < 0:
            yield from bucket
        else:
            yield from itertools.islice(bucket, 0, erased)
            yield from itertools.islice(bucket, erased + 1, None)


def policy_origins(buckets, indices):
    return [buckets[bi][i].coordinates for bi, i in enumerate(indices) if i >= 0]


def census(buckets, n=83, desired=42, cap=450):
    started = time.process_time()
    width = (n + 8) // 8
    counts = [len(bucket) for bucket in buckets]
    output = []
    for signs in SIGN_MENU:
        arrow_groups = signed_arrows(buckets, signs)
        digest = hashlib.sha256()
        totals = [[0, 0, 0] for _ in range(8)]
        first_feasible = {}
        zero_bits = None
        complete = True
        choices = [range(-1, count) for count in counts]
        for index, policy in enumerate(itertools.product(*choices)):
            if index % 128 == 0 and time.process_time() - started >= cap:
                complete = False
                break
            spectrum = capacity_bits(policy_arrows(arrow_groups, policy), n)
            status = (1 + bool(spectrum & (1 << desired))) if spectrum else 0
            mask = sum((i >= 0) << b for b, i in enumerate(policy))
            totals[mask][status] += 1
            digest.update(spectrum.to_bytes(width, "little"))
            if index == 0:
                zero_bits = spectrum
            if status == 2 and mask not in first_feasible:
                first_feasible[mask] = {"indices": policy, "coordinates": policy_origins(buckets, policy)}
        output.append({"signs": signs, "complete": complete, "by_deletion_mask": totals,
                       "spectrum_sha256": digest.hexdigest(), "zero_bits": zero_bits,
                       "first_feasible": first_feasible})
    return output


def bucket_summary(buckets):
    return [{"panel_pair": pair, "unique_coordinates": len(bucket),
             "atlas_incidences": sum(len(edge.origins) for edge in bucket),
             "unique_unordered_glyph_edges": len({tuple(sorted(edge.labels)) for edge in bucket}),
             "incidence_counts": dict(sorted(Counter(len(edge.origins) for edge in bucket).items()))}
            for pair, bucket in zip(PANEL_PAIRS, buckets)]


def three_leg_control(legs, cells):
    rows = {leg: legs[leg][4:-4] for leg in (10, 11, 18)}
    buckets = register(rows, cells)
    raw = signed_arrows(buckets, (0, 0, 0))
    assert sum(map(len, raw)) == 68
    assert len({c for bucket in buckets for edge in bucket for c in edge.coordinates}) == 136
    assert not capacity_bits(policy_arrows(raw, (-1, -1, -1)), 83) & (1 << 42)
    passing = []
    for bi, bucket in enumerate(buckets):
        for i, edge in enumerate(bucket):
            policy = [-1, -1, -1]
            policy[bi] = i
            arrows = list(policy_arrows(raw, policy))
            if capacity_bits(arrows, 83) & (1 << 42):
                groups = signed.union_groups(arrows, 83)
                passing.append({"coordinates": edge.coordinates, "glyphs": edge.labels,
                                "partitions": signed.exact_unions(groups, 42)})
    assert len(passing) == 7
    assert any(p["coordinates"] == (("E4", 91), ("W4", 94)) for p in passing)
    return passing


def main():
    cells = csv_cells()
    legs = screen.load_rows()
    control = three_leg_control(legs, cells)
    print("Trimmed W259 control: 7/68 one-deletion policies fit", flush=True)
    for trim in TRIMS:
        buckets = eye_buckets(trim, cells, legs)
        started = time.process_time()
        table = census(buckets)
        elapsed = time.process_time() - started
        # A capped run never certifies closure, even if an interrupted row has zero fits.
        payload = {"trim": trim, "status_order": ["parity_conflict", "capacity_failure", "feasible"],
                   "buckets": bucket_summary(buckets), "census": table, "cpu_seconds": elapsed,
                   "three_leg_control": control,
                   "catalogue": [[vars(edge) for edge in bucket] for bucket in buckets]}
        (RESULTS / f"eye_trim{trim}.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
        print(json.dumps({key: value for key, value in payload.items() if key != "catalogue"}), flush=True)


if __name__ == "__main__":
    main()
