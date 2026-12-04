"""W299 rank null and exact geometric opportunity for two-pair positive controls."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from random import Random
import sys
from time import perf_counter

import screen
import replay

sys.path.insert(0, str(screen.ROOT / "scripts/work/W221"))
import geometry

MOD = 83
RANK_SEED = 2990083
RANK_DRAWS = 399
CAP = 10_000
UNKNOWN = {"capped", "translation_unsat_unverified"}


def rank_null(atlas, bodies):
    rng = Random(RANK_SEED)
    results = []
    primary_atlas = screen.framing.passages({})
    names = [glyph for glyph in range(MOD) if glyph != 66]
    for _ in range(RANK_DRAWS):
        permutation = dict(zip(names, rng.sample(names, len(names))))
        permutation[66] = 66
        assert set(permutation) == set(permutation.values()) == set(range(MOD))
        packet = {panel: tuple(map(permutation.__getitem__, body)) for panel, body in bodies.items()}
        assert all(new[0] == 66 and replay.kernel(bodies[panel]) == replay.kernel(new)
                   for panel, new in packet.items())
        detail = screen.grade(screen.prepared_menu(primary_atlas, packet), screen.HOLDS, detail=True)
        independent = replay.prepare(atlas, packet, screen.HEADS, screen.HOLDS)
        actual, _, _ = replay.menu(independent, screen.HOLDS)
        assert all(value == detail[k] for k, value in actual.items())
        mixed_trained = sum(group["training"] for k, group in detail["counts"].items() if k[-2:] in screen.MIXED)
        same_trained = sum(group["training"] for k, group in detail["counts"].items() if k[-2:] not in screen.MIXED)
        assert len(independent) == mixed_trained + same_trained
        passed_legs = sum(row["probes"][i]["training"] for row in detail["rows"] for i in range(4))
        results.append(dict(actual, mixed_trained=mixed_trained, same_trained=same_trained, trained_legs=passed_legs))
    eye_score = replay.load("primary.json")["eyes"]["score"]
    tail = 1 + sum(r["score"] >= eye_score for r in results)
    return {"seed": RANK_SEED, "draws": results, "tail": [tail, 1 + RANK_DRAWS]}


def inequality_pairs(nodes, label):
    return [(u, 0, v, 0, label) for u, v in combinations(nodes, 2)]


def solve(nodes, equality, inequality):
    status, names, branches = geometry.solve(sorted(nodes), equality, inequality, MOD, CAP)
    if status == "translation_unsat":
        status = "translation_unsat_unverified"
    return status, names, branches


def rank_embedding(legs, bodies):
    """One common permutation for the supplied set of legs."""
    image = {66}
    charts = set()
    edges = []
    for panel, start, word in legs:
        read = bodies[panel][start:start + len(word)]
        assert len(read) == len(word)
        for i, (c, raw) in enumerate(zip(word, read), start):
            chart = (panel, c)
            charts.add(chart)
            image.add(raw)
            edges.append((chart, ("raw", raw), i))
    labels = [("raw", raw) for raw in sorted(image)]
    distinct = inequality_pairs(labels, "raw_collision")
    for panel, _, _ in legs:
        distinct.extend(inequality_pairs(sorted(c for c in charts if c[0] == panel), "letter_collision"))
    status, names, branches = solve(charts | set(labels), edges, distinct)
    if names is None:
        return status, branches, None
    shift = 66 - names["raw", 66]
    permutation = {raw: (names["raw", raw] + shift) % MOD for raw in image}
    leftover_src = sorted(set(range(MOD)) - permutation.keys())
    leftover_dst = sorted(set(range(MOD)) - set(permutation.values()))
    permutation.update(zip(leftover_src, leftover_dst))
    assert permutation[66] == 66 and set(permutation) == set(permutation.values()) == set(range(MOD))
    witnesses = {}
    for panel, start, word in legs:
        new = tuple(permutation[glyph] for glyph in bodies[panel])
        assert replay.kernel(new) == replay.kernel(bodies[panel])
        chart = {c: (names[panel, c] + shift) % MOD for c in set(word)}
        assert len(set(chart.values())) == len(chart)
        assert all(new[t] == (chart[c] + t) % MOD for t, c in enumerate(word, start))
        witnesses[panel] = (new, word, chart, start)
    return status, branches, witnesses


def atlas_embedding(leg, body, intervals):
    panel, start, word = leg
    end = start + len(word)
    changed = set(range(start, end))
    for a, b in intervals:
        changed.update(range(a, b))
    assert min(changed) >= 24
    fixed = ("fixed", 0)
    positions = {t: ("cell", t) for t in changed}
    letters = {c: ("letter", c) for c in set(word)}
    equality = [(letters[c], positions[t], t) for t, c in enumerate(word, start)]
    inequality = inequality_pairs(sorted(letters.values()), "letter_collision")
    for a, b in intervals:
        # Repeated classes constrain equality. Only one representative of each class
        # is needed for inequalities because its class is already joined.
        classes = defaultdict(list)
        for t in range(a, b):
            classes[body[t]].append(positions[t])
        equality.extend((group[0], vertex, 0) for group in classes.values() for vertex in group[1:])
        inequality.extend(inequality_pairs([group[0] for group in classes.values()], "core_collision"))
    for i, j in zip(range(len(body) - 1), range(1, len(body))):
        if i not in positions and j not in positions:
            continue
        left = (positions[i], 0) if i in positions else (fixed, body[i])
        right = (positions[j], 0) if j in positions else (fixed, body[j])
        inequality.append((*left, *right, "adjacent_collision"))
    nodes = set(positions.values()) | set(letters.values()) | {fixed}
    status, names, branches = solve(nodes, equality, inequality)
    if names is None:
        return status, branches, None
    shift = -names[fixed]
    new = tuple((names[positions[t]] + shift) % MOD if t in positions else glyph for t, glyph in enumerate(body))
    chart = {c: (names[node] + shift) % MOD for c, node in letters.items()}
    assert len(set(chart.values())) == len(chart)
    assert all(new[t] == (chart[c] + t) % MOD for t, c in enumerate(word, start))
    assert all(new[t] == glyph for t, glyph in enumerate(body) if t not in changed)
    for a, b in intervals:
        assert replay.kernel(new[a:b]) == replay.kernel(body[a:b])
    return status, branches, {panel: (new, word, chart, start)}


def menu_cases(atlas, bodies):
    cases = {}
    for row, offset, spelling, order in product(atlas, (0, 4), screen.SPELLINGS, screen.ORDERS):
        legs = [(panel, begin + offset, screen.HEADS[spelling][v] + screen.HOLDS[v])
                for (panel, begin, _), v in zip(atlas[row], order)]
        if all(start + len(word) <= len(bodies[panel]) for panel, start, word in legs):
            cases[row, offset, spelling, order] = tuple(legs)
    return cases


def packet_replay(bodies, old_shapes, panels):
    observed = {}
    for panel, body in bodies.items():
        layout = old_shapes[panel]
        # Transfer each rank to the three independent eye cells of its known panel.
        values = (layout[0][2],) + body
        assert len(values) == len(layout)
        drawn = {}
        for glyph, (coordinates, _, _) in zip(values, layout):
            assert all(site not in drawn for site in coordinates)
            drawn.update(zip(coordinates, replay.physical.base5(glyph)))
        observed[panel] = [(xyz, tuple(drawn[coord] for coord in xyz), glyph)
                           for xyz, _, glyph in layout]
        assert tuple(map(replay.read_observed, observed[panel])) == values
    for panel, (_, word, chart, start) in panels.items():
        replay.replay_word(word, chart, start, 1, observed[panel], Counter(), "geometry")
    return sum(len(x[1]) for x in panels.values())


def test_carrier(atlas, bodies, frames, selection, witnesses):
    packet = dict(bodies, **{panel: value[0] for panel, value in witnesses.items()})
    for panel, new in packet.items():
        assert len(bodies[panel]) == len(new) and new[0] == 66
        assert all(x != y for x, y in zip(new, new[1:]))
    for legs in atlas.values():
        for panel, a, b in legs:
            assert replay.kernel(packet[panel][a:b]) == replay.kernel(bodies[panel][a:b])
    count = packet_replay(packet, frames, witnesses)
    primary = screen.prepared_menu(screen.framing.passages({}), packet)
    independent = replay.prepare(atlas, packet, screen.HEADS, screen.HOLDS)
    score = screen.grade(primary, screen.HOLDS, detail=True)
    check, _, qualified = replay.menu(independent, screen.HOLDS)
    assert check["score"] == score["score"] and score["score"] >= 2
    for row, offset, spelling, order in selection:
        assert (row, offset, spelling, 1, order) in qualified
    draws = list(screen.null_holds())
    scored_nulls = screen.score_nulls(primary, draws)
    assert scored_nulls == [replay.menu(independent, d)[0] for d in draws]
    exceeding = sum(s["score"] >= score["score"] for s in scored_nulls)
    return {"selection": selection, "score": score["score"], "tail": [1 + exceeding, 1 + len(draws)],
            "physical_excerpt_cells": count,
            "delta_cells": {panel: sum(a != b for a, b in zip(packet[panel], old)) for panel, old in bodies.items()},
            "body_sha256": {panel: sha256(bytes(body)).hexdigest() for panel, body in packet.items()}}


def combined_status(statuses):
    if all(s == "feasible" for s in statuses):
        return "feasible"
    if any(s != "feasible" and s not in UNKNOWN for s in statuses):
        return "structurally_impossible"
    return "unknown"


def opportunity(atlas, bodies, frames):
    intervals = defaultdict(set)
    for legs in atlas.values():
        for panel, a, b in legs:
            intervals[panel].add((a, b))
    cases = menu_cases(atlas, bodies)
    unique = sorted({leg for legs in cases.values() for leg in legs})
    bank = {"panel": {}, "atlas": {}}
    for leg in unique:
        panel = leg[0]
        bank["panel"][leg] = rank_embedding((leg,), bodies)
        bank["atlas"][leg] = atlas_embedding(leg, bodies[panel], sorted(intervals[panel]))
    assignments = {}
    selections = {}
    sample = {}
    global_summary = Counter()
    max_global_branches = 0
    for envelope, possibilities in bank.items():
        by_modes = defaultdict(Counter)
        mixed = []
        for identity, legs in cases.items():
            is_mixed = identity[-1] in screen.MIXED
            status = combined_status([possibilities[leg][0] for leg in legs])
            by_modes["mixed" if is_mixed else "same"][status] += 1
            if is_mixed and status != "structurally_impossible":
                mixed.append((identity, status))
        assignments[envelope] = by_modes
        selected = Counter()
        sample[envelope] = []
        if envelope == "panel":
            sample["global"] = []
        for (one, status_one), (two, status_two) in combinations(sorted(mixed), 2):
            legs = cases[one] + cases[two]
            if len({leg[0] for leg in legs}) != 4:
                continue
            if "unknown" in (status_one, status_two):
                selected["unknown"] += 1
                if envelope == "panel":
                    global_summary["unknown"] += 1
                continue
            selected["feasible"] += 1
            selection = (one, two)
            if len(sample[envelope]) < 8:
                witness = {panel: value for leg in legs for panel, value in possibilities[leg][2].items()}
                sample[envelope].append(test_carrier(atlas, bodies, frames, selection, witness))
            if envelope == "panel":
                code, branches, global_carriers = rank_embedding(legs, bodies)
                global_summary[code] += 1
                max_global_branches = max(max_global_branches, branches)
                if global_carriers is not None and len(sample["global"]) < 8:
                    sample["global"].append(test_carrier(atlas, bodies, frames, selection, global_carriers))
        # Count all candidate disjoint selections, including ones eliminated by a leg.
        total = sum(len({leg[0] for leg in cases[a] + cases[b]}) == 4
                    for a, b in combinations(sorted(k for k in cases if k[-1] in screen.MIXED), 2))
        selected["structurally_impossible"] = total - selected["feasible"] - selected["unknown"]
        selections[envelope] = selected
    global_summary["via_panel_impossible"] = selections["panel"]["structurally_impossible"]
    return {"leg_counts": {key: Counter(result[0] for result in cases.values()) for key, cases in bank.items()},
            "max_branches": dict({key: max(result[1] for result in cases.values()) for key, cases in bank.items()},
                                 global_rank=max_global_branches),
            "counts_by_assignment": assignments, "selections": selections, "common_rank_selections": global_summary,
            "provided_packets": sample,
            "leg_checks": [[panel, start, word, bank["panel"][panel, start, word][:2],
                            bank["atlas"][panel, start, word][:2]] for panel, start, word in unique]}


def main():
    started = perf_counter()
    atlas, bodies, frames = replay.physical.load_frames()
    placement = opportunity(atlas, bodies, frames)
    nulls = rank_null(atlas, bodies)
    result = {"opportunity": placement, "rank_null": nulls, "wall_seconds": perf_counter() - started}
    (replay.OUT / "geometry.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"leg_counts": placement["leg_counts"], "selections": placement["selections"],
           "common_rank": placement["common_rank_selections"], "rank_tail": nulls["tail"],
           "ranks_with_training": sum(row["trained_legs"] > 0 for row in nulls["draws"]),
           "seconds": result["wall_seconds"]})


if __name__ == "__main__":
    main()
