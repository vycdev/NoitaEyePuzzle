"""Bound the full W279 rank image without selecting any block boundaries."""

import hashlib
import json
import time
from collections import Counter
from itertools import product

import palette_bounds
import row_pairs
import trial

BASE = 83
RECEIPT = trial.RECEIPT.with_name("framing_certificate.json")


def shifted(palette, shifts):
    return {(rank + shift) % BASE for rank in palette for shift in shifts}


def quotient_columns(palette, offset, width):
    return [shifted(palette, range(offset // power, (offset + power - 1) // power + 1))
            for power in (BASE ** place for place in range(width))]


def carry_columns(palette, offset, width):
    """Use all ranks at lower places, then project P only at the tested place."""
    loans = {0}
    direction = -1 if offset < 0 else 1
    magnitude = abs(offset)
    columns = []
    for _ in range(width):
        magnitude, digit = divmod(magnitude, BASE)
        shifts = {direction * digit + loan for loan in loans}
        columns.append(shifted(palette, shifts))
        loans = {(rank + shift) // BASE for rank in range(BASE) for shift in shifts}
    return columns


def qualify(palette):
    decimal = {sign: shifted(palette, [sign * shift for shift in (0, 1, 2, 28)])
               for sign in (-1, 1)}
    repunit = {sign: shifted(palette, [sign * shift for shift in (0, 1, 2)])
               for sign in (-1, 1)}
    digitwise = shifted(palette, (0, 1, 28))
    cases = 0
    for sign, width in product((-1, 1), range(1, 13)):
        columns = quotient_columns(palette, sign * 111, width)
        assert columns == carry_columns(palette, sign * 111, width)
        assert set().union(*columns) <= decimal[sign]
        cases += 1
        if width >= 3:
            assert set().union(*columns) == decimal[sign]
        for repunit_length in range(1, 13):
            offset = sign * ((BASE ** repunit_length - 1) // (BASE - 1))
            columns = quotient_columns(palette, offset, width)
            assert columns == carry_columns(palette, offset, width)
            assert set().union(*columns) <= repunit[sign]
            cases += 1
    assert set().union(*palette_bounds.reachable_image(BASE, 3, palette, 111, False)) == digitwise
    return {"decimal_111_encode_minus": decimal[-1], "decimal_111_encode_plus": decimal[1],
            "digitwise_111_encode_plus": digitwise, "repunit_encode_minus": repunit[-1],
            "repunit_encode_plus": repunit[1]}, cases


def masked_histograms(panels, spans):
    results = {scope: Counter() for scope in ("body", "body_interior", "physical_interior")}
    for name, panel in panels.items():
        values = panel.raw[1:]
        physical_indices = [i for start, end in spans[name] for i in range(max(start + 3, 24), end - 3)]
        pair_labels = [site[0][0] // 2 for site in panel.sites[1:]]
        pair_sizes, passed = Counter(pair_labels), Counter()
        independent_indices = []
        for index, pair in enumerate(pair_labels):
            index_in_pair = passed[pair]
            if index >= 24 and 3 <= index_in_pair < pair_sizes[pair] - 3:
                independent_indices.append(index)
            passed[pair] += 1
        assert independent_indices == physical_indices
        results["body"].update(values)
        results["body_interior"].update(values[24:-3])
        results["physical_interior"].update(values[i] for i in physical_indices)
    return results


def main():
    start = time.perf_counter()
    palette = {trial.ALPHABET.index(char) for char in palette_bounds.PALETTES["P67"]}
    images, cases = qualify(palette)
    full_control, _ = qualify(set(range(BASE)))
    assert all(len(allowed) == BASE for allowed in full_control.values())
    csv_bytes, physical_bytes = trial.CSV.read_bytes(), trial.PHYSICAL.read_bytes()
    panels = trial.read_eye(csv_bytes, physical_bytes)
    histograms = masked_histograms(panels, row_pairs.csv_ranges(csv_bytes))
    results = {}
    for scope, counts in histograms.items():
        floors = {}
        for name, image in images.items():
            cap = len(image)
            missing = max(0, len(counts) - cap)
            floor = sum(sorted(counts.values())[:missing])
            assert palette_bounds.frequency_floor([counts], [cap]) == [floor]
            floors[name] = floor
        assert palette_bounds.frequency_floor([counts], [BASE]) == [0]
        results[scope] = {"cell_count": sum(counts.values()), "distinct": len(counts), "floors": floors}
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 3 — Check whether unknown grouping or padding can restore support", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## Limits", 1)[0].strip()
    receipt = {"protocol_sha256": hashlib.sha256(protocol.encode("utf-8")).hexdigest(),
               "input_sha256": {str(path.relative_to(trial.ROOT)): hashlib.sha256(data).hexdigest()
                                for path, data in ((trial.CSV, csv_bytes), (trial.PHYSICAL, physical_bytes))},
               "validated_cases_each_palette": cases,
               "max_inventory": {name: len(image) for name, image in images.items()},
               "scopes": results, "runtime_seconds": time.perf_counter() - start}
    trial.write_json(RECEIPT, receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
