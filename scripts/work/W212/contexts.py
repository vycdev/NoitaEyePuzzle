"""Exhaust all outward context widths using the unchanged atlas core maps."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import comb
import time

from catalogue import atlas_rows, core_relation, fixed_cells, side_legs
from linked import LABELS, MODES, PAIRS, Leg, removed_blocks
from run import GEN, RESULTS, dump, load, no_double, rng_for, utc
from sensitivity import wide_plant
from verify import independent_mask, physical_bodies


def outward_context(leg, side, length):
    lo, hi = leg.core
    return (lo, 0) if side == "left" else (hi, length)


def endpoint_steps(glyphs, leg, side, blocks):
    near, far = outward_context(leg, side, len(glyphs))
    rightward = side == "right"
    jump = dict(blocks if rightward else ((b, a) for a, b in blocks))
    position = near
    widths, previous = [], None
    while position != far:
        if position in jump:
            position = jump[position]
            widths.append(abs(position - near))
            continue
        if previous is not None:
            yield previous, widths
        previous = position if rightward else position - 1
        position += 1 if rightward else -1
        widths = [abs(position - near)]
    if previous is not None:
        yield previous, widths


def nearest_pair(a, b, retained):
    if a[0] > retained or b[0] > retained:
        return a[0], b[0]
    alternatives = []
    if len(a) > 1:
        alternatives.append((a[1], b[0]))
    if len(b) > 1:
        alternatives.append((a[0], b[1]))
    return min(alternatives, key=lambda x: (sum(x), x), default=None)


def context_count(panel, legs, side, blocks, maps):
    glyphs = [panel[leg.body] for leg in legs]
    steps = [endpoint_steps(stream, leg, side, cuts) for stream, leg, cuts in zip(glyphs, legs, blocks)]
    retained = [[], []]
    arrows = set()
    total = 0
    witness = None
    for (x, a), (y, b) in zip(*steps):
        source, target = glyphs[0][x], glyphs[1][y]
        if maps[0].get(source) != target or maps[1].get(target) != source:
            break
        retained[0].append(x)
        retained[1].append(y)
        arrows.add((source, target))
        if len(arrows) < 2:
            continue
        n = len(retained[0])
        available = len(a) * len(b) - (a[0] == n and b[0] == n)
        total += available
        if available and witness is None:
            witness = {"widths": nearest_pair(a, b, n),
                       "positions": [list(sorted(coords)) for coords in retained],
                       "arrows": sorted(arrows)}
    return total, witness


def literal_options(glyphs, leg, side, blocks):
    lo, hi = leg.core
    protected = set(range(lo, hi))
    gone = {i for a, b in blocks for i in range(a, b)}
    if gone.intersection(protected):
        return None
    if side == "left":
        anchor, last = lo, 0
    else:
        anchor, last = hi, len(glyphs)
    forbidden_edges = {i for a, b in blocks for i in range(a + 1, b)}
    outer = range(anchor - 1, last - 1, -1) if side == "left" else range(anchor, last)
    positions = [pos for pos in outer if pos not in gone]
    endpoints = []
    for i, current in enumerate(positions):
        next_pos = positions[i + 1] if i + 1 < len(positions) else (last - 1 if side == "left" else last)
        edges = (range(current, next_pos, -1) if side == "left" else range(current + 1, next_pos + 1))
        widths = [abs(anchor - edge) for edge in edges if edge not in forbidden_edges]
        endpoints.append((current, widths))
    return endpoints


def replay_context(panel, legs, side, blocks, maps):
    glyphs = [panel[leg.body] for leg in legs]
    options = [literal_options(stream, leg, side, cuts) for stream, leg, cuts in zip(glyphs, legs, blocks)]
    if None in options:
        return 0
    relation = set(maps[0].items())
    prefix = set()
    count = 0
    for n, pair in enumerate(zip(*options), 1):
        (a, endpoints_a), (b, endpoints_b) = pair
        arrow = glyphs[0][a], glyphs[1][b]
        if arrow not in relation:
            break
        prefix.add(arrow)
        if len(prefix) >= 2:
            count += sum(x != n or y != n for x, y in product(endpoints_a, endpoints_b))
    return count


def brute_placements(panel, legs, side, blocks, maps):
    allowed = []
    for leg, block in zip(legs, blocks):
        near, far = outward_context(leg, side, len(panel[leg.body]))
        widths = {}
        for width in range(2, abs(far - near) + 1):
            if side == "left":
                zone = set(range(near - width, near))
            else:
                zone = set(range(near, near + width))
            erased = set()
            for lo, hi in block:
                part = set(range(lo, hi))
                if part & zone and part - zone:
                    break
                erased.update(part & zone)
            else:
                widths[width] = ([panel[leg.body][i] for i in sorted(zone - erased)], bool(erased))
        allowed.append(widths)
    hits = set()
    expected = set(maps[0].items())
    for a, b in product(*allowed):
        (left, x), (right, y) = allowed[0][a], allowed[1][b]
        arrows = set(zip(left, right))
        if (x or y) and len(left) == len(right) and len(arrows) >= 2 and arrows <= expected:
            hits.add((a, b))
    return hits


def qualify():
    supplied = Counter()
    for case in range(1, 25):
        panels, truth = wide_plant(case)
        pool = tuple(truth["pool"])
        for arm, panel in panels.items():
            good = []
            for name, legs in PAIRS.items():
                side = "left" if legs[0].halo[1] == legs[0].core[0] else "right"
                raw_legs = tuple((leg.body, *leg.core) for leg in legs)
                distinct = len(set(panel[legs[0].body][slice(*legs[0].core)]))
                maps = core_relation(panel, raw_legs, distinct)
                blocks = [removed_blocks(panel[leg.body], pool, "linked") for leg in legs]
                assert None not in blocks
                count, witness = context_count(panel, legs, side, blocks, maps)
                replayed = replay_context(panel, legs, side, blocks, maps)
                assert count == replayed
                expected = tuple(truth["widths"][name])
                placements = brute_placements(panel, legs, side, blocks, maps)
                assert count == len(placements) and (count == 0) == (witness is None)
                if witness:
                    assert witness["widths"] in placements
                good.append(expected in placements)
                supplied["full_context_cases"] += 1
            supplied["exact" if arm == "linked" else "detached"] += all(good)
    assert supplied["exact"] >= 18 and supplied["detached"] <= 2
    tiny = Counter()
    fixture = [seq for n in range(2, 7) for seq in product((0, 1, 2), repeat=n) if no_double(seq)]
    maps = ({0: 0, 1: 1}, {0: 0, 1: 1})
    for side in ("left", "right"):
        for a, b in product(fixture, repeat=2):
            panel = {"A": a, "B": b}
            location_a = len(a) if side == "left" else 0
            location_b = len(b) if side == "left" else 0
            legs = (Leg("A", (location_a,) * 2, (0, 0)), Leg("B", (location_b,) * 2, (0, 0)))
            for mode in MODES:
                cuts = [removed_blocks(stream, {2}, mode) for stream in (a, b)]
                if None in cuts:
                    continue
                count, witness = context_count(panel, legs, side, cuts, maps)
                replay = replay_context(panel, legs, side, cuts, maps)
                hit = brute_placements(panel, legs, side, cuts, maps)
                assert count == replay == len(hit) and (count == 0) == (witness is None)
                if witness is not None:
                    assert witness["widths"] in hit
                tiny["graded"] += 1
                tiny["positive"] += bool(hit)
    return {"supplied": dict(supplied), "tiny": dict(tiny)}


def scan(panel, atlas, parser, score, deadline=None):
    parse = lru_cache(maxsize=32_768)(lambda body, pool, mode: parser(panel[body], pool, mode))
    records = {mode: {} for mode in MODES}
    checks = Counter()
    menu = 0
    for name, (entry, distinct) in atlas.items():
        maps = core_relation(panel, entry, distinct)
        alphabet = set(LABELS) - (maps[0].keys() | maps[1].keys())
        sides = {side: side_legs(entry, side) for side in ("left", "right")}
        for side, legs in sides.items():
            extents = [abs(a - b) for leg in legs
                       for a, b in [outward_context(leg, side, len(panel[leg.body]))]]
            checks["geometry_width_settings"] += max(0, extents[0] - 1) * max(0, extents[1] - 1)
        menu += comb(len(alphabet), 3)
        for index, pool in enumerate(combinations(sorted(alphabet), 3)):
            if deadline is not None and index % 256 == 0 and time.process_time() >= deadline:
                raise TimeoutError("Full-context null reached its aggregate CPU cap.")
            for mode in MODES:
                cuts = [parse(body, pool, mode) for body, _, _ in entry]
                if None in cuts or any(lo < b and a < hi for (_, lo, hi), blocks in zip(entry, cuts)
                                       for a, b in blocks):
                    continue
                checks[f"{mode}_legal_pair_pools"] += 1
                for side, legs in sides.items():
                    total, witness = score(panel, legs, side, cuts, maps)
                    if total:
                        records[mode][name, side, pool] = {"total": total, "witness": witness}
    checks["candidate_pair_pools"] = menu
    checks["unpruned_width_pool_settings_per_mode"] = checks["geometry_width_settings"] * comb(83, 3)
    checks["body_parses"] = parse.cache_info().misses
    return records, checks


def obs_score(panel, legs, side, cuts, maps):
    return context_count(panel, legs, side, cuts, maps)


def replay_score(panel, legs, side, cuts, maps):
    return replay_context(panel, legs, side, cuts, maps), None


def stats(records):
    result = {}
    for mode in MODES:
        by_pool = {}
        for name, side, pool in records[mode]:
            by_pool.setdefault(pool, set()).add(int(name[1:]) <= 5)
        spanning = sorted(pool for pool, sides in by_pool.items() if len(sides) == 2)
        result[mode] = {
            "sides": len({(name, side) for name, side, _ in records[mode]}),
            "side_pool_hits": len(records[mode]),
            "width_pool_hits": sum(row["total"] for row in records[mode].values()),
            "cross_group_count": len(spanning),
            "cross_group_pools": spanning,
        }
    return result


def test_observation():
    atlas = atlas_rows()
    panel, _ = physical_bodies()
    found, counts = scan(panel, atlas, removed_blocks, obs_score)
    replayed, audited = scan(panel, atlas, independent_mask, replay_score)
    for mode in MODES:
        assert {k: v["total"] for k, v in found[mode].items()} == {
            k: v["total"] for k, v in replayed[mode].items()
        }
        assert audited[f"{mode}_legal_pair_pools"] == counts[f"{mode}_legal_pair_pools"]
        for (name, side, pool), row in found[mode].items():
            raw, distinct = atlas[name]
            legs = side_legs(raw, side)
            blocks = [independent_mask(panel[leg.body], pool, mode) for leg in legs]
            assert row["witness"]["widths"] in brute_placements(
                panel, legs, side, blocks, core_relation(panel, raw, distinct)
            )
    compact = {"counts": dict(counts), "replay_counts": dict(audited), "totals": stats(found),
               "sides": {mode: dict(sorted(Counter(f"{name}/{side}" for name, side, _ in found[mode]).items()))
                         for mode in MODES}}
    witnesses = {mode: [{"name": name, "side": side, "pool": pool, **row}
                        for (name, side, pool), row in found[mode].items()] for mode in MODES}
    dump(GEN / "full_context_witnesses.json", witnesses)
    for mode in MODES:
        compact["representatives"] = compact.get("representatives", {})
        first_by_side = {}
        for row in witnesses[mode]:
            key = row["name"], row["side"]
            incumbent = first_by_side.get(key)
            width = row["witness"]["widths"]
            if incumbent is None or (sum(width), width, row["pool"]) < (
                    sum(incumbent["witness"]["widths"]), incumbent["witness"]["widths"], incumbent["pool"]):
                first_by_side[key] = row
        compact["representatives"][mode] = list(first_by_side.values())
    return compact


def shuffle(packet, fixed, draw):
    result = {}
    for name, stream in packet.items():
        random = rng_for("full-context-null", draw, name)
        indices = [i for i in range(len(stream)) if i not in fixed[name]]
        old = [stream[i] for i in indices]
        candidate = stream.copy()
        for _ in range(100_000):
            random.shuffle(old)
            for i, value in zip(indices, old):
                candidate[i] = value
            if no_double(candidate):
                break
        else:
            raise RuntimeError(f"No null body accepted in draw {draw}, {name}")
        assert Counter(stream) == Counter(candidate)
        assert all(stream[i] == candidate[i] for i in fixed[name])
        result[name] = candidate
    return result


def evaluate_null():
    eye = load(RESULTS / "full_context_eye.json")
    observed = eye["totals"]["linked"]["cross_group_count"]
    if observed == 0:
        return {"requested": 0, "why": "No shared linked pool spans the atlas components."}
    rows = atlas_rows()
    panel, _ = physical_bodies()
    fixed = fixed_cells(rows)
    deadline = time.process_time() + 1800
    grades = []
    for draw in range(1, 32):
        try:
            found, _ = scan(shuffle(panel, fixed, draw), rows, removed_blocks, obs_score, deadline)
        except TimeoutError:
            break
        grades.append({mode: value["cross_group_count"] for mode, value in stats(found).items()})
    tally = sum(grade["linked"] >= observed for grade in grades)
    return {"requested": 31, "performed": len(grades), "scores": grades,
            "inclusive_tail": (1 + tally) / 32 if len(grades) == 31 else None}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("qualify", "eye", "null"))
    args = cli.parse_args()
    start = time.perf_counter()
    cpu = time.process_time()
    if args.stage == "qualify":
        report = qualify()
    elif args.stage == "eye":
        assert load(RESULTS / "full_context_qualify.json")["supplied"]["exact"] >= 18
        report = test_observation()
    else:
        report = evaluate_null()
    report.update(utc=utc(), seconds=time.perf_counter() - start, cpu_seconds=time.process_time() - cpu)
    dump(RESULTS / f"full_context_{args.stage}.json", report)
    print({key: value for key, value in report.items() if key != "representatives"}, flush=True)
