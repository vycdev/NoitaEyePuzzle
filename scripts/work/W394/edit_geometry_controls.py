"""Known edit boundaries on every full-size native geometry."""

import json
from time import perf_counter, process_time

import edit_census as census
import repeat_masks as mask
import w394_model as model
from w394_replay import emit, verify
from work.W383.physical_replay import replace_values, synthetic_wire

EDIT_COUNTS = (0, 1, 3, 6, 7)


def plant(template, lengths, law):
    rank_values, chart_values, wire_rows = [], [], []
    tweaks = []
    phase = 0
    for pair, width in enumerate(lengths):
        material = model.MATERIALS[law.order[pair % 4]]
        phase = (phase if law.carry else 0) + material.suffix
        # The two size-seven blocks give seven disjoint unedited constraints.
        chart_ranks = list(range(7)) * 2 + list(range(7, width - 7)) if pair < 2 else list(range(width))
        if pair < 2:
            for i in range(14, width - 1, 2):
                new_rank = (chart_ranks[i] - phase - (i + 1) * material.room) % 83
                tweaks.append((i, pair, len(rank_values) + i + 1, new_rank))
        ranks = [(p - phase - i * material.room) % 83 for i, p in enumerate(chart_ranks)]
        row = tuple(model.chart(material)[p] for p in chart_ranks)
        rank_values.extend(ranks)
        chart_values.extend(row)
        wire_rows.append(row)
        phase = (phase + width * material.room) % 83
    text = model.text_of((rank_values,))
    forward = emit(template, text, law)
    if forward[2:] != tuple(chart_values):
        raise AssertionError("Synthetic chart rank construction failed the independent forward wheel")
    actual = replace_values(template, forward)
    verify(actual, text, law)
    from_wire = census.payloads_from_csv({"test": actual})["test"]
    if tuple(wire_rows) != from_wire:
        raise AssertionError("Synthetic named geometry and independent wire disagree")
    return bytes(rank_values), tuple(wire_rows), from_wire, sorted(tweaks)


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    receipt = model.RESULTS / "literal.json"
    geometry = json.loads(receipt.read_bytes())["geometry"]
    checks = []
    for panel in model.PANELS:
        pair_sizes = geometry[panel]["pair_lengths_including_frame"]
        template = synthetic_wire(pair_sizes)
        lengths = [pair_sizes[0] - 2, *pair_sizes[1:]]
        for law in model.LAWS:
            source, wire_rows, from_wire, tweaks = plant(template, lengths, law)
            for edits in EDIT_COUNTS:
                changed = bytearray(source)
                for _, _, index, rank in tweaks[:edits]:
                    changed[index] = rank
                if sum(a != b for a, b in zip(source, changed)) != edits:
                    raise AssertionError("The exact constructed source edits were not disjoint")
                tables = mask.source_differences(bytes(changed), max(lengths) - 1)
                result = census.check_stream_panel(bytes(changed), wire_rows, from_wire, tables)
                expected = [int(i >= edits) for i in range(census.CAP + 1)]
                if any([entry["count"] for entry in actual["exact"]] != expected for actual in result.values()):
                    raise AssertionError((panel, law.name, edits, "full geometry edit threshold"))
                checks.append({"panel": panel, "law": law.name, "number_of_edits": edits,
                               "retained_by_budget_0_to_6": expected})
    data = {"utc_start": start, "verified_cases": len(checks), "drive_menus_checked": len(checks) * 2,
            "literal_geometry": model.pin(receipt), "code": model.pin(model.HERE / "edit_geometry_controls.py"),
            "checks": checks, "wall_seconds": perf_counter() - wall,
            "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "edit_geometry_controls.json", data)
    print(data["utc_end"], data["wall_seconds"], data["verified_cases"], data["drive_menus_checked"])


if __name__ == "__main__":
    main()
