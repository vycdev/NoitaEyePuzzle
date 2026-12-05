"""Enumerate single-pupil physical interventions in every literal declaration."""

import random
import time
from collections import Counter

from adapters import ADAPTERS, decode, encode, menu
from audit import ARMS, OUTPUT, SOURCE, admissible, fixture_raw, fixtures, write_json
from corpus import triangles
from reference import Trace, changed_positions, geometry_from_widths


SEED = 20261204331
WIDTHS = ((1, 61, 3, 5, 7, 9, 10, 5), (64, 3, 1, 3, 9, 11, 13, 5))


def make_panels(arm):
    chart, _ = next(fixtures(arm))
    rng = random.Random(SEED)
    values = []
    for frame, widths, prose in zip((123, 32), WIDTHS, SOURCE):
        geom = geometry_from_widths(widths)
        length = len(geom.row_ids) - int(arm == "W004")
        values.append((geom, frame, prose[:length], rng.sample(chart, len(chart))))
    return chart, values


def classification(arm, geom, chart, raw, i, replacement):
    if i == 0:
        return "raw_frame_rejected_seam" if arm == "W004" and replacement == 66 else "raw_frame_admitted"
    if i == 1:
        return "rigid_marker"
    if replacement not in chart:
        return "outside_supplied_chart"
    if replacement == raw[i - 1] or (i + 1 < len(raw) and replacement == raw[i + 1]):
        return "adjacent_double"
    return "mutable_payload"


def verify_physical(rows, geom, indices, orient, raw, rendered):
    row, col = indices
    changed = [line.copy() for line in rows]
    changed[row][col] = orient
    trigrams = triangles(changed)
    assert [entry["value"] for entry in trigrams] == raw
    swaps, packed = ADAPTERS["W222"].replay, ADAPTERS["W279"].replay
    assert [entry.value for entry in swaps.reconstruct(changed)] == raw
    assert packed.read_pupils(changed, geom.sites) == raw
    if rendered:
        assert packed.render_pupils(raw, list(map(len, changed)), geom.sites) == changed


def audit_setting(arm, chart, panels, setting):
    data = ADAPTERS[arm.split("-")[0]]
    if arm == "W170":
        tables = data.trial.inverse(data.trial.chart_pair(chart))
    else:
        tables = None
    counts, classes, witnesses = Counter(), Counter(), {}
    for leg, p in enumerate(panels, 1):
        geom = p[0]
        raw, text, trace = fixture_raw(arm, geom, setting, chart, *p[1:])
        assert set(raw[1:]) == set(chart)
        rows = ADAPTERS["W222"].replay.scatter(raw, geom.stencil)
        actual_stencil = ADAPTERS["W222"].replay.reconstruct(rows)
        assert [entry.coordinates for entry in actual_stencil] == geom.sites
        for i, t in enumerate(actual_stencil):
            kind = t.direction
            row_width = geom.widths[t.row_pair]
            ragged = row_width % 2 and (i == len(raw) - 1 or geom.stencil[i + 1].row_pair != t.row_pair)
            for place, (r, c) in enumerate(t.coordinates):
                old = rows[r][c]
                for orientation in range(5):
                    if orientation == old:
                        continue
                    replacement = raw[i] + (orientation - old) * 5 ** (2 - place)
                    digits = list(t.digits)
                    assert digits[place] == old
                    digits[place] = orientation
                    assert int("".join(map(str, digits)), 5) == replacement
                    category = classification(arm, geom, chart, raw, i, replacement)
                    counts[category] += 1
                    classes[(kind, place, category, bool(ragged))] += 1
                    variant = raw[:i] + [replacement] + raw[i + 1:]
                    eligible = category in ("raw_frame_admitted", "mutable_payload")
                    assert eligible == admissible(variant, chart, arm)
                    if category == "mutable_payload":
                        start, before, after = trace.mutation(raw, text, i, replacement)
                        expected = text[:start] + after + text[start + len(before):]
                        assert expected == decode(arm, geom, setting, chart, variant, tables)
                        assert before != after
                        num_changed = sum(a != b for a, b in zip(before, after))
                        counts[f"mutable_changes_{num_changed}"] += 1
                    elif eligible:
                        new_frame = replacement
                        after = Trace(arm, geom, setting, chart, new_frame).decode(variant)
                        assert after == decode(arm, geom, setting, chart, variant, tables)
                        if arm != "W170" or setting[0] == "zero":
                            assert after == text
                        counts["frame_glyph_changes_text"] += int(after != text)
                    identifier = f"{kind}:{place}:{category}:{'ragged' if ragged else 'complete'}"
                    if identifier in witnesses:
                        continue
                    verify_physical(rows, geom, (r, c), orientation, variant, eligible)
                    proof = {"panel": leg, "raw_index": i, "pupil_rc": [r, c], "orientation": [old, orientation],
                             "glyph_before_after": [raw[i], replacement]}
                    if eligible:
                        actual = decode(arm, geom, setting, chart, variant, tables)
                        assert encode(arm, geom, setting, chart, actual, variant[0]) == variant
                        proof["output_positions"] = changed_positions(text, actual)
                    witnesses[identifier] = proof
    for kind in ("up", "down"):
        for place in range(3):
            assert sum(value for (direction, pos, category, _), value in classes.items()
                       if direction == kind and pos == place and category == "mutable_payload") > 0
    return {"setting": setting, "counts": counts, "roles": [[*key, count] for key, count in sorted(classes.items())],
            "witnesses": witnesses}


def main():
    start = time.monotonic()
    report = []
    for arm in ARMS:
        chart, panels = make_panels(arm)
        results = [audit_setting(arm, chart, panels, setting) for setting in menu(arm)]
        totals = sum((entry["counts"] for entry in results), Counter())
        receipt = {"arm": arm, "seed": SEED, "synthetic_row_pair_lengths": WIDTHS, "settings": results, "total": totals}
        pin = write_json(OUTPUT / f"pupils_{arm.lower()}.json", receipt)
        print(arm, totals, pin, flush=True)
        report.append({"arm": arm, "total": totals, "receipt": pin})
    total = sum((entry["total"] for entry in report), Counter())
    receipt = {"arms": report, "total": total, "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "pupils.json", receipt), receipt["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
