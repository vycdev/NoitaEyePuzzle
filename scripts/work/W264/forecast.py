"""Transfer calibration-selected chart outputs and test the frozen selector null."""

import json
import random
from time import perf_counter

from common_map import book_bank, decide, load_specs
from replay_common_map_null import NAMES, check_cover, load_literal, mutable_indices, replicate
from required_tiles import search
from screen import RESULT, inputs
from visit_menu import physical_layout, sampled_panel

SEED = 2641908
DRAW_COUNT = 39
MANDATORY_LIMIT = 15
TRANSFER_LIMIT = 5
SPLIT = 6


def fixed_cover(book, engine):
    deadline = perf_counter() + TRANSFER_LIMIT
    restricted = engine.full
    for d, length in enumerate(book):
        restricted = engine.restrict(restricted, d, length)
    if any(not recipe & restricted for recipe in engine.covers):
        return {"status": "impossible", "cover": None}
    try:
        cover = engine.full_cover(restricted, deadline)
    except TimeoutError:
        return {"status": "UNKNOWN", "cover": None}
    return {"status": "covered" if cover is not None else "impossible", "cover": cover}


def forecast(packet, specifications):
    # Construct and select training candidates before building any transfer menus.
    training = packet[:SPLIT]
    train_specs = specifications[:SPLIT]
    recipes, models = book_bank(training, train_specs, "any")
    initial = {"ordinary": decide(models), "mandatory": search(train_specs, recipes, MANDATORY_LIMIT)}
    if any(result["status"] == "covered" for result in initial.values()):
        _, held = book_bank(packet[SPLIT:], specifications[SPLIT:], "any")
    else:
        held = []
    reports = {}
    for name, result in initial.items():
        if result["status"] != "covered":
            reports[name] = {"training": result, "transfer": [], "status": result["status"]}
            continue
        book = result["map"]
        outcomes = [fixed_cover(book, chart) for chart in held]
        statuses = {trial["status"] for trial in outcomes}
        if "impossible" in statuses:
            status = "impossible"
        elif "UNKNOWN" in statuses:
            status = "UNKNOWN"
        else:
            status = "covered"
        reports[name] = {"training": result, "transfer": outcomes, "status": status}
    states = {item["status"] for item in reports.values()}
    overall = next(state for state in ("covered", "UNKNOWN", "impossible") if state in states)
    return {"selectors": reports, "status": overall}


def replay_winners(outcome, pupil_records, literal):
    for choice in outcome["selectors"].values():
        if choice["status"] != "covered":
            continue
        chart = choice["training"]["map"]
        covers = choice["training"]["covers"] + [panel["cover"] for panel in choice["transfer"]]
        assert len(covers) == len(NAMES)
        for name, rectangles in zip(NAMES, covers):
            check_cover(pupil_records[name], literal[name], rectangles, chart, first=False)


def main():
    started = perf_counter()
    panels = inputs()
    specs = load_specs(panels)
    _, strata, glyphs = physical_layout(panels)
    pupils, literal = load_literal()
    source_groups = mutable_indices()
    eye = forecast(glyphs, specs)
    replay_winners(eye, pupils, literal)
    primary = random.Random(SEED)
    check = random.Random(SEED)
    receipts = []
    hits = 0
    for draw in range(DRAW_COUNT):
        try:
            packet = [sampled_panel(tri, groups, primary) for tri, groups in zip(glyphs, strata)]
            rebuilt = {name: replicate(literal[name], source_groups[name], check) for name in NAMES}
        except TimeoutError:
            receipts.append({"draw": draw, "status": "UNKNOWN", "proposal_cap": True})
            # Later draws would no longer have independently synchronized RNG state.
            break
        for name, (labels, attempts) in zip(NAMES, packet):
            values, retry = rebuilt[name]
            assert tuple(labels) == tuple(item[2] for item in values) and attempts == retry
        result = forecast([labels for labels, _ in packet], specs)
        replay_winners(result, pupils, {name: rebuilt[name][0] for name in NAMES})
        receipts.append({"draw": draw, "proposals": [attempts for _, attempts in packet], **result})
        hits += result["status"] == "covered"
        print(f"draw {draw + 1}/{DRAW_COUNT}: {result['status']}; {hits} replayed hits", flush=True)
        if hits >= 2:
            break
    unknown = sum(result["status"] == "UNKNOWN" for result in receipts)
    missing = DRAW_COUNT - len(receipts)
    interval = ((1 + hits) / (1 + DRAW_COUNT), (1 + hits + unknown + missing) / (1 + DRAW_COUNT))
    output = {"seconds": perf_counter() - started, "eye": eye, "seed": SEED, "planned_draws": DRAW_COUNT,
              "null": receipts, "replayed_hits": hits, "capped": unknown, "unrun": missing,
              "inclusive_tail_interval": interval}
    (RESULT / "forecast.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print({"hits": hits, "capped": unknown, "unrun": missing, "tail_interval": interval,
           "seconds": output["seconds"]})


if __name__ == "__main__":
    main()
