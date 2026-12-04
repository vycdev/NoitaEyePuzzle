"""Exact sensitivity of the W212 core predictions to local order and wider halos."""

import argparse
from collections import Counter
from itertools import combinations, permutations, product
from math import comb
import time

from linked import (
    LABELS, LENGTHS, MODES, ORDER, PAIRS, TRAIN, TRANSFER, aligns, bijection, removed_blocks,
)
from run import GEN, RESULTS, dump, load, no_double, put, rng_for, source_tokens, utc
from verify import independent_mask


WIDTH_LIMIT = 16


def chart(panel, legs):
    a, b = legs
    return bijection(panel[a.body][slice(*a.core)], panel[b.body][slice(*b.core)])


def physical_side(leg):
    return "left" if leg.halo[1] == leg.core[0] else "right"


def window(leg, width):
    if physical_side(leg) == "left":
        return leg.core[0] - width, leg.core[0]
    return leg.core[1], leg.core[1] + width


def width_limit(panel, leg, protected):
    if physical_side(leg) == "left":
        edge = leg.core[0]
        limit = max((hi for lo, hi in protected[leg.body] if hi <= edge), default=0)
        return min(WIDTH_LIMIT, edge - limit)
    edge = leg.core[1]
    limit = min((lo for lo, hi in protected[leg.body] if lo >= edge), default=len(panel[leg.body]))
    return min(WIDTH_LIMIT, limit - edge)


def original_side(panel, leg):
    return panel[leg.body][slice(*leg.halo)]


def available_arrows(left, right, forward):
    return sorted((a, forward[a]) for a in set(left) & forward.keys() if forward[a] in right)


def ordered_deletion_witness(left, right, forward):
    if max(len(left), len(right)) <= 2:
        return None
    matches = [(i, j, a, b) for i, a in enumerate(left) for j, b in enumerate(right)
               if forward.get(a) == b]
    return next(([i, j, x, y] for i, j, a, b in matches for x, y, c, d in matches
                 if i < x and j < y and (a, b) != (c, d)), None)


def complete_bijection_class(left, right, maps):
    forward, reverse = (mapping.copy() for mapping in maps)
    distinct = set(zip(left, right))
    if len(distinct) < 2:
        return None
    for a, b in zip(left, right):
        if forward.get(a, b) != b or reverse.get(b, a) != a:
            return None
        forward[a], reverse[b] = b, a
    return sum(maps[0].get(a) == b for a, b in distinct)


def new_arrow_counts(left, right, maps):
    counts = Counter({known: 0 for known in range(3)})
    for a, b in product(range(3), repeat=2):
        known = complete_bijection_class(left[:a] + left[a + 2:], right[:b] + right[b + 2:], maps)
        if known is not None:
            counts[known] += 1
    return dict(counts)


def local_orders(panel, leg):
    glyphs = panel[leg.body]
    lo, hi = leg.halo
    original = glyphs[lo:hi]
    join_left = glyphs[max(lo - 1, 0):lo]
    join_right = glyphs[hi:hi + 1]
    return sorted({order for order in permutations(original)
                   if no_double(join_left + list(order) + join_right)})


def four_cell_rows(left, right, maps):
    hits = []
    for a, b in product(range(3), repeat=2):
        if len(aligns(left[:a] + left[a + 2:], right[:b] + right[b + 2:], *maps)) == 2:
            must = {left[a], right[b]}
            forbid = set(left[:a] + left[a + 1:] + right[:b] + right[b + 1:])
            hits.append((must, forbid))
    return hits


def has_pool(hits, alphabet):
    return any(len(must) <= 3 and must <= alphabet - forbid and len(alphabet - forbid) >= 3
               for must, forbid in hits)


def local_order_check(panel, maps, existing_protected):
    orders = {(leg.body, leg.halo): local_orders(panel, leg)
              for legs in PAIRS.values() for leg in legs}
    pairs = {}
    splits = {}
    for names in (TRAIN, TRANSFER):
        alphabet = set(LABELS) - core_labels(panel, protected_cores(names))
        pair_hits = {}
        for name in names:
            legs = PAIRS[name]
            indexes = [(leg.body, leg.halo) for leg in legs]
            total = ordered = candidate = placements = 0
            pair_hits[name] = {}
            for left, right in product(*(orders[index] for index in indexes)):
                hits = four_cell_rows(left, right, maps[name])
                placements += len(hits)
                ordered += bool(hits)
                total += 1
                if has_pool(hits, alphabet):
                    pair_hits[name][left, right] = hits
                    candidate += 1
            pairs[name] = {"orders": total, "orders_with_placements": ordered,
                           "placements": placements, "orders_with_pool": candidate}
        keys = sorted({(leg.body, leg.halo) for name in names for leg in PAIRS[name]})
        denominator = 1
        for key in keys:
            denominator *= len(orders[key])
        joint = 0
        if all(pair_hits.values()):
            positions = {key: i for i, key in enumerate(keys)}
            for choice in product(*(orders[key] for key in keys)):
                lookup = [tuple(choice[positions[leg.body, leg.halo]] for leg in PAIRS[name])
                          for name in names]
                first, second = (pair_hits[name].get(ordering, ()) for name, ordering in zip(names, lookup))
                joint += has_pool([(a | c, b | d) for (a, b), (c, d) in product(first, second)], alphabet)
        splits["/".join(names)] = {"orders": denominator, "orders_with_common_pool": joint}
    for (body, halo), sequences in orders.items():
        assert all(not set(range(*halo)).intersection(range(*core))
                   for core in existing_protected[body])
        assert tuple(panel[body][slice(*halo)]) in sequences
    return {"by_halo": {f"{body}:{lo}-{hi}": len(count) for (body, (lo, hi)), count in orders.items()},
            "by_pair": pairs, "by_split": splits}


def protected_cores(names):
    result = {body: set() for body in ORDER}
    for name in names:
        for leg in PAIRS[name]:
            result[leg.body].add(leg.core)
    return result


def core_labels(panel, protected):
    return {glyph for body, intervals in protected.items() for lo, hi in intervals
            for glyph in panel[body][lo:hi]}


def body_blocks(panel, pool, mode, protected, parser):
    blocks = {}
    for body, cores in protected.items():
        if not cores:
            continue
        cuts = parser(panel[body], pool, mode)
        if cuts is None or any(lo < stop and start < hi for lo, hi in cores for start, stop in cuts):
            return None
        blocks[body] = cuts
    return blocks


def width_options(panel, leg, blocks, limit):
    for width in range(2, limit + 1):
        lo, hi = window(leg, width)
        cuts = [(start, stop) for start, stop in blocks if start < hi and lo < stop]
        if any(start < lo or stop > hi for start, stop in cuts):
            continue
        kept = tuple(i for i in range(lo, hi) if not any(start <= i < stop for start, stop in cuts))
        if len(kept) >= 2:
            yield width, tuple(panel[leg.body][i] for i in kept), kept, bool(cuts)


def width_witnesses(panel, legs, blocks, limits, maps):
    options = [list(width_options(panel, leg, blocks[leg.body], cap))
               for leg, cap in zip(legs, limits)]
    for left, right in product(*options):
        if not (left[3] or right[3]):
            continue
        arrows = aligns(left[1], right[1], *maps)
        if len(arrows) >= 2:
            yield (left[0], right[0]), {"kept": [left[2], right[2]], "arrows": arrows}


def widened(panel, names, parser=removed_blocks):
    protected = protected_cores(names)
    alphabet = sorted(set(LABELS) - core_labels(panel, protected))
    maps = {name: chart(panel, PAIRS[name]) for name in names}
    limits = {name: tuple(width_limit(panel, leg, protected) for leg in PAIRS[name]) for name in names}
    arms = {}
    for mode in MODES:
        legal, trials = 0, {}
        found = {name: set() for name in names}
        for pool in combinations(alphabet, 3):
            blocks = body_blocks(panel, frozenset(pool), mode, protected, parser)
            if blocks is None:
                continue
            legal += 1
            for name in names:
                placements = list(width_witnesses(panel, PAIRS[name], blocks, limits[name], maps[name]))
                if placements:
                    found[name].add(pool)
                    trials[name, pool] = dict(placements)
        arms[mode] = {"legal": legal, "pools": found, "trials": trials}
    return {"limits": limits, "available_labels": len(alphabet), "eligible": comb(len(alphabet), 3),
            "modes": arms}


def oracle_widths(panel, name, maps, limits):
    legs = PAIRS[name]
    windows = [{width: panel[leg.body][slice(*window(leg, width))]
                for width in range(2, cap + 1)} for leg, cap in zip(legs, limits)]
    options = {}
    for a, b in product(*windows):
        match = ordered_deletion_witness(windows[0][a], windows[1][b], maps[0])
        if match is not None:
            options[a, b] = match
    return options


def wide_plant(case):
    rng = rng_for("wide-qualification", case)
    reserved = sorted(rng.sample(LABELS, 3))
    ordinary = [glyph for glyph in LABELS if glyph not in reserved]
    charts = {body: rng.sample(ordinary, len(ordinary)) for body in ORDER}
    fixed = {body: [None] * length for body, length in zip(ORDER, LENGTHS)}
    for name, count in zip(PAIRS, (22, 20, 27, 27)):
        legs = PAIRS[name]
        width = legs[0].core[1] - legs[0].core[0]
        source = source_tokens(rng, width, count)
        while physical_side(legs[0]) == "left" and source[0] == 1:
            source = source_tokens(rng, width, count)
        for leg in legs:
            put(fixed[leg.body], leg.core[0], [charts[leg.body][token] for token in source])
    linked = {body: values.copy() for body, values in fixed.items()}
    detached = {body: values.copy() for body, values in fixed.items()}
    planned, retained, widths = {}, {}, {}
    for name, legs in PAIRS.items():
        widths[name] = []
        retained[name] = []
        for index, leg in enumerate(legs):
            length = 1 if leg.body == "W4" else 2 + (case + index + int(name[-1])) % 3
            width = 2 + length * 2
            lo, hi = window(leg, width)
            widths[name].append(width)
            key = leg.body, lo, hi
            if key in planned:
                retained[name].append(planned[key])
                continue
            clean = charts[leg.body][:2]
            run = [rng.choice(reserved)]
            for _ in range(length - 1):
                run.append(rng.choice([m for m in reserved if m != run[-1]]))
            for _ in range(1000):
                start = rng.randrange(2)
                fillers = rng.sample([g for g in ordinary if g not in clean], length)
                observed = clean[:start] + run + fillers + clean[start:]
                control = observed.copy()
                i = start + 2 * length - 1
                control[i], control[i + 1] = control[i + 1], control[i]
                before, after = fixed[leg.body][lo - 1], fixed[leg.body][hi]
                if all(no_double([before, *row, after]) for row in (observed, control)):
                    break
            else:
                raise RuntimeError(f"No matched wider burst placement in case {case}, {name}")
            put(linked[leg.body], lo, observed)
            put(detached[leg.body], lo, control)
            planned[key] = [i for i in range(lo, hi) if not lo + start <= i < lo + start + 2 * length]
            retained[name].append(planned[key])
    for body in ORDER:
        for i, value in enumerate(linked[body]):
            if value is not None:
                continue
            neighbors = {g for panel in (linked, detached)
                         for j, g in enumerate(panel[body][max(0, i - 1):i + 2], max(0, i - 1)) if i != j}
            fill = rng.choice([glyph for glyph in ordinary if glyph not in neighbors])
            linked[body][i] = detached[body][i] = fill
        assert no_double(linked[body]) and no_double(detached[body])
        assert Counter(linked[body]) == Counter(detached[body])
    truth = {"pool": reserved, "widths": widths, "retained": retained}
    return {"linked": linked, "detached": detached}, truth


def replay_fixed_widths(panel, names, pool, mode, limits, allowed=None, cuts=None):
    """Replay wide projections using physical masks and literal equalities."""
    protected = protected_cores(names)
    blocks = cuts if cuts is not None else body_blocks(panel, frozenset(pool), mode, protected, independent_mask)
    if blocks is None:
        return {}
    observations = {}
    for name in names:
        legs = PAIRS[name]
        a_core, b_core = [panel[leg.body][slice(*leg.core)] for leg in legs]
        expected = set(zip(a_core, b_core))
        options = [range(2, cap + 1) for cap in limits[name]]
        pairs = allowed[name] if allowed is not None else product(*options)
        for pair in pairs:
            positions, glyphs = [], []
            changed, clipped = False, False
            for leg, width in zip(legs, pair):
                zone = set(range(*window(leg, width)))
                for lo, hi in blocks[leg.body]:
                    block = set(range(lo, hi))
                    if zone & block:
                        if block - zone:
                            clipped = True
                            break
                        zone.difference_update(block)
                        changed = True
                ordered = sorted(zone)
                positions.append(tuple(ordered))
                glyphs.append([panel[leg.body][i] for i in ordered])
            if clipped or not changed or len(glyphs[0]) != len(glyphs[1]):
                continue
            arrows = set(zip(*glyphs))
            if len(arrows) >= 2 and arrows <= expected:
                observations[name, pair] = {"kept": positions, "arrows": sorted(arrows)}
    return observations


def independent_oracle(panel, name, protected, expected_caps):
    a, b = PAIRS[name]
    arrows = set(zip(panel[a.body][slice(*a.core)], panel[b.body][slice(*b.core)]))
    sequences = []
    for leg in (a, b):
        occupied = {i for lo, hi in protected[leg.body] for i in range(lo, hi)}
        lo, hi = leg.core
        outward = (range(lo - 1, -1, -1) if leg.halo[1] == lo
                   else range(hi, len(panel[leg.body])))
        positions = []
        for i in outward:
            if len(positions) == WIDTH_LIMIT or i in occupied:
                break
            positions.append(i)
        sequences.append({width: [panel[leg.body][i] for i in sorted(positions[:width])]
                          for width in range(2, len(positions) + 1)})
    assert tuple(max(side, default=1) for side in sequences) == expected_caps
    legal = set()
    for wa, wb in product(*sequences):
        if wa == wb == 2:
            continue
        left, right = sequences[0][wa], sequences[1][wb]
        for x, y in product(combinations(left, 2), combinations(right, 2)):
            paired = set(zip(x, y))
            if len(paired) == 2 and paired <= arrows:
                legal.add((wa, wb))
                break
    return legal


def audit_widened(panel, names, fit):
    protected = protected_cores(names)
    cores = {body: {i for lo, hi in spans for i in range(lo, hi)}
             for body, spans in protected.items() if spans}
    banned = {panel[body][i] for body, coordinates in cores.items() for i in coordinates}
    allowed = {name: independent_oracle(panel, name, protected, fit["limits"][name]) for name in names}
    trials = {mode: {} for mode in MODES}
    legal = Counter()
    eligible = 0
    for pool in combinations(LABELS, 3):
        if banned.intersection(pool):
            continue
        eligible += 1
        for mode in MODES:
            blocks = {}
            for body, coordinates in cores.items():
                block = independent_mask(panel[body], set(pool), mode)
                if block is None or any(i in coordinates for lo, hi in block for i in range(lo, hi)):
                    break
                blocks[body] = block
            if len(blocks) != len(cores):
                continue
            legal[mode] += 1
            replayed = replay_fixed_widths(panel, names, pool, mode, fit["limits"], allowed, blocks)
            for (name, width), witness in replayed.items():
                trials[mode].setdefault((name, pool), {})[width] = witness
    assert eligible == fit["eligible"]
    for mode in MODES:
        assert legal[mode] == fit["modes"][mode]["legal"]
        assert trials[mode] == fit["modes"][mode]["trials"]
    return allowed


def widen_qualify():
    cases = []
    for case in range(1, 25):
        panels, expected = wide_plant(case)
        pool = tuple(expected["pool"])
        row = {"case": case, "pool": pool, "widths": expected["widths"], "modes": {}}
        for arm, panel in panels.items():
            row["modes"][arm] = {}
            for mode in MODES:
                accepted = {}
                for names in (TRAIN, TRANSFER):
                    protected = protected_cores(names)
                    limits = {name: tuple(width_limit(panel, leg, protected) for leg in PAIRS[name])
                              for name in names}
                    maps = {name: chart(panel, PAIRS[name]) for name in names}
                    replayed = replay_fixed_widths(panel, names, pool, mode, limits)
                    blocks = body_blocks(panel, frozenset(pool), mode, protected, removed_blocks)
                    tested = {}
                    if blocks is not None:
                        for name in names:
                            tested.update({(name, pair): witness for pair, witness in
                                           width_witnesses(panel, PAIRS[name], blocks, limits[name], maps[name])})
                    assert tested == replayed
                    for name in names:
                        witness = tested.get((name, tuple(expected["widths"][name])))
                        accepted[name] = bool(witness and [list(coords) for coords in witness["kept"]]
                                              == expected["retained"][name])
                row["modes"][arm][mode] = accepted
        cases.append(row)
    linked = sum(all(row["modes"]["linked"]["linked"].values()) for row in cases)
    detached = sum(all(row["modes"]["detached"]["linked"].values()) for row in cases)
    return {"cases": cases, "exact": linked, "detached_exact": detached,
            "qualified": linked >= 18 and detached <= 2}


def widened_eye():
    panel = load(GEN / "eye_and_null_panels.json")[0]
    maps = {name: chart(panel, legs) for name, legs in PAIRS.items()}
    local = {}
    for name, legs in PAIRS.items():
        left, right = (original_side(panel, leg) for leg in legs)
        local[name] = {"arrows_any_order": available_arrows(left, right, maps[name][0]),
                       "arbitrary_index_witness": ordered_deletion_witness(left, right, maps[name][0]),
                       "new_arrow_counts": new_arrow_counts(left, right, maps[name])}
    protected = protected_cores(PAIRS)
    order_control = local_order_check(panel, maps, protected)
    widths = {}
    for names in (TRAIN, TRANSFER):
        fit = widened(panel, names)
        key = "/".join(names)
        widths[key] = {
            "eligible": fit["eligible"], "available_labels": fit["available_labels"],
            "limits": fit["limits"], "by_pair": {}, "by_split": {},
        }
        audited = audit_widened(panel, names, fit)
        for name in names:
            limit = fit["limits"][name]
            optimal = oracle_widths(panel, name, maps[name], limit)
            assert audited[name] == set(optimal)
            row = {
                "menu": (limit[0] - 1) * (limit[1] - 1),
                "oracle": len(optimal),
                "nearest_oracle_widths": min(optimal, key=lambda x: (max(x), sum(x), x), default=None),
            }
            for mode in MODES:
                fit_mode = fit["modes"][mode]
                settings = {}
                for pool in sorted(fit_mode["pools"][name]):
                    for width, witness in fit_mode["trials"][name, pool].items():
                        assert width in optimal
                        settings.setdefault(width, {"pool": pool, **witness})
                row[mode] = {"pools": len(fit_mode["pools"][name]), "width_pairs": len(settings),
                             "witnesses": [{"width_pair": k, **v} for k, v in sorted(settings.items())]}
            widths[key]["by_pair"][name] = row
        for mode in MODES:
            report = fit["modes"][mode]
            common = set.intersection(*(report["pools"][name] for name in names))
            widths[key]["by_split"][mode] = {"legal": report["legal"], "common": sorted(common)}
    return {"local": local, "order_control": order_control, "widened": widths}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=("qualify", "eye"))
    args = cli.parse_args()
    start = time.perf_counter()
    cpu = time.process_time()
    if args.stage == "qualify":
        report = widen_qualify()
    else:
        assert load(RESULTS / "wide_qualify.json")["qualified"]
        report = widened_eye()
    report.update(utc=utc(), seconds=time.perf_counter() - start, cpu_seconds=time.process_time() - cpu)
    dump(RESULTS / f"wide_{args.stage}.json", report)
    print({k: v for k, v in report.items() if k != "cases"}, flush=True)
