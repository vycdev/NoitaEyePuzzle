"""Supply the declared charts to full-size bilingual plants and matched twins."""

from collections import Counter
import json
import random
from time import perf_counter, process_time

import literal
import w394_model as model
from corpus import triangles
from gate import euler_draw
from w394_replay import emit
from work.W383.physical_replay import replace_values, synthetic_wire

SOURCE_SEEDS = {"EN": 394120511, "FI": 394120512}
LABEL_SEED = 394120513
TRAIL_SEED = 394120514
N = 24


def draw_sources(language):
    rng = random.Random(SOURCE_SEEDS[language])
    source = model.halves(language)[1]
    occupied = set()
    for draw in range(1, N + 1):
        plaintexts, windows, proposals = {}, {}, {}
        for panel, size in zip(model.PANELS, model.LENGTHS):
            for attempt in range(1, 257):
                start = rng.randrange(len(source) - size + 1)
                position = set(range(start, start + size))
                if not occupied & position:
                    occupied.update(position)
                    plaintexts[panel] = model.text_of((source[start:start + size],))
                    windows[panel] = (start, start + size)
                    proposals[panel] = attempt
                    break
            else:
                raise RuntimeError(f"Fixed source proposal cap at {language} {draw} {panel}")
        yield draw, plaintexts, windows, proposals


def straight_wire(template, text, law):
    return replace_values(template, emit(template, text, law))


def label_map(rng):
    shuffled = [rank for rank in model.IDENTITY if rank != 66]
    rng.shuffle(shuffled)
    shuffled.insert(66, 66)
    return tuple(shuffled)


def trail_wires(wires, rng):
    bodies = {panel: tuple(slot.cell.value for slot in wire.slots[2:])
              for panel, wire in wires.items()}
    for attempt in range(1, 17):
        altered = {panel: tuple(euler_draw(body, rng)) for panel, body in bodies.items()}
        if altered != bodies:
            break
    else:
        raise RuntimeError("Fixed Euler packet proposal cap")
    replay = {}
    for panel, body in bodies.items():
        twin = altered[panel]
        if (len(body), body[0], body[-1], Counter(zip(body, body[1:]))) != (
                len(twin), twin[0], twin[-1], Counter(zip(twin, twin[1:]))):
            raise AssertionError("Directed Euler control changed the pinned invariants")
        template = wires[panel]
        frame = tuple(slot.cell.value for slot in template.slots[:2])
        replay[panel] = replace_values(template, frame + twin)
    changed = sum(a != b for panel, body in bodies.items() for a, b in zip(body, altered[panel]))
    return replay, attempt, changed


def double_counts(wires):
    counts = Counter(dict.fromkeys(("interior", "seam", "external_66"), 0))
    panels_free = 0
    for wire in wires.values():
        hits = 0
        for i, (prev, curr) in enumerate(zip(wire.slots[1:], wire.slots[2:])):
            if prev.cell.value != curr.cell.value:
                continue
            hits += 1
            if i == 0:
                counts["external_66"] += 1
            elif prev.cell.pair != curr.cell.pair:
                counts["seam"] += 1
            else:
                counts["interior"] += 1
        panels_free += hits == 0
    return dict(counts), panels_free


def evaluate(wires, tables, relabel=model.IDENTITY):
    groups = {panel: model.pair_values(triangles(wire.rows)) for panel, wire in wires.items()}
    offers, rows, pupils = literal.evaluate(groups, wires, tables, model.LAWS, labels=relabel)
    chosen = model.winner(rows)
    return chosen, rows, offers[chosen["law"]], pupils


def record_controls(wires, tables, arms, text, null_maxima):
    variants = {}
    total_pupils = 0
    for key, wire, permutation in arms:
        selected, rows, offered, replayed = evaluate(wire, tables, permutation)
        variants[key] = {"winner": selected, "scores": rows,
                         "exact_source": offered == text,
                         "same_characters": sum(a == b for p in text for a, b in zip(text[p], offered[p]))}
        total_pupils += replayed
        if key in null_maxima and (not null_maxima[key] or selected["score"] > null_maxima[key]["winner"]["score"]):
            null_maxima[key] = {"winner": selected, "plaintext": offered}
    return variants, total_pupils


def summarize(rows):
    summaries = {}
    for language in SOURCE_SEEDS:
        summaries[language] = {}
        for law in model.LAWS:
            group = [record for record in rows if record["language"] == language and record["law"] == law.name]
            plant_winners = [case["arms"]["plant"]["winner"] for case in group]
            differences = {
                arm: [record["arms"]["plant"]["winner"]["score"] - record["arms"][arm]["winner"]["score"]
                      for record in group] for arm in ("label", "euler")
            }
            row = {
                "complete_draws": len(group),
                "exact_text": sum(case["arms"]["plant"]["exact_source"] for case in group),
                "exact_law": sum(winner["law"] == law.name for winner in plant_winners),
                "correct_score_edition": sum(winner["language"] == language for winner in plant_winners),
                "euler_same_text": sum(case["arms"]["euler"]["exact_source"] for case in group),
                "label_same_text": sum(case["arms"]["label"]["exact_source"] for case in group),
                "wins_and_gap_range": {arm: [sum(delta > 0 for delta in gaps), min(gaps), max(gaps)]
                                       for arm, gaps in differences.items()},
                "packets_without_doubles": sum(case["panels_without_doubles"] == 9 for case in group),
                "panels_without_doubles": sum(case["panels_without_doubles"] for case in group),
                "total_doubles": dict(sum((Counter(case["doubles"]) for case in group), Counter())),
            }
            row["passes_sensitivity"] = (
                row["complete_draws"] == N and row["exact_text"] >= 22
                and row["exact_law"] >= 22
                and all(gap[0] >= 22 for gap in row["wins_and_gap_range"].values()))
            summaries[language][law.name] = row
    return summaries


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    geometry_receipt = model.RESULTS / "literal.json"
    geometry = json.loads(geometry_receipt.read_bytes())["geometry"]
    templates = {panel: synthetic_wire(geometry[panel]["pair_lengths_including_frame"])
                 for panel in model.PANELS}
    templates = {panel: replace_values(
        wire, (105 + i, 66) + (0,) * model.LENGTHS[i])
        for i, (panel, wire) in enumerate(templates.items())}
    tables, _ = model.diagnostic_tables()
    label_rng, trail_rng = random.Random(LABEL_SEED), random.Random(TRAIL_SEED)
    checks, reads = [], {}
    pupils = 0
    for language in SOURCE_SEEDS:
        maxima = dict.fromkeys(("label", "euler"))
        for draw, text, windows, proposals in draw_sources(language):
            first_rows = {}
            for law in model.LAWS:
                wires = {panel: straight_wire(templates[panel], text[panel], law) for panel in model.PANELS}
                first_pair = tuple(tuple(slot.cell.value for slot in wire.slots if slot.cell.pair == 0)
                                   for wire in wires.values())
                if law.carry and first_pair != first_rows[law.order]:
                    raise AssertionError("Reset and carry disagreed before the first boundary")
                first_rows[law.order] = first_pair
                trail, trail_tries, changed = trail_wires(wires, trail_rng)
                relabel = label_map(label_rng)
                arms = (("plant", wires, model.IDENTITY), ("label", wires, relabel),
                        ("euler", trail, model.IDENTITY))
                variants, checked = record_controls(wires, tables, arms, text, maxima)
                pupils += checked
                doubles, panels_free = double_counts(wires)
                checks.append({"language": language, "draw": draw, "law": law.name,
                               "source_windows": windows, "window_proposals": proposals,
                               "euler_proposals": trail_tries, "euler_positions_moved": changed,
                               "doubles": doubles, "panels_without_doubles": panels_free,
                               "arms": variants})
        reads[language] = maxima
        print(language, "completed", len(checks), "truth packets", flush=True)
    by_cohort = summarize(checks)
    model.write_json(model.RESULTS / "calibration_reads.json", reads)
    model.write_json(model.BULK / "calibration_cases.json", checks)
    summary = {"utc_start": start, "inputs": [model.pin(path) for path in [
        geometry_receipt, model.HERE / "calibration.py", *model.EDITIONS.values()]],
        "seeds": {"source": SOURCE_SEEDS, "fixed_label": LABEL_SEED, "euler": TRAIL_SEED},
        "truth_packets": len(checks), "controls_each": len(checks),
        "panel_replays": len(checks) * 3 * len(model.LAWS) * len(model.PANELS),
        "pupils_replayed": pupils, "cohorts": by_cohort,
        "max_proposals_observed": {
            "source": max(max(record["window_proposals"].values()) for record in checks),
            "euler": max(record["euler_proposals"] for record in checks)},
        "outputs": [model.pin(path) for path in (model.RESULTS / "calibration_reads.json",
                                                model.BULK / "calibration_cases.json")],
        "wall_seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "calibration.json", summary)
    for lang, cohorts in by_cohort.items():
        for law, cohort in cohorts.items():
            print(lang, law, cohort)
    print(summary["utc_end"], summary["wall_seconds"])


if __name__ == "__main__":
    main()
