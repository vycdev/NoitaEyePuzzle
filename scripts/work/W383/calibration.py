"""Full-size synthetic sensitivity check for the nine fixed settings."""

from collections import defaultdict
import json
import random
from time import perf_counter

from model import ALPHABET, ARMS, MODULUS, PANEL_NAMES, PREFIXES, RESULTS, chart_orders, from_rows
from physical_replay import replace_values, synthetic_wire, turn_forward
from schedules import SETTINGS, check_traversals, encode, name_of, physical_traversal
from schedules import evaluate as evaluate_added
from trial import (
    ORDINARY, altered_wires, compare_geometry, edition_halves, evaluate, fit_diagnostics, winner, write_json,
)


def random_window(text, length, occupied, rng):
    free = []
    boundary = 0
    for lo, hi in sorted(occupied) + [(len(text), len(text))]:
        if lo - boundary >= length:
            free.append((boundary, lo - length + 1))
        boundary = hi
    ordinal = rng.randrange(sum(hi - lo for lo, hi in free))
    for lo, hi in free:
        n = hi - lo
        if ordinal < n:
            start = lo + ordinal
            occupied.append((start, start + length))
            return start, text[start:start + length]
        ordinal -= n
    raise AssertionError("Uniform start ordinal fell outside the gaps")


def build_truth_wire(base, plain, bank, setting):
    arm = next((arm for arm in ARMS if arm.name == setting), None)
    if arm is not None:
        values, rows = turn_forward(base, plain, chart_orders(PREFIXES, arm.swapped),
                                    bank, ALPHABET, arm.self_update)
    else:
        schedule, swapped = next(setting_arguments for setting_arguments in SETTINGS
                                 if name_of(*setting_arguments) == setting)
        route = physical_traversal(base, schedule)
        values, rows = encode(base, plain, bank, chart_orders(PREFIXES, swapped), route)
    wire = replace_values(base, values)
    panel = from_rows(rows)
    compare_geometry(panel, wire)
    return panel, wire


def score_menu(panels, wires, bank, tables, traversal, relabel=None):
    target = altered_wires(wires, relabel) if relabel is not None else wires
    main_text, main_scores = evaluate(panels, target, bank, PREFIXES, tables, relabel)
    added_text, added_scores = evaluate_added(panels, target, bank, PREFIXES, tables, traversal, relabel)
    scores = {**main_scores, **added_scores}
    best, setting, language = winner(scores)
    texts = {**main_text, **added_text}
    return {
        "setting": setting, "language": language, "score": best, "text": texts[setting],
        "all_scores": {name: details["scores"] for name, details in scores.items()},
        "all_texts": texts,
    }


def wire_profile(wires):
    doubles = {}
    labels = set()
    for name, wire in wires.items():
        body = [slot.cell.value for slot in wire.slots[1:]]
        labels.update(body)
        doubles[name] = sum(a == b for a, b in zip(body, body[1:]))
    return {"body_doubles": doubles, "inventory": len(labels)}


def main():
    started = perf_counter()
    geometry = json.loads((RESULTS / "trial.json").read_bytes())["geometry"]
    lengths = {name: geometry[name]["payload"] for name in PANEL_NAMES}
    template = {}
    for i, name in enumerate(PANEL_NAMES):
        sizes = [row["cells"] for row in geometry[name]["row_pairs"]]
        wire = synthetic_wire(sizes)
        template[name] = replace_values(wire, [105 + i, 66] + [0] * lengths[name])
    tables, _ = fit_diagnostics()
    starts_random = random.Random(20261205385)
    relabel_random = random.Random(20261205386)
    bank = list(range(MODULUS))
    shufflable = [rank for rank in bank if rank != 66]
    names = [arm.name for arm in ARMS] + [name_of(*setting) for setting in SETTINGS]
    records = []
    successes = defaultdict(int)
    for language in ("EN", "FI"):
        _, text = edition_halves(language)
        occupied = []
        for draw in range(1, 5):
            windows = {name: random_window(text, lengths[name], occupied, starts_random)
                       for name in PANEL_NAMES}
            truth = {name: clear for name, (_, clear) in windows.items()}
            for setting in names:
                panels = {}
                wires = {}
                for name, plain in truth.items():
                    panels[name], wires[name] = build_truth_wire(template[name], plain, bank, setting)
                routes = {mode: {name: check_traversals(panel, wires[name], mode)
                                 for name, panel in panels.items()} for mode, _ in SETTINGS}
                true = score_menu(panels, wires, bank, tables, routes)
                labels = dict(zip(shufflable, relabel_random.sample(shufflable, len(shufflable))))
                labels[66] = 66
                twin = score_menu(panels, wires, bank, tables, routes, labels)
                if true["all_texts"][setting] != truth:
                    raise AssertionError("Exact supplied plant failure at truth setting")
                if twin["text"] == truth:
                    raise AssertionError("Relabeled twin unexpectedly offers the planted text")
                exact = true["text"] == truth
                if exact and true["setting"] == setting:
                    successes[language, setting] += 1
                records.append({
                    "language": language, "draw": draw, "setting": setting,
                    "starts": {name: index for name, (index, _) in windows.items()},
                    "profile": wire_profile(wires), "ordinary_clear": sum(
                        c in ORDINARY for plain in truth.values() for c in plain),
                    "plant": {
                        "selected": true["setting"], "language": true["language"], "exact": exact,
                        "score": true["score"], "scores": true["all_scores"],
                    },
                    "label_twin": {
                        "selected": twin["setting"], "language": twin["language"], "score": twin["score"],
                        "ordinary": sum(c in ORDINARY for plain in twin["text"].values() for c in plain),
                        "scores": twin["all_scores"],
                    },
                })
            print(language, draw, "finished", flush=True)
    qualification = {lang: {arm: successes[lang, arm] for arm in names} for lang in ("EN", "FI")}
    write_json(RESULTS / "calibration.json", {
        "qualified": all(n >= 3 for arm_results in qualification.values() for n in arm_results.values()),
        "exact_and_right_setting_by_language": qualification,
        "records": records, "wall_seconds": perf_counter() - started,
    })


if __name__ == "__main__":
    main()
