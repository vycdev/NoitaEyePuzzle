"""Run DECOMP83 only on the opened DECKTEXT83 synthetic practice packets."""

from dataclasses import asdict, replace
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

from dc1573_runtime import (
    CLOSEOUT, GIB, GROUPS, OUT, PYTHON, ROOT, WORK, awake, begin, checkpoint, child,
    install_signal_handler, relpin, remaining, require_success, setup,
)

setup()

from cl1466_engine import load_case
from cr1413_prepare import matched_null
from cs1464_engine import prefix_packet
from ds1484_packets import encrypt, legal_row, replay
from lf1458_family import make_context
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, verify, write

HISTORY = ROOT / "results/decktext83_1568_20261121"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
WORKER = ROOT / "scripts/dc1573_worker.py"
COUNT_CAP = 120
PRICE = 604.3297390640046
CEILING = 3.5 * GIB
SIZE_PLANTS = ("29-en", "29-fi", "43-en", "43-fi", "83-en")


def paths(label):
    base = WORK / "inputs" / label
    return base.with_suffix(".json"), base.with_suffix(".root.json")


def save_case(case, packet):
    data = asdict(case)
    for field in ("names", "moves"):
        data[field] = list(data[field].items())
    write(packet, data)


def proof_units(key, rows):
    return {("name", slot, glyph) for slot, glyph in enumerate(key["q"])} | {
        ("move", letter, new, old)
        for letter, row in enumerate(key["T"]) if letter not in rows
        for new, old in enumerate(row)
    }


def truth_at(label):
    return read(WORK / "answers" / f"{label}.json")


def verified_copy(record, source, target):
    verify(dict(record, path=str(source)))
    shutil.copyfile(source, target)
    verify(dict(record, path=str(target)))
    return relpin(target)


def command(action, *args):
    return [PYTHON, "-B", WORKER, action, *args]


def count(label, *, deadline=None):
    packet, root = paths(label)
    target = WORK / "outputs" / f"{label}.count.json"
    timing = child(f"count-{label}", COUNT_CAP, command("count", packet, root, target),
                   deadline=deadline, tolerate_cap=True)
    require_success(timing)
    observed = read(target)
    estimated = PRICE * observed["cnf"]["clauses"]
    return dict(observed, estimated_peak_bytes=estimated, fits=estimated <= CEILING, timing=timing)


def stage0():
    begin(0)
    import pysolvers

    old = read(HISTORY / "STAGE0.json")
    frozen = old["frozen"]
    records = [*frozen["frozen"], frozen["engine"], frozen["record"], frozen["protocol"]]
    assert all(not (Path(row["path"]).parts[:1] == ("generated",)) for row in records)
    engine = [verify(row) for row in records]
    assert any(Path(pin["path"]).resolve() == Path(sys.executable).resolve() for pin in engine)
    assert any(Path(pin["path"]).resolve() == Path(pysolvers.__file__).resolve() for pin in engine)
    tc1549 = read("results/tiecore360_1549_20261121/PINS.json")
    for record in tc1549["dependencies"]:
        path = Path(record["path"])
        if path.parts[0] in ("scripts", "results"):
            verify(record)
    assets = {}
    for asset in tc1549["assets"]:
        record = asset["local"]
        basename = Path(record["path"]).name
        assert record["sha256"] == frozen["assets"][basename]["sha256"]
        assets[basename] = verified_copy(record, Path(record["path"]), WORK / "assets" / basename)
    exporter = verified_copy(frozen["exporter"], Path("generated/cg1551/root_export"),
                             WORK / "root_export")
    (WORK / "root_export").chmod(0o700)
    assert read(frozen["record"]["path"])["seed"] == 1409
    cells = read(HISTORY / "STAGE1.json")["formula_rows"]
    results = {}
    for label in SIZE_PLANTS:
        original = old["plants"][label]
        packet, root = paths(f"{label}-full")
        files = original["modes"]["full"]["files"]
        copied = {k: verified_copy(files[k], Path(files[k]["path"]), target)
                  for k, target in (("packet", packet), ("root", root))}
        answer = original["answer"]
        copied["answer"] = verified_copy(answer, Path(answer["path"]), WORK / "answers" / f"{label}.json")
        case, key = load_case(packet), truth_at(label)
        assert key["plaintext"] == case.crib
        assert len(replay(case.packet(), key)) == 1027
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        control = original["one_row"]
        altered = key["T"].copy()
        letter = control["letter"]
        altered[letter] = make_context(case.readers)["keygen"](control["donor_seed"], case.n)[0]["T"][letter]
        assert altered[letter] != key["T"][letter] and legal_row(altered[letter], letter, case.readers, case.n)
        changed = encrypt(case.crib, key["q"], altered, case.readers)
        differences = [sum(x != y for x, y in zip(a, b, strict=True))
                       for a, b in zip(changed, case.ciphertext, strict=True)]
        assert differences == control["changed_per_message"] and all(differences)
        results[label] = dict(inputs=copied, replayed=9, wrong_row=letter, differences=differences)
        if case.n in (29, 43):
            measured = count(f"{label}-full")
            expected = cells[str(case.n)]["full"]["cells"][label.split("-")[1]]["cnf"]
            assert measured["cnf"] == expected, (label, measured["cnf"], expected)
            results[label].update(formula=measured, expected_cnf=expected)
    checkpoint("STAGE0", status="PASS", engine_and_c1=engine, assets=assets,
               exporter=exporter, measurements=results, wide_mask_adapter=relpin(ROOT / "scripts/dt1568_paths.py"))


def subset(case, positions):
    return replace(case, ciphertext=[case.ciphertext[i] for i in positions],
                   crib=[case.crib[i] for i in positions])


def local_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def prepare(label, case, exporter, *, deadline=None):
    target, root = paths(label)
    save_case(case, target)
    prefix = target.with_suffix(".prefix.txt")
    prefix_packet(case, prefix, 90)
    timing = child(f"root-{label}", 90, [exporter, prefix, root, "root"],
                   deadline=deadline, tolerate_cap=True)
    require_success(timing)
    summary = read(root)
    assert summary["status"] == "ROOT_COMPLETE" and summary["root_consistent"]
    return dict(packet=relpin(target), root=relpin(root), timing=timing)


def unit_summary(units, case):
    names = sum(unit[0] == "name" for unit in units)
    entries = sum(unit[0] == "move" for unit in units)
    rows = [x for x in range(case.a) if x not in case.moves
            and sum(u[0] == "move" and u[1] == x for u in units) == case.n]
    return dict(names=names, name_candidates=case.n, move_entries=entries,
                move_entry_candidates=case.n * (case.a - len(case.moves)),
                complete_rows=rows, row_candidates=case.a - len(case.moves))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin(1)
    toy_path = WORK / "outputs" / "toys.json"
    if not toy_path.exists():
        timing = child("toys", 180, command("toys", toy_path))
        require_success(timing)
    else:
        require_success(read(WORK / "outputs/toys.timing.json"))
    toys = read(toy_path)
    audits = {}
    for label in SIZE_PLANTS[:-1]:
        case = local_case(paths(f"{label}-full")[0])
        truth = truth_at(label)
        for name, selected in GROUPS.items():
            group_label = f"{label}-{name}"
            group = subset(case, selected)
            packet, root = paths(group_label)
            root_timing = WORK / "outputs" / f"root-{group_label}.timing.json"
            if root.exists() and root_timing.exists():
                assert load_case(packet) == group
                prep = dict(packet=relpin(packet), root=relpin(root), timing=read(root_timing))
            else:
                prep = prepare(group_label, group, WORK / "root_export")
            checks = dict(truth, plaintext=[truth["plaintext"][i] for i in selected])
            assert len(replay(group.packet(), checks)) == sum(map(len, group.crib))
            audit_answer = WORK / "answers" / f"{group_label}.json"
            write(audit_answer, checks)
            output = WORK / "outputs" / f"{group_label}.validate.json"
            trial = f"validate-{group_label}"
            timing_file = WORK / "outputs" / f"{trial}.timing.json"
            if output.exists() and timing_file.exists():
                timing = read(timing_file)
            else:
                retry = "-retry" if timing_file.exists() else ""
                timing = child(trial + retry, 80,
                               lambda launch, end: command("validate", packet, root, audit_answer, output,
                                                           end - .5))
            if timing["returncode"] != 0 and timing["watchdog"] != "time":
                require_success(timing)
            proof = read(output)
            units = {tuple(fact) for fact in proof["proved"]}
            assert units <= proof_units(truth, case.moves), (label, name, "conflicting forced fact")
            audits[group_label] = dict(prepared=prep, timing=timing, planted_group_sat=True,
                                       proved_agree=len(units), proof_status=proof["status"],
                                       **unit_summary(units, group), proof=relpin(output))
    checkpoint("STAGE1", status="PASS", toys=toys, group_planted_audits=audits)


def c1_pick(case, records):
    import pf1474_select as c1
    from lr1434_score import Model

    model = Model(case) if records else None
    entries = [
        dict(rank=i, flat=replay(case.packet(), row["witness"]), witness=row["witness"],
             text_sha256=row["text_sha256"], old4=model.score(row["witness"]["plaintext"], 4),
             S=model.score(row["witness"]["plaintext"], 5))
        for i, row in enumerate(records, 1)
    ]
    pool = c1.Pool(None, case, entries, {})
    with patch.object(c1, "ASSETS", WORK / "assets"):
        pick, branch = c1.choose_c1(pool, c1.ranked(pool))
    return dict(branch=branch, known_letters=sum(x is not None for row in case.crib for x in row),
                pick={k: pick[k] for k in ("rank", "text_sha256", "old4", "S", "worst")} if pick else None)


def search(label, truth, certificate_cap, backbone_cap=0, *, unit_path=None, limit=1,
           selector=False, deadline=None, check_truth=True):
    packet, root = paths(label)
    output = WORK / "outputs" / f"{label}.solver.json"
    backbone = output.with_suffix(".backbone.json")
    assert not output.exists() and not backbone.exists(), f"Preserve previous run for {label}"
    timing = child(label, certificate_cap + backbone_cap,
                   lambda launch, end: command("search", packet, root, output,
                                               unit_path or "-", launch, end - .23,
                                               certificate_cap, backbone_cap, limit),
                   deadline=deadline, tolerate_cap=True,
                   proof_phase=(certificate_cap, output.with_suffix(".phase.json"))
                   if backbone_cap else None)
    if timing["returncode"] != 0 and timing["watchdog"] not in ("time", "memory"):
        require_success(timing)
    raw = read(output) if output.exists() else {}
    assert raw.get("replay_rejections", 0) == 0
    records = [r for r in raw.get("certificates", [])
               if r["seconds"] + raw["solver_startup_seconds"] <= min(
                   certificate_cap, timing["effective_budget_seconds"])
               and r["peak_rss_bytes"] < 4 * GIB]
    proof = read(backbone) if records and backbone.exists() else {}
    units = {tuple(fact) for fact in proof.get("proved", [])}
    case = local_case(packet)
    if check_truth:
        assert units <= proof_units(truth, case.moves), (label, "backbone contradicts plant")
    matches = 0
    for record in records:
        key = record["witness"]
        assert record["text_sha256"] == text_hash(key["plaintext"])
        assert len(replay(case.packet(), key)) == sum(map(len, case.ciphertext))
        physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        assert units <= proof_units(key, case.moves), (label, "backbone contradicts solved replay")
        if unit_path:
            assert {tuple(row) for row in read(unit_path)} <= proof_units(key, case.moves)
        matches += key["plaintext"] == truth["plaintext"]
    unit_record = OUT / f"UNITS_{label}.json"
    if backbone_cap:
        write(unit_record, sorted(units))
    first = records[0] if records else None
    if first:
        write(OUT / f"CERT_{label}.json", first["witness"])
    selected = c1_pick(case, records) if selector else None
    return dict(status=raw.get("status", "NO_SNAPSHOT"), timing=timing, certificates=len(records),
                exact_text_certificates=matches, replayed_messages=len(case.crib) if first else 0,
                replayed_characters=sum(map(len, case.crib)) if first else 0,
                first_certificate_awake_seconds=(first["seconds"] + raw["solver_startup_seconds"]
                                                 if first else None),
                first_certificate_cpu_seconds=raw.get("first_certificate_cpu_seconds") if first else None,
                selector=selected, base_cnf=raw.get("base_cnf"), cnf=raw.get("initial_cnf"),
                applied_units=raw.get("applied_units"), sat=raw.get("sat"),
                proof_status=proof.get("status"), proof_seconds=proof.get("seconds"),
                proof_cpu_seconds=proof.get("cpu_seconds"), proof_unresolved=proof.get("unresolved"),
                proof_refuted=proof.get("refuted"), proof_checks=len(proof.get("trace", [])),
                forced=unit_summary(units, case), witness=relpin(OUT / f"CERT_{label}.json") if first else None,
                units=relpin(unit_record) if backbone_cap else None,
                snapshot=relpin(output) if output.exists() else None,
                proof_trace=relpin(backbone) if proof else None)


def union_for(label, groups, case):
    union = {tuple(fact) for record in groups.values() if record["units"]
             for fact in read(ROOT / record["units"]["path"])}
    by_coordinate = {unit[:-1]: unit[-1] for unit in union}
    assert len(by_coordinate) == len(union)
    path = OUT / f"UNION_{label}.json"
    write(path, sorted(union))
    return path, unit_summary(union, case)


def group_search(label, groups, cap, extraction, *, deadline=None, check_truth=True):
    results = {}
    truth = truth_at("29-en" if label == "29-en-null" else label)
    for name, indices in groups.items():
        target = f"{label}-{name}"
        reference = dict(truth, plaintext=[truth["plaintext"][i] for i in indices])
        row = search(target, reference, cap, extraction, deadline=deadline, check_truth=check_truth)
        results[name] = row
        checkpoint(f"RUN_{target}", **row)
    return results


def null_pilot():
    label = "29-en-null"
    source = read(HISTORY / "STAGE0.json")
    plant = source["plants"]["29-en"]
    case = local_case(paths("29-en-full")[0])
    geometry = read(GEOMETRY)
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    assert list(map(len, case.crib)) == geometry["lengths"]
    cuts = source["partial_prefixes"]
    assert sum(cuts) == 899
    masked = [row[:cut] + [None] * (len(row) - cut) for row, cut in zip(case.crib, cuts, strict=True)]
    shuffled, changes = matched_null(case.ciphertext,
                                    [[-1 if x is None else x for x in row] for row in masked],
                                    protected, plant["seeds"]["shuffle"])
    null = replace(case, ciphertext=shuffled, crib=masked)
    prep = prepare(f"{label}-full", null, WORK / "root_export")
    for name, indices in GROUPS.items():
        prepare(f"{label}-{name}", subset(null, indices), WORK / "root_export")
    groups = group_search(label, GROUPS, 120, 120, check_truth=False)
    units, forced = union_for(label, groups, null)
    truth = truth_at("29-en")
    full = search(f"{label}-full", truth, 180, unit_path=units, limit=400,
                  selector=True, check_truth=False)
    assert not full["exact_text_certificates"] and all(
        not row["exact_text_certificates"] for row in groups.values())
    return dict(input=prep, protected_cells=len(protected), cuts=cuts,
                shuffle_seed=plant["seeds"]["shuffle"], shuffle=changes, groups=groups,
                union=forced, full=full, exact_plant_matches=0,
                no_replay_contradictions=True)


def stage2(resume=False):
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    frozen = read(OUT / ("NULL_ADAPTER_FREEZE.json" if resume else "FREEZE.json"))
    for record in frozen["files"]:
        verify(record)
    label = "29-en"
    if resume:
        assert not (OUT / "STAGE2.json").exists()
        groups = {name: read(OUT / f"RUN_{label}-{name}.json") for name in GROUPS}
        for row in groups.values():
            for field in ("witness", "units", "snapshot", "proof_trace"):
                if row[field]:
                    verify(row[field])
        checkpoint("STAGE2_RESUME", status="RUNNING", reused_planted_groups=list(groups),
                   correction=relpin(OUT / "NULL_ADAPTER_FREEZE.json"))
    else:
        begin(2)
        groups = group_search(label, GROUPS, 180, 180)
    units, forced = union_for(label, groups, local_case(paths(f"{label}-full")[0]))
    null = null_pilot()
    clears = forced["names"] * 4 >= forced["name_candidates"] or len(forced["complete_rows"]) >= 5
    checkpoint("STAGE2", status="PASS" if clears else "DECOMP-WEAK", groups=groups, union=forced,
               union_units=relpin(units), null=null, gate_cleared=clears)


def full_stage(stage, language):
    label = f"43-{language}"
    end = awake() + remaining() - CLOSEOUT
    begin(stage)
    baseline_data = read(HISTORY / f"RUN_{label}-full.json")
    baseline = {k: baseline_data[k] for k in ("outcome", "certificates",
                                               "first_certificate_awake_seconds",
                                               "first_certificate_cpu_seconds")}
    baseline.update(cpu_seconds=baseline_data["timing"]["cpu_seconds"],
                    awake_seconds=baseline_data["timing"]["awake_seconds"])
    groups = {}
    group_end = end - 1802
    for position, (name, indices) in enumerate(GROUPS.items()):
        if group_end - awake() < 5:
            break
        key = truth_at(label)
        reference = dict(key, plaintext=[key["plaintext"][i] for i in indices])
        slots = len(GROUPS) - position
        limit = group_end
        if stage == 5:
            allotment = (group_end - awake()) / slots
            if allotment < 1200:
                limit = awake() + allotment
        row = search(f"{label}-{name}", reference, 600, 600, deadline=limit)
        groups[name] = row
        checkpoint(f"RUN_{label}-{name}", **row)
    if len(groups) < len(GROUPS):
        checkpoint(f"STAGE{stage}", status="INCOMPLETE_TIME", baseline=baseline, groups=groups,
                   missing_groups=sorted(set(GROUPS) - groups.keys()), full=None)
        return
    units, forced = union_for(label, groups, local_case(paths(f"{label}-full")[0]))
    row = search(f"{label}-full", truth_at(label), 1800, unit_path=units, selector=True)
    if row["base_cnf"]:
        expect = read(OUT / "STAGE0.json")["measurements"][label]["expected_cnf"]
        assert row["base_cnf"] == expect
        assert row["cnf"] == dict(expect, clauses=expect["clauses"] + row["applied_units"],
                                 literals=expect["literals"] + row["applied_units"])
    selected = row["selector"]["pick"]
    exact = (bool(selected) and row["exact_text_certificates"] == 1
             and row["replayed_messages"] == 9 and row["replayed_characters"] == 1027)
    if selected:
        assert selected["text_sha256"] == text_hash(truth_at(label)["plaintext"])
    child_cpu = row["first_certificate_cpu_seconds"]
    speed = baseline["first_certificate_cpu_seconds"] / child_cpu if exact and language == "fi" else None
    checkpoint(f"STAGE{stage}", status="READ" if exact else row["status"], groups=groups,
               union=forced, union_units=relpin(units), full=row, baseline=baseline,
               exact_replayed_c1=exact, first_cert_cpu_speedup=speed,
               end_to_end_cpu_seconds=row["timing"]["cpu_seconds"] +
               sum(g["timing"]["cpu_seconds"] for g in groups.values()))


def wide_exporter(deadline):
    source = (ROOT / "scripts/mb1405_decode.cpp").read_text()
    changes = {
        "for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)":
            "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)",
        "readers[x]=(n==83&&a==27)?3*x:n*x/a;": "readers[x]=n*x/a;",
    }
    for original, new in changes.items():
        assert source.count(original) == 1
        source = source.replace(original, new)
    local = WORK / "root_export_floor.cpp"
    local.write_text(source)
    expected = read(HISTORY / "STAGE0.json")["floor_exporter"]["floor_source"]
    verify(dict(expected, path=str(local)))
    binary = WORK / "root_export_floor"
    manifest = WORK / "wide_exporter.json"
    if manifest.exists():
        record = read(manifest)
        assert record["source"] == relpin(local) and record["binary"] == relpin(binary)
    else:
        obj = WORK / "root_export_floor.o"
        compile_timing = child("root-compile-wide", 120, [
            "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
            "-c", local, "-o", obj,
        ], deadline=deadline, tolerate_cap=True)
        require_success(compile_timing)
        link_timing = child("root-link-wide", 40, ["clang++", obj, "-o", binary],
                            deadline=deadline, tolerate_cap=True)
        require_success(link_timing)
        record = dict(source=relpin(local), binary=relpin(binary), object=relpin(obj),
                      compile=compile_timing, link=link_timing)
        write(manifest, record)
    return binary, record


def stage4():
    begin(4)
    end = awake() + remaining() - CLOSEOUT
    preflight_end = end - 1802
    if preflight_end - awake() < 60:
        checkpoint("STAGE4", status="INCOMPLETE_TIME", reason="83-card preflight and search budget")
        return
    exporter, build = wide_exporter(preflight_end)
    case = local_case(paths("83-en-full")[0])
    inspected = {}
    groups = dict(GROUPS)

    def inspect(name, indices):
        label = f"83-en-{name}"
        prep = prepare(label, subset(case, indices), exporter, deadline=preflight_end)
        inspected[name] = dict(prepared=prep, **count(label, deadline=preflight_end))
        checkpoint("STAGE4_PREFLIGHT", status="RUNNING", groups=inspected)

    for name, indices in groups.items():
        inspect(name, indices)
    if not any(row["fits"] for row in inspected.values()):
        groups = {f"single{i + 1}": (i,) for i in range(9)}
        for name, indices in groups.items():
            inspect(name, indices)
    fitting = [name for name, row in inspected.items() if row["fits"]]
    if not fitting:
        checkpoint("STAGE4", status="MEMORY", groups=inspected, exporter=build, fits=fitting)
        return
    best = min(fitting, key=lambda name: inspected[name]["estimated_peak_bytes"])
    result = group_search("83-en", {best: groups[best]}, 1200, 600)[best]
    checkpoint("STAGE4", status="DECOMP-83G" if result["exact_text_certificates"] else result["status"],
               fits=fitting, selected=best, estimated_peak_price=PRICE, launch_ceiling_bytes=CEILING,
               groups=inspected, exporter=build, run=result)


if __name__ == "__main__":
    install_signal_handler()
    for action in sys.argv[1:]:
        resume = action == "2-resume"
        number = 2 if resume else int(action)
        try:
            if number >= 3 and not read(OUT / "STAGE2.json")["gate_cleared"]:
                break
            {0: stage0, 1: stage1, 2: lambda: stage2(resume), 3: lambda: full_stage(3, "en"), 4: stage4,
             5: lambda: full_stage(5, "fi")}[number]()
        except Exception as exc:
            checkpoint(f"STAGE{number}_ERROR", status=type(exc).__name__, detail=str(exc))
            raise
