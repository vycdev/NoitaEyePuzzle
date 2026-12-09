"""Independent CSV geometry, direct score, and full seeded null replay."""

import argparse
import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W442"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
BASE = (25, 5, 1)
ROLE_TABLE = tuple(tuple((v // place) % 5 for v in range(125)) for place in BASE)


@dataclass
class Panel:
    name: str
    tape: list
    mask: set
    contacts: list
    buckets: list
    orientation: list


def crosswalk():
    rows = json.loads(ATLAS.read_bytes())["rows"]
    return {name: {n for passage in rows
                   for named, (left, right) in zip(passage["bodies"], passage["coordinates"])
                   if named == name for n in range(left + 1, right + 1)} | set(range(25))
            for name in PANELS}


def parse_csv():
    """Invert the CSV by solving the row/column residue to digit-slot map."""
    all_rows = defaultdict(list)
    with CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            name = record["message"][0].upper() + record["message"][-1]
            number = int(record["value"])
            assert int(record["digits_base5"], 5) == number
            assert len(record["digits_base5"]) == 3
            assert int(record["index"]) == len(all_rows[name])
            all_rows[name].append((int(record["row_pair"]), record["type"], number))
    return all_rows


def loc(row, col):
    """Physical row and column to local face index and digit order."""
    tile, offset = divmod(col, 3)
    if row % 2:
        return (2 * tile, 2) if offset == 0 else (2 * tile + 1, 2 - offset)
    return (2 * tile, offset) if offset < 2 else (2 * tile + 1, 2)


def coordinates(records):
    """Recover the vertices by assigning every occupied grid point to a face."""
    by_row = defaultdict(list)
    for i, (row, _, _) in enumerate(records):
        by_row[row].append(i)
    assignment = {}
    seen = set()
    for pair, cells in by_row.items():
        local = [dict() for i in cells]
        for parity, col in product(range(2), range(39)):
            row = 2 * pair + parity
            face, digit = loc(row, col)
            if face < len(cells):
                assert digit not in local[face]
                local[face][digit] = (row, col)
                assert (row, col) not in seen
                seen.add((row, col))
        for face, (raw, vertices) in enumerate(zip(cells, local)):
            assert set(vertices) == {0, 1, 2}
            assert records[raw][1] == ("down" if face % 2 else "up")
            assignment[raw] = tuple(vertices[d] for d in range(3))
    return by_row, assignment


def centroid(points):
    return tuple(Fraction(sum(axis), len(axis)) for axis in zip(*points))


def nearest(ordered_a, center_b):
    distances = [(x - center_b[0]) ** 2 + (y - center_b[1]) ** 2 for x, y in ordered_a]
    return [distances.index(v) if distances.count(v) == 1 else None
            for v in sorted(distances)]


def independent_panels(eye):
    records = parse_csv()
    masks = crosswalk()
    json_eyes = json.loads(MESSAGES.read_bytes())["messages"]
    panels, replays = [], []
    for p, reference in zip(PANELS, eye["panels"]):
        rows = records[p]
        tape = [number for (_, _, number) in rows]
        by_row, verts = coordinates(rows)
        full = {point: ROLE_TABLE[d][tape[i]] for i, points in verts.items()
                for d, point in enumerate(points)}
        message = json_eyes[("east" if p[0] == "E" else "west") + p[1]]
        actual = {(pupil["row"], pupil["col"]): pupil["orientation"] for pupil in message["glyphs"]}
        assert full == actual
        assert tape == message["values"]
        # Use full-column x units and y steps, with exact fractional centroids.
        scaled = {j: tuple((Fraction(2 * col + row % 2, 2), row) for row, col in verts[j])
                  for j in verts}
        centers = {j: centroid(pts) for j, pts in scaled.items()}
        masks_here = masks[p]
        assert sorted(masks_here) == reference["protected_cells"]
        eligible, buckets, history = [], [], Counter()
        for row, row_cells in sorted(by_row.items()):
            ordered = sorted(row_cells, key=lambda j: centers[j][0])
            free = {kind: [i for i in row_cells if rows[i][1] == kind and i not in masks_here]
                    for kind in ("up", "down")}
            buckets.extend(ix for ix in free.values() if ix)
            for a, b in zip(ordered, ordered[1:]):
                history["all_native"] += 1
                ranks_a = nearest(scaled[a], centers[b])
                ranks_b = nearest(scaled[b], centers[a])
                roles = [[x, y] if isinstance(x, int) and isinstance(y, int) else None
                         for x, y in zip(ranks_a, ranks_b)]
                if roles[0] is None:
                    history["nearest_tied"] += 1
                    continue
                if a in masks_here or b in masks_here:
                    history["protected_endpoint"] += 1
                    continue
                if any(r is None for r in roles):
                    history["later_tied"] += 1
                assert a + 1 == b and tape[a] != tape[b]
                history["included"] += 1
                assert rows[a][1] != rows[b][1]
                distinct = [(tape[j], tape[k]) for j, k in product(free[rows[a][1]], free[rows[b][1]])
                            if tape[j] != tape[k]]
                probs = []
                for pair in roles:
                    if pair is None:
                        probs.append(None)
                    else:
                        d, e = pair
                        matches = sum((x // BASE[d]) % 5 == (y // BASE[e]) % 5 for x, y in distinct)
                        probs.append(Fraction(matches, len(distinct)))
                eligible.append([a, b, rows[a][1], roles, [tape[a], tape[b]],
                                 [str(x) if x is not None else None for x in probs]])
        assert reference["geometry"] == dict(history)
        assert reference["contacts"] == eligible
        assert reference["free_buckets"] == buckets
        assert reference["raw_cells"] == len(tape)
        panels.append(Panel(p, tape, masks_here, eligible, buckets, [kind for _, kind, _ in rows]))
        replays.append({"panel": p, "pupils": len(full), "trigrams": len(tape),
                        "contacts": len(eligible), "raw_counts": tally(panels[-1], tape)})
        assert reference["counts"] == replays[-1]["raw_counts"]
    return panels, replays


def tally(panel, tape):
    totals = [0, 0, 0]
    for i, j, _, roles, _, _ in panel.contacts:
        a, b = tape[i], tape[j]
        for r, pair in enumerate(roles):
            if pair is not None:
                d, e = pair
                totals[r] += ROLE_TABLE[d][a] == ROLE_TABLE[e][b]
    return totals


def score(panels, tapes):
    before, after = [0, 0, 0], [0, 0, 0]
    for n, (p, tape) in enumerate(zip(panels, tapes)):
        dst = before if n < 6 else after
        for r, nmatch in enumerate(tally(p, tape)):
            dst[r] += nmatch
    return [before, after]


def rules(panels):
    expectations, exposures = [], []
    for group in (panels[:6], panels[6:]):
        p_list = [entry[-1] for panel in group for entry in panel.contacts]
        expectations.append([sum(Fraction(x) for x in entries if x is not None) for entries in zip(*p_list)])
        exposures.append([sum(x is not None for x in entries) for entries in zip(*p_list)])
    return expectations, exposures


def selection(observed, exp, sizes):
    early, late = [[(n - e) / k for n, e, k in zip(group, base, size)]
                   for group, base, size in zip(observed, exp, sizes)]
    highest = sorted(range(3), key=lambda r: (-early[r], r))[0]
    return highest, early[highest], late[highest]


class Sampler:
    """Replay random draws by permuting occurrence indices instead of labels."""

    def __init__(self, panels, seed):
        self.rng = random.Random(seed)
        self.attempts = [[0, 0] for _ in panels]
        self.variables = []
        self.signatures = []
        for p in panels:
            self.variables.append([tuple(ix) for ix in p.buckets if len(ix) > 1])
            self.signatures.append([Counter(p.tape[i] for i in ix) for ix in p.buckets])

    def get(self, n, panel, audit=False):
        while True:
            self.attempts[n][0] += 1
            by_site = panel.tape[:]
            for ix in self.variables[n]:
                donors = list(ix)
                self.rng.shuffle(donors)
                for target, donor in zip(ix, donors):
                    by_site[target] = panel.tape[donor]
            if any(by_site[i] == by_site[i - 1] for i in range(1, len(by_site))):
                continue
            self.attempts[n][1] += 1
            if audit:
                self.verify(n, panel, by_site)
            return by_site

    def verify(self, n, panel, tape):
        assert all(tape[i] == panel.tape[i] for i in panel.mask)
        assert all(a != b for a, b in zip(tape, tape[1:]))
        assert [Counter(tape[i] for i in ix) for ix in panel.buckets] == self.signatures[n]


def replay_trial(panels, packet, receipt, exp, sizes, draws):
    obs = score(panels, packet)
    r, a, b = selection(obs, exp, sizes)
    assert receipt["counts"] == obs and receipt["selected_rank"] == r + 1
    sampler = Sampler(panels, receipt["seed"])
    rank_hist, transfer_hist, digest = Counter(), Counter(), hashlib.sha256()
    hits = guard_hits = 0
    sums = [[0] * 3, [0] * 3]
    for j in range(draws):
        tapes = [sampler.get(n, p, audit=(j % 97 == 0)) for n, p in enumerate(panels)]
        counts = score(panels, tapes)
        for group, row in enumerate(counts):
            for rank, c in enumerate(row):
                sums[group][rank] += c
        digest.update(b"".join(c.to_bytes(2, "little") for c in counts[0] + counts[1]))
        r, aa, bb = selection(counts, exp, sizes)
        rank_hist[str(r + 1)] += 1
        transfer_hist[r + 1, counts[1][r]] += 1
        hits += bb >= b
        guard_hits += aa > 0 and bb >= b
    assert receipt["hits"] == hits
    assert receipt["joint_hits_diagnostic"] == guard_hits
    assert receipt["inclusive_tail"] == float(Fraction(hits + 1, draws + 1))
    assert receipt["call"] == (a > 0 and b > 0 and Fraction(hits + 1, draws + 1) <= Fraction(1, 20))
    assert receipt["selected_rank_histogram"] == rank_hist
    assert receipt["selected_transfer_histogram"] == [[rank, count, n]
                                                       for (rank, count), n in sorted(transfer_hist.items())]
    assert receipt["null_sum_counts"] == sums
    assert receipt["proposed_accepted_by_panel"] == sampler.attempts
    assert receipt["draw_count_sha256"] == digest.hexdigest()


def rebuild_twins(panels, receipt):
    gen = Sampler(panels, receipt["generation_seed"])
    targets, controls = [], []
    for n, p in enumerate(panels):
        arr = [gen.get(n, p, audit=True) for _ in range(17)]
        counts = [tally(p, tape)[0] for tape in arr[:16]]
        assert receipt["candidate_facing_counts"][n] == counts
        peak = sorted(range(len(counts)), key=lambda j: (-counts[j], j))[0]
        assert receipt["candidate_peak_and_panel_proposals"][n] == [peak, gen.attempts[n][0]]
        targets.append(arr[peak])
        controls.append(arr[-1])
    return targets, controls


def write(name, report, started):
    report["seconds"] = time.perf_counter() - started
    (RESULTS / f"{name}.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{name}: {report['seconds']:.3f}s", flush=True)


def main(args):
    started = time.perf_counter()
    eye = json.loads((RESULTS / "eye.json").read_bytes())
    ctr = json.loads((RESULTS / "controls.json").read_bytes())
    panels, witnesses = independent_panels(eye)
    exp, sizes = rules(panels)
    assert exp == [[Fraction(x) for x in row] for row in eye["expected_counts"]]
    assert sizes == eye["exposures"]
    draws = eye["draws_per_packet"]
    replay_trial(panels, [p.tape for p in panels], eye["result"], exp, sizes, draws)
    if args.mode == "all":
        for i, case in enumerate(ctr["cases"]):
            pos, neg = rebuild_twins(panels, case)
            replay_trial(panels, pos, case["positive"], exp, sizes, draws)
            replay_trial(panels, neg, case["null"], exp, sizes, draws)
            if (i + 1) % 4 == 0:
                print(f"replayed twins {i + 1}/{len(ctr['cases'])}", flush=True)
        qualification = sum(c["positive"]["call"] and c["positive"]["selected_rank"] == 1 for c in ctr["cases"])
        false = sum(c["null"]["call"] for c in ctr["cases"])
        assert (qualification, false) == (ctr["qualified_positives"], ctr["false_calls"])
    trials = 1 if args.mode == "eye" else 1 + 2 * len(ctr["cases"])
    write("replay" if args.mode == "all" else "replay_eye",
          {"utc": args.utc, "panel_witnesses": witnesses, "replayed_null_packets": trials * draws,
           "replayed_synthetic_twins": (trials - 1) // 2, "matching_count_digests": trials,
           "full_invariant_audit_stride": 97}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("eye", "all"))
    parser.add_argument("--utc", required=True)
    main(parser.parse_args())
