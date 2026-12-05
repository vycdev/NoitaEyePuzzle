"""Perturb a singleton physical label with the packet-wide chart re-inferred."""

import random
import time
from collections import Counter

from adapters import decode, encode, menu
from admission import capture_rejection, inventory
from audit import ARMS, OUTPUT, admissible, check_offered, fixture_raw, fixtures, registers, write_json
from ranking_audit import select
from reference import Trace, blocks, changed_positions, physical_check


SEED = 20261204328
CHART = tuple(list(range(0, 83, 2)) + list(range(83, 124)))
VICTIM = 40
SAME_RANK = 41
NEW_RANK = 81


def make_packet(arm, panels):
    rng = random.Random(SEED)
    raws = []
    first_setting = menu(arm)[0]
    for index, p in enumerate(panels):
        geom, frame, text, _ = p
        raw, _, _ = fixture_raw(arm, geom, first_setting, CHART, frame, text, rng.sample(CHART, len(CHART)))
        guard = raw.index(VICTIM, len(raw) - len(CHART)) if index == 0 else None
        for site in range(2, len(raw)):
            if raw[site] != VICTIM or site == guard:
                continue
            neighbors = (raw[site - 1], raw[site + 1] if site + 1 < len(raw) else None)
            raw[site] = next(g for g in CHART if g not in neighbors and g != VICTIM)
        assert admissible(raw, CHART, arm)
        raws.append(raw)
    assert sum(raw[1:].count(VICTIM) for raw in raws) == 1
    assert inventory(arm, [raw[1:] for raw in raws]) == CHART
    return raws


def resupply(arm, panels, chart, raws):
    for setting in menu(arm):
        for p, raw in zip(panels, raws):
            text = Trace(arm, p[0], setting, chart, raw[0]).decode(raw)
            assert encode(arm, p[0], setting, chart, text, raw[0]) == raw
            assert decode(arm, p[0], setting, chart, raw) == text
            physical_check(raw, p[0])


def mutate(raws, site, replacement):
    variant = [raw.copy() for raw in raws]
    variant[0][site] = replacement
    return variant


def counts_for(arm, setting, panel, raw, changed, chart, revised, plain, after, physical_site):
    geom = panel[0]
    direct_index = physical_site - (2 if arm == "W004" else 1)
    first, second = ({g: i for i, g in enumerate(order)} for order in (chart, revised))
    rank_change = [i for i, (a, b) in enumerate(zip(raw[2 if arm == "W004" else 1:],
                                                  changed[2 if arm == "W004" else 1:]))
                   if first[a] != second[b]]
    observed = changed_positions(plain, after)
    if arm.startswith("W279"):
        block_ranges = blocks(arm, geom, setting[0])
        predicted = [row for row in block_ranges if any(row[0] <= site < row[1] for site in rank_change)]
        actual = [row for row in block_ranges if plain[row[0]:row[1]] != after[row[0]:row[1]]]
        assert actual == predicted
        assert any(not (a <= direct_index < b) for a, b in actual)
        return len(rank_change), len(observed), len(actual)
    trace = Trace(arm, geom, setting, chart, raw[0])
    expected = sorted(trace.scalars[i][0] for i in rank_change)
    assert observed == expected
    assert any(i != direct_index for i in rank_change)
    return len(rank_change), len(observed), len(observed)


def audit(arm):
    _, panels = next(fixtures(arm))
    base = make_packet(arm, panels)
    site = base[0].index(VICTIM)
    same = mutate(base, site, SAME_RANK)
    cross = mutate(base, site, NEW_RANK)
    charts = [inventory(arm, [raw[1:] for raw in packet]) for packet in (base, same, cross)]
    assert charts[0] == CHART and charts[1].index(SAME_RANK) == CHART.index(VICTIM)
    assert charts[2].index(NEW_RANK) != CHART.index(VICTIM)
    register = registers(base) if arm == "W170" else {}
    if arm == "W170":
        assert registers(same) == registers(cross) == register
    offered = []
    for packet, chart in zip((base, same, cross), charts):
        assert all(admissible(raw, chart, arm) for raw in packet)
        resupply(arm, panels, chart, packet)
        offered.append(check_offered(arm, panels, chart, packet, register))
    assert offered[0] == offered[1]
    if arm in ("W170", "W222", "W279"):
        assert select(arm, [offered[0], offered[1]]) == select(arm, [offered[0], offered[0]])
    results = []
    for setting, (observation, _, changed) in zip(menu(arm), zip(*offered)):
        per_panel = [counts_for(arm, setting, panel, raw, variant, charts[0], charts[2], old, new,
                                site if i == 0 else -1)
                     for i, (panel, raw, variant, old, new) in enumerate(
                         zip(panels, base, cross, observation[0], changed[0]))]
        assert all(n > 0 for n, _, _ in per_panel)
        failures = [
            capture_rejection(lambda: decode(arm, panels[0][0], setting, CHART, raw),
                              (ValueError, KeyError))
            for raw in (same[0], cross[0])
        ]
        results.append({"setting": setting, "rank_char_block_changes_by_panel": per_panel,
                        "crossing_changed_score_record": observation[1] != changed[1],
                        "frozen_chart_rejections": failures})
    replace_with_known = next(g for g in CHART if g not in base[0][site - 1:site + 2])
    drop = mutate(base, site, replace_with_known)
    extra = mutate(base, 2, NEW_RANK)
    assert sum(raw[1:].count(base[0][2]) for raw in base) > 1
    counts = [len(set(value for raw in packet for value in raw[1:])) for packet in (drop, extra)]
    assert counts == [82, 84]
    rejected = [capture_rejection(lambda: inventory(arm, [raw[1:] for raw in packet]), AssertionError)
                for packet in (drop, extra)]
    return {"arm": arm, "raw_edit": {"panel": 1, "index": site, "before": VICTIM,
                                     "same_rank": SAME_RANK, "crossing": NEW_RANK},
            "inventory_positions": [chart.index(value) for chart, value in zip(charts, (VICTIM, SAME_RANK, NEW_RANK))],
            "size_gate_rejections": dict(zip(counts, rejected)), "settings": results}


def main():
    start = time.monotonic()
    report = [audit(arm) for arm in ARMS]
    out = {"arms": report, "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "inventory.json", out), flush=True)
    for result in report:
        scores = Counter(record["crossing_changed_score_record"] for record in result["settings"])
        print(result["arm"], result["raw_edit"], result["inventory_positions"], scores, flush=True)


if __name__ == "__main__":
    main()
