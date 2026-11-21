"""Opened Noita practice checks and the TIECORROB360 run entry point."""
from contextlib import contextmanager
import json
from pathlib import Path
import sys
from unittest.mock import patch

import cr1558_common as common
from cr1558_common import (CORE, DEV, GEOMETRY, OLD, OUT, PLANTS, TRIMMED, WORK, START, PY,
                          awake, canonical, checkpoint, git_pin, invoke, local_case, local_copy,
                          pin, read, verify, write)
from cr1558_rules import Evidence, RULES, pairs, score

CODE = [Path(f"scripts/cr1558_{part}.py") for part in ("common", "rules", "run", "fresh", "sources")]


def pins():
    from sc1409_sat import SEED
    import pysolvers

    prior = read(DEV / "PINS.json")
    solver, pipeline = prior["solver"], prior["pipeline"]
    assert SEED == solver["native_seed"] == 1409
    assert Path(pysolvers.__file__).resolve() in {Path(p["path"]).resolve() for p in solver["dependencies"]}
    files = [verify(p) for section in ("dependencies", "archives", "historical") for p in solver[section]]
    files.extend(verify(solver[k]) for k in ("pins", "actual_python", "geometry", "oracle_ties",
                                           "original_plants", "comparison"))
    files.extend(verify(p) for p in [pipeline["protocol"], *pipeline["source"], *pipeline["predecessors"]])
    files.extend(git_pin(p, "2c5c197b4") for p in [
        "scripts/tt1554_run.py", "scripts/tt1554_fresh.py", TRIMMED / "PLAN.md",
        TRIMMED / "STAGE1.json", TRIMMED / "STAGE2.json", TRIMMED / "COHORT.json", TRIMMED / "SURVIVOR.json",
        DEV / "STAGE1.json", DEV / "PINS.json", OLD / "PINS.json", CORE / "PROTOCOL.json",
    ])
    for entry in solver["assets"]:
        local = local_copy(entry)
        path = WORK / "assets" / Path(local["path"]).name
        if not path.exists():
            path.symlink_to(Path(local["path"]).absolute())
        files.append(verify(dict(entry, path=str(path))))
    write(OUT / "PINS.json", dict(native_seed=SEED, verified=files))


def loaded_cases():
    solver = read(DEV / "PINS.json")["solver"]
    prior = read(DEV / "STAGE1.json")
    trimmed = read(TRIMMED / "STAGE2.json")
    fresh = read(TRIMMED / "COHORT.json")["plants"]
    for cohort in ("1553", "1554"):
        for tag in PLANTS:
            if cohort == "1553":
                spec = dict(solver["plants"][f"{tag}-360"], answer=solver["answers"][tag],
                            null_packet=prior["shuffles"][tag]["shuffle"]["packet"])
                row, null = (prior[k][tag]["blind_raw"] for k in ("plants", "shuffles"))
                archive = prior["plants"][tag]["tie_file"]
            else:
                spec = fresh[tag]
                row, null = (trimmed[k][tag]["raw"] for k in ("plants", "shuffles"))
                archive = trimmed["plants"][tag]["trimmed_tie_file"]
            local = {k: local_copy(spec[k]) for k in ("packet", "root", "answer", "null_packet")}
            local.update(raw=local_copy(row), null_raw=local_copy(null), original_ties=local_copy(archive))
            yield f"{cohort}-{tag}", local


def keyed_child(packet, root, answer, grid, output):
    from ct1544_worker import ARM, add_equalities, matches
    from ds1484_packets import replay
    from kn25_1493_checks import assumptions, extract
    import kn25_1493_eager as eager
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED

    case = local_case(packet)
    truth = read(answer)
    assert len(replay(case.packet(), truth)) == 1027
    assert sum(x is not None for row in case.crib for x in row) == 360
    grids = read(grid)
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, read(root), ARM)
        given = assumptions(model, truth)
        assert FALSE not in given
        equality = model.formula.equality
        selectors = {}
        for rule, groups in grids.items():
            selectors[rule] = model.formula.fresh()
            with patch.object(model.formula, "equality", lambda _, a, b: equality(selectors[rule], a, b)):
                add_equalities(model, [g for g in groups if len(g) > 1])
        results = {}
        for rule, selector in selectors.items():
            sat = solver.solve(assumptions=[*given, *(s if s == selector else -s for s in selectors.values())])
            assert sat == matches(truth["plaintext"], grids[rule])
            if sat:
                recovered, _ = extract(model, solver, "eager")
                assert recovered == truth
            results[rule] = "SAT" if sat else "UNSAT"
    write(output, dict(key_checks=results, key_assumptions=len(given), independently_replayed_messages=9))


def keyed(label, spec, groups, *, deadline=common.END - common.CLOSEOUT, cap=120):
    grid = WORK / "outputs" / f"{label}-grid.json"
    out = WORK / "outputs" / f"{label}-keyed.json"
    write(grid, groups)
    timing = invoke(f"{label}-keyed", cap, "keyed", *(verify(spec[k])["path"] for k in
                        ("packet", "root", "answer")), grid, out, deadline=deadline)
    return read(out)["key_checks"], timing


def evidence(geometry, raw_pin):
    row = read(verify(raw_pin)["path"])
    assert canonical(row["repairs"]) == row["status"]["alternatives_sha256"]
    return Evidence(geometry, row["windows"], row["repairs"]), row


def stage0():
    deadline = START + 1500
    checkpoint("STAGE0_START", status="RUNNING", initial_clock=common.CLOCK)
    pins()
    geometry = read(GEOMETRY)
    dev = read(TRIMMED / "STAGE1.json")["dev"]["4"]
    recent = read(TRIMMED / "STAGE2.json")["plants"]
    survivor = tuple(map(tuple, read(TRIMMED / "SURVIVOR.json")["pair"]))
    rows = {}
    for label, spec in loaded_cases():
        cohort, tag = label.split("-")
        val, raw = evidence(geometry, spec["raw"])
        assert val.groups("untrimmed") == [list(map(tuple, g)) for g in raw["groups"]]
        trimmed = val.groups("C0")
        case = local_case(spec["packet"]["path"])
        truth = read(spec["answer"]["path"])
        if label == "1553-en0":
            from ds1484_packets import decrypt, replay
            from lf1458_family import make_context
            assert (case.n, case.a, case.readers) == (29, 27, common.READERS)
            assert len(replay(case.packet(), truth)) == 1027
            assert decrypt(case.ciphertext, truth["q"], truth["T"], case.readers, case.crib) == truth["plaintext"]
            assert make_context(case.readers)["encrypt"](truth["plaintext"], truth, case.n) == case.ciphertext
        result = score(trimmed, case.crib, truth["plaintext"])
        ref = (dev if cohort == "1553" else recent)[tag]
        assert all(result[k] == ref[k] for k in ("pairs", "classes", "implied", "wrong_pairs")), (label, result)
        expected_bad = {survivor} if label == "1554-en1" else set()
        assert {p for p in pairs(trimmed) if truth["plaintext"][p[0][0]][p[0][1]] !=
                truth["plaintext"][p[1][0]][p[1][1]]} == expected_bad
        if cohort == "1554":
            archive_groups = read(spec["original_ties"]["path"])["nonsingleton_classes"]
            assert [g for g in trimmed if len(g) > 1] == [list(map(tuple, g)) for g in archive_groups]
        statuses, timing = keyed(f"{label}-trim-replay", spec, {"C0": trimmed}, deadline=deadline, cap=75)
        assert statuses["C0"] == ref["planted_key"]
        audit = OUT / f"{label.upper()}_DIRECT.jsonl"
        with audit.open("w") as stream:
            for row in val.audit():
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
        rows[label] = dict(**result, planted_key=statuses["C0"], repairs=len(val.holes),
                           direct_pairs=len(val.direct), evidence=pin(audit), timing=timing, input_pins=spec)
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", cases=rows,
               roundtrip=dict(plant="1553-en0", exact_messages=9, characters=1027,
                              independent_push_encryption=True, exact_inverse=True),
               allowed_awake_seconds=1500)


def stage1():
    checkpoint("STAGE1_START", status="RUNNING", menu=RULES,
               simplest_first=["C0", "C1", "C2", "C2b", "C3", "C4"])
    geometry = read(GEOMETRY)
    precheck = read(OUT / "STAGE0.json")
    assert precheck["status"] == "PASS"
    rules = {rule: {} for rule in RULES}
    timings = {}
    for label, opened in precheck["cases"].items():
        spec = opened["input_pins"]
        case, null = (local_case(verify(spec[k])["path"]) for k in ("packet", "null_packet"))
        assert case.crib == null.crib
        text = read(verify(spec["answer"])["path"])["plaintext"]
        val, _ = evidence(geometry, spec["raw"])
        ctrl, _ = evidence(geometry, spec["null_raw"])
        partitions = {rule: val.groups(rule) for rule in RULES}
        trim_pairs = pairs(partitions["C0"])
        statuses, timings[label] = keyed(f"{label}-rule-grid", spec, partitions)
        for rule, groups in partitions.items():
            assert pairs(groups) <= trim_pairs
            shuffle = score(ctrl.groups(rule), null.crib)
            shuffle["pairs_above_background"] = shuffle["pairs"] - 257
            assert shuffle["pairs_above_background"] == 0
            row = score(groups, case.crib, text)
            assert (statuses[rule] == "SAT") == (row["wrong_pairs"] == 0)
            rules[rule][label] = dict(**row, planted_key=statuses[rule], shuffle=shuffle)
    summary = {rule: dict(zero_wrong=sum(r["wrong_pairs"] == 0 for r in rows.values()),
                          wrong_pairs=sum(r["wrong_pairs"] for r in rows.values()),
                          planted_key_sat=sum(r["planted_key"] == "SAT" for r in rows.values()),
                          pairs=sum(r["pairs"] for r in rows.values()),
                          implied=sum(r["implied"] for r in rows.values()))
               for rule, rows in rules.items()}
    qualified = [rule for rule in RULES if summary[rule]["zero_wrong"] == summary[rule]["planted_key_sat"] == 8]
    selected = max(qualified, key=lambda rule: summary[rule]["implied"]) if qualified else "C0"
    checkpoint("STAGE1", status="FROZEN", selection="QUALIFIES" if qualified else "CORROB-FAILS",
               rule=selected, description=RULES[selected], rules=rules, summary=summary, timings=timings)


def main():
    action, *args = sys.argv[1:]
    if action in ("stage0", "stage1", "keyed"):
        {"stage0": stage0, "stage1": stage1, "keyed": keyed_child}[action](*args)
        return
    import cr1558_fresh
    cr1558_fresh.main(action, args)


if __name__ == "__main__":
    main()
