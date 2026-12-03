"""Fresh selective-alternation controls for W162 follow-up B."""

import argparse
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations, permutations
import json
import random
from time import perf_counter

import replay
import transport as w


ROLE_PAIRS = tuple(combinations(range(6), 2))
CYCLING_PAIRS = ((0, 1), (2, 3), (4, 5))


def cycles(projection, pair):
    seen = [value for value in projection if value in pair]
    return len(seen) == 4 and all(x != y for x, y in zip(seen, seen[1:]))


def role_projections(bodies, row, segments):
    info = {}
    for name, (start, _) in zip(row.dyad, row.spans):
        labels = bodies[name][start:start+6]
        legend = {glyph: role for role, glyph in enumerate(labels)}
        sites = [p for _, cells in segments[name] for p in cells if bodies[name][p] in legend]
        decoded = [legend[bodies[name][p]] for p in sites]
        assert len(set(labels)) == 6 and Counter(decoded) == dict.fromkeys(range(6), 2)
        info[name] = (labels, sites, decoded)
    return info


def selective_arm(baseline, info, force, seed):
    rng = random.Random(seed)
    arm, attempts, realized = {}, {}, {}
    for name, reference in baseline.items():
        labels, sites, _ = info[name]
        order = list(range(6)) * 2
        body = list(reference)
        for attempt in range(1, w.ATTEMPTS+1):
            rng.shuffle(order)
            if not all(cycles(order, pair) for pair in CYCLING_PAIRS[:force]):
                continue
            for position, role in zip(sites, order):
                body[position] = labels[role]
            if w.no_doubles(body):
                arm[name] = body
                attempts[name] = attempt
                realized[name] = sum(cycles(order, pair) for pair in CYCLING_PAIRS)
                break
        else:
            raise TimeoutError(f"{name} selective-plant cap")
    return arm, attempts, realized


def rank_numerators(projection):
    transitions = {}
    for pair in ROLE_PAIRS:
        selected = [role for role in projection if role in pair]
        transitions[pair] = sum(a != b for a, b in zip(selected, selected[1:]))
    counts = Counter(transitions.values())
    centered = {level: sum(count if other < level else -count
                           for other, count in counts.items() if other != level)
                for level in counts}
    return {pair: centered[level] for pair, level in transitions.items()}


def exact_map_tail(projections):
    first, second = [rank_numerators(order) for _, _, order in projections.values()]
    def product(mapping):
        return sum(first[a, b] * second[min(mapping[a], mapping[b]), max(mapping[a], mapping[b])]
                   for a, b in ROLE_PAIRS)
    observed = product(tuple(range(6)))
    count = sum(product(mapping) >= observed for mapping in permutations(range(6)))
    return Fraction(observed, 15*28*28), count


def generate(shard):
    tick, start = perf_counter(), w.utc()
    rows = w.atlas_rows(w.ATLAS.read_bytes())
    row_by_id = {row.id: row for row in rows}
    cases = []
    path = w.BULK / f"power_{shard}.jsonl.gz"
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=3) as log:
        for block in range(shard, 96, 2):
            row = row_by_id[w.SYNTHETIC_ROWS[block % len(w.SYNTHETIC_ROWS)]]
            segments, carrier, _ = w.synthetic_pair(row, rows, 1623000 + block)
            info = role_projections(carrier, row, segments)
            for force in range(4):
                label = f"{block:02}/{force}"
                seed = 1624000 + 4*block + force
                try:
                    bodies, attempts, realized = selective_arm(carrier, info, force, seed)
                except TimeoutError as error:
                    cases.append({"label": label, "block": block, "arm": force,
                                  "geometry": row.id, "cap": str(error)})
                    continue
                outcome, _ = w.run_case(label, bodies, segments, [row], 1625000 + 4*block + force, log)
                exact_score, exact_tail = exact_map_tail(role_projections(bodies, row, segments))
                assert str(exact_score) == outcome["observed"]
                exact_flag = (exact_score > 0 and exact_tail <= 36 and outcome["tails_over_400"][1] is not None
                              and outcome["tails_over_400"][1] <= 20)
                cases.append(dict(outcome, block=block, arm=force, geometry=row.id,
                                  plant_attempts=attempts, realized_pair_cycles=realized,
                                  exact_map_tail_over_720=exact_tail, exact_map_flag=exact_flag))
    result = {
        "shard": shard, "cases": cases, "bulk_bytes": path.stat().st_size,
        "bulk_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "seconds": round(perf_counter()-tick, 6), "start_utc": start, "end_utc": w.utc(),
    }
    w.write_json(w.OUT / f"power_{shard}.json", result)


def independent_exact_tail(header, geometry):
    bodies = header["bodies"]
    free = replay.masks(bodies, geometry, 60)
    pairs, _ = replay.arrow_witnesses(bodies, geometry, header["active_rows"])
    scored = replay.local_candidates(bodies, free, pairs)
    assert len(scored) == 1
    alternatives = next(iter(scored.values()))
    assert len(alternatives) == 15
    scores = [[case[leg][0] for case in alternatives] for leg in (2, 3)]
    scaled = [[int(28 * replay.centered_by_comparison(value, vector)) for value in vector]
              for vector in scores]
    original = sum(x*y for x, y in zip(*scaled))
    target_lookup = {frozenset(y for _, y in pair[0]): value
                     for pair, value in zip(alternatives, scaled[1])}
    arrows = sorted(set(arrow for pair in alternatives for arrow in pair[0]))
    labels = [y for _, y in arrows]
    target_keys = [tuple(y for _, y in pair[0]) for pair in alternatives]
    hits = 0
    for permuted in permutations(labels):
        rename = dict(zip(labels, permuted))
        value = sum(weight * target_lookup[frozenset((rename[x], rename[y]))]
                    for weight, (x, y) in zip(scaled[0], target_keys))
        hits += value >= original
    return Fraction(original, 15*28*28), hits


def verify_arm(header, summary, geometry, pair_reference):
    bodies = header["bodies"]
    free = replay.masks(bodies, geometry, 60)
    endpoints = geometry[summary["geometry"]]
    fingerprints = {}
    for name, core in endpoints:
        body = bodies[name]
        roles = [body[i] for i in list(core)[:6]]
        off_core = sorted(free[name, 0] + free[name, 1])
        sites = {i for i in off_core if body[i] in roles}
        assert len(sites) == 12 and len(set(roles)) == 6
        assert Counter(body[i] for i in sites) == dict.fromkeys(roles, 2)
        fingerprints[name] = (sites, [g for i, g in enumerate(body) if i not in sites], roles)
        assert not any(a == b for a, b in zip(body, body[1:]))
        cycle_count = 0
        for a, b in ((0, 1), (2, 3), (4, 5)):
            projection = [body[i] for i in sorted(sites) if body[i] in (roles[a], roles[b])]
            alternating = projection == projection[:2]*2
            cycle_count += alternating
            if a//2 < summary["arm"]:
                assert alternating
        assert summary["realized_pair_cycles"][name] == cycle_count
        assert 1 <= summary["plant_attempts"][name] <= 10_000
    assert pair_reference is None or fingerprints == pair_reference
    return fingerprints


def audit(shard):
    tick = perf_counter()
    path = w.OUT / f"power_{shard}.json"
    result = json.loads(path.read_bytes())
    geometry = replay.atlas_markdown()
    count, valid_nulls, max_attempt = 0, 0, 0
    block, reference = None, None
    with gzip.open(w.BULK / f"power_{shard}.jsonl.gz", "rt") as handle:
        draws = map(json.loads, handle)
        for summary in result["cases"]:
            if "cap" in summary:
                continue
            if summary["block"] != block:
                block, reference = summary["block"], None
            header = next(draws)
            assert header["case"] == summary["label"]
            reference = verify_arm(header, summary, geometry, reference)
            score, exact = independent_exact_tail(header, geometry)
            assert str(score) == summary["observed"] and exact == summary["exact_map_tail_over_720"]
            segment_tail = summary["tails_over_400"][1]
            assert summary["exact_map_flag"] == (score > 0 and exact <= 36 and
                                                 segment_tail is not None and segment_tail <= 20)
            checks = replay.validate_case(header, draws, geometry, summary, None)
            count += 1
            max_attempt = max(max_attempt, checks["max_attempt"])
            valid_nulls += checks["valid_draw_pairs"]
        assert next(draws, None) is None
    w.write_json(w.OUT / f"power_{shard}_replay.json", {
        "shard": shard, "cases": count, "map_permutations": count*720,
        "valid_draw_pairs": valid_nulls, "max_null_attempt": max_attempt,
        "seconds": round(perf_counter()-tick, 6), "end_utc": w.utc(),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=(0, 1))
    parser.add_argument("stage", choices=("generate", "audit", "full"), default="full", nargs="?")
    args = parser.parse_args()
    if args.stage in ("generate", "full"):
        generate(args.shard)
    if args.stage in ("audit", "full"):
        audit(args.shard)


if __name__ == "__main__":
    main()
