"""Replay lag-five and adjacent-bigram matched controls for W370."""

import random
import sys
from collections import Counter
from time import perf_counter

import certificates
import independent
import run

sys.path.append(str(run.ROOT / "scripts/work/W060"))
from gate import euler_draw

LANE_SEED = 20261204370
PHYSICAL_SEED = 20261205370
PLANT_SEED = 20261206370
PREFIX = 25


def edges(values):
    return Counter(zip(values, values[1:]))


def sampled_body(body, rng, mode):
    if mode == "physical":
        return body[:PREFIX - 1] + tuple(euler_draw(body[PREFIX - 1:], rng))
    interleaved = list(body)
    for lane in range(5):
        indices = slice(1 + lane, None, 5)
        interleaved[indices] = euler_draw(body[indices], rng)
    return tuple(interleaved)


def verify_control(before, after, mode):
    assert before[0] == after[0] == 66 and run.distinct_neighbors(after)
    assert len(before) == len(after) and Counter(before) == Counter(after)
    if mode == "physical":
        assert before[:PREFIX] == after[:PREFIX] and before[-1] == after[-1]
        assert edges(before) == edges(after)
    else:
        assert before[:6] == after[:6] and before[-5:] == after[-5:]
        for lane in range(5):
            assert edges(before[1 + lane::5]) == edges(after[1 + lane::5])


def packet_controls(eyes, seed, mode):
    rng = random.Random(seed)
    seen = {eyes}
    for draw in range(1, run.NULL_COUNT + 1):
        for proposals in range(1, 129):
            rows, attempts = [], []
            for body in eyes:
                for attempt in range(1, 257):
                    candidate = sampled_body(body, rng, mode)
                    if run.distinct_neighbors(candidate):
                        break
                else:
                    return {"draw": draw, "cap": "panel", "mode": mode}
                verify_control(body, candidate, mode)
                rows.append(candidate)
                attempts.append(attempt)
            packet = tuple(rows)
            if packet not in seen:
                break
        else:
            return {"draw": draw, "cap": "distinct packet", "mode": mode}
        seen.add(packet)
        yield packet, {
            "draw": draw, "packet_proposals": proposals, "panel_proposals": attempts,
            "panel_cell_changes": [sum(a != b for a, b in zip(left, right))
                                   for left, right in zip(eyes, packet)],
        }
    return {"draw": run.NULL_COUNT, "cap": None, "mode": mode}


def verify_reference_witnesses(physical, witnesses):
    # Explicit physical coordinates, independent of the CSV stream used by the scanner.
    endpoints = set()
    coordinate_witnesses = {}
    for group, cycles in witnesses.items():
        coordinate_witnesses[group] = saved = []
        for cycle in cycles:
            edge_list = []
            for panel, t in cycle:
                _, coordinates, _, rows = physical[panel]
                start_raw = t - 3
                end_raw = t + 2
                assert end_raw - start_raw == 5
                assert (panel, end_raw) not in endpoints
                endpoints.add((panel, end_raw))
                raw_pair = (start_raw, end_raw)
                positions = [coordinates[raw] for raw in raw_pair]
                a, b = [int("".join(str(rows[r][c]) for r, c in site), 5) for site in positions]
                edge_list.append({
                    "panel": run.NICKNAMES[panel], "raw_indices": raw_pair, "glyphs": (a, b),
                    "triangle_coordinates": positions,
                })
            assert all(a["glyphs"][1] == b["glyphs"][0]
                       for a, b in zip(edge_list, edge_list[1:] + edge_list[:1]))
            assert len({edge["glyphs"][0] for edge in edge_list}) == len(cycle)
            saved.append(edge_list)
    return coordinate_witnesses


def lane_comparison(eyes, glyphs, actual):
    summaries, outputs = [], []
    seen_by_panel = [set() for _ in eyes]
    generator = packet_controls(eyes, LANE_SEED, "lane")
    while True:
        try:
            packet, summary = next(generator)
        except StopIteration as finished:
            cap = finished.value
            break
        output = run.replay_menu(packet, glyphs)
        statuses = {}
        for key, texts in output.items():
            canvas = [Counter(a) == Counter(b) for a, b in zip(actual[key], texts)]
            statuses[key] = sum(canvas)
            if not key.endswith("/ciphertext"):
                assert all(canvas)
        for seen, body in zip(seen_by_panel, packet):
            seen.add(body)
        summary["equal_histogram_panels"] = statuses
        summary["descriptors"] = {key: run.descriptors(texts) for key, texts in output.items()}
        summaries.append(summary)
        outputs.append(output)
    picked = {}
    for key in actual:
        if not summaries:
            break
        best = max(
            summaries,
            key=lambda d: (d["descriptors"][key]["longest_ordinary"],
                           d["descriptors"][key]["ordinary_cells"], -d["draw"]),
        )
        picked[f"{key}; lane Euler draw {best['draw']}"] = outputs[best["draw"] - 1][key]
    run.dump(run.BULK / "lane_outputs.json", outputs)
    run.render(picked, run.BULK / "lane_selected.txt")
    return {
        "seed": LANE_SEED, "cap": cap, "draws": summaries,
        "distinct_panel_counts": [len(seen) for seen in seen_by_panel],
        "verified_body_replays": len(outputs) * len(actual) * len(eyes),
        "rendered_setting_draws": list(picked),
    }


def main():
    start_utc, start = run.now(), perf_counter()
    qualified = certificates.qualify(32, run.CANONICAL_LENGTHS, PLANT_SEED)
    eyes, _, glyphs, physical = run.read_eyes()
    actual = run.replay_menu(eyes, glyphs, physical)
    lane = lane_comparison(eyes, glyphs, actual)
    count, indices = certificates.short_cycles(eyes)
    witnesses = verify_reference_witnesses(physical, indices)
    for key, plaintext in actual.items():
        if key.endswith("/plaintext"):
            assert certificates.verify_supplied_packet(eyes, plaintext) == count
    histogram = []
    for packet, summary in run.histogram_nulls(eyes):
        summary["certificate"], _ = certificates.short_cycles(packet)
        histogram.append(summary)
    physical_control = []
    generator = packet_controls(eyes, PHYSICAL_SEED, "physical")
    while True:
        try:
            packet, summary = next(generator)
        except StopIteration as finished:
            cap = finished.value
            break
        summary["certificate"], _ = certificates.short_cycles(packet)
        physical_control.append(summary)
    run.dump(run.RESULTS / "followups.json", {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "qualification": qualified, "lane_control": lane,
        "eye_certificate": count, "witnesses": witnesses, "histogram_certificate": histogram,
        "physical_control_seed": PHYSICAL_SEED, "physical_control_cap": cap,
        "physical_control_certificate": physical_control,
        "output_pins": [run.fingerprint(run.BULK / name) for name in ("lane_outputs.json", "lane_selected.txt")],
    })
    print({"lane": len(lane["draws"]), "histogram": len(histogram), "physical": len(physical_control),
           "lane_end": lane["cap"], "physical_end": cap, "eye_certificate": count})


if __name__ == "__main__":
    main()
