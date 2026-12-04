"""Exhaust the registered mask, row and panel-split sensitivity census."""

from collections import Counter
from itertools import combinations
import json
import time

from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from replay import compare, inventory, native, score, selected_table, tail_first
from scan import Census, HELD, NAMES, exposure, held_score, inventory_heads, scan, select


PANELS = frozenset(range(len(NAMES)))
WIDTH = 2


def subset(pooled, panels):
    heads, hits = {}, {}
    for key, sites in pooled.heads.items():
        kept = [site for site in sites if site[0] in panels]
        if kept:
            heads[key] = kept
    for key, sites in pooled.hits.items():
        kept = [site for site in sites if site[0] in panels]
        if kept:
            hits[key] = kept
    return Census(heads, hits, Counter(site[2] for group in hits.values() for site in group))


def independent_oracles(pooled, panel_set):
    heads = {word: [(p, at) for p, at in positions if p in panel_set]
             for word, positions in pooled.heads.items()}
    bound = max((len(sites) for sites in heads.values() if len({p for p, _ in sites}) > 1), default=0)
    oracle = []
    for (head, tail), observed in pooled.hits.items():
        if len(heads[head]) < 4:
            continue
        matches = [(p, gap) for p, _, gap in observed if p in panel_set]
        if len({p for p, _ in matches}) >= 2 and len({gap for _, gap in matches}) >= 2:
            oracle.append((head, tail))
    return bound, set(oracle)


def scope(runs, slots, geometry, join_rows):
    pooled = scan(runs, WIDTH, PANELS)
    alternate = tail_first(slots, WIDTH, PANELS, join_rows)
    compare(pooled, alternate)
    raw_heads = inventory_heads(runs, WIDTH, PANELS)
    assert raw_heads == inventory(slots, WIDTH, PANELS, join_rows)
    pair_hist = Counter(map(len, pooled.hits.values()))
    repeated_pairs = {pair: rows for pair, rows in pooled.hits.items() if len(rows) >= 2}
    variable_pairs = {pair: rows for pair, rows in repeated_pairs.items() if len({w[2] for w in rows}) >= 2}
    held_rows = []
    for four in combinations(sorted(PANELS), len(HELD)):
        held_panels = frozenset(four)
        training, held = subset(pooled, PANELS - held_panels), subset(pooled, held_panels)
        pair, n_candidates = select(training)
        summary = held_score(held, pair)
        assert (pair, n_candidates, summary) == score(subset(alternate, PANELS - held_panels),
                                                       subset(alternate, held_panels))
        eligible = exposure(held.heads)
        oracles = sorted(key for key in held.hits if held_score(held, key)["score"] > 0)
        assert (eligible["across_panels_max"], set(oracles)) == independent_oracles(alternate, held_panels)
        report = dict(held=[NAMES[p] for p in four], training_candidates=n_candidates, selected=pair,
                      across_max=eligible["across_panels_max"], exposed_heads=len(eligible["reaching_floor"]),
                      oracle_pair_count=len(oracles), **summary)
        if held_panels == HELD or summary["score"]:
            report["selected_witness"] = selected_table(held, pair, WIDTH, geometry)
        if oracles:
            report["first_oracle_pair"] = oracles[0]
        held_rows.append(report)
    primary_split = next(row for row in held_rows if set(row["held"]) == {NAMES[p] for p in HELD})
    return dict(pooled_windows=sum(pooled.windows.values()), pooled_marker_pairs=len(pooled.hits),
                pooled_eligible=exposure(pooled.heads), pooled_inventory=exposure(raw_heads),
                pair_multiplicity_histogram=dict(sorted(pair_hist.items())),
                repeated_pairs=[[key, rows] for key, rows in sorted(repeated_pairs.items())],
                variable_gap_pairs=[[key, rows] for key, rows in sorted(variable_pairs.items())],
                splits_with_any_exposure=sum(bool(row["exposed_heads"]) for row in held_rows),
                splits_with_oracle_pair=sum(bool(row["oracle_pair_count"]) for row in held_rows),
                splits_with_selection=sum(bool(row["training_candidates"]) for row in held_rows),
                splits_with_selected_exposure=sum(row["exposed"] for row in held_rows),
                splits_with_call=sum(row["score"] > 0 for row in held_rows), original_split=primary_split,
                max_across_all_splits=max(row["across_max"] for row in held_rows), splits=held_rows)


def main():
    began, start = utc(), time.process_time()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    primary = json.loads((OUT / "screen.json").read_bytes())
    assert pins == primary["input_sha256"]
    slots, geometry = native(physical, by_panel, atlas, intervals, masks)
    raw_slots = [{at: (cell[0], cell[1]) for at, cell in enumerate(panel) if at >= 24} for panel in geometry]
    scopes = {}
    for keep_core_mask, keep_rows in ((True, True), (True, False), (False, True), (False, False)):
        label = f"{'mask_cores' if keep_core_mask else 'admit_cores'}__{'native_rows' if keep_rows else 'join_rows'}"
        mask = masks if keep_core_mask else [set(range(24)) for _ in NAMES]
        runs = make_runs(bodies, mask, join_rows=not keep_rows)
        scopes[label] = scope(runs, slots if keep_core_mask else raw_slots, geometry, not keep_rows)
    baseline = scopes["mask_cores__native_rows"]["original_split"]
    assert baseline["training_candidates"] == primary["arms"]["2"]["training_candidates"]
    assert baseline["score"] == primary["arms"]["2"]["eye"]["score"]
    protocol = NOTE.read_bytes().split(b"### Follow-up 1 ")[1].split(b"### Follow-up 2 ")[0]
    files = ("framing.py", "inputs.py", "replay.py", "scan.py")
    write(OUT / "framing.json", dict(started_utc=began, ended_utc=utc(), cpu_seconds=time.process_time() - start,
              frozen_section_sha256=digest(protocol), inputs=pins,
              code={name: digest((HERE / name).read_bytes()) for name in files}, scopes=scopes))
    keys = ("pooled_windows", "pooled_marker_pairs", "max_across_all_splits", "splits_with_any_exposure",
            "splits_with_oracle_pair", "splits_with_selection", "splits_with_call")
    for name, result in scopes.items():
        print(name, {k: result[k] for k in keys})


if __name__ == "__main__":
    main()
