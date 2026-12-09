"""Literal successive keyed column reads with a fresh ragged grid at each stage."""

import json
from dataclasses import dataclass
from functools import lru_cache
from time import perf_counter

import rank_conventions
import trial


@dataclass(frozen=True)
class Repack:
    name: str
    group: str
    stages: tuple


def menu_for_repacking():
    ordered = {"outer": trial.alphabetical(trial.OUTER), "inner": trial.alphabetical(trial.INNER)}
    groups = (("outer_inner", ("outer", "inner")), ("inner_outer", ("inner", "outer")),
              ("outer", ("outer",)), ("inner", ("inner",)))
    return tuple(Repack(f"{group}_{label}", group, tuple(ordered[ring][::direction] for ring in rings))
                 for group, rings in groups for label, direction in (("printed", 1), ("reversed", -1)))


def stage(tile, columns):
    return tuple(tile[i] for col in columns for i in range(col, len(tile), len(columns)))


@lru_cache(maxsize=None)
def direct_order(width, stages):
    output = tuple(range(width))
    for columns in stages:
        output = stage(output, columns)
    return output


def inverse_by_coordinates(width, stages):
    pull = tuple(range(width))
    for columns in stages:
        occupied = [divmod(i, len(columns)) for i in range(width)]
        places = sorted(occupied, key=lambda rc: (columns.index(rc[1]), rc[0]))
        pull = tuple(pull[occupied.index(site)] for site in places)
    return pull


@lru_cache(maxsize=None)
def independent_order(width, stages):
    return inverse_by_coordinates(width, stages)


def decode(payload, orders, ranks):
    output = bytearray(len(payload))
    for first in range(0, len(payload), 30):
        tile = payload[first:first + 30]
        for glyph, loc in zip(tile, orders[len(tile)]):
            output[first + loc] = ranks[glyph]
    return bytes(output)


def forward(ranks, setting, chart, frame):
    wire = list(frame)
    for first in range(0, len(ranks), 30):
        block = ranks[first:first + 30]
        wire.extend(chart[block[i]] for i in independent_order(len(block), setting.stages))
    return tuple(wire)


def route_audit(menu):
    expanded = rank_conventions.expanded_menu()
    observed = tuple(sorted({(n - 1) % 30 + 1 for n in trial.LENGTHS} | {30}))
    width_checks = 0
    rows = {}
    for setting in menu:
        for width in range(1, 31):
            actual = direct_order(width, setting.stages)
            assert actual == independent_order(width, setting.stages) and sorted(actual) == list(range(width))
            width_checks += 1
        if len(setting.stages) == 2:
            first, second = setting.stages
            assert direct_order(30, setting.stages) == tuple(len(first) * r + c for r in second for c in first)
        rows[setting.name] = {width: [other.name for other in expanded
                                     if trial.block_map(width, other) == direct_order(width, setting.stages)]
                              for width in range(1, 31)}
    matches = {setting.name: sorted(set.intersection(*(set(rows[setting.name][width]) for width in observed)))
               for setting in menu}
    route_count = len({tuple(direct_order(width, s.stages) for width in observed) for s in menu})
    return {"width_checks": width_checks, "full_form_checks": 4, "distinct_on_observed": route_count,
            "previous_menu_matches_by_width": rows, "previous_menu_matches_observed": matches}


def tests(menu, heldout, previous):
    chart = tuple(previous["chart"])
    rank = {label: i for i, label in enumerate(chart)}
    plants = {}
    for item in previous["preflight"]["plant_results"]:
        key = item["language"], item["draw"]
        plants[key] = item["windows"]
    exact = 0
    for setting in menu:
        orders = {width: direct_order(width, setting.stages) for width in range(1, 31)}
        for (edition, _), windows in plants.items():
            for lo, hi in windows:
                expected = heldout[edition][lo:hi]
                wire = forward(expected, setting, chart, (124, 66))
                assert decode(wire[trial.FRAME_LEN:], orders, rank) == expected
                exact += 1
    return {"plant_packets": len(plants) * len(menu), "plant_panels": exact}


def evaluate(packet, panels, menu, chart, models, independent, orders):
    rank = {label: i for i, label in enumerate(chart)}
    targets = [trial.replay.target_rows(raw, panel.message) for raw, panel in zip(packet, panels)]
    result = {}
    for setting in menu:
        decoded = [decode(raw[trial.FRAME_LEN:], orders[setting.name], rank) for raw in packet]
        for row, raw, target, panel in zip(decoded, packet, targets, panels):
            wired = forward(row, setting, chart, raw[:trial.FRAME_LEN])
            assert wired == raw and trial.replay.physical_replay(wired, panel.physical) == target
        scores = trial.score(decoded, models, independent)
        result[setting.name] = {"score": max(scores.values()), "scores": scores,
                                "texts": list(map(trial.text_for, decoded))}
    return result


def main():
    started, start = trial.utc(), perf_counter()
    protocol = trial.followup_protocol(4)
    primary = json.loads((trial.RESULTS / "primary.json").read_text())
    expanded = json.loads((trial.RESULTS / "rank_conventions.json").read_text())
    menu = menu_for_repacking()
    audit = route_audit(menu)
    models, independent, heldout, pins = trial.models()
    preflight = tests(menu, heldout, primary)
    panels, chart = trial.load_eyes()
    eyes = tuple(panel.values for panel in panels)
    orders = {setting.name: {width: direct_order(width, setting.stages) for width in range(1, 31)} for setting in menu}
    result = evaluate(eyes, panels, menu, chart, models, independent, orders)
    selected, draws = {}, {}
    groups = {"all": menu,
              "outer_inner": tuple(s for s in menu if s.group == "outer_inner"),
              "inner_outer": tuple(s for s in menu if s.group == "inner_outer")}
    for arm, draw, packet, metadata in rank_conventions.controls(eyes, primary["draws"]):
        assert metadata["wire_sha256"] == expanded["draws"][arm][draw - 1]["wire_sha256"]
        offers = evaluate(packet, panels, menu, chart, models, independent, orders)
        draws.setdefault(arm, []).append({"draw": draw, "wire_sha256": metadata["wire_sha256"],
                                         "scores": {name: offer["score"] for name, offer in offers.items()}})
        family = selected.setdefault(arm, {})
        for group, subset in groups.items():
            winner = max(subset, key=lambda s: offers[s.name]["score"]).name
            row = {"draw": draw, "setting": winner, **offers[winner]}
            if group not in family or row["score"] > family[group]["score"]:
                family[group] = row
    for arm, family in selected.items():
        for group, winner in family.items():
            chosen = min((-row["scores"][setting.name], row["draw"], i, setting.name)
                         for row in draws[arm] for i, setting in enumerate(groups[group]))
            assert (-winner["score"], winner["draw"], winner["setting"]) == (chosen[0], chosen[1], chosen[3])
    packets = 1 + sum(map(len, draws.values()))
    trial.write_json(trial.RESULTS / "repack.json", {"start_utc": started, "end_utc": trial.utc(),
                     "wall_seconds": perf_counter() - start, "protocol_section_sha256": trial.digest(protocol.encode()),
                     "code": [trial.pin(trial.HERE / filename) for filename in
                              ("repack.py", "rank_conventions.py", "trial.py", "coordinate_replay.py")],
                     "score_models": pins, "menu": [vars(setting) for setting in menu], "preflight": preflight,
                     "route_audit": audit, "eye": result, "selected": selected, "draws": draws,
                     "panel_replays": packets * len(panels) * len(menu)})


if __name__ == "__main__":
    main()
