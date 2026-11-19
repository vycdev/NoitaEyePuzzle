"""Timed stage controller for the synthetic W4 move-type ladder."""
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

from sc1409_replay_io import pin, read, verify, write
from w4l1473_watch import Job, OUT, WORK, PYTHON, awake, checkpoint, remaining, setup, solo, supervise

OLD = Path("results/w4clause_1471_20261119")
CL = Path("results/clauselean_1466_20261119")
W4 = Path("results/w4exact_1414_20261118")
LANE1 = Path.home() / "code/NoitaEyePuzzle"
CAP, LIMIT = 1200, 400
NEW_ENGINE = "scripts/w4l1473_engine.py"
OLD_ENGINE = "scripts/w4c1471_engine.py"


def before(stage):
    assert remaining() > 180
    checkpoint(f"STAGE{stage}_START", status="STARTED")


def check_child(child):
    assert child["returncode"] == 0 and child["watchdog"] is None and child["reaped"]
    return child


def output(name):
    return WORK / "outputs" / f"{name}.json"


def solve_job(name, packet, root, law, cap=CAP, limit=LIMIT, driver=NEW_ENGINE):
    return Job(name, cap, lambda start: [
        PYTHON, "-B", driver, "solve", packet, root, output(name), start + cap - .8,
        limit, start, *(("--move-types", law) if driver == NEW_ENGINE else (law,)),
    ])


def pinned_revision():
    revision = subprocess.check_output(["git", "rev-parse", "f4042695a^{commit}"], text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    return revision


def commit_paths(message, paths):
    assert remaining() > 30
    subprocess.run(["git", "add", "--", *map(str, paths)], check=True)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True)
    subprocess.run(["git", "diff", "--cached", "--check"], check=True)
    subprocess.run(["git", "commit", "-m", message, "--", *map(str, paths)], check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def stage0():
    from cl1466_engine import load_case
    from w4c1471_grade import grade_replay
    from w4c1471_run import opened_replay

    checkpoint("START", initial=read(WORK / "start.json"), clock="Darwin CLOCK_UPTIME_RAW",
               solver_workers=2, minimum_launch_disk_gib=6, watchdog_gib=4)
    before(0)
    revision = pinned_revision()
    old_freeze = read(OLD / "FREEZE.json")
    tracked = {item["path"] for item in old_freeze["implementation"]}
    tracked.update(map(str, (OLD / "FREEZE.json", OLD / "STAGE0_BUILD.json",
                             OLD / "W4_ROOTS.json", OLD / "CHECK_ROW_CONTROLS.json",
                             OLD / "PRACTICE_INPUTS.json", OLD / "STAGE0.json",
                             CL / "STAGE3_INPUTS.json", CL / "STAGE4_EN1_SEALED.json",
                             W4 / "STAGE1_CATALOGUE.json", W4 / "PLANT_FREEZE.json",
                             Path("notes/W4CLAUSE_20261119.md"), Path("scripts/cl1466_checks.py"),
                             Path("scripts/tq1283_common.py"), Path("scripts/w4x1414_moves.h"))))
    for path in sorted(tracked):
        assert Path(path).read_bytes() == subprocess.check_output(["git", "show", f"{revision}:{path}"]), path
    runtime = [verify(item) for item in old_freeze["upstream_runtime"]]
    assert Path(runtime[0]["path"]).resolve() == PYTHON.resolve()
    replay = opened_replay()
    practice = read(OLD / "PRACTICE_INPUTS.json")["pilot_en1"]
    for field in ("packet", "answer"):
        verify(practice[field])
    old_rows = read(W4 / "STAGE1_CATALOGUE.json")["dump"]
    catalogue = verify(old_rows | {"path": str(LANE1 / old_rows["path"])})
    for path in ("scripts/w4c1471_engine.py", "scripts/cl1466_lean.py", "scripts/cs1464_engine.py"):
        py_compile.compile(path, cfile=str(WORK / "cache" / (Path(path).stem + ".pyc")), doraise=True)

    legacy = read(OLD / "STAGE0_BUILD.json")
    wide = read(OLD / "W4_ROOTS.json")["build"]
    for spec in (legacy["native_source"], wide["source"], wide["header"]):
        shutil.copyfile(verify(spec)["path"], WORK / Path(spec["path"]).name)
    builds = {}
    for name, source in (("root_legacy", WORK / "root_legacy.cpp"),
                         ("root_w4", WORK / "root_w4.cpp"),
                         ("catalogue", Path("scripts/w4l1473_catalogue.cpp"))):
        obj = WORK / f"{name}.o"
        compile_step = check_child(solo(Job(f"build_{name}", 120, lambda _: [
            "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
            "-c", source, "-o", obj,
        ])))
        link_step = check_child(solo(Job(f"link_{name}", 45, lambda _: ["clang++", obj, "-o", WORK / name])))
        builds[name] = dict(compile=compile_step, link=link_step)
    native = legacy["root_child"]["command"]
    replay_root = WORK / "inputs/replay.root.json"
    root_build = check_child(solo(Job("root_replay", 90, lambda _: [
        WORK / "root_legacy", native[1], replay_root, "root", native[-1],
    ])))
    old_root = read(verify(legacy["root"])["path"])
    rebuilt = read(replay_root)
    for field in ("status", "root_domains"):
        assert rebuilt[field] == old_root[field], field
    checkpoint("PINS", status="PASS", commit=revision, pinned_tracked=len(tracked),
               runtime=runtime, replay=replay, replay_root=pin(replay_root),
               practice=practice, catalogue=catalogue, builds=builds, root_child=root_build,
               native={name: pin(WORK / name) for name in builds})

    def replay_lane():
        timing = yield solve_job("replay_1471", replay["packet"]["path"], replay_root,
                                 "L1249", cap=1800, driver=OLD_ENGINE)
        result = grade_replay(replay, output("replay_1471"), timing)
        assert result["C1"] == read(OLD / "STAGE0.json")["C1"]
        checkpoint("REPLAY_1471", status="PASS", **result)
        return result

    def checks_lane():
        timing = check_child((yield Job("row_controls_1471", 180, lambda _: [
            PYTHON, "-B", "scripts/w4c1471_checks.py", "controls", practice["packet"]["path"],
            practice["answer"]["path"], catalogue["path"], output("row_controls_1471"),
        ])))
        control = read(output("row_controls_1471"))
        historical = read(OLD / "CHECK_ROW_CONTROLS.json")
        assert all(v == historical[k] for k, v in control.items())
        checkpoint("ROWS_1471", **control, child=timing)
        native_rows = check_child((yield Job("catalogue_1249", 90, lambda _: [WORK / "catalogue"])))
        from w4l1473_moves import compare_catalogues
        counts = compare_catalogues(native_rows["log"]["path"], catalogue["path"])
        checkpoint("CATALOGUE29", status="PASS", **counts, child=native_rows)
        return counts

    assert load_case(replay["packet"]["path"]).n == 29
    results = supervise(replay=replay_lane(), checks=checks_lane())
    checkpoint("STAGE0", status="PASS", catalogue=results["checks"],
               C1=results["replay"]["C1"], certificates=results["replay"]["certificates"])


def build_swap_root():
    header = (WORK / "w4c1471_root_moves.h").read_text()
    old = "            ++universe;\n"
    assert header.count(old) == 1
    header = header.replace(old, "")
    old = "                if (!same) continue;\n"
    assert header.count(old) == 1
    header = header.replace(old, old + "                if (kind >= 7) return;\n                ++universe;\n")
    hpath = WORK / "w4l1473_root_moves.h"
    hpath.write_text(header)
    source = WORK / "root_with_swaps.cpp"
    source.write_text((WORK / "root_w4.cpp").read_text().replace(
        '"w4c1471_root_moves.h"', '"w4l1473_root_moves.h"'))
    obj, exe = source.with_suffix(".o"), source.with_suffix("")
    compile_step = check_child(solo(Job("build_root_with_swaps", 120, lambda _: [
        "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
        "-c", source, "-o", obj,
    ])))
    link = check_child(solo(Job("link_root_with_swaps", 45, lambda _: ["clang++", obj, "-o", exe])))
    return dict(source=pin(source), header=pin(hpath), binary=pin(exe), compile=compile_step, link=link)


def check_job(name, cap, *args):
    return Job(name, cap, lambda _: [
        PYTHON, "-B", "scripts/w4l1473_checks.py", *args, output(name),
    ])


def checked_output(name, timing):
    check_child(timing)
    summary = dict(read(output(name)), output=pin(output(name)), child=timing)
    assert summary["status"] == "PASS"
    checkpoint(name.upper(), **summary)
    return summary


def stage1():
    from w4c1471_grade import grade_replay
    from w4c1471_sampler import replay_generator
    from w4l1473_inputs import check_root, generator, make_plant, opened_sources, root_job, root_path

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    before(1)
    pins = read(OUT / "PINS.json")
    replay = pins["replay"]
    extra_dependencies = [
        "scripts/tt1298_search.cpp",
        "results/tailenc_1444_20261119/FREEZE.json",
        "results/freshgate716c_1412_20261118/FRESH_CHOICE.json",
        "results/freshgate716c_1412_20261118/GENERATION_FREEZE.json",
    ]
    for path in extra_dependencies:
        assert Path(path).read_bytes() == subprocess.check_output(
            ["git", "show", f'{pins["commit"]}:{path}']), path
    original = read(W4 / "PLANT_FREEZE.json")
    rows = original["cases"]["en1"]["generator_replay"]["move_list"]
    rows = verify(rows | {"path": "generated/hw1321/moves.npz"})
    ns = generator(rows)
    generator_match = replay_generator(rows, LANE1)
    sources = opened_sources(LANE1.with_name(LANE1.name + "-lane3"))
    checkpoint("GENERATOR_PIN", status="PASS", exact_1414_replay=generator_match, sources=sources, sampler=rows)

    def replay_lane():
        timing = yield solve_job("replay_A", replay["packet"]["path"], verify(pins["replay_root"])["path"],
                                 "A", cap=1800)
        result = grade_replay(replay, output("replay_A"), timing)
        assert result["C1"] == read(OUT / "STAGE0.json")["C1"]
        checkpoint("REPLAY_A", status="PASS", **result)
        return result

    def tests_lane():
        results = {}
        for name, cap, mode in (("catalogue7", 180, "catalogue"), ("toys", 300, "toys")):
            results[name] = checked_output(name, (yield check_job(name, cap, mode)))
        for rung in "ABC":
            tag = f"row_and_profile_{rung}"
            case, key, spec = make_plant(ns, tag, rung, "en", sources["en"], 14730001, 10000014730001)
            child = check_child((yield root_job(tag, case, rung)))
            check_root(tag, case, rung, key)
            results[rung] = dict(input=spec, root=pin(root_path(tag)), root_child=child)
            for mode, data in (("rows", spec["answer"]["path"]), ("profile", root_path(tag))):
                name = f"{mode}_{rung}"
                result = checked_output(name, (yield check_job(name, 180, mode, rung, spec["packet"]["path"], data)))
                assert result["known"] == 449
                results[rung][mode] = result
        return results

    native = build_swap_root()
    results = supervise(replay=replay_lane(), tests=tests_lane())
    checkpoint("STAGE1", status="PASS", replay=results["replay"], tests=results["tests"],
                          native_with_swaps=native)
    local = sorted(Path("scripts").glob("w4l1473_*"))
    dev_seeds = {lang: dict(text_seed=14730100 + i, key_seed=10000014730200 + i)
                 for i, lang in enumerate(("en", "fi"))}
    checkpoint("FREEZE", status="FROZEN_BEFORE_DEV_GENERATION", pinned_revision=pins["commit"],
               implementation=[pin(p) for p in [*local, *extra_dependencies]],
               assets=pins["runtime"], sampler=rows, source_pins=sources,
               native=pins["native"] | {"root_with_swaps": native["binary"]},
               stage1=pin(OUT / "STAGE1.json"), known=449, total=1027, cards=29,
               layout="floor readers supplied; names and nonstructural moves unknown",
               solver="CaDiCaL 3.0.0, seed 1409, pinned lazy replay and 400 distinct texts",
               selector="C1 unchanged", dev_seeds=dev_seeds,
               pairing="Each language uses the same source draw and initial key RNG seed across laws.",
               budget_seconds=CAP, text_limit=LIMIT, workers=2, match_minimum=1007,
               dev_rule="First rung below 2/2 C1 >=1007. Panel allowed only if B or C is 2/2.",
               panel_rule="Widest eligible rung: 3/4 C1 >=1007 with all-nine legal replay and no null text.")
    revision = commit_paths("Freeze channelled W4 ladder and development seeds", [*local, OUT])
    print("W4 ladder freeze", revision, flush=True)


def committed(path):
    assert subprocess.check_output(["git", "show", f"HEAD:{path}"]) == path.read_bytes()
    return read(path)


def frozen():
    protocol = committed(OUT / "FREEZE.json")
    for spec in [*protocol["implementation"], *protocol["assets"], *protocol["native"].values(),
                 protocol["sampler"], protocol["stage1"], *protocol["source_pins"].values()]:
        verify(spec)
    return protocol


def grade_case(tag, case, rung, timing, answer):
    from w4c1471_grade import grade_w4
    from w4l1473_moves import move_type, RUNGS

    path = output(tag)
    capture = read(path) if path.exists() else {}
    for record in capture.get("certificates", []):
        assert all(move_type(row) in RUNGS[rung] for row in record["witness"]["T"]), tag
    summary = grade_w4(case, path, timing, answer)
    first = summary["first_certificate_seconds"]
    summary["first_certificate_from_launch_seconds"] = (
        None if first is None else first + capture["solver_startup_seconds"]
    )
    summary["conflicts"] = (summary["sat"] or {}).get("conflicts")
    summary["rung"] = rung
    return summary


def stage2():
    from w4l1473_inputs import check_root, generator, make_plant, root_job, root_path

    protocol = frozen()
    before(2)
    ns = generator(protocol["sampler"])
    cases = {}
    for rung in "ABC":
        for language, seeds in protocol["dev_seeds"].items():
            tag = f"{rung}_{language}"
            cases[tag] = make_plant(ns, tag, rung, language, protocol["source_pins"][language], **seeds)
    checkpoint("DEV_INPUTS", status="OPENED_SYNTHETIC", cases={tag: spec for tag, (_, _, spec) in cases.items()})

    def lane(language):
        raw = {}
        for rung in "ABC":
            tag = f"{rung}_{language}"
            case, answer, spec = cases[tag]
            child = check_child((yield root_job(tag, case, rung)))
            check_root(tag, case, rung, answer)
            root = pin(root_path(tag))
            checkpoint(f"ROOT_{tag}", status="PASS", root=root, child=child)
            timing = yield solve_job(tag, spec["packet"]["path"], root["path"], rung)
            raw[tag] = grade_case(tag, case, rung, timing, answer)
            checkpoint(f"GRADE_{tag}", **raw[tag])
        tag = f"C_{language}_1471"
        timing = yield solve_job(tag, spec["packet"]["path"], root["path"], "W4", driver=OLD_ENGINE)
        raw[tag] = grade_case(tag, case, "C", timing, answer)
        checkpoint(f"GRADE_{tag}", **raw[tag])
        return raw

    work = supervise(en=lane("en"), fi=lane("fi"))
    rows = work["en"] | work["fi"]
    tally = {rung: sum(rows[f"{rung}_{lang}"]["pass_98"] for lang in ("en", "fi")) for rung in "ABC"}
    widest = next((rung for rung in "CB" if tally[rung] == 2), None)
    breakpoint = next((rung for rung in "ABC" if tally[rung] < 2), None)
    old_c = sum(rows[f"C_{lang}_1471"]["pass_98"] for lang in ("en", "fi"))
    checkpoint("STAGE2", status="PANEL_AUTHORIZED" if widest else "EARLY_CLOSE",
               cases=rows, passes=tally, breakpoint=breakpoint, widest_panel_rung=widest,
               legacy_C_passes=old_c, channelled_C_passes=tally["C"])


if __name__ == "__main__":
    setup()
    stage = sys.argv[1]
    if stage == "stage3":
        from w4l1473_panel import stage3
        stage3()
    else:
        {"stage0": stage0, "stage1": stage1, "stage2": stage2}[stage]()
