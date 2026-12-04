"""Literal MUNA/LINTU trial with one first return per axis."""

import json
import random
import time
from dataclasses import dataclass
from functools import lru_cache

import orbit
import qualify
import torus
import trial


@dataclass(frozen=True)
class Ordered:
    setting: torus.Setting
    order: str

    @property
    def label(self):
        return f"{self.setting.label.rsplit('/', 1)[0]}/{self.order}"


MENU = tuple(Ordered(setting, order) for setting in torus.PRIMARY for order in ("RC", "CR"))


@lru_cache(maxsize=None)
def direct_table(layout, dr, dc, order):
    row = torus.walk_table(layout, dr % 9, 0)
    column = torus.walk_table(layout, 0, dc % 10)
    first, second = (row, column) if order == "RC" else (column, row)
    output = []
    for middle, first_distance in first:
        end, second_distance = second[middle]
        output.append((end, first_distance + second_distance - 2))
    return tuple(output)


@lru_cache(maxsize=None)
def composed_maps(layout, swap, sign, order):
    rows = orbit.clock_tables(layout, swap, sign, "row")
    columns = orbit.clock_tables(layout, swap, sign, "column")
    first, second = (rows, columns) if order == "RC" else (columns, rows)
    return [tuple(right[middle] for middle in left) for left, right in zip(first, second)]


def transform(ranks, name, candidate, direction):
    setting = candidate.setting
    order = candidate.order if direction == 1 else candidate.order[::-1]
    output, holes = [], []
    for cell, rank in enumerate(ranks):
        dr, dc = setting.translation(name, cell)
        mapping = direct_table(setting.layout, direction * dr % 9, direction * dc % 10, order)
        next_rank, skipped = mapping[rank]
        output.append(next_rank)
        holes.append(skipped)
    return output, holes


def encode_independently(text, name, candidate, chart):
    setting = candidate.setting
    west_swap = name.startswith("west") and setting.swap_west
    maps = composed_maps(setting.layout, west_swap, setting.sign, candidate.order)
    return [chart[maps[t % 20][orbit.LETTERS.index(letter)]] for t, letter in enumerate(text)]


def qualify_maps():
    hand = [("row", 70, 1, 3, 82, 3, 6), ("column", 72, 3, 1, 3, 81, 6)]
    for layout, start, dr, dc, row_first, column_first, together in hand:
        assert direct_table(layout, dr, dc, "RC")[start][0] == row_first
        assert direct_table(layout, dr, dc, "CR")[start][0] == column_first
        assert torus.first_return(start, dr, dc, layout)[0] == together
    count = 0
    for layout in ("row", "column"):
        for dr in range(9):
            for dc in range(10):
                row = orbit.forward_table(layout, dr, 0)
                column = orbit.forward_table(layout, 0, dc)
                orders = {"RC": (row, column), "CR": (column, row)}
                for order, (first, second) in orders.items():
                    forward = direct_table(layout, dr, dc, order)
                    backward = direct_table(layout, -dr % 9, -dc % 10, order[::-1])
                    for rank, (target, holes) in enumerate(forward):
                        assert second[first[rank]] == target and backward[target] == (rank, holes)
                        count += 1
    return {"exhaustive_inverse_and_orbit_checks": count, "hand_distinctions": hand}


def describe_maps():
    tables, output = {}, {}
    for candidate in MENU:
        setting = candidate.setting
        ordered, combined, one_axis, other_order = [], [], ([], []), []
        for swap in (False, setting.swap_west):
            ordered.extend(composed_maps(setting.layout, swap, setting.sign, candidate.order))
            combined.extend(orbit.clock_tables(setting.layout, swap, setting.sign, "both"))
            other_order.extend(composed_maps(setting.layout, swap, setting.sign, candidate.order[::-1]))
            for result, axis in zip(one_axis, ("row", "column")):
                result.extend(orbit.clock_tables(setting.layout, swap, setting.sign, axis))

        def differences(other):
            return sum(a != b for ma, mb in zip(ordered, other) for a, b in zip(ma, mb))

        tables[candidate.label] = tuple(ordered)
        output[candidate.label] = {"cells_vs_joint": differences(combined),
                                   "cells_vs_other_order": differences(other_order),
                                   "cells_vs_row_only": differences(one_axis[0]),
                                   "cells_vs_column_only": differences(one_axis[1])}
    for label, change in output.items():
        change["aliases"] = [other for other in tables if other != label and tables[other] == tables[label]]
    return output


def plant_marker(text, name, candidate):
    setting = candidate.setting
    for cell in range(len(text) - 1, len(text) - 21, -1):
        dr, dc = setting.translation(name, cell)
        mapping = direct_table(setting.layout, dr % 9, dc % 10, candidate.order)
        for rank in range(len(torus.ALPHABET) - 1, len(torus.PALETTE) - 1, -1):
            if mapping[rank][1] > 0:
                marker = torus.ALPHABET[rank]
                return text[:cell] + marker + text[cell + 1:], [cell, marker]
    raise AssertionError("no filler character traversed a hole in the final 20 cells")


def qualify_packets():
    sources, _ = qualify.source_texts()
    plants = []
    for i, candidate in enumerate(MENU):
        truth, encoded = {}, {}
        for b, (name, length) in enumerate(zip(trial.NAMES, qualify.LENGTHS)):
            source = sources["FI" if (i + b) % 2 == 0 else "EN"]
            start = 211 * i + 137 * b
            truth[name] = source[start:start + length]
            encoded[name] = transform([torus.ALPHABET.index(x) for x in truth[name]], name, candidate, 1)
        marker = None
        if not any(depth for _, holes in encoded.values() for depth in holes):
            name = trial.NAMES[0]
            truth[name], marker = plant_marker(truth[name], name, candidate)
            encoded[name] = transform([torus.ALPHABET.index(x) for x in truth[name]], name, candidate, 1)
            assert encoded[name][1][marker[0]] > 0
        chart = tuple(range(42, 125))
        hole_counts = []
        for b, name in enumerate(trial.NAMES):
            ranks, holes = encoded[name]
            decoded, reverse_holes = transform(ranks, name, candidate, -1)
            assert "".join(torus.ALPHABET[x] for x in decoded) == truth[name]
            assert holes == reverse_holes
            raw = (17 * i + 31 * b) % 125
            values = [raw] + [chart[x] for x in ranks]
            independent = [raw] + encode_independently(truth[name], name, candidate, chart)
            assert values == independent
            rows = trial.synthetic_rows(values)
            slots = trial.triangles(rows)
            assert [slot["value"] for slot in slots] == values
            assert trial.restore(independent, rows, slots) == rows
            hole_counts.append(sum(depth > 0 for depth in holes))
        assert sum(hole_counts) > 0
        plants.append({"setting": candidate.label, "hole_fixture_in_e1": marker, "holes_by_body": hole_counts})
    return plants


def run_menu(sequences, chart, geometry):
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    by_name = {name: [chart_index[glyph] for glyph in values[1:]] for name, values in sequences.items()}
    metrics, outputs = {}, {}
    for candidate in MENU:
        texts, palette_counts, holes_by_body, max_skips = {}, [], [], []
        for name, ranks in by_name.items():
            clear, holes = transform(ranks, name, candidate, -1)
            text = "".join(torus.ALPHABET[r] for r in clear)
            physical_rows, slots, values = geometry[name]
            independent = [values[0]] + encode_independently(text, name, candidate, chart)
            assert independent == values and trial.restore(independent, physical_rows, slots) == physical_rows
            texts[name] = text
            palette_counts.append(sum(c in torus.PALETTE for c in text))
            holes_by_body.append(sum(depth > 0 for depth in holes))
            max_skips.append(max(holes))
        outputs[candidate.label] = texts
        metrics[candidate.label] = {"palette": sum(palette_counts), "holes_by_body": holes_by_body,
                                    "max_skips_by_body": max_skips}
    return metrics, outputs


def main():
    start = time.monotonic()
    exhaustive = qualify_maps()
    map_comparisons = describe_maps()
    plants = qualify_packets()
    print(f"Sequential qualification passed in {time.monotonic() - start:.3f}s", flush=True)

    sequences, chart, geometry, pins = trial.read_inputs()
    original = json.loads((trial.RESULTS / "trial.json").read_bytes())
    assert original["input_sha256"] == pins
    eye, eye_outputs = run_menu(sequences, chart, geometry)
    seeds = random.Random(trial.MASTER_SEED)
    nulls, null_scores = [], []
    for baseline in original["histogram_nulls"]:
        seed = seeds.getrandbits(64)
        assert seed == baseline["seed"]
        packet, attempts = trial.histogram_packet(sequences, seed)
        assert attempts == baseline["attempts"]
        scores, outputs = run_menu(packet, chart, trial.matched_physical(packet, geometry))
        null_scores.append(scores)
        nulls.append(outputs)
    selections = {}
    lines = []
    output_by_label = {setting.label: setting for setting in MENU}
    for label, output in eye_outputs.items():
        winner = max(range(len(nulls)), key=lambda index: null_scores[index][label]["palette"])
        selections[label] = {"draw": winner + 1, "palette": null_scores[winner][label]["palette"]}
        setting = output_by_label[label].setting
        for source, texts in (("Eye", output), (f"histogram null {winner + 1}", nulls[winner][label])):
            lines.append(f"{label} | {source}")
            lines.extend(f"{name} {json.dumps(texts[name], ensure_ascii=False)}" for name in trial.NAMES)
            lines.append("")
        map_comparisons[label]["eye_cells_vs_joint"] = sum(
            a != b for name, values in sequences.items()
            for a, b in zip(
                transform([chart.index(glyph) for glyph in values[1:]], name, output_by_label[label], -1)[0],
                torus.transform([chart.index(glyph) for glyph in values[1:]], name, setting, -1)[0],
            )
        )
    readout = trial.BULK / "sequential_readout.txt"
    raw = "\n".join(lines).encode()
    readout.write_bytes(raw)
    trial.save_json(trial.RESULTS / "sequential.json", {
        "input_sha256": pins, "maps": exhaustive, "map_comparisons": map_comparisons,
        "qualification": plants, "eye": eye, "histogram_menu_palette": [
            {label: row["palette"] for label, row in scores.items()} for scores in null_scores
        ], "selected_nulls": selections, "independent_eye_replays": 9 * len(MENU),
        "independent_null_replays": 9 * len(MENU) * len(nulls),
        "readout": {"file": str(readout.relative_to(trial.ROOT)), "bytes": len(raw),
                    "sha256": trial.digest(raw)},
    })
    print(f"Total sequential runtime {time.monotonic() - start:.3f}s")


if __name__ == "__main__":
    main()
