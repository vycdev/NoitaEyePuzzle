"""Replay subwindow rejection under union-only copying and no-double sampling."""

import hashlib
import json
import random
import signal
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

import registration as reg
from registration_replay import (coordinate_edges, has_direct, replay_setting, wire_by_source_slot)
from subwindows import candidate_rows, count_unique_source
from subwindows_replay import master_for, raw_by_rival, symbolic_words
from scripts.work.W103.replay import certify_added, forward_triples, reencode, replay_stages


START = 2026120360000
TITLE = "### Follow-up 7 — Stress candidate registrations with less copying and no adjacent repeats\n"


def independent_rows():
    for pair, i, edges in raw_by_rival():
        group = tuple(b - a for a, b, _ in pair)
        yield pair, i, group, not has_direct(edges, symbolic_words(master_for(group)))


def choose_groups(catalog):
    groups = defaultdict(lambda: defaultdict(list))
    for pair, i, group, clean in catalog:
        if clean:
            groups[group][i].append(pair)
    selected = []
    for group, contenders in sorted(groups.items()):
        if len(contenders) == 3:
            menu = [(i, min(pairs, key=lambda pair: (
                sum(w[2] for w in pair), -count_unique_source(pair), pair)))
                    for i, pairs in sorted(contenders.items())]
            selected.append((group, menu))
    return selected


def copied_positions(menu):
    copied = {}
    for _, pair in menu:
        for row, (a, b, width) in enumerate(pair, 1):
            for k in range(width):
                assert copied.setdefault((row, b + k), (0, a + k)) == (0, a + k)
    return copied


def symbolic_check(menu, copied):
    rows = [[tuple((*copied.get((row, pos), (row, pos)), axis) for axis in range(3))
             for pos in range(reg.SIZE)] for row in range(3)]
    raw = [word for row, period in zip(rows, reg.PERIODS) for word in reg.weave(row, period)]
    names = {word: label for label, word in enumerate(sorted(set(raw)))}
    aliases = [names[word] for word in raw]
    verify_raw = [word for row, period in zip(rows, reg.PERIODS) for word in forward_triples(row, period)]
    assert raw == verify_raw
    result = []
    for i, pair in menu:
        periods, shift = reg.MENU[i]
        unique = [list(range(r * reg.SIZE, (r + 1) * reg.SIZE)) for r in range(3)]
        wires = [reg.inverse_slots(row, period) for row, period in zip(unique, periods)]
        all_edges = tuple(edge for n, span in enumerate(pair, 1)
                          for edge in reg.ties(wires, span, n, shift))
        clean = not reg.direct_pairs(all_edges, aliases)
        independent = [wire_by_source_slot(row, period) for row, period in zip(unique, periods)]
        parallel = [(a, b, 1 << u) for n, span in enumerate(pair, 1)
                    for (a, u), (b, v) in coordinate_edges(independent, span, n, shift) if u == v]
        assert not has_direct(parallel)
        assert clean == (not has_direct(parallel, aliases))
        if clean:
            result.append(i)
    return result


def make_plant(seed, copied):
    rng = random.Random(seed)
    cube = list(product(range(5), repeat=3))
    bank = rng.sample(cube, 27)
    raw = [[rng.choice(bank) for _ in range(reg.SIZE)] for _ in reg.PERIODS]
    for (row, pos), (anchor, index) in copied.items():
        raw[row][pos] = raw[anchor][index]
    source = tuple(map(tuple, raw))
    woven = tuple(reg.weave(row, period) for row, period in zip(source, reg.PERIODS))
    used = set().union(*map(set, woven))
    chart = sorted(used) + rng.sample([word for word in cube if word not in used], 83 - len(used))
    rng.shuffle(chart)
    labels = {word: label for label, word in enumerate(chart)}
    return chart, tuple(tuple(labels[word] for word in row) for row in woven)


def verify_plant(seed, copied, rows, chart):
    rng = random.Random(seed)
    cube = list(product(range(5), repeat=3))
    bank = rng.sample(cube, 27)
    randomized = {(r, p): bank[rng.randrange(27)] for r, p in product(range(3), range(reg.SIZE))}
    source = [tuple(randomized[copied.get((r, p), (r, p))] for p in range(reg.SIZE))
              for r in range(3)]
    raw = [forward_triples(row, period) for row, period in zip(source, reg.PERIODS)]
    used = set().union(*map(set, raw))
    expected = sorted(used) + rng.sample(sorted(set(cube) - used), 83 - len(used))
    rng.shuffle(expected)
    assert expected == chart and len(set(chart)) == len(chart) == 83
    assert rows == tuple(reencode(row, period, chart) for row, period in zip(source, reg.PERIODS))
    assert all(source[r][p] == source[a][q] for (r, p), (a, q) in copied.items())
    return source


def train_arm(group_index, arm, menu, copied, symbolically_clean):
    records = []
    retained = 0
    if len(symbolically_clean) < 2:
        return records
    for draw in range(192):
        seed = START + 1000 * group_index + 300 * arm + draw
        chart, rows = make_plant(seed, copied)
        source = verify_plant(seed, copied, rows, chart)
        adjacent = sum(a == b for row in rows for a, b in zip(row, row[1:]))
        independent_adjacency = sum(reg.SIZE - 1 - sum(x != y for x, y in zip(row[1:], row))
                                    for row in rows)
        assert adjacent == independent_adjacency
        eligible = []
        details = []
        for i, pair in menu:
            decoded, true_edges, diag = replay_setting(rows, chart, reg.PERIODS, pair, 0)
            assert source == decoded
            assert diag == {"known_chart_mismatches": [0, 0], "all_direct_pairs": []}
            truth = reg.stages(rows, reg.PERIODS, pair, 0)
            assert not any(s["rejected"] for s in replay_stages(true_edges, truth))
            if i not in symbolically_clean:
                details.append({"menu_index": i, "reason": "symbolic_direct"})
                continue
            periods, shift = reg.MENU[i]
            diagnostics, _ = reg.diagnostics(rows, chart, periods, pair, shift)
            _, _, independent = replay_setting(rows, chart, periods, pair, shift)
            assert json.loads(json.dumps(diagnostics)) == independent
            valid = all(diagnostics["known_chart_mismatches"]) and not diagnostics["all_direct_pairs"]
            if valid:
                eligible.append(i)
            details.append({"menu_index": i, **diagnostics, "eligible": valid})
        selected = eligible[:2] if len(eligible) >= 2 and (not arm or not adjacent) else []
        records.append({"seed": seed, "ciphertext": rows, "adjacent_equals": adjacent, "eligible": eligible,
                        "details": details, "selected": selected})
        retained += bool(selected)
        if retained == 12:
            break
    return records


def grade_arm(records, menu, copied):
    reason_counts = Counter()
    added_packets = 0
    stages_verified = 0
    retained = 0
    for record in records:
        rows = record["ciphertext"]
        record["scores"] = []
        gained = False
        retained += bool(record["selected"])
        if not record["selected"]:
            continue
        chart, regenerated = make_plant(record["seed"], copied)
        assert regenerated == rows
        for i in record["selected"]:
            pair = dict(menu)[i]
            periods, shift = reg.MENU[i]
            result = reg.stages(rows, periods, pair, shift)
            _, edges, _ = replay_setting(rows, chart, periods, pair, shift)
            first, union = replay_stages(edges, json.loads(json.dumps(result)))
            report = {"menu_index": i, "stages": result}
            stages_verified += 2
            reason_counts[first["rejected"], union["rejected"]] += 1
            if union["rejected"] and not first["rejected"]:
                report["witness"] = certify_added(record["seed"], i, edges, union["colliding_labels"])
                gained = True
            record["scores"].append(report)
        added_packets += gained
    return {"drawn": len(records), "retained": retained, "added_rejection_packets": added_packets,
            "with_adjacent_equals": sum(r["adjacent_equals"] > 0 for r in records),
            "eligibility_histogram": sorted(Counter(len(r["eligible"]) for r in records).items()),
            "rival_stages": [[a, b, n] for (a, b), n in sorted(reason_counts.items())],
            "rival_stages_verified": stages_verified,
            "truth_stages_verified": 2 * len(menu) * len(records),
            "replicated": "UNCLEAR" if retained < 12 else added_packets >= 6}


def main():
    signal.alarm(300)
    started = perf_counter()
    context = reg.NOTE.read_text().split(TITLE, 1)[1]
    context = context.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    groups = choose_groups(candidate_rows())
    assert groups == choose_groups(independent_rows())
    after_catalog = perf_counter()
    reports = []
    for group_index, (group, menu) in enumerate(groups):
        copied = copied_positions(menu)
        clean = symbolic_check(menu, copied)
        arms = []
        for arm in (0, 1):
            rows = train_arm(group_index, arm, menu, copied, clean)
            arms.append({"condition": "no_adjacent_repeats" if arm else "unrestricted",
                         "summary": grade_arm(rows, menu, copied), "draws": rows})
        reports.append({"group": group, "menu": menu, "symbolic_clean": clean, "arms": arms,
                        "source_cells_copied": [sum(r == row for r, _ in copied) for row in (1, 2)]})
    result = {"protocol_sha256": hashlib.sha256(context.encode()).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "groups": reports, "geometry_seconds": after_catalog - started,
              "wall_seconds": perf_counter() - started}
    print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
