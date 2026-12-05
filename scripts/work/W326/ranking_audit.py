"""Replay the literal report selectors on admitted synthetic score interventions."""

import ast
import inspect
import time
from collections import Counter

from adapters import ADAPTERS, decode, encode, menu
from audit import (
    BULK, OUTPUT, admissible, check_offered, compare_mutation, fixture_raw, fixtures,
    legal_replacements, ordinary, registers, stub_report, write_json,
)
from reference import Trace, changed_positions, physical_check


def source_tree(function):
    source = inspect.getsource(function)
    return source, ast.parse(source)


def excerpt(function, predicate):
    source, tree = source_tree(function)
    nodes = [node for node in ast.walk(tree) if predicate(node)]
    assert len(nodes) == 1, (function.__module__, len(nodes))
    return ast.get_source_segment(source, nodes[0]), nodes[0]


def assigns(node, name):
    return (isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name) and node.targets[0].id == name)


def selects_into(node, field):
    return isinstance(node, ast.If) and ast.unparse(node.test).startswith(field)


def compiled_source():
    w170 = ADAPTERS["W170"].trial.main
    w222 = ADAPTERS["W222"].trial.main
    w279 = ADAPTERS["W279"].trial.main
    w279_row = ADAPTERS["W279"].row.main
    arms = {
        "W170": (excerpt(w170, lambda n: assigns(n, "comparison"))[0],
                 excerpt(w170, lambda n: selects_into(n, "assignment not in selected"))[0]),
        "W222": (excerpt(w222, lambda n: selects_into(n, "mask not in best"))[0],),
        "W279": (excerpt(w279, lambda n: assigns(n, "selected"))[0],),
    }
    source, tree = source_tree(w279_row)
    draw = [value for node in ast.walk(tree) if isinstance(node, ast.Dict)
            for key, value in zip(node.keys, node.values)
            if isinstance(key, ast.Constant) and key.value == "read_draw_one_based"]
    assert len(draw) == 1 and ast.literal_eval(draw[0]) == 1
    snippets = {arm: "\n".join(code) for arm, code in arms.items()}
    codes = {arm: compile(source, f"{arm} historical selector", "exec")
             for arm, source in snippets.items()}
    return codes, {**snippets, "W279-row": ast.get_source_segment(source, draw[0])}


CODES, SELECTOR_SOURCE = compiled_source()


def groups(arm):
    if arm == "W170":
        return (0, 1)
    if arm == "W222":
        return ADAPTERS[arm].trial.MASKS
    return tuple(range(1, len(menu(arm)) + 1))


def groups_for(arm, setting, index):
    if arm == "W170":
        return setting[1]
    if arm == "W222":
        return setting[0]
    return index


def score(arm, fields):
    return fields[{"W170": "ordinary_letters", "W222": "ordinary", "W279": "palette"}[arm]]


def select(arm, draws):
    """Call the extracted branches, then check against an independently sorted list."""
    selected, best = {}, {}
    observations = {group: [] for group in groups(arm)}
    for replicate, rows in enumerate(draws, 1):
        for index, (setting, (texts, fields)) in enumerate(zip(menu(arm), rows), 1):
            group = groups_for(arm, setting, index)
            observations[group].append((score(arm, fields), replicate, index))
            if arm == "W170":
                row = {**fields, "texts": texts}
                exec(CODES[arm], {}, {"selected": selected, "assignment": group,
                                     "row": row, "j": index, "i": replicate})
            if arm == "W222":
                exec(CODES[arm], {}, {"best": best, "mask": group, "counts": fields,
                                     "replicate": replicate, "index": index, "packet": texts})
    if arm == "W170":
        actual = {group: (entry[1]["ordinary_letters"], entry[1]["replicate"], entry[1]["setting"])
                  for group, entry in selected.items()}
    elif arm == "W222":
        actual = {group: entry[:3] for group, entry in best.items()}
    else:
        actual = {}
        for group, candidates in observations.items():
            local = {"NULL_COUNT": len(draws), "control_counts": [entry[0] for entry in candidates]}
            exec(CODES[arm], {}, local)
            actual[group] = candidates[local["selected"]]
    if arm == "W170":
        order_key = lambda record: (-record[0], record[2], record[1])
    else:
        order_key = lambda record: (-record[0], record[1], record[2])
    expected = {group: sorted(candidates, key=order_key)[0]
                for group, candidates in observations.items()}
    assert actual == expected
    return actual


def raise_score(arm, panel, chart, raw, original, setting):
    """Return a single forward-encoded rank move with a positive score delta."""
    trace = Trace(arm, panel[0], setting, chart, raw[0])
    for index in range(2, len(raw)):
        for glyph in legal_replacements(raw, index, chart, trace.rank):
            _, old, new = trace.mutation(raw, original, index, glyph)
            delta = ordinary(new, arm) - ordinary(old, arm)
            if delta <= 0:
                continue
            altered, actual, changed, _ = compare_mutation(
                arm, panel[0], setting, chart, raw, original, trace, index, glyph, None)
            assert admissible(altered, chart, arm)
            assert encode(arm, panel[0], setting, chart, actual, raw[0]) == altered
            physical_check(altered, panel[0])
            return altered, actual, {
                "raw_index": index, "raw_rank_move": [trace.rank[raw[index]], trace.rank[glyph]],
                "output_indices": changed, "output_before": "".join(original[i] for i in changed),
                "output_after": "".join(actual[i] for i in changed), "delta": delta,
            }
    raise AssertionError(("could not raise score", arm, setting))


def strict_and_tie(arm):
    examples = []
    results = Counter()
    for serial, (chart, panels) in enumerate(fixtures(arm)):
        settings = menu(arm)
        planted = settings[serial % len(settings)]
        raws = [fixture_raw(arm, p[0], planted, chart, *p[1:])[0] for p in panels]
        base = check_offered(arm, panels, chart, raws, registers(raws) if arm == "W170" else {})
        baseline = select(arm, (base, base))
        stubs = [stub_report(arm, panels, chart, setting)[0] for setting in settings]
        stub_rows = [(entry["texts"], entry["fields"]) for entry in stubs]
        stub_baseline = select(arm, (stub_rows, stub_rows))
        for group, original in baseline.items():
            old_score, old_draw, old_index = original
            assert old_draw == 1 and stub_baseline[group][1] == 1
            setting = settings[old_index - 1]
            text, other = base[old_index - 1][0]
            modified, output, witness = raise_score(arm, panels[0], chart, raws[0], text, setting)
            variant = [modified, raws[1]]
            other_fields = registers(variant) if arm == "W170" else {}
            candidates = check_offered(arm, panels, chart, variant, other_fields, setting, (output, other))
            new_score, new_draw, new_index = select(arm, (base, candidates))[group]
            assert new_draw == 2 and new_score >= old_score + witness["delta"]
            assert select(arm, (stub_rows, stub_rows)) == stub_baseline
            results["strict_draw_changes"] += 1
            if serial == 0:
                examples.append({"group": group, "before": original, "after": (new_score, new_draw, new_index),
                                 "positive_witness": witness, "stub_winner": stub_baseline[group]})
    return {"counts": results, "examples": examples}


def dedup():
    arm = "W222"
    chart, panels = next(fixtures(arm))
    setting = menu(arm)[0]
    a = [fixture_raw(arm, p[0], setting, chart, *p[1:]) for p in panels]
    base = tuple(entry[1] for entry in a)
    _, changed, witness = raise_score(arm, panels[0], chart, a[0][0], base[0], setting)
    BULK.mkdir(parents=True, exist_ok=True)
    output = BULK / "w222_dedup_fixture.txt"
    source = ADAPTERS[arm].trial
    assert source.display_packets(output, "Synthetic duplicate reports", [(1, 1, base), (2, 1, base)]) == 1
    assert "Identical to Null 1, setting 1" in output.read_text()
    assert source.display_packets(output, "Synthetic separated reports",
                                  [(1, 1, base), (2, 1, (changed, base[1]))]) == 2
    assert "Identical to" not in output.read_text()
    return witness


def blocks_and_first_draw():
    import random

    from adapters import panel
    from reference import blocks

    source = ADAPTERS["W279"]
    rng = random.Random(20261204327)
    records = []
    for setting in menu("W279-row"):
        count = Counter()
        for chart, panels in fixtures("W279-row"):
            for p in panels:
                geom = p[0]
                raw, text, _ = fixture_raw("W279-row", geom, setting, chart, *p[1:])
                original = panel(raw, geom)
                all_blocks = blocks("W279-row", geom, setting[0])
                text_bag = Counter(text[start:stop] for start, stop in all_blocks)
                for _ in range(39):
                    shuffled, _, changes = source.row.shuffled_blocks(original, geom.spans, setting[0], rng)
                    actual = source.row.decode_and_verify(shuffled, list(geom.spans), setting, chart)
                    assert admissible(shuffled.raw, chart, "W279-row")
                    assert ordinary(actual, "W279-row") == ordinary(text, "W279-row")
                    assert Counter(actual[start:stop] for start, stop in all_blocks) == text_bag
                    assert (actual != text) == (changes > 0)
                    count["aligned_null_panels"] += 1
                    count["changed_text_with_exact_tied_score"] += int(actual != text)
        records.append({"setting": setting, **count})
    return records


def main():
    start = time.monotonic()
    report = {"selector_source": SELECTOR_SOURCE}
    for arm in ("W170", "W222", "W279"):
        report[arm] = strict_and_tie(arm)
        print(arm, report[arm]["counts"], flush=True)
    report["W222_text_deduplication"] = dedup()
    report["W279-row"] = blocks_and_first_draw()
    report["seconds"] = round(time.monotonic() - start, 6)
    pin = write_json(OUTPUT / "selectors.json", report)
    print("selectors", pin, report["seconds"], flush=True)


if __name__ == "__main__":
    main()
