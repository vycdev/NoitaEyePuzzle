"""Screen both wall clauses on independently started and keyed physical rails."""

import argparse
import itertools
import json
import random
from collections import Counter, defaultdict
from time import perf_counter

from controls import PALETTE, fill_matched_background
from crib import ARM_NAMES, FORECAST_FLOOR, SEED_WIDTH, maximum_disjoint, sources
from layout import ROOT, chartless_row_render, physical_visits, read_eyes, short_name

RAILS = ("up", "down")
SEED = 20261203431
OUT = ROOT / "results/work/W430"


def rail_indices(panels):
    return {
        name: {
            rail: tuple(visit.raw for visit in visits if visit.raw > 1 and visit.rail == rail)
            for rail in RAILS
        }
        for name, visits in panels.items()
    }


def canonical_values(panels):
    return {name: tuple(visit.glyph for visit in visits) for name, visits in panels.items()}


def modal_defects(source, labels):
    by_token = defaultdict(Counter)
    by_glyph = defaultdict(Counter)
    for token, glyph in zip(source, labels):
        by_token[token][glyph] += 1
        by_glyph[glyph][token] += 1
    missed_types = len(source) - sum(max(row.values()) for row in by_token.values())
    missed_glyphs = len(source) - sum(max(row.values()) for row in by_glyph.values())
    return missed_types, missed_glyphs


def independent_defects(source, labels):
    observations = list(zip(source, labels))
    alphabet, glyphs = set(source), set(labels)
    weights = Counter(observations)
    first = len(source) - sum(max(weights[token, glyph] for glyph in glyphs) for token in alphabet)
    second = len(source) - sum(max(weights[token, glyph] for token in alphabet) for glyph in glyphs)
    legal = all((a == b) == (p == q) for (a, p), (b, q) in itertools.combinations(observations, 2))
    assert legal == (first == second == 0)
    return first, second


def validate_small(rng):
    equal = strict = 0
    for _ in range(128):
        size = rng.randint(2, 9)
        source = tuple(rng.randrange(4) for _ in range(size))
        labels = tuple(rng.randrange(5) for _ in range(size))
        defects = max(modal_defects(source, labels))
        assert modal_defects(source, labels) == independent_defects(source, labels)
        # Literal deletion by retained positions, independent of the modal proof.
        best = next(
            n for n in range(size, -1, -1)
            if any(
                all((source[a] == source[b]) == (labels[a] == labels[b])
                    for a, b in itertools.combinations(retain, 2))
                for retain in itertools.combinations(range(size), n)
            )
        )
        assert defects <= size - best
        equal += defects == size - best
        strict += defects < size - best
    return {"equal_to_exact": equal, "strict_lower_bound": strict}


def per_rail(cells, indices, source, check):
    values = tuple(cells[idx] for idx in indices)
    size = len(source)
    stats = Counter()
    exact = defaultdict(list)
    for i in range(len(values) - size + 1):
        window = values[i:i + size]
        defects = modal_defects(source, window)
        if check:
            assert defects == independent_defects(source, window)
        bound = max(defects)
        stats[bound] += 1
        if bound == 0:
            exact[window].append(indices[i] - 1)
    assert stats, "rail has no complete visit window"
    return {"minimum": min(stats), "histogram": stats, "exact": exact}


def panel_edges(names, tables, assignment, arm, allow_forecasts):
    if not allow_forecasts:
        return []
    return [
        (i, j) for i, j in itertools.combinations(range(len(names)), 2)
        if all(
            tables[names[i], arm, rail, clause]["exact"].keys()
            & tables[names[j], arm, rail, clause]["exact"].keys()
            for clause, rail in enumerate(assignment)
        )
    ]


def score(packet, indices, source_by_arm, check=False):
    names = list(packet)
    tables = {
        (name, arm, rail, clause): per_rail(packet[name], indices[name][rail], source, check)
        for name, arm, rail in itertools.product(names, ARM_NAMES, RAILS)
        for clause, source in enumerate(source_by_arm[arm])
    }
    results = {}
    for arm in ARM_NAMES:
        opportunities = []
        for line in source_by_arm[arm]:
            seed_types = set(line[:SEED_WIDTH])
            opportunities.append(sum(token in seed_types for token in line[SEED_WIDTH:]))
        for assignment in (RAILS, RAILS[::-1]):
            key = f"{arm}/{'A-up' if assignment == RAILS else 'B-up'}"
            all_windows = 0
            relaxed_exact = 0
            defect = None
            for name in names:
                a, b = [tables[name, arm, rail, clause] for clause, rail in enumerate(assignment)]
                all_windows += sum(a["histogram"].values()) * sum(b["histogram"].values())
                relaxed_exact += a["histogram"][0] * b["histogram"][0]
                bound = max(a["minimum"], b["minimum"])
                defect = bound if defect is None else min(bound, defect)
            edges = panel_edges(names, tables, assignment, arm,
                                all(opportunities) and sum(opportunities) >= FORECAST_FLOOR)
            results[key] = {
                "pair_placements": all_windows,
                "local_exact_pair_placements": relaxed_exact,
                "edges": [(short_name(names[i]), short_name(names[j])) for i, j in edges],
                "disjoint": maximum_disjoint(edges, len(names)),
                "joint_lower_bound": defect,
                "forecast_opportunities": opportunities,
            }
    summaries = {
        f"{short_name(name)}/{arm}/{rail}/{'AB'[clause]}": {
            "lower_bound_histogram": row["histogram"],
            "exact_starts": sorted(start for starts in row["exact"].values() for start in starts),
        }
        for (name, arm, rail, clause), row in tables.items()
    } if check else None
    packet_score = max(row["disjoint"] for row in results.values())
    minimum_defect = min(row["joint_lower_bound"] for row in results.values())
    return packet_score, minimum_defect, results, summaries


def swap_columns(cells, x, y):
    cells[x:x + 2], cells[y:y + 2] = cells[y:y + 2], cells[x:x + 2]


def is_legal(values):
    return all(a != b for a, b in zip(values[1:], values[2:]))


def columns_orbit(packet, indices):
    starts = list(range(26, min(map(len, packet.values())) - 1, 4))
    candidates = list(zip(starts[::2], starts[1::2]))
    accepted = []
    for x, y in candidates:
        assert all(x in rails["up"] and x + 1 in rails["down"] and y in rails["up"] and y + 1 in rails["down"]
                   for rails in indices.values())
        test = [list(cells) for cells in packet.values()]
        for cells in test:
            swap_columns(cells, x, y)
        changed = any(tuple(cells) != base for cells, base in zip(test, packet.values()))
        if changed and all(map(is_legal, test)):
            accepted.append((x, y))
    return candidates, accepted


def evaluate_orbit(packet, indices, swaps, source_by_arm):
    score_hist = Counter()
    defect_hist = Counter()
    original_multisets = {
        (name, rail): Counter(packet[name][i] for i in indices[name][rail])
        for name, rail in itertools.product(packet, RAILS)
    }
    starts = [i for pair in swaps for i in pair]
    original_columns = Counter(tuple(cells[i:i + 2] for cells in packet.values()) for i in starts)
    seen = set()
    for mask in range(1 << len(swaps)):
        shuffled_list = {name: list(cells) for name, cells in packet.items()}
        reindex = {}
        for bit, (x, y) in enumerate(swaps):
            if mask & (1 << bit):
                reindex.update({x: y, x + 1: y + 1, y: x, y + 1: x + 1})
                for values in shuffled_list.values():
                    swap_columns(values, x, y)
        shuffled = {name: tuple(values) for name, values in shuffled_list.items()}
        for name, values in shuffled.items():
            assert values == tuple(packet[name][reindex.get(i, i)] for i in range(len(values)))
            assert values[:26] == packet[name][:26] and is_legal(values)
        assert Counter(tuple(cells[i:i + 2] for cells in shuffled.values()) for i in starts) == original_columns
        assert all(Counter(shuffled[name][i] for i in indices[name][rail]) == old
                   for (name, rail), old in original_multisets.items())
        fingerprint = tuple(shuffled.values())
        assert fingerprint not in seen
        seen.add(fingerprint)
        hit, loss, _, _ = score(shuffled, indices, source_by_arm)
        score_hist[hit] += 1
        defect_hist[loss] += 1
    return score_hist, defect_hist


def planted_controls(rng, source_by_arm):
    rows = []
    widths = (24, 24, 24, 24, 24, 7)
    blanks = physical_visits(chartless_row_render(widths, [0] * sum(widths)))
    template = {"east1": blanks, "west1": blanks}
    indices = rail_indices(template)
    for arm, assignment, distinct, replicate in itertools.product(ARM_NAMES, (RAILS, RAILS[::-1]),
                                                                    (False, True), range(3)):
        seed = rng.getrandbits(64)
        packet_rng = random.Random(seed)
        lines = source_by_arm[arm]
        a, b = (sorted(set(line)) for line in lines)
        labels = packet_rng.sample(PALETTE, len(a) * 2 + len(b))
        chart_a = dict(zip(a, labels[:len(a)]))
        other_a = dict(zip(a, labels[len(a):2 * len(a)]))
        chart_b = dict(zip(b, labels[2 * len(a):]))
        first = packet_rng.randrange(13)
        if distinct:
            gaps = [tuple(packet_rng.sample(range(13), 2)) for _ in range(2)]
            while gaps[1] == gaps[0]:
                gaps[1] = tuple(packet_rng.sample(range(13), 2))
        else:
            gaps = [(first, first)] * 2
        prefill = []
        for name, gap, chart in (("east1", gaps[0], chart_a),
                                  ("west1", gaps[1], chart_a),
                                  ("west1", gaps[1], other_a)):
            values = [None] * sum(widths)
            values[1] = 66
            for rail, cut, line, key in zip(assignment, gap, lines, (chart, chart_b)):
                for raw, token in zip(indices[name][rail][cut:], line):
                    values[raw] = key[token]
            prefill.append(values)
        fill_matched_background((prefill[0],), packet_rng)
        fill_matched_background(tuple(prefill[1:]), packet_rng)
        rendered = [physical_visits(chartless_row_render(widths, values)) for values in prefill]
        assert [tuple(visit.glyph for visit in panel) for panel in rendered] == list(map(tuple, prefill))
        planted = {"east1": tuple(prefill[0]), "west1": tuple(prefill[1])}
        wrong = {"east1": tuple(prefill[0]), "west1": tuple(prefill[2])}
        key = f"{arm}/{'A-up' if assignment == RAILS else 'B-up'}"
        result = score(planted, indices, source_by_arm, check=True)
        negative = score(wrong, indices, source_by_arm, check=True)
        rows.append({
            "seed": seed, "setting": key, "asynchronous": distinct, "replicate": replicate, "gaps": gaps,
            "planted_pass": result[2][key]["disjoint"] == 1,
            "wrong_pass": negative[0] != 0,
            "minimum_defect": result[1],
            "wrong_minimum_defect": negative[1],
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    rng = random.Random(SEED)
    source_by_arm = sources()
    tiny = validate_small(rng)
    plants = planted_controls(rng, source_by_arm)
    positive = sum(row["planted_pass"] for row in plants)
    wrong = sum(row["wrong_pass"] for row in plants)
    print(f"tiny {tiny}, plants {positive}/24, wrong {wrong}/24", flush=True)
    if args.controls_only:
        return
    assert positive >= 18 and wrong <= 2
    eyes = read_eyes()
    packet, indices = canonical_values(eyes), rail_indices(eyes)
    observed_hit, observed_defect, menu, candidates = score(packet, indices, source_by_arm, check=True)
    print(f"eye matching size {observed_hit}, joint per-rail max lower bound {observed_defect}", flush=True)
    columns, legal_swaps = columns_orbit(packet, indices)
    hist, defects = evaluate_orbit(packet, indices, legal_swaps, source_by_arm)
    denominator = 1 << len(legal_swaps)
    receipt = {
        "utc_start": args.utc,
        "seed": SEED,
        "small_cases": tiny,
        "plants": plants,
        "hit": observed_hit,
        "minimum_joint_lower_bound": observed_defect,
        "settings": menu,
        "per_track_windows": candidates,
        "proposed_raw_column_swaps": columns,
        "legal_raw_column_swaps": legal_swaps,
        "null_matching_size_hist": hist,
        "null_defect_lower_bound_hist": defects,
        "exact_hit_tail": [sum(n for value, n in hist.items() if value >= observed_hit), denominator],
        "descriptive_defect_tail": [sum(n for value, n in defects.items() if value <= observed_defect), denominator],
        "seconds": perf_counter() - start,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "separate.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("exact_hit_tail", "descriptive_defect_tail", "seconds")}))


if __name__ == "__main__":
    main()
