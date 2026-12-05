"""Audit W170's register fields and W222's ordinary-run boundary with legal fixtures."""

import time
from collections import Counter
from itertools import combinations

from adapters import ADAPTERS, ALPHABET, decode, encode, menu
from audit import NAMES, OUTPUT, admissible, fixture_raw, fixtures, legal_replacements, write_json
from reference import PINS, Trace, changed_positions, pin_index


ARM = "W170"


def pin_pair(raws, origin, a, b):
    return tuple(int(PINS[pin_index(t, raw[0], origin)]) for raw, t in zip(raws, (a, b)))


def row(left, right, length, distinct, literal):
    return (("S1", left), ("S2", right), length, distinct, literal)


def independently_forward(arm, setting, chart, panels, raws):
    texts = []
    for panel, raw in zip(panels, raws):
        assert admissible(raw, chart, arm)
        trace = Trace(arm, panel[0], setting, chart, raw[0])
        text = trace.decode(raw)
        assert encode(arm, panel[0], setting, chart, text, raw[0]) == raw
        assert decode(arm, panel[0], setting, chart, raw) == text
        texts.append(text)
    return texts


def atlas_fields(chart, panels, raws, setting, registers):
    trial = ADAPTERS[ARM].trial
    texts = independently_forward(ARM, setting, chart, panels, raws)
    bodies = dict(zip(NAMES, (raw[1:] for raw in raws)))
    trial.verify_atlas(registers, bodies)
    actual = trial.arrow_counts(registers, bodies, dict(zip(NAMES, (raw[0] for raw in raws))),
                                dict(zip(NAMES, texts)), setting, chart, True)
    unique = {}
    local = {}
    for key, ((_, a), (_, b), span, _, _) in registers.items():
        edges = [(a + pos, b + pos) for pos in range(span)]
        counts = Counter()
        arrow_classes = set()
        for i, j in edges:
            pins = pin_pair(raws, setting[0], i, j)
            match = texts[0][i] == texts[1][j]
            same_pin = pins[0] == pins[1]
            unique[(i, j)] = same_pin, match
            counts["equal_pin"] += same_pin
            counts["equal_pin_matches"] += same_pin and match
            counts["different_pin_matches"] += not same_pin and match
            arrow_classes.add((pins, raws[0][i + 1], raws[1][j + 1]))
        local[key] = {field: counts[field] for field in
                      ("equal_pin", "equal_pin_matches", "different_pin_matches")}
        local[key]["repeated_arrow_occurrences"] = span - len(arrow_classes)
    expected = {"unique_edges": len(unique),
                "equal_pin_edges": sum(equal_pin for equal_pin, _ in unique.values()),
                "equal_pin_matches": sum(equal_pin and match for equal_pin, match in unique.values()),
                "different_pin_matches": sum(not equal_pin and match for equal_pin, match in unique.values()),
                "listed_matches": sum(f["equal_pin_matches"] + f["different_pin_matches"] for f in local.values()),
                "matches": sum(match for _, match in unique.values()), "by_row": local}
    assert expected == actual
    return actual


def comparison_witness(chart, panels, raw, setting, same_pin):
    maps = [Trace(ARM, p[0], setting, chart, r[0]).scalars for p, r in zip(panels, raw)]
    for a in range(2, 31):
        for b in range(a + 1, a + 14):
            pins = pin_pair(raw, setting[0], a, b)
            if (pins[0] == pins[1]) != same_pin:
                continue
            _, left, shift_a = maps[0][a]
            _, right, shift_b = maps[1][b]
            x = raw[0][a + 1]
            output = (left[x] - shift_a) % 83
            y = next(g for g in right if right[g] == (output + shift_b) % 83)
            if y in (x, raw[1][b], raw[1][b + 2]):
                continue
            x_other = next(g for g in legal_replacements(raw[0], a + 1, chart, maps[0][a][1])
                           if g != y)
            matched = [raw[0].copy(), raw[1].copy()]
            matched[1][b + 1] = y
            miss = [matched[0].copy(), matched[1]]
            miss[0][a + 1] = x_other
            registers = {name: row(a, b, 1, 1, 0) for name in ("R1", "R2")}
            fields_before = atlas_fields(chart, panels, matched, setting, registers)
            fields_after = atlas_fields(chart, panels, miss, setting, registers)
            selected_field = "equal_pin_matches" if same_pin else "different_pin_matches"
            assert fields_before[selected_field] == fields_before["matches"] == 1
            assert fields_after[selected_field] == fields_after["matches"] == 0
            assert fields_before["listed_matches"] == 2 and fields_after["listed_matches"] == 0
            assert fields_before["unique_edges"] == fields_after["unique_edges"] == 1
            assert fields_before["equal_pin_edges"] == fields_after["equal_pin_edges"] == int(same_pin)
            # If possible this same witness moves the menu-max diagnostic.
            hits_then = [atlas_fields(chart, panels, matched, candidate, registers)["matches"]
                         for candidate in menu(ARM)]
            hits_now = [atlas_fields(chart, panels, miss, candidate, registers)["matches"]
                        for candidate in menu(ARM)]
            return {"positions": (a, b), "pins": pins, "raw_match": [x, y], "raw_miss": [x_other, y],
                    "before": fields_before, "after": fields_after,
                    "menu_matches_before": hits_then, "menu_matches_after": hits_now}
    raise AssertionError(("no stratum witness", setting, same_pin))


def repeated_witness(chart, panels, raw, setting):
    length = 8
    for a in range(2, 31):
        for b in range(2, 31):
            phases = [pin_pair(raw, setting[0], a + i, b + i) for i in range(length)]
            pairs = [(i, j) for i, j in combinations(range(length), 2) if j - i > 1]
            alias = next(((i, j) for i, j in pairs if phases[i] == phases[j]), None)
            split = next(((i, j) for i, j in pairs if phases[i] != phases[j]), None)
            if alias is None or split is None:
                continue
            outside = {raw[0][a], raw[0][a + length + 1], raw[1][b], raw[1][b + length + 1]}
            labels = [g for g in chart if g not in outside][:2 * length]
            baseline = [r.copy() for r in raw]
            variant = [r.copy() for r in raw]
            for body, start in enumerate((a, b)):
                part = labels[body * length:(body + 1) * length]
                baseline[body][start + 1:start + length + 1] = part
                variant[body][start + 1:start + length + 1] = part
                baseline[body][start + alias[1] + 1] = part[alias[0]]
                variant[body][start + split[1] + 1] = part[split[0]]
            registers = {"R1": row(a, b, length, length - 1, 0)}
            first = atlas_fields(chart, panels, baseline, setting, registers)
            second = atlas_fields(chart, panels, variant, setting, registers)
            assert first["by_row"]["R1"]["repeated_arrow_occurrences"] == 1
            assert second["by_row"]["R1"]["repeated_arrow_occurrences"] == 0
            assert first["equal_pin_edges"] == second["equal_pin_edges"]
            return {"spans": [(a, a + length), (b, b + length)], "phases": phases,
                    "repeated_alias_positions": alias, "repeated_split_positions": split,
                    "before": first, "after": second}
    raise AssertionError(("no registered repeat witness", setting))


def frame_witness(chart, panels, raw, setting):
    after = [r.copy() for r in raw]
    after[0][0] = (after[0][0] + 1) % 125
    for a in range(2, 31):
        b = a + 1
        before_pins = pin_pair(raw, setting[0], a, b)
        after_pins = pin_pair(after, setting[0], a, b)
        if (before_pins[0] == before_pins[1]) == (after_pins[0] == after_pins[1]):
            continue
        registers = {"R1": row(a, b, 1, 1, int(raw[0][a + 1] == raw[1][b + 1]))}
        f1 = atlas_fields(chart, panels, raw, setting, registers)
        f2 = atlas_fields(chart, panels, after, setting, registers)
        assert f1["equal_pin_edges"] != f2["equal_pin_edges"]
        return {"frame": [raw[0][0], after[0][0]], "positions": [a, b], "pins": [before_pins, after_pins],
                "equal_pin_edges": [f1["equal_pin_edges"], f2["equal_pin_edges"]]}
    raise AssertionError(("missing frame-to-register witness", setting))


def metric_empty_and_run():
    arm = "W222"
    chart, panels = next(fixtures(arm))
    trial = ADAPTERS[arm].trial
    setting = ("zero", "HIISIANVIL", "row")
    texts, raws = [], []
    for p in panels:
        trace = Trace(arm, p[0], setting, chart, p[1])
        first = trace.scalars[0][1][66]
        assert first in range(31, 82)
        text = ALPHABET[first] * len(p[0].row_ids)
        texts.append(text)
        raws.append(encode(arm, p[0], setting, chart, text, p[1]))
    assert independently_forward(arm, setting, chart, panels, raws) == texts
    assert all(set(raw[1:]) == set(chart) for raw in raws)
    try:
        trial.metrics(texts)
    except ValueError as exc:
        assert str(exc) == "max() arg is an empty sequence"
        exception = str(exc)
    else:
        raise AssertionError("all nonordinary unexpectedly scored")
    logical_pos = [5, 6, 12]
    before = [list(texts[0]), list(texts[1])]
    for k in (logical_pos[0], logical_pos[2]):
        before[0][k] = "A"
    after = [before[0].copy(), before[1]]
    after[0][logical_pos[2]] = texts[0][logical_pos[2]]
    after[0][logical_pos[1]] = "A"
    inputs = []
    for ptexts in (before, after):
        pt = ["".join(text) for text in ptexts]
        ct = [encode(arm, p[0], setting, chart, text, p[1]) for p, text in zip(panels, pt)]
        assert independently_forward(arm, setting, chart, panels, ct) == pt
        inputs.append((ct, trial.metrics(pt)))
    assert inputs[0][1]["ordinary"] == inputs[1][1]["ordinary"] == 2
    assert inputs[0][1]["longest_ordinary_run"] == 1 and inputs[1][1]["longest_ordinary_run"] == 2
    # Moving one ordinary character between bodies changes the vector but not the pooled score.
    redistributed = [after[0].copy(), after[1].copy()]
    redistributed[0][logical_pos[0]] = texts[0][logical_pos[0]]
    redistributed[1][logical_pos[0]] = "A"
    pt = ["".join(text) for text in redistributed]
    ct = [encode(arm, p[0], setting, chart, text, p[1]) for p, text in zip(panels, pt)]
    assert independently_forward(arm, setting, chart, panels, ct) == pt
    vector = trial.metrics(pt)
    assert vector["ordinary_by_body"] == [1, 1] and vector["ordinary"] == 2
    return {"admitted_zero_ordinary_error": exception, "zero_ordinary_lengths": list(map(len, texts)),
            "zero_ordinary_symbol": [t[0] for t in texts], "logical_sites": logical_pos,
            "changed_raw_positions": changed_positions(inputs[0][0][0], inputs[1][0][0]),
            "metrics_before": inputs[0][1], "metrics_after": inputs[1][1], "redistributed": vector}


def main():
    start = time.monotonic()
    chart, panels = next(fixtures(ARM))
    report = []
    for setting in menu(ARM):
        raws = [fixture_raw(ARM, p[0], setting, chart, *p[1:])[0] for p in panels]
        item = {"setting": setting,
                "same_pin": comparison_witness(chart, panels, raws, setting, True),
                "different_pin": comparison_witness(chart, panels, raws, setting, False),
                "repeated_arrows": repeated_witness(chart, panels, raws, setting)}
        if setting[0] == "frame":
            item["frame_pin_counts"] = frame_witness(chart, panels, raws, setting)
        report.append(item)
    metrics = metric_empty_and_run()
    result = {"atlas": report, "W222_metrics": metrics, "runtime_seconds": time.monotonic() - start}
    print(write_json(OUTPUT / "special_scores.json", result), metrics)
    print("Atlas settings:", len(report),
          "menu maxima moved:", sum(max(case["menu_matches_before"]) != max(case["menu_matches_after"])
                                    for item in report for case in (item["same_pin"], item["different_pin"])))


if __name__ == "__main__":
    main()
