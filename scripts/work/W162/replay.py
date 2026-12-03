"""Replay W162 from explicit positions, atlas Markdown and physical trigram rows."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W162"
BULK = ROOT / "generated/work_W162"
BODY_TO_LONG = dict(zip("E1 W1 E2 W2 E3 W3 E4 W4 E5".split(),
                        "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()))
CUT = dict(zip(BODY_TO_LONG, (24, 24, 24, 5, 9, 5, 20, 20, 20)))


def atlas_markdown():
    note = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    hits = re.findall(r"^\| (P\d+) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)",
                      note.read_text(), re.M)
    assert len(hits) == 18
    return {ident: ((a, range(int(s), int(e))), (b, range(int(t), int(u))))
            for ident, a, s, e, b, t, u in hits}


def physical_bodies():
    csv_path = ROOT / "data/derived/trigrams.csv"
    json_path = ROOT / "data/derived/messages.json"
    packet = json.loads(json_path.read_bytes())["messages"]
    csv_values = defaultdict(list)
    with csv_path.open(newline="") as rows:
        for row in csv.DictReader(rows):
            name, position = row["message"], int(row["index"])
            assert position == len(csv_values[name])
            value = int(row["digits_base5"], 5)
            assert value == int(row["value"])
            csv_values[name].append(value)
    result = {}
    for name, long_name in BODY_TO_LONG.items():
        physical = packet[long_name]["rows"]
        values = []
        seen = set()
        for row in range(0, len(physical), 2):
            upper, lower = physical[row:row+2]
            for column in range(0, max(len(upper), len(lower)), 3):
                for coords in (((row, column), (row, column+1), (row+1, column)),
                               ((row+1, column+2), (row+1, column+1), (row, column+2))):
                    present = [(r, c) for r, c in coords if c < len(physical[r])]
                    if present:
                        assert len(present) == 3 and not seen.intersection(present)
                        seen.update(present)
                        values.append(int("".join(str(physical[r][c]) for r, c in present), 5))
        assert len(seen) == sum(map(len, physical))
        assert values == csv_values[long_name] == packet[long_name]["values"] and values[1] == 66
        result[name] = values[1:]
    return result, hashlib.sha256(csv_path.read_bytes()).hexdigest()


def masks(bodies, geometry, boundary):
    free = {}
    for name, body in bodies.items():
        windows = [cells for row in geometry.values() for current, cells in row if current == name]
        for region, indices in enumerate((range(boundary), range(boundary, len(body)))):
            free[name, region] = tuple(i for i in indices
                                       if CUT[name] <= i < len(body)
                                       and all(i not in window for window in windows))
    return free


def arrow_witnesses(bodies, geometry, active_rows):
    pairs = defaultdict(lambda: defaultdict(set))
    called_arrows = {}
    for ident in active_rows:
        (a, left), (b, right) = geometry[ident]
        aligned = [(bodies[a][i], bodies[b][j]) for i, j in zip(left, right)]
        for (x, y), (v, w) in combinations(aligned, 2):
            assert (x == v) == (y == w)
        repeat = sorted(set(arrow for arrow in aligned if aligned.count(arrow) >= 2))
        called_arrows[ident] = [[x, y, aligned.count((x, y))] for x, y in repeat]
        for arrows in combinations(repeat, 2):
            pairs[a, b][arrows].add(ident)
    return pairs, called_arrows


def postings(bodies, free):
    index = {}
    for key, cells in free.items():
        by_value = defaultdict(tuple)
        for i in cells:
            label = bodies[key[0]][i]
            by_value[label] += (i,)
        index[key] = by_value
    return index


def projection(index, left, right):
    a, b = index.get(left, ()), index.get(right, ())
    count = len(a) + len(b)
    if not a or not b or count < 4:
        return None
    cuts = sorted((*a, *b))
    values = [left if cut in a else right for cut in cuts]
    changes = sum(values[i] != values[i-1] for i in range(1, count))
    pair_probability = Fraction(2 * len(a) * len(b), count * (count - 1))
    expectation = (count - 1) * pair_probability
    return changes - expectation, changes, expectation, list(zip(cuts, values))


def local_candidates(bodies, free, pairs, transformations=None):
    index = postings(bodies, free)
    scored = {}
    for (a, b), alternatives in sorted(pairs.items()):
        for region in (0, 1):
            choices = []
            rename = (transformations or {}).get((a, b, region), {})
            for ((x, y), (v, w)), source_rows in sorted(alternatives.items()):
                left = projection(index[a, region], x, v)
                if left is not None:
                    right = projection(index[b, region], rename.get(y, y), rename.get(w, w))
                    if right is not None:
                        choices.append((((x, y), (v, w)), source_rows, left, right))
            if choices:
                scored[a, b, region] = choices
    return scored


def centered_by_comparison(value, scores):
    if len(scores) == 1:
        return Fraction(0)
    numerator = sum(other < value for other in scores) - sum(other > value for other in scores)
    return Fraction(numerator, 2 * (len(scores) - 1))


def pooled(scored, collect=False):
    region_values, witnesses = defaultdict(list), []
    for (a, b, region), cases in scored.items():
        local = []
        left_scores, right_scores = [c[2][0] for c in cases], [c[3][0] for c in cases]
        for arrows, source_rows, left, right in cases:
            x = centered_by_comparison(left[0], left_scores)
            y = centered_by_comparison(right[0], right_scores)
            local.append(x * y)
            if collect:
                witness = {"bodies": [a, b], "region": region, "arrows": [list(z) for z in arrows],
                           "atlas_rows": sorted(source_rows)}
                for leg, score, rank in (("source", left, x), ("target", right, y)):
                    excess, changes, expectation, cells = score
                    witness[leg] = {"positions": [list(z) for z in cells], "changes": changes,
                                    "expectation": str(expectation), "excess": str(excess),
                                    "rank": str(rank)}
                witnesses.append(witness)
        region_values[a, b].append(sum(local) / len(local))
    pair_values = [sum(regions) / len(regions) for regions in region_values.values()]
    return (sum(pair_values) / len(pair_values) if pair_values else None), witnesses


def bounded_reference():
    total = 0
    for n in range(2, 13):
        for a in range(1, n):
            changes = []
            for ones in combinations(range(n), a):
                binary = [i in ones for i in range(n)]
                changes.append(sum(x != y for x, y in zip(binary, binary[1:])))
            assert Fraction(sum(changes), len(changes)) == Fraction(2*a*(n-a), n)
            total += len(changes)
    return total


def stratum_ids(scored):
    return {key: tuple(case[0] for case in cases) for key, cases in scored.items()}


def validate_case(header, draw_iter, geometry, summary, eyes):
    bodies = header["bodies"]
    free = masks(bodies, geometry, 60)
    pairs, repeat_arrows = arrow_witnesses(bodies, geometry, header["active_rows"])
    baseline = local_candidates(bodies, free, pairs)
    observed, witnesses = pooled(baseline, collect=True)
    assert str(observed) == header["observed"] == summary["observed"]
    if eyes:
        assert repeat_arrows == eyes["supported_arrows"]
        assert witnesses == eyes["regional_witnesses"]
    ids = stratum_ids(baseline)
    unique = defaultdict(set)
    for (a, b, _), arrows in ids.items():
        unique[a, b].update(arrows)
    max_disjoint = max((len(unique[a])+len(unique[b])
                        for a, b in combinations(unique, 2) if not set(a).intersection(b)), default=0)
    assert sum(map(len, unique.values())) == summary["distinct_transports"]
    assert sum(map(len, ids.values())) == summary["regional_transports"]
    assert max_disjoint == summary["disjoint_support"]
    groups, fixed = segment_margins(bodies, free)
    count_groups = recipient_groups(bodies, free, geometry, repeat_arrows)
    greater_equal = [0, 0]
    distinct = [set(), set()]
    largest_attempt = 0
    for k in range(summary["completed_draws"]):
        draw = next(draw_iter)
        assert draw["draw"] == k
        maps = {(a, b, region): dict(items) for a, b, region, items in draw["map"]}
        assert set(maps) == set(count_groups)
        for key, mapping in maps.items():
            groups_for_map = count_groups[key]
            assert set(mapping) == set().union(*groups_for_map)
            for group in groups_for_map:
                assert {mapping[glyph] for glyph in group} == group
        validate_segment_draw(bodies, draw["segment"], groups, fixed)
        assert set(draw["attempts"]) == set(bodies) and all(1 <= n <= 10_000 for n in draw["attempts"].values())
        largest_attempt = max(largest_attempt, *draw["attempts"].values())
        outcome = [local_candidates(bodies, free, pairs, maps),
                   local_candidates(draw["segment"], free, pairs)]
        for arm, field in enumerate(("map_score", "segment_score")):
            assert stratum_ids(outcome[arm]) == ids
            statistic = pooled(outcome[arm])[0]
            assert str(statistic) == draw[field]
            distinct[arm].add(statistic)
            if observed is not None:
                greater_equal[arm] += statistic >= observed
    if summary["completed_draws"] < 399:
        assert next(draw_iter)["cap"]
    expected_tails = [count + 1 if observed is not None and summary["completed_draws"] == 399
                      else None for count in greater_equal]
    assert summary["tails_over_400"] == expected_tails
    enough = max_disjoint >= 8 if eyes else sum(map(len, unique.values())) >= 8
    assert summary["flag"] == (enough and observed > 0 and all(p <= 20 for p in expected_tails
                                                            if p is not None)
                               and None not in expected_tails)
    return {
        "label": summary["label"], "position_witnesses": len(witnesses),
        "valid_draw_pairs": summary["completed_draws"], "distinct_null_statistics": list(map(len, distinct)),
        "max_attempt": largest_attempt,
    }


def recipient_groups(bodies, free, geometry, repeat_arrows):
    unique = defaultdict(set)
    for ident, arrows in repeat_arrows.items():
        a, b = (name for name, _ in geometry[ident])
        unique[a, b].update(y for _, y, _ in arrows)
    result = {}
    for (a, b), images in unique.items():
        for region in (0, 1):
            counts = Counter(bodies[b][i] for i in free[b, region])
            result[a, b, region] = [{y for y in images if min(counts[y], 3) == count}
                                     for count in (1, 2, 3)]
    return result


def segment_margins(bodies, free):
    groups = defaultdict(list)
    fixed = {}
    for name, body in bodies.items():
        used = set()
        for region in (0, 1):
            current = []
            for i in free[name, region]:
                if current and current[-1] + 1 != i:
                    groups[name].append(tuple(current))
                    current.clear()
                current.append(i)
                used.add(i)
            if current:
                groups[name].append(tuple(current))
        fixed[name] = set(range(len(body))) - used
    return groups, fixed


def validate_segment_draw(baseline, shuffled, groups, fixed):
    assert set(baseline) == set(shuffled)
    for name, body in shuffled.items():
        original = baseline[name]
        assert len(body) == len(original)
        assert not any(body[i] == body[i-1] for i in range(1, len(body)))
        assert all(body[i] == original[i] for i in fixed[name])
        for segment in groups[name]:
            assert Counter(body[i] for i in segment) == Counter(original[i] for i in segment)


def validate_twin(first, second, geometry):
    assert first["active_rows"] == second["active_rows"]
    (a, left), (b, right) = geometry[first["active_rows"][0]]
    for name, cells in ((a, left), (b, right)):
        positive, ordinary = first["bodies"][name], second["bodies"][name]
        assert all(positive[i] == ordinary[i] for i in cells)
        counts = Counter(positive[i] for i in cells)
        roles = [positive[i] for i in cells if counts[positive[i]] == 2][:6]
        assert len(set(roles)) == 6
        free = masks(first["bodies"], geometry, 60)
        role_positions = [i for r in (0, 1) for i in free[name, r] if positive[i] in roles]
        assert len(role_positions) == 12
        role_set = set(role_positions)
        assert all(positive[i] == ordinary[i] for i in range(len(positive)) if i not in role_set)
        assert Counter(positive[i] for i in role_positions) == Counter(ordinary[i] for i in role_positions)
        known_pattern = [roles.index(positive[i]) for i in role_positions]
        assert "".join(map(str, known_pattern)) in ("012031425354", "453524130210")
        for body in (positive, ordinary):
            assert all(body[i] != body[i-1] for i in range(1, len(body)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("synthetic", "eyes"))
    stage = parser.parse_args().stage
    tick = perf_counter()
    geometry = atlas_markdown()
    original = json.loads((OUT / f"{stage}.json").read_bytes())
    eye = original if stage == "eyes" else None
    summaries = [original["case"]] if eye else original["cases"]
    csv_sha = None
    authored_positive = None
    checks = []
    with gzip.open(BULK / f"{stage}_null_draws.jsonl.gz", "rt") as handle:
        lines = map(json.loads, handle)
        for summary in summaries:
            header = next(lines)
            assert header["case"] == summary["label"]
            if eye:
                physical, csv_sha = physical_bodies()
                assert header["bodies"] == physical
            elif summary["arm"] == "positive":
                authored_positive = header
            else:
                validate_twin(authored_positive, header, geometry)
            checks.append(validate_case(header, lines, geometry, summary, eye))
        assert next(lines, None) is None
    result = {
        "stage": stage, "cases": checks, "tiny_binary_orders": bounded_reference(),
        "physical_positions": 1036 if eye else 0, "trigrams_csv_sha256": csv_sha,
        "utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        "seconds": round(perf_counter() - tick, 6),
    }
    (OUT / f"{stage}_replay.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
