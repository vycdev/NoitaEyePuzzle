"""Freeze and run the synthetic scramble-restart pilot and its sealed gate."""

from pathlib import Path
import sys
from types import SimpleNamespace

from br2061_build import marked_replace
from dr2012_model import MIN_CORRECT, shuffle_control, w4_control
from sr2099_runtime import (BUILD, CPU_RESERVE, OUT, ROOT, SEED, WORK, archive_specs, awake, begin, build,
                            checkpoint, joint, model, native_trial, pin, pinned_json, read, setup,
                            sm, verify, write)

PROGRAM = BUILD / "jm2099-v1"
PILOT_BOOKS = ("P-EN1", "P-EN2", "G-EN2", "P-FI1", "G-FI1", "R-FI")
EARLY_BOOKS = {"P-EN1", "P-FI1"}
CONTROL_BOOKS = {"P-EN2", "G-FI1"}
CAP = 1200


def assemble(end):
    old = (BUILD / "tr2087_entry.hpp").read_text()
    code = marked_replace(old, "static void tr_packet(", "static std::pair<Deck, int> sr_k24(")
    code = marked_replace(code, "const Deck& extra_pull) {", "const Deck& extra_pull, bool report = false) {")
    code = marked_replace(code, "        return;\n    }", "        return {key.reset, initial};\n    }")
    code = marked_replace(code, "                return;\n            }", "                return {deck, value};\n            }")
    # Keep the pinned repair's score validation. The adapter returns its
    # terminal deck/score and leaves naming to the single overall winner.
    tail = '    std::cout << "basin "'
    code = marked_replace(code, tail, "    if (!report) return {deck, value};\n" + tail)
    code = code.rstrip().removesuffix("}") + "    return {deck, value};\n}\n"
    adapter = BUILD / "sr2099_k24.hpp"
    adapter.write_text(code)
    main = BUILD / "sr2099_reader.cpp"
    source = (BUILD / "jm2096_reader.cpp").read_text()
    main.write_text(marked_replace(source, '#include "jm2096_entry.hpp"', '#include "sr2099_entry.hpp"'))
    build.command([*joint.FLAGS, "-I", str(BUILD), str(main), "-o", str(PROGRAM)], end)
    return [pin(path) for path in (adapter, main, PROGRAM)]


def run(packet, folder, name, end, arm="J", size=0, cap=CAP):
    data = sm.wire(packet, arm, cap - CPU_RESERVE, end, size=size)
    output, timing = sm.native([str(PROGRAM), *map(str, build.models())], data, folder, name, end)
    assert timing["cpu_s"] <= cap
    lines, restarts, totals = [], [], None
    for line in output.read_text().splitlines():
        values = line.split()
        if values[0] == "restart":
            _, epoch, score, cpu, tag, *push = values
            move = list(map(int, push))
            assert sorted(move) == model.IDENTITY
            restarts.append(dict(epoch=int(epoch), score=int(score), cpu_s=float(cpu), tag=tag,
                                 pull=sm.invert(move)))
        elif values[0] == "restart-totals":
            totals = dict(zip(("restarts", "hits", "move_scores", "steps"), map(int, values[1:]), strict=True))
        else:
            lines.append(line)
    assert totals is not None and totals["restarts"] == len(restarts)
    chosen = joint.parse_joint(SimpleNamespace(read_text=lambda: "\n".join(lines)))
    if arm == "J":
        assert chosen["score"] == min(item["score"] for item in restarts)
    else:
        assert not restarts and all(row["pull"] == chosen["pull"] for row in chosen["trace"])
    return dict(chosen=chosen, restarts=restarts, totals=totals, **timing)


def make_books():
    for book in (*PILOT_BOOKS, *model.FRESH):
        spec = model.books()[book]
        yield build.pinned_file(spec["file"], WORK / "books" / f"pg{spec['id']}.txt")["copy"]


def freeze():
    end = begin("PILOT_FREEZE")
    power = read(OUT / "STAGE1.json")
    assert power["status"] == "PASS"
    builds = assemble(end)
    case = archive_specs("P-FI1")
    packet = pinned_json(case["packet"])
    sheet = model.load_sheet(ROOT / verify(case["answer"])["path"])
    smoke = WORK / "smoke"
    joint.prepare(smoke)
    exact_packet = dict(packet, deck=sheet["key"]["physical"])
    check = run(exact_packet, smoke, "exact-deck", end, cap=45)
    grade = joint.assess(exact_packet, check, sheet, smoke, "joint", "plant")
    assert check["totals"]["restarts"] > 1 and check["totals"]["steps"] > 0
    fixed = run(packet, smoke, "fixed", end, arm="C", size=sheet["sizes"][1], cap=2)
    assert fixed["chosen"]["score"] == model.reference(
        packet["glyphs"], fixed["chosen"]["deck"], packet["space"], packet["space_pull"],
        packet["extra"], fixed["chosen"]["pull"])[0]
    assert len(model.pull_support(fixed["chosen"]["pull"])) == sheet["sizes"][1]
    checkpoint("PILOT_SMOKE", status="PASS", joint_score=grade["score"], joint_correct=grade["correct"],
               joint=check["output"],
               joint_restarts=check["totals"]["restarts"], fixed=fixed["output"], fixed_score=fixed["chosen"]["score"])
    times = {}
    for book in power["rows"]:
        raw = WORK / "power" / f"{book}-true.out"
        fields = raw.read_text().splitlines()[-1].split()
        assert fields[0] == "cpu"
        times[book] = sum(map(float, fields[1:5]))
    assert max(times.values()) < 7 and max(times.values()) > 5
    paths = [Path(__file__), ROOT / "scripts/sr2099_entry.hpp", OUT / "STAGE1.json", OUT / "PILOT_SMOKE.json",
             OUT / "POWER_PROTOCOL.json", model.GEOMETRY, model.BOOK_INDEX, model.FINNISH_BOOK,
             *build.models(), BUILD / "jm2096-v1", BUILD / "tr2087-v1"]
    checkpoint("PILOT_PROTOCOL", status="FROZEN", solver="jm2099-v1", family="tm2073 two-mover Separator",
               known_letters=0, workers=1, cpu_s_per_case=CAP, seed_namespace=SEED,
               supplied=["original 24-scrambled deck", "glyphs", "first move and width", "both sites", "advance=1"],
               withheld=["second move and width", "scramble locations", "plaintext"],
               restart=dict(cpu_s=7, selection="Smallest repaired S2, then lexicographic move and deck.",
                            rationale="Five true moves reached zero with under 0.5 CPU s of repair, and the slowest "
                                      "used about 5.86 s. Seven seconds covers these while allowing repeated proposals.",
                            stage1_repair_cpu_s=times, seed="Archived K24 schedule with each new case's search seed "
                                                           "reset at every candidate and the identical original deck.",
                            proposal="Cycle through original, space-only 6-second K24 shadow, and best restart deck. "
                                     "Each cycle ranks the best residual and random seed per width and takes three "
                                     "from each arm. Freeze the context deck for three round-robin sweeps of 2096 "
                                     "width-changing descent. Judge every distinct seed and strict downhill step. "
                                     "Expand the three best previous restart results and same-support kicks on their "
                                     "context decks. Only the original-scramble repairs rank the retained results. "
                                     "Reuse a move's first repair. Stop on score zero and run the inherited naming."),
               pilot=dict(books=PILOT_BOOKS, force_early=sorted(EARLY_BOOKS), early="At least five bodies fire by clock 20",
                          baseline="Frozen tr2087-v1 with the true second move and same deck and seed; "
                                   "replace misses within book/early stratum by incrementing the draw ordinal.",
                          control_books=sorted(CONTROL_BOOKS), control="One legal random true-width move; "
                                       "hold fixed for the full K24 cap; all controls must stay keyless.",
                          min_certified=4, comparison="Report-only jm2096-v1 on identical cases and seeds, "
                                                        "only if at least 45 awake minutes remain after controls."),
               gate=dict(name="P33", books=model.FRESH, min_certified=3, same_solver_and_budget=True,
                         controls=["W4", "glyph-shuffle", "random-deck"], controls_keyless=True,
                         w4_attempts_per_parent=4, minimum_awake_s=5400),
               rule=dict(min_correct=MIN_CORRECT, bodies=9, require_legal_exact_ciphertext_replay=True,
                         seal_outputs_before_grading=True),
               pins=[*map(pin, paths), *builds, *make_books()])


def frozen(end):
    path = OUT / "PILOT_PROTOCOL.json"
    build.git("fetch", "origin", "main", end=end)
    assert build.git("show", f"origin/main:{path.relative_to(ROOT)}", end=end) == path.read_text().strip()
    protocol = read(path)
    for spec in protocol["pins"]:
        verify(spec)
    return protocol


def saved_case(folder, label, operation):
    result_path = folder / f"{label}.json"
    if result_path.exists():
        result = read(result_path)
        for key in ("input", "output", "stderr"):
            verify(result[key])
    else:
        result = operation()
        write(result_path, result)
    print(label, "S2", result["chosen"]["score"], "CPU", round(result["cpu_s"], 3), flush=True)
    return pin(result_path)


def pilot_inputs(folder, end):
    old = read(OUT / "STAGE2_INPUTS.json")
    if old:
        return old["cases"], old["baseline"]
    joint.prepare(folder)
    cases, attempts = {}, {}
    for book in PILOT_BOOKS:
        ordinal = 0
        attempts[book] = []
        while True:
            label, entry, index, early = joint.get_case(folder, "STAGE2", book, ordinal, book in EARLY_BOOKS, end)
            packet, sheet = joint.load(entry)
            truth = sheet["key"]["moves"][sheet["movers"][1]]
            baseline = saved_case(folder / "baseline", label, lambda: native_trial(
                packet, "K", CAP, end, folder / "baseline", label, pull=truth))
            result = pinned_json(baseline)
            grade = model.grade(dict(packet, extra_pull=truth), result["chosen"], sheet)
            cert = grade.pop("certificate")
            if cert:
                path = folder / "graded" / f"{label}-baseline.json"
                write(path, cert)
                grade["certificate"] = pin(path)
            attempts[book].append(dict(label=label, entry=entry, early_bodies=early, timing_rejects=index - ordinal,
                                       output=baseline, cpu_s=result["cpu_s"], grade=grade))
            if grade["read"]:
                cases[book] = dict(label=label, **entry)
                break
            ordinal = index + 1
        checkpoint("STAGE2_BASELINE_PROGRESS", status="RUNNING", attempts=attempts)
    summary = dict(attempts=attempts, reads=len(cases), replacements=sum(len(rows) - 1 for rows in attempts.values()),
                   timing_rejects=sum(row["timing_rejects"] for rows in attempts.values() for row in rows),
                   cpu_s=sum(row["cpu_s"] for rows in attempts.values() for row in rows))
    checkpoint("STAGE2_INPUTS", status="SEALED", cases=cases, baseline=summary)
    return cases, summary


def assess(folder, tasks, outputs):
    rows = {}
    for label, spec in outputs.items():
        entry = tasks[label]
        packet, sheet = joint.load(entry)
        result = pinned_json(spec)
        role = entry["role"]
        grade = joint.assess(packet, result, sheet, folder, label,
                             "plant" if role == "fixed-random" else role)
        grade["output"] = spec
        chosen = result["chosen"]
        if role != "plant":
            grade.update(role=role, keyless=chosen["score"] > 0 and chosen["names"] is None,
                         full_budget=result["cpu_s"] >= CAP - 1)
        grade["restarts"] = result.get("totals", {}).get("restarts")
        grade["score"] = chosen["score"]
        rows[label] = grade
    return rows


def panel(stage, folder, tasks, end, old=False):
    outputs = {}
    start = awake()
    try:
        for label, entry in tasks.items():
            packet = pinned_json(entry["packet"])
            size = entry.get("size", 0)
            arm = "C" if size else "J"
            scratch = folder / "native"
            solver = native_trial if old else run
            if old:
                operation = lambda: solver(packet, arm, CAP, end, scratch, label, size=size)
            else:
                operation = lambda: solver(packet, scratch, label, end, arm=arm, size=size)
            outputs[label] = saved_case(scratch, label, operation)
            checkpoint(f"{stage}_PROGRESS", status="RUNNING", outputs=outputs)
    except (TimeoutError, InterruptedError) as error:
        checkpoint(f"{stage}_INTERRUPTION", status="INTERRUPTED", reason=str(error))
    checkpoint(f"{stage}_SEAL", status="SEALED", outputs=outputs, pending=sorted(set(tasks) - set(outputs)))
    rows = assess(folder, tasks, outputs)
    groups = {}
    for label, row in rows.items():
        group = "plant" if tasks[label]["role"] == "plant" else "control"
        summary = groups.setdefault(group, dict(cases=0, reads=0, keyless=0, cpu_s=0.0))
        summary["cases"] += 1
        summary["reads"] += row["read"]
        summary["keyless"] += row.get("keyless", False)
        summary["cpu_s"] += row["cpu_s"]
    return dict(rows=rows, groups=groups, pending=sorted(set(tasks) - set(outputs)),
                measured_awake_s=round(awake() - start, 3))


def pilot():
    end = begin("STAGE2")
    frozen(end)
    folder = WORK / "pilot"
    cases, baseline = pilot_inputs(folder, end)
    tasks = {entry["label"]: entry for entry in cases.values()}
    for book in PILOT_BOOKS:
        if book in CONTROL_BOOKS:
            entry = cases[book]
            _, sheet = joint.load(entry)
            tasks[f"{entry['label']}-control"] = dict(entry, role="fixed-random", size=sheet["sizes"][1])
    result = panel("STAGE2", folder, tasks, end)
    groups = result["groups"]
    reads = groups.get("plant", {}).get("reads", 0)
    keyless = groups.get("control", {}).get("keyless", 0)
    controls = [row for label, row in result["rows"].items() if tasks[label]["role"] != "plant"]
    full = all(row["cpu_s"] >= CAP - 1 for row in controls)
    passed = reads >= 4 and keyless == len(CONTROL_BOOKS) and full
    status = "INCOMPLETE" if result["pending"] else ("PASS" if passed else "FAIL")
    checkpoint("STAGE2", status=status, baseline=baseline, **result)


def comparison():
    end = begin("COMPARISON")
    stage2 = read(OUT / "STAGE2.json")
    if stage2["pending"] or end + 120 - awake() < 2700:
        checkpoint("COMPARISON", status="SKIPPED", reason="Fewer than 45 awake minutes remain after completed controls.")
        return
    folder = WORK / "comparison"
    joint.prepare(folder)
    cases = read(OUT / "STAGE2_INPUTS.json")["cases"]
    result = panel("COMPARISON", folder, {entry["label"]: entry for entry in cases.values()}, end, old=True)
    checkpoint("COMPARISON", status="INCOMPLETE" if result["pending"] else "REPORTED", **result)


def gate_inputs(folder, end):
    cases, plants = {}, {}
    joint.prepare(folder)
    for book in model.FRESH:
        label, entry, _, early = joint.get_case(folder, "P33", book, 0, False, end)
        cases[label] = dict(entry, early_bodies=early)
        plants[label] = joint.load(entry)[1]
    for label, parent in plants.items():
        for attempt in range(4):
            try:
                w4 = w4_control(parent, model.seed(SEED, "P33", label, "W4", attempt), lambda: sm.check(end))
                break
            except RuntimeError as error:
                if str(error) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
        else:
            continue
        break
    else:
        raise RuntimeError("The four frozen W4 attempts per plant exhausted")
    shuffled = shuffle_control(parent, model.seed(SEED, "P33", label, "shuffle"))
    for role, sheet in (("W4", w4), ("glyph-shuffle", shuffled), ("random-deck", parent)):
        given = sm.stage_packet(parent, "P33", label, random=role == "random-deck", glyphs=sheet["glyphs"])
        cases[role] = joint.save_case(folder, role, given, sheet, role)
    checkpoint("P33_INPUTS", status="SEALED", cases=cases, controls_parent=label, w4_attempt=attempt)
    return cases


def gate():
    end = begin("P33")
    protocol = frozen(end)
    stage2 = read(OUT / "STAGE2.json")
    if stage2["status"] != "PASS":
        checkpoint("P33", status="CLOSED", reason=f"Stage 2 status {stage2['status']}.")
        return
    assert not (OUT / "P33_EXECUTION.json").exists(), "P33 already executed"
    folder = WORK / "p33"
    sealed = read(OUT / "P33_INPUTS.json")
    tasks = sealed["cases"] if sealed else gate_inputs(folder, end)
    if end + 120 - awake() < protocol["gate"]["minimum_awake_s"]:
        checkpoint("P33", status="SEALED FOR NEXT STEP", remaining_awake_s=end + 120 - awake())
        return
    checkpoint("P33_EXECUTION", status="RUNNING", inputs=pin(OUT / "P33_INPUTS.json"), remaining_awake_s=end - awake())
    result = panel("P33", folder, tasks, end)
    groups = result["groups"]
    controls = [row for label, row in result["rows"].items() if tasks[label]["role"] != "plant"]
    passed = (groups.get("plant", {}).get("reads", 0) >= 3 and len(controls) == 3
              and all(row["keyless"] and row["cpu_s"] >= CAP - 1 for row in controls))
    checkpoint("P33", status="INCOMPLETE" if result["pending"] else ("PASS" if passed else "FAIL"), **result)


if __name__ == "__main__":
    setup()
    {"freeze": freeze, "pilot": pilot, "comparison": comparison, "gate": gate}[sys.argv[1]]()
