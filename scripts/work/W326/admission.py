"""Run the historical readers and independent replay guards on synthetic files."""

import ast
import copy
import csv
import inspect
import io
import json
import time
from contextlib import contextmanager

from adapters import ADAPTERS, ALPHABET, decode, encode, menu, panel
from audit import BULK, OUTPUT, admissible, fixture_raw, fixtures, registers, write_json
from corpus import NAMES, triangles
from reference import Trace


@contextmanager
def paths(module, **temporary):
    original = {key: getattr(module, key) for key in temporary}
    try:
        for key, value in temporary.items():
            setattr(module, key, value)
        yield
    finally:
        for key, value in original.items():
            setattr(module, key, value)


def guards_from_source(module):
    """Reuse the actual column-inventory assertion without invoking its enclosing main."""
    source = inspect.getsource(module.main)
    tree = ast.parse(source)
    criteria = [
        node for node in ast.walk(tree) if isinstance(node, ast.Assert)
        and ("len(chart) == 83" == ast.unparse(node.test)
             or "len(glyphs) == SIZE" == ast.unparse(node.test)
             or "len(inventory) == SIZE" == ast.unparse(node.test))
    ]
    assert len(criteria) == 1
    return compile(ast.get_source_segment(source, criteria[0]), module.__name__ + " inventory", "exec")


def w170_body_guard(bodies):
    module = ADAPTERS["W170"].trial
    source = inspect.getsource(module.main)
    tree = ast.parse(source)
    criterion = [node for node in ast.walk(tree) if isinstance(node, ast.Assert)
                 and "body[0] == 66" in ast.unparse(node.test)]
    assert len(criterion) == 1
    check = compile(ast.get_source_segment(source, criterion[0]), module.__name__ + " marker", "exec")
    exec(check, {}, {"bodies": bodies})


def inventory(arm, canonical):
    observed = tuple(sorted({glyph for body in canonical for glyph in body}))
    trial = ADAPTERS[arm.split("-")[0]].trial
    exec(guards_from_source(trial), {},
         {"chart": observed, "glyphs": observed, "inventory": observed, "SIZE": 83})
    return observed


def serializations(panels, raws):
    replay = ADAPTERS["W222"].replay
    records = {}
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("message", "index", "row_pair", "type", "digits_base5", "value"))
    for name, p, raw in zip(NAMES, panels, raws):
        rows = replay.scatter(raw, p[0].stencil)
        trigrams = triangles(rows)
        values = [entry["value"] for entry in trigrams]
        assert values == raw
        records[name] = {"rows": rows, "trigrams": trigrams, "values": values,
                         "rendered_stream": "".join("".join(map(str, row)) + "5" for row in rows)}
        for trigram in trigrams:
            writer.writerow((name, trigram["index"], trigram["row_pair"], trigram["type"],
                             "".join(map(str, trigram["digits"])), trigram["value"]))
    return stream.getvalue(), {"messages": records}


def readers(arm, csv_path, json_path):
    trial, replay = ADAPTERS[arm].trial, ADAPTERS[arm].replay
    if arm == "W004":
        raw = trial.read_eye(csv_path.read_bytes())
        assert raw == replay.read_trigram_digits(csv_path)
        return list(raw.values())
    if arm == "W170":
        with paths(trial, CSV=csv_path):
            raw = trial.read_csv()
        assert raw == replay.physical_streams(json_path, trial.NAMES, triangles)
        w170_body_guard({k: v[1:] for k, v in raw.items()})
        return list(raw.values())
    if arm == "W222":
        with paths(trial, MESSAGES=json_path, TRIGRAMS=csv_path):
            readouts = trial.read_eyes()
        return [[value["frame"], *value["body"]] for value in readouts.values()]
    decoded = trial.read_eye(csv_path.read_bytes(), json_path.read_bytes())
    return [p.raw for p in decoded.values()]


def read_admission():
    BULK.mkdir(parents=True, exist_ok=True)
    chart, panels = next(fixtures("W004"))
    setting = menu("W004")[0]
    seeded = [fixture_raw("W004", p[0], setting, chart, *p[1:])[0] for p in panels]
    panels = [panels[i % 2] for i in range(len(NAMES))]
    raw = [seeded[i % 2].copy() for i in range(len(NAMES))]
    alternate = [r.copy() for r in raw]
    variant = next(x for x in chart if x not in alternate[0][:3])
    # This pair has identical text under every W004 declaration when the other raw cells stay fixed.
    alternate[0][0] = variant
    assert admissible(alternate[0], chart, "W004")
    assert encode("W004", panels[0][0], setting, chart,
                  Trace("W004", panels[0][0], setting, chart, variant).decode(alternate[0]), variant) == alternate[0]

    bad_marker = [r.copy() for r in raw]
    bad_marker[0][1] = variant
    with_double = [r.copy() for r in raw]
    with_double[0][5] = with_double[0][4]
    frame_equals_marker = [r.copy() for r in raw]
    frame_equals_marker[0][0] = 66
    base_csv, base_physical = serializations(panels, raw)
    damaged_json = copy.deepcopy(base_physical)
    changed_pupil = damaged_json["messages"][NAMES[0]]["rows"][0]
    changed_pupil[0] = (changed_pupil[0] + 1) % 5
    lines = base_csv.splitlines(keepends=True)
    data = lines[6].strip().split(",")
    original_number = int(data[-1])
    data[-1] = str((original_number + 1) % 125)
    bad_number_csv = "".join(lines[:6] + [",".join(data) + "\n"] + lines[7:])
    # Cut the last full serialized trigram without updating the physical reference.
    truncated_csv = "".join(lines[:-1])
    catalog = {
        "valid_packet": (base_csv, base_physical, raw, set(ADAPTERS)),
        "legal_raw_frame_change": (*serializations(panels, alternate), alternate, set(ADAPTERS)),
        "wrong_fixed_body_marker": (*serializations(panels, bad_marker), None, set()),
        "adjacent_body_double": (*serializations(panels, with_double), None, set()),
        "raw_frame_equals_body_marker": (*serializations(panels, frame_equals_marker),
                                         frame_equals_marker, set(ADAPTERS) - {"W004"}),
        "numeric_vs_digits_disagree": (bad_number_csv, base_physical, None, set()),
        "physical_pupil_disagrees": (base_csv, damaged_json, raw, {"W004"}),
        "csv_shorter_than_physical": (truncated_csv, base_physical, raw[:-1] + [raw[-1][:-1]], {"W004"}),
    }
    receipt = {}
    for case, (csv_text, document, expect, accepts) in catalog.items():
        csv_path = BULK / f"reader_{case}.csv"
        json_path = BULK / f"reader_{case}.json"
        csv_path.write_text(csv_text, encoding="utf-8")
        json_path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
        result = {}
        for arm in ADAPTERS:
            try:
                parsed = readers(arm, csv_path, json_path)
            except (AssertionError, ValueError, KeyError) as exc:
                assert arm not in accepts, (case, arm, repr(exc))
                result[arm] = type(exc).__name__
                continue
            assert arm in accepts and parsed == expect, (case, arm)
            assert inventory(arm, (body[1:] for body in parsed)) == chart
            result[arm] = "admitted"
        receipt[case] = result
    return receipt


def capture_rejection(invoke, valid_errors):
    try:
        invoke()
    except valid_errors as exc:
        return type(exc).__name__
    raise AssertionError("an intentionally false claim passed the real guard")


def adapter_violations(arm):
    chart, panels = next(fixtures(arm))
    setting = menu(arm)[0]
    (raw, text, _), (other, _, _) = [fixture_raw(arm, p[0], setting, chart, *p[1:]) for p in panels]
    geometry = panels[0][0]
    trial = ADAPTERS[arm.split("-")[0]].trial
    missing_rank = next(g for g in range(125) if g not in chart)
    different_raw = raw.copy()
    different_raw[8] = missing_rank
    unknown = capture_rejection(lambda: decode(arm, geometry, setting, chart, different_raw), (ValueError, KeyError))
    contains_new = [raw[1:], different_raw[1:]]
    only_old = [g for g in chart if g != raw[8]]
    too_many = capture_rejection(lambda: inventory(arm, contains_new), AssertionError)
    too_few = capture_rejection(lambda: inventory(arm, (only_old,)), AssertionError)
    different_raw[8] = next(g for g in chart if g not in raw[7:10])
    wrong_char = next(c for c in ALPHABET if c != text[0])
    wrong_text = wrong_char + text[1:]
    assert encode(arm, geometry, setting, chart, wrong_text, raw[0]) != raw
    if arm == "W004":
        disagreements = capture_rejection(
            lambda: trial.run_menu({"S1": raw[1:]}, {"S1": different_raw[1:]}, chart), AssertionError)
    elif arm == "W170":
        actual = {"S1": raw[1:], "S2": other[1:]}
        disagreements = capture_rejection(
            lambda: trial.run_menu(actual, {"S1": raw[0], "S2": other[0]},
                                   {"S1": different_raw, "S2": other},
                                   registers([raw, other]), chart, eye=True), AssertionError)
    elif arm == "W222":
        info = {"S1": {"frame": raw[0], "stencil": geometry.stencil, "pairs": geometry.pairs}}
        rows = panel(different_raw, geometry).rows
        disagreements = capture_rejection(
            lambda: trial.apply_menu([raw[1:]], info, chart, [rows]), AssertionError)
    else:
        original_panel = panel(raw, geometry)
        if arm == "W279-row":
            row = ADAPTERS["W279"].row
            stale_rows = trial.Panel(different_raw, original_panel.rows, original_panel.sites)
            disagreements = capture_rejection(
                lambda: row.decode_and_verify(stale_rows, list(geometry.spans), setting, chart), AssertionError)
            bad_spans = capture_rejection(
                lambda: row.decode_and_verify(original_panel, [(0, len(raw) - 1)], setting, chart), AssertionError)
        else:
            disagreements = capture_rejection(lambda: trial.verify(wrong_text, original_panel, setting, chart),
                                             AssertionError)
    report = {"missing_rank": unknown, "84_label_chart": too_many, "82_label_chart": too_few,
              "false_replay_or_reference": disagreements}
    if arm == "W279-row":
        report["incorrect_physical_spans"] = bad_spans
    return report


def main():
    start = time.monotonic()
    report = {"reader_admission": read_admission(), "decoder_admission": {
        arm: adapter_violations(arm) for arm in ("W004", "W170", "W222", "W279", "W279-row")}}
    report["runtime_seconds"] = time.monotonic() - start
    print(write_json(OUTPUT / "admission.json", report), json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    main()
