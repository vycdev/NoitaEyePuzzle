"""Freeze and grade the report-only 1,800-CPU-second survivor pilot."""

from collections import Counter
from itertools import chain

from cd2089_banks import GEOMETRY, DEPTH, SPACE, pattern
from cs2093_census import groups
from cs2093_run import (
    BUILD, FULL_CAP, OLD_WORK, OUT, RESERVE, archived, begin, checkpoint,
    deadline, pin, read, screen, worker_limit, write,
)
from dr2012_model import CELLS, MIN_CORRECT, encrypt, make_key, replay, trace


def select(census):
    old, packets, runs = archived()
    labels = packets["labels"]
    manifest = packets["packets"]
    archived_rows = {row["tag"]: row for row in runs}
    selected = list(old["books"]["plants"])[:6]

    def true_case(sheet, target):
        [tag] = [t for t, m in labels.items() if (m["sheet"], m["target"], m["kind"]) == (sheet, target, "true")]
        if target == "plant":
            assert archived_rows[tag]["status"] == "CAPPED"
        else:
            assert not archived_rows[tag]["key"]
        return dict(tag=tag, input=manifest[tag], **labels[tag])

    true = [true_case(sheet, "plant") for sheet in selected]
    near = []
    for sheet in selected:
        eligible = [r["tag"] for r in runs if r["status"] == "CAPPED" and
                    (m := labels[r["tag"]])["sheet"] == sheet and m["target"] == "plant" and
                    m["kind"] == "near" and len(m["detail"]["tree_cell_edits"]) == census["most_common_distance"]]
        if eligible:
            tag = eligible[0]
            assert archived_rows[tag]["input"]["sha256"] == manifest[tag]["sha256"]
            near.append(dict(tag=tag, input=manifest[tag], **labels[tag]))
    assert len(near) >= 3
    return dict(status="FROZEN_PILOT", first_tier_cpu_s=30, second_tier_cpu_s=FULL_CAP,
                true_rule="First six labels in the archived pilot plan's book order.",
                near_rule="Take the first archived 30-second survivor in journal order at the census modal "
                         "exact distance. Use the first three eligible sheets in true-panel order.",
                control_rule="Use the archived true opening on the first two sheets' glyph shuffles.",
                grading="One global 2020-style letter assignment with space fixed. Anchor all unedited "
                        "opening groups and maximize agreement among unnamed letters. Check both legal replays.",
                threshold_characters=MIN_CORRECT, total_characters=CELLS, workers_at_freeze=worker_limit(),
                true_read_minimum=5, stop_after_true_failures=2,
                near_max_low_accuracy_keys=0, control_max_legal_keys=0,
                near_edit_distance=census["most_common_distance"], true=true, near=near[:3],
                controls=[true_case(sheet, "shuffle") for sheet in selected[:2]],
                reader=pin(BUILD / "js2005-v1"), census=pin(OUT / "STAGE1.json"))


def anchoring(found, truth, deleted):
    from scipy.optimize import linear_sum_assignment

    names = {SPACE: SPACE}
    for body in range(len(truth)):
        for offset in range(DEPTH):
            if (body, offset) in deleted:
                continue
            a, b = found[body][offset], truth[body][offset]
            assert names.setdefault(a, b) == b
    assert len(set(names.values())) == len(names)
    source_missing = sorted(set(range(SPACE)) - set(names))
    target_missing = sorted(set(range(SPACE)) - set(names.values()))
    if source_missing:
        counts = Counter(zip(chain.from_iterable(found), chain.from_iterable(truth), strict=True))
        weights = [[counts[a, b] for b in target_missing] for a in source_missing]
        i, j = linear_sum_assignment(weights, maximize=True)
        names.update({source_missing[a]: target_missing[b] for a, b in zip(i, j, strict=True)})
    return names


def evaluate(spec, path, row, tree_groups):
    row.update(sheet=spec["sheet"], kind=spec["kind"], target=spec["target"], planted_width=spec["size"],
               read=False, correct=None)
    if not row["key"]:
        return row
    from cs2093_run import previous

    glyphs = read(path)["ciphertext"]
    [witness] = read(path.with_name("witnesses.json"))
    key = make_key(witness["q"], 1, witness["sites"], witness["separator_row"])
    key = previous.complete_readers(key, witness["plaintext"])
    assert encrypt(key, witness["plaintext"]) == glyphs and trace(key, glyphs) == witness["plaintext"]
    if spec["target"] == "shuffle":
        return row
    planted = read(OLD_WORK / "pilot_answers" / f"{spec['sheet']}.json")
    truth = planted["plaintext"]
    assert len(replay(planted["key"], truth, glyphs)) == 9
    assert pattern(witness["plaintext"]) == read(path)["pattern"]
    edited_groups = [tree_groups[g] for g, *_ in spec["detail"].get("tree_cell_edits", [])]
    names = anchoring(witness["plaintext"], truth, set(chain.from_iterable(edited_groups)))
    named = [[names[a] for a in body] for body in witness["plaintext"]]
    completed_sites = key["sites"][:]
    for a, b in names.items():
        completed_sites[b] = key["sites"][a]
    key = {**key, "sites": completed_sites}
    assert len(replay(key, named, glyphs)) == 9
    differences = [[i, j] for i, (a, b) in enumerate(zip(named, truth, strict=True))
                   for j, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    correct = CELLS - len(differences)
    certificate = path.with_name("certified_key.json")
    write(certificate, dict(key=key, plaintext=named))
    row.update(correct=correct, accuracy=correct / CELLS, difference_positions=differences,
               selected=pin(certificate), read=correct >= MIN_CORRECT and row["status"] in ("KEY", "CAPPED"))
    return row


def pilot():
    census = read(OUT / "STAGE1.json")
    assert census["status"] == "PASS"
    begin("STAGE2")
    file = OUT / "PILOT_PLAN.json"
    plan = select(census)
    if file.exists():
        saved = read(file)
        plan["workers_at_freeze"] = saved["workers_at_freeze"]
        assert saved == plan
    else:
        write(file, plan)
    limit = deadline() - RESERVE
    tree_groups = groups(read(GEOMETRY))

    def run(label, specs, stop=lambda rows: False):
        indexed = {row["tag"]: row for row in specs}
        return screen(label, {tag: row["input"] for tag, row in indexed.items()}, FULL_CAP, limit,
                      stop=stop, grade=lambda tag, path, row: evaluate(indexed[tag], path, row, tree_groups))

    def true_failures(rows):
        return sum(not r["read"] and r["status"] in ("KEY", "KEYLESS", "CAPPED") for r in rows.values())

    def completed(rows):
        return sum(r["status"] in ("KEY", "KEYLESS", "CAPPED") for r in rows.values())

    true = run("stage2_true", plan["true"], lambda rows: true_failures(rows) >= plan["stop_after_true_failures"])
    reads = sum(row["read"] for row in true.values())
    near, controls = {}, {}
    if reads >= plan["true_read_minimum"] and completed(true) == len(plan["true"]):
        near = run("stage2_near", plan["near"])
        controls = run("stage2_shuffles", plan["controls"])
    low = [r for r in near.values() if r["key"] and not r["read"]]
    null_keys = sum(r["key"] for r in controls.values())
    if true_failures(true) >= plan["stop_after_true_failures"] or low or null_keys:
        status = "FAIL"
    elif completed(near) == len(plan["near"]) and completed(controls) == len(plan["controls"]):
        status = "PASS"
    else:
        status = "INCOMPLETE"
    checkpoint("STAGE2", status=status, plan=pin(file), true_reads=reads, true_planned=len(plan["true"]),
               true_completed=completed(true), true_failures=true_failures(true),
               true=sorted(true.values(), key=lambda r: [x["tag"] for x in plan["true"]].index(r["tag"])),
               near=list(near.values()), controls=list(controls.values()),
               near_legal_keys=sum(r["key"] for r in near.values()), near_reads=sum(r["read"] for r in near.values()),
               near_low_accuracy_keys=len(low), control_keys=null_keys,
               cpu_s=sum(r["cpu_s"] for r in chain(true.values(), near.values(), controls.values())))
