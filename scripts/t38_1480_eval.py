"""Offline tracing and grading for the synthetic TRACE38 cases."""
from pathlib import Path

from t38_1480_run import ROOT, baseline, frontier, load, path, pin, stream, verify_key, clean

from fg1389_run import model_source
from lf1458_family import make_context
from pf1474_archives import json_hash


def replay_panel(binary, base, *, identical=True, flags=()):
    inputs = load(baseline.PARENT / "PANEL_INPUTS.json")["cases"]["en1"]
    old = load(baseline.PARENT / "PANEL_OUTPUTS.json")["cases"]["en1"]
    for name in ("input", "native", "readers", "clause"):
        path(inputs[name])
    task, native = frontier("en1", inputs, base, binary=binary, flags=flags)
    receipt = yield task
    clean(receipt)
    witness_path = stream(native, "alltexts.jsonl")
    witness = pin(witness_path) if witness_path.is_file() else None
    if identical:
        expected = next(row for row in old["streams"]
                        if Path(row["path"]).name == "native.json.alltexts.jsonl")
        path(expected)
        assert witness["sha256"] == expected["sha256"]
    decision, pool = yield from baseline.decide_one(inputs, native, receipt, baseline.PREFIXES_716)
    if identical:
        for field in ("C1", "count"):
            assert decision[field] == old["decision"][field]
        for field in ("C1_pick", "C1_P_pick"):
            for id_field in ("text_sha256", "witness"):
                before = old["decision"][field][id_field]
                after = decision[field][id_field]
                assert (before == after if id_field == "text_sha256" else before["sha256"] == after["sha256"])
    plan = load(baseline.PARENT / "PANEL_PLAN.json")
    case = next(row for row in plan["cases"] if row["case"] == "en1")
    plain, offsets = model_source(plan["framing"])["source"](
        path(case["book"]["body"]).read_text(), inputs["source"]["seed"])
    assert offsets == inputs["source"]["offsets"]
    readers = inputs["reader_coordinates"]
    key, _ = make_context(readers)["keygen"](case["key_seed"], 29)
    answer = dict(key, plaintext=plain, readers=readers)
    assert json_hash(answer) == inputs["answer_sha256"]
    grade = baseline.grade_pick(decision["C1_P_pick"], pool.case, verify_key(pool.case, answer))
    if identical:
        assert grade["correct"] == 1027
    return dict(certificate_stream=witness, identical_required=identical, child=receipt,
                C1=decision["C1"], C1_P=grade, count=decision["count"])


def planted_answer(tag, row):
    group, case = tag.split("_", 1)
    _, source, spec = baseline.parent_sources(group, case)
    assert source == row["source"]
    expected, alternate = spec
    return load(baseline.verify_at(expected, alternate)), expected


def domain_values(row, key):
    raw = path(row["native"]).read_text().splitlines()
    n, a, *_ = map(int, raw[0].split())
    states, edges, _ = map(int, raw[a+2].split())
    physical = [[(v+1) % n for v in move] for move in key["T"]]
    trajectory = [None]*states
    trajectory[0] = key["q"]
    for edge in raw[a+3:a+3+edges]:
        parent, child, letter = map(int, edge.split())
        assert trajectory[child] is None
        trajectory[child] = [trajectory[parent][site] for site in physical[letter]]
    return [value for row in physical + trajectory
            for values in (row, [row.index(card) for card in range(n)]) for value in values]
