"""Rotation and cycle-capacity refutations across two quote branches."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from random import Random
from time import perf_counter, process_time

import replay
from screen import HEAD, LETTERS, MOD, PANELS, RESULTS, TAILS, read_eyes
from unknown_cycles import PROFILES, advance, align, check, encode_panel, passes, supplied_forward


CPU_CAP = 1200


def residue_groups(component):
    groups = {-1: [offset for _, offset in component["glyph_offsets"]]}
    groups.update({i: [offset for _, offset in offsets] for i, offsets in component["chart_offsets"]})
    return groups


def shifts(left, right, length):
    forbidden = {(x - y) % length for key in left.keys() & right.keys()
                 for x in left[key] for y in right[key]}
    return set(range(length)) - forbidden


def direct_shifts(left, right, length):
    fixed = {name: {offset % length for offset in values} for name, values in left.items()}
    return {delta for delta in range(length) if all(
        residues.isdisjoint((offset + delta) % length for offset in right.get(name, ()))
        for name, residues in fixed.items()
    )}


def rotations_mask(offsets):
    return sum(1 << x for x in offsets)


def sum_mask(a, b, mod):
    full = (1 << mod) - 1
    na, nb = bin(a).count("1"), bin(b).count("1")
    if na + nb > mod:
        return full
    if na > nb:
        a, b = b, a
    result = 0
    while a and result != full:
        bit = a & -a
        shift = bit.bit_length() - 1
        result |= ((b << shift) | (b >> (mod - shift))) & full
        a ^= bit
    return result


def path_test(groups, length, direct=False):
    count = len(groups)
    if direct:
        domains = {(i, j): direct_shifts(a, b, length)
                   for i, a in enumerate(groups) for j, b in enumerate(groups) if i != j}
    else:
        domains = {(i, j): rotations_mask(shifts(a, b, length))
                   for i, a in enumerate(groups) for j, b in enumerate(groups) if i != j}
    if not all(domains.values()):
        return "shift_pair"
    changed = True
    while changed:
        changed = False
        for i, j, k in permutations(range(count), 3):
            ij, jk, ik = domains[i, j], domains[j, k], domains[i, k]
            if direct:
                supported = {(x + y) % length for x in ij for y in jk}
            else:
                supported = sum_mask(ij, jk, length)
            new = ik & supported
            if not new:
                return "shift_triangle"
            if new != ik:
                domains[i, k] = new
                changed = True
    return "compatible"


def excessive_clique(groups, periods, degree):
    minimum = list(map(min, periods))
    if sum(minimum) <= degree:
        return ()
    neighbors = [set() for _ in groups]
    for i, j in combinations(range(len(groups)), 2):
        if not any(shifts(groups[i], groups[j], m) for m in periods[i] & periods[j]):
            neighbors[i].add(j)
            neighbors[j].add(i)

    def search(available, spare):
        if spare < 0:
            return ()
        if sum(minimum[i] for i in available) <= spare:
            return None
        remaining = set(available)
        for i in sorted(available, key=lambda x: (-minimum[x], x)):
            remaining.remove(i)
            more = search(remaining & neighbors[i], spare - minimum[i])
            if more is not None:
                return (i,) + more
        return None

    clique = search(set(range(len(groups))), degree)
    if clique is None:
        return ()
    assert sum(minimum[i] for i in clique) > degree
    for i, j in combinations(clique, 2):
        assert all(not direct_shifts(groups[i], groups[j], m) for m in periods[i] & periods[j])
    return clique


def grade(rows, degree=MOD, direct=False):
    components = check(rows, degree)
    single_ok, arbitrary_ok = passes(components, degree)
    groups = list(map(residue_groups, components))
    periods = [set(part["lengths"]) for part in components]
    single = path_test(groups, degree) if single_ok else "period"
    if single not in ("period", "compatible") or (direct and single_ok):
        assert single == path_test(groups, degree, direct=True)
    if not arbitrary_ok:
        arbitrary = "period"
    else:
        arbitrary = "compatible" if not excessive_clique(groups, periods, degree) else "capacity"
    return single, arbitrary


def source_positions(start, gap, tail):
    end = start + len(HEAD)
    return (*range(start, end), *range(end + gap, end + gap + len(tail)))


def supplied_controls():
    cases = []
    for k in range(24):
        seed = 20261203802 + k
        rng = Random(seed)
        profile = PROFILES[k % 4]
        forward = supplied_forward(profile, rng)
        start = 7 * k % 25
        gaps = (11 * k % 25, 14 * k % 25)
        issues = (k // 4 % 2, (k // 4 + k) % 2)
        rows = []
        for gap, issue in zip(gaps, issues):
            tail = TAILS[issue]
            row = encode_panel(forward, source_positions(start, gap, tail), HEAD + tail, rng)
            slots = tuple(advance(glyph, time, forward) for time, glyph, _ in row)
            assert replay.pairwise_consistent(HEAD + tail, slots)
            rows.append(row)
        single, arbitrary = grade(rows, direct=True)
        assert arbitrary == "compatible"
        assert profile != (MOD,) or single == "compatible"
        cases.append({"seed": seed, "profile": profile, "start": start, "gaps": gaps, "issues": issues,
                      "single": single, "arbitrary": arbitrary})
    return cases


def brute_joint(rows, degree):
    single = arbitrary = False
    for key in permutations(range(degree)):
        if not all(replay.pairwise_consistent(tuple(letter for _, _, letter in row),
                                             tuple(advance(glyph, t, key) for t, glyph, _ in row)) for row in rows):
            continue
        arbitrary = True
        if len({advance(0, t, key) for t in range(degree)}) == degree:
            single = True
            break
    return single, arbitrary


def verify_toys():
    counts = Counter()
    for k in range(128):
        rng = Random(20261203902 + k)
        degree = 2 + k // 2 % 5
        forward = supplied_forward((degree,), rng)
        rows = []
        for _ in range(2):
            length = rng.randrange(3, 8)
            positions = sorted(rng.sample(range(15), length))
            text = rng.choices(LETTERS[:min(degree, 3)], k=length)
            if k % 2 == 0:
                row = encode_panel(forward, positions, text, rng)
            else:
                row = tuple(zip(positions, rng.choices(range(degree), k=length), text))
            rows.append(row)
        actual = brute_joint(rows, degree)
        grade_out = grade(rows, degree, direct=True)
        possible = tuple(out == "compatible" for out in grade_out)
        assert all(not truth or admitted for truth, admitted in zip(actual, possible))
        counts[f"{actual} -> {possible}"] += 1
    successor = (((0, 0, "A"), (1, 1, "A")), ((0, 2, "A"), (1, 1, "A")))
    for row in successor:
        assert grade((row,), 5) == ("compatible", "compatible")
    assert grade(successor, 5) == ("period", "period")
    assert brute_joint(successor, 5) == (False, False)

    capacity = (tuple(zip((0, 1, 2, 4, 5, 6, 7, 9), (0, 1, 2, 0, 3, 4, 5, 3), "AAAABBBB")),)
    assert passes(check(capacity, 6), 6) == (False, True)
    assert grade(capacity, 6) == ("period", "capacity")
    assert brute_joint(capacity, 6) == (False, False)

    triangle = (tuple(zip((0, 2, 4, 6, 8, 10), range(6), "AABBCC")),)
    assert passes(check(triangle, 6), 6) == (True, True)
    assert grade(triangle, 6)[0] == "shift_triangle"
    assert not brute_joint(triangle, 6)[0]
    return dict(counts)


def forecast_trace(row):
    anchor = {letter: (time, glyph) for time, glyph, letter in row[:len(HEAD)][::-1]}
    return tuple((*anchor[letter], time, glyph) for time, glyph, letter in row[len(HEAD):] if letter in anchor)


def placements(eyes):
    receipt = json.loads((RESULTS / "unknown_cycles.json").read_text())
    grouped = defaultdict(dict)
    for (start, gap, issue), arms in receipt["survivors"]:
        for label in arms[1]:
            index = PANELS.index(label)
            row = align(eyes[index], start, gap, TAILS[issue])
            prefix = eyes[index][:row[-1][0] + 1]
            key = gap, issue, prefix
            if key not in grouped[start]:
                grouped[start][key] = {"panels": [], "row": row, "trace": forecast_trace(row)}
            grouped[start][key]["panels"].append(label)
    return grouped


def summarise_stage(counter, grades):
    for name, status in zip(("single", "arbitrary"), grades):
        counter[f"{name}_{status}"] += 1


def main():
    clock, cpu = perf_counter(), process_time()
    synthetic = supplied_controls()
    toy = verify_toys()
    eyes, _ = read_eyes()
    group = placements(eyes)
    individual, reports = Counter(), defaultdict(Counter)
    survivors = defaultdict(set)
    cases = defaultdict(list)
    capped = False
    for start, rows in sorted(group.items()):
        individual_grade = {key: grade((value["row"],)) for key, value in rows.items()}
        for key, result in individual_grade.items():
            summarise_stage(individual, result)
            if start < 2 and key[0] == 0:
                cases["original_individual"].append([start, key[:2], rows[key]["panels"], result])
        for first, second in combinations(rows, 2):
            if process_time() - cpu > CPU_CAP:
                capped = True
                break
            a, b = rows[first], rows[second]
            agap, aissue, aprefix = first
            bgap, bissue, bprefix = second
            extent = min(len(aprefix), len(bprefix))
            if aprefix[:extent] == bprefix[:extent] or a["trace"] == b["trace"]:
                continue
            assert set(a["panels"]).isdisjoint(b["panels"])
            subsets = ["all_pairs", "same_issue" if aissue == bissue else "mixed_issues"]
            if agap == bgap and aissue == bissue:
                subsets.append("same_issue_and_gap")
            if start < 2 and agap == bgap == 0:
                subsets.append("original_anchors")
            if all(individual_grade[key][1] == "compatible" for key in (first, second)):
                outcome = grade((a["row"], b["row"]))
                assert outcome[0] != "compatible" or all(
                    individual_grade[key][0] == "compatible" for key in (first, second))
            else:
                outcome = (
                    "individual" if any(individual_grade[key][0] != "compatible" for key in (first, second)) else
                    grade((a["row"], b["row"]))[0],
                    "individual",
                )
            trace = tuple(sorted((a["trace"], b["trace"])))
            for name in subsets:
                summarise_stage(reports[name], outcome)
                for arm, status in enumerate(outcome):
                    if status == "compatible":
                        survivors[name, arm].add(trace)
            if "original_anchors" in subsets or (aissue != bissue and "compatible" in outcome):
                cases["notable_pairs"].append([start, first[:2], a["panels"], second[:2], b["panels"], outcome])
        if capped:
            break
    output = {"synthetic": synthetic, "toy": toy, "individual": dict(individual), "pair_counts": reports,
              "deduplicated_pair_survivors": [[name, arm, len(values)] for (name, arm), values in survivors.items()],
              "cases": cases, "capped": capped, "seconds": perf_counter() - clock, "cpu": process_time() - cpu}
    (RESULTS / "shared_cycles.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({key: output[key] for key in ("toy", "individual", "pair_counts", "capped", "seconds")}))
    print("deduplicated pair survivors", output["deduplicated_pair_survivors"])


if __name__ == "__main__":
    main()
