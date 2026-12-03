"""W162 rank transport and recorded conditional controls."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations, groupby
import json
from pathlib import Path
import random
import subprocess
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W162"
BULK = ROOT / "generated/work_W162"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
MESSAGE_FILE = ROOT / "data/derived/messages.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LONG_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTH = dict(zip(NAMES, (98, 102, 117, 101, 136, 123, 118, 119, 113)))
CUT = dict(zip(NAMES, (24, 24, 24, 5, 9, 5, 20, 20, 20)))
SYNTHETIC_ROWS = ("P01", "P03", "P06", "P07", "P08", "P09")
BOUNDARY = 60
DRAWS = 399
ATTEMPTS = 10_000


@dataclass(frozen=True)
class Row:
    id: str
    dyad: tuple
    spans: tuple
    atlas_arrows: tuple


def atlas_rows(blob):
    atlas = json.loads(blob)
    assert atlas["schema"] == "step286-atlas-v1"
    rows = []
    for record in atlas["rows"]:
        dyad = tuple(record["bodies"])
        spans = tuple(map(tuple, record["coordinates"]))
        assert [CUT[name] for name in dyad] == record["fixed_opening_cuts"]
        for name, (start, end) in zip(dyad, spans):
            assert 0 <= start < end <= LENGTH[name] and end - start == record["length"]
        rows.append(Row(record["id"], dyad, spans, tuple(map(tuple, record["forward_map"]))))
    assert [row.id for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def free_segments(names, rows, boundary=BOUNDARY):
    masked = {name: set(range(CUT[name])) for name in names}
    for row in rows:
        for name, (start, end) in zip(row.dyad, row.spans):
            if name in masked:
                masked[name].update(range(start, end))
    result = {}
    for name in names:
        segments = []
        key = lambda position: (position in masked[name], position >= boundary)
        for (fixed, region), cells in groupby(range(LENGTH[name]), key):
            if not fixed:
                segments.append((int(region), tuple(cells)))
        result[name] = segments
    return result


def no_doubles(body):
    return all(left != right for left, right in zip(body, body[1:]))


def map_network(bodies, active_rows, check_atlas=False):
    candidates = defaultdict(lambda: defaultdict(list))
    supported_images = defaultdict(set)
    row_detail = {}
    for row in active_rows:
        windows = [bodies[name][start:end] for name, (start, end) in zip(row.dyad, row.spans)]
        counts = Counter(zip(*windows))
        assert len(counts) == len(set(windows[0])) == len(set(windows[1]))
        if check_atlas:
            assert sorted(counts) == list(row.atlas_arrows)
        arrows = sorted(arrow for arrow, count in counts.items() if count >= 2)
        row_detail[row.id] = [[source, target, counts[source, target]] for source, target in arrows]
        supported_images[row.dyad].update(target for _, target in arrows)
        for first, second in combinations(arrows, 2):
            candidates[row.dyad][first, second].append(row.id)
    return candidates, supported_images, row_detail


def occurrence_index(bodies, segments):
    positions = {}
    for name, runs in segments.items():
        for region, cells in runs:
            region_index = positions.setdefault((name, region), defaultdict(list))
            for position in cells:
                region_index[bodies[name][position]].append(position)
    return positions


def projected_score(index, first, second):
    a = index.get(first, ())
    b = index.get(second, ())
    if not a or not b or len(a) + len(b) < 4:
        return None
    cell_order = sorted([(p, first) for p in a] + [(p, second) for p in b])
    changes = sum(x[1] != y[1] for x, y in zip(cell_order, cell_order[1:]))
    expected = Fraction(2 * len(a) * len(b), len(cell_order))
    return changes - expected, changes, expected, cell_order


def centered_ranks(scores):
    if len(scores) == 1:
        return [Fraction(0)]
    ranks = [None] * len(scores)
    order = sorted(range(len(scores)), key=scores.__getitem__)
    start = 0
    for _, tie in groupby(order, key=scores.__getitem__):
        indexes = list(tie)
        stop = start + len(indexes)
        rank = Fraction(start + stop - len(scores), 2 * (len(scores) - 1))
        for i in indexes:
            ranks[i] = rank
        start = stop
    return ranks


def mean(values):
    return sum(values, Fraction(0)) / len(values)


def stat(candidates, positions, replacements=None, detail=False):
    per_body_pair = defaultdict(list)
    support = defaultdict(set)
    witnesses = []
    for dyad, edges in sorted(candidates.items()):
        for region in (0, 1):
            source, target = (positions.get((name, region), {}) for name in dyad)
            remap = (replacements or {}).get((dyad, region), {})
            usable = []
            for ((a, x), (b, y)), row_ids in sorted(edges.items()):
                left = projected_score(source, a, b)
                if left is None:
                    continue
                right = projected_score(target, remap.get(x, x), remap.get(y, y))
                if right is not None:
                    usable.append((((a, x), (b, y)), row_ids, left, right))
            if not usable:
                continue
            left_ranks = centered_ranks([case[2][0] for case in usable])
            right_ranks = centered_ranks([case[3][0] for case in usable])
            per_body_pair[dyad].append(mean([a * b for a, b in zip(left_ranks, right_ranks)]))
            if detail:
                for (arrows, row_ids, left, right), a, b in zip(usable, left_ranks, right_ranks):
                    support[dyad].add(arrows)
                    witnesses.append({
                        "bodies": dyad, "region": region, "arrows": arrows, "atlas_rows": row_ids,
                        "source": print_projection(left, a), "target": print_projection(right, b),
                    })
    score = mean([mean(values) for values in per_body_pair.values()]) if per_body_pair else None
    return score, support, witnesses


def print_projection(projection, rank):
    score, changes, expected, cells = projection
    return {"positions": cells, "changes": changes, "expectation": str(expected),
            "excess": str(score), "rank": str(rank)}


def image_bins(images, positions):
    bins = {}
    for dyad, images_in_dyad in sorted(images.items()):
        for region in (0, 1):
            recipient = positions.get((dyad[1], region), {})
            bins[dyad, region] = [sorted(glyph for glyph in images_in_dyad
                                          if min(len(recipient.get(glyph, ())), 3) == count)
                                  for count in (1, 2, 3)]
    return bins


def shuffle_map(bins, rng):
    result = {}
    for key, groups in bins.items():
        replacements = {}
        for glyphs in groups:
            shuffled = list(glyphs)
            rng.shuffle(shuffled)
            replacements.update(zip(glyphs, shuffled))
        result[key] = replacements
    return result


def shuffle_body(body, runs, rng):
    originals = [(cells, [body[p] for p in cells]) for _, cells in runs if len(cells) >= 2]
    for attempt in range(1, ATTEMPTS + 1):
        shuffled = list(body)
        for cells, values in originals:
            draw = list(values)
            rng.shuffle(draw)
            for position, glyph in zip(cells, draw):
                shuffled[position] = glyph
        if no_doubles(shuffled):
            return shuffled, attempt
    raise TimeoutError("segment no-double rejection cap")


def disjoint_support(support):
    return max((len(support[a]) + len(support[b])
                for a, b in combinations(support, 2) if set(a).isdisjoint(b)), default=0)


def null_tail(scores, observed):
    if observed is None or any(value is None for value in scores) or len(scores) != DRAWS:
        return None
    return 1 + sum(value >= observed for value in scores)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write_json(path, item):
    path.write_text(json.dumps(item, indent=2) + "\n", encoding="utf-8")


def write_line(log, item):
    log.write(json.dumps(item, separators=(",", ":")) + "\n")


def run_case(label, bodies, segments, rows, seed, log, check_atlas=False):
    started = perf_counter()
    candidates, images, row_detail = map_network(bodies, rows, check_atlas)
    positions = occurrence_index(bodies, segments)
    observed, support, witnesses = stat(candidates, positions, detail=True)
    bins = image_bins(images, positions)
    seed_rng = random.Random(seed)
    map_rng = random.Random(seed_rng.getrandbits(64))
    sequence_rng = random.Random(seed_rng.getrandbits(64))
    write_line(log, {"case": label, "bodies": bodies, "active_rows": [row.id for row in rows],
                     "seed": seed, "observed": str(observed)})
    map_scores, segment_scores = [], []
    for draw in range(DRAWS):
        replacements = shuffle_map(bins, map_rng)
        map_value = stat(candidates, positions, replacements)[0]
        map_scores.append(map_value)
        try:
            shuffled = {name: shuffle_body(body, segments[name], sequence_rng)
                        for name, body in bodies.items()}
        except TimeoutError:
            write_line(log, {"draw": draw, "cap": True})
            break
        sequences = {name: body for name, (body, _) in shuffled.items()}
        segment_value = stat(candidates, occurrence_index(sequences, segments))[0]
        segment_scores.append(segment_value)
        write_line(log, {
            "draw": draw, "map": [[*dyad, region, list(mapping.items())]
                                  for (dyad, region), mapping in replacements.items()],
            "segment": sequences, "attempts": {name: pair[1] for name, pair in shuffled.items()},
            "map_score": str(map_value), "segment_score": str(segment_value),
        })
    tails = [null_tail(scores, observed) for scores in (map_scores, segment_scores)]
    distinct_count = sum(map(len, support.values()))
    enough = disjoint_support(support) >= 8 if check_atlas else distinct_count >= 8
    flag = enough and observed > 0 and all(tail is not None and tail <= 20 for tail in tails)
    summary = {
        "label": label, "observed": str(observed), "distinct_transports": distinct_count,
        "regional_transports": len(witnesses), "disjoint_support": disjoint_support(support),
        "stratum_sizes": [[*dyad, region, sum(w["bodies"] == dyad and w["region"] == region
                                             for w in witnesses)]
                          for dyad in sorted(candidates) for region in (0, 1)],
        "tails_over_400": tails, "flag": flag, "completed_draws": len(segment_scores),
        "seconds": round(perf_counter() - started, 6),
    }
    return summary, {"supported_arrows": row_detail, "regional_witnesses": witnesses}


def synthetic_pair(row, atlas, seed):
    rng = random.Random(seed)
    segments = free_segments(row.dyad, atlas)
    choices = {name: {region: next((cells for r, cells in segments[name]
                                    if r == region and len(cells) >= 12), None)
                      for region in (0, 1)} for name in row.dyad}
    region = next(r for r in (0, 1) if all(choices[name][r] for name in row.dyad))
    positive, control = {}, {}
    pattern = list(map(int, "012031425354"))
    assert Counter(pattern) == dict.fromkeys(range(6), 2)
    for name, (start, end) in zip(row.dyad, row.spans):
        chart = rng.sample(range(83), 83)
        carrier = [None] * LENGTH[name]
        core = list(range(6)) * 2 + list(range(6, end - start - 6))
        carrier[start:end] = [chart[role] for role in core]
        sites = sorted(rng.sample(choices[name][region], 12))
        for position, role in zip(sites, pattern if rng.randrange(2) else pattern[::-1]):
            carrier[position] = chart[role]
        for position, glyph in enumerate(carrier):
            if glyph is None:
                adjacent = carrier[max(0, position - 1):position] + carrier[position + 1:position + 2]
                carrier[position] = rng.choice([glyph for glyph in chart[6:] if glyph not in adjacent])
        assert no_doubles(carrier)
        positive[name] = carrier
        shuffled = list(carrier)
        order = [carrier[position] for position in sites]
        for _ in range(ATTEMPTS):
            rng.shuffle(order)
            for position, glyph in zip(sites, order):
                shuffled[position] = glyph
            if no_doubles(shuffled):
                break
        else:
            raise TimeoutError("ordinary synthetic carrier rejection cap")
        control[name] = shuffled
    return segments, positive, control


def run_synthetic(rows, log):
    cohort = []
    geometry = {row.id: row for row in rows}
    for k in range(24):
        row = geometry[SYNTHETIC_ROWS[k % len(SYNTHETIC_ROWS)]]
        seed = 1620100 + k
        segments, positive, control = synthetic_pair(row, rows, seed)
        for arm, bodies, null_seed in (("positive", positive, 1621000 + 2*k),
                                       ("ordinary", control, 1621001 + 2*k)):
            summary, _ = run_case(f"{k:02}/{arm}", bodies, segments, [row], null_seed, log)
            cohort.append(dict(summary, arm=arm, geometry=row.id, carrier_seed=seed))
    return {
        "cases": cohort, "positive_flags": sum(c["flag"] for c in cohort if c["arm"] == "positive"),
        "ordinary_flags": sum(c["flag"] for c in cohort if c["arm"] == "ordinary"),
    }


def run_eyes(rows, log):
    blob = MESSAGE_FILE.read_bytes()
    packet = json.loads(blob)["messages"]
    bodies = {short: packet[long]["values"][1:] for short, long in zip(NAMES, LONG_NAMES)}
    for short, long in zip(NAMES, LONG_NAMES):
        assert bodies[short][0] == 66
        assert len(bodies[short]) == LENGTH[short] and no_doubles(packet[long]["values"])
    summary, detail = run_case("eyes", bodies, free_segments(NAMES, rows), rows, 1622000, log, True)
    return {"case": summary, **detail, "messages_sha256": hashlib.sha256(blob).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eyes"))
    stage = parser.parse_args().stage
    start, tick = utc(), perf_counter()
    blob = ATLAS.read_bytes()
    rows = atlas_rows(blob)
    audit_path = BULK / f"{stage}_null_draws.jsonl.gz"
    with gzip.open(audit_path, "wt", encoding="utf-8", compresslevel=3) as log:
        result = run_synthetic(rows, log) if stage == "synthetic" else run_eyes(rows, log)
    result.update(start_utc=start, end_utc=utc(), seconds=round(perf_counter() - tick, 6),
                  atlas_sha256=hashlib.sha256(blob).hexdigest(),
                  code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  audit_bytes=audit_path.stat().st_size,
                  audit_sha256=hashlib.sha256(audit_path.read_bytes()).hexdigest())
    write_json(OUT / f"{stage}.json", result)


if __name__ == "__main__":
    main()
