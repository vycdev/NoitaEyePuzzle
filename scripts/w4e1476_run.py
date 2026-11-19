"""Bounded development controller for the synthetic W4 English search."""
from pathlib import Path
import shutil
import subprocess
import sys

from sc1409_replay_io import pin, read, verify, write
from w4e1476_watch import Job, OUT, WORK, PYTHON, checkpoint, setup, solo, supervise

PREVIOUS = Path("results/w4ladder_1473_20261119")
REVISION = "3cd51e63c"
CASES = ("A_en", "C_en", "A_fi", "C_fi")
BASELINE = "scripts/w4l1473_engine.py"
DRIVER = "scripts/w4e1476_engine.py"


def git(*args):
    return subprocess.check_output(["git", *args])


def checked(child):
    assert child["returncode"] == 0 and child["watchdog"] is None and child["reaped"], child
    return child


def output(tag):
    return WORK / "outputs" / f"{tag}.json"


def packet(tag):
    return WORK / "inputs" / f"{tag}.json"


def root(tag, rung):
    return WORK / "inputs" / f"{tag}_{rung}.root.json"


def solve_job(tag, case, rung, cap=1200, limit=400, setting="O0", oracle=None):
    driver = BASELINE if setting == "O0" else DRIVER
    args = ("--move-types", rung) if setting == "O0" else (rung, setting, *((oracle,) if oracle else ()))
    return Job(tag, cap, lambda start: [
        PYTHON, "-B", driver, "solve", packet(case), root(case, rung), output(tag),
        start + cap - .8, limit, start, *args,
    ])


def archived_answer(case):
    assert case in CASES
    expected = Path("generated/w4l1473/answers") / f"{case}.json"
    spec = read(PREVIOUS / "DEV_INPUTS.json")["cases"][case]["answer"]
    assert Path(spec["path"]) == expected
    return read(verify(spec)["path"])


def run_root(case, rung):
    from cl1466_engine import load_case
    from w4e1476_inputs import check_root, root_job
    name = f"{case}_{rung}"
    data = load_case(packet(case))
    timing = checked(solo(root_job(name, data, rung)))
    check_root(name, data, rung)
    return timing


def grade(tag, case, child, answer, rung):
    from cl1466_engine import load_case
    from w4c1471_grade import grade_w4
    from w4l1473_moves import RUNGS, move_type
    assert child["reaped"]
    if output(tag).exists():
        captured = read(output(tag))
        for record in captured["certificates"]:
            assert all(move_type(row) in RUNGS[rung] for row in record["witness"]["T"])
    data = load_case(packet(case))
    report = grade_w4(data, output(tag), child, answer)
    report["first_from_launch"] = (
        None if report["first_certificate_seconds"] is None else
        report["first_certificate_seconds"] + captured["solver_startup_seconds"]
    )
    return report


def stage0():
    checkpoint("STAGE0_START", status="STARTED")
    revision = git("rev-parse", f"{REVISION}^{{commit}}").decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    freeze_path = PREVIOUS / "FREEZE.json"
    assert freeze_path.read_bytes() == git("show", f"{revision}:{freeze_path}")
    freeze = read(freeze_path)
    for item in (*freeze["implementation"], freeze["stage1"]):
        spec = verify(item)
        assert Path(spec["path"]).read_bytes() == git("show", f"{revision}:{spec['path']}")
    dependencies = ("cl1466_engine.py", "cl1466_lean.py", "cg1426_pool.py", "cs1464_engine.py",
                    "sc1409_sat.py", "sc1409_replay_sat.py", "sc1409_replay_io.py",
                    "w4c1471_engine.py", "w4c1471_grade.py", "w4c1471_inputs.py", "w4c1471_sampler.py",
                    "lr1434_score.py", "pf1451_pool.py", "mb1405_moves.h", "mv1401_matching.h",
                    "w4x1414_moves.h", "mb1405_transport.h")
    for name in dependencies:
        path = Path("scripts") / name
        assert path.read_bytes() == git("show", f"{revision}:{path}"), path
    assets = [verify(item) for item in (*freeze["assets"], freeze["sampler"], *freeze["source_pins"].values())]
    assert Path(assets[0]["path"]).resolve() == PYTHON.resolve()
    oldroot = Path("generated/w4l1473")
    earlier = Path("results/w4clause_1471_20261119")
    legacy = read(earlier / "STAGE0_BUILD.json")
    wide = read(earlier / "W4_ROOTS.json")["build"]
    for spec in (legacy["native_source"], wide["source"], wide["header"]):
        source = Path(verify(spec)["path"])
        prior = oldroot / source.name
        assert source.read_bytes() == prior.read_bytes()
        shutil.copyfile(prior, WORK / prior.name)
    manifest = read(PREVIOUS / "BULK_MANIFEST.json")
    item_list = next(v for v in manifest.values() if isinstance(v, list) and v and "path" in v[0])
    entries = {row["path"]: row for row in item_list}
    dev = read(PREVIOUS / "DEV_INPUTS.json")["cases"]
    replay_roots = {}
    for rung, exe in (("A", "root_legacy"), ("C", "root_w4")):
        src = WORK / (exe + ".cpp")
        obj = src.with_suffix(".o")
        checked(solo(Job("compile_" + exe, 120, lambda _: [
            "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
            "-c", src, "-o", obj,
        ])))
        checked(solo(Job("link_" + exe, 45, lambda _: ["clang++", obj, "-o", WORK / exe])))
        for case in (c for c in CASES if c[0] == rung):
            prior = Path(verify(dev[case]["packet"])["path"])
            shutil.copyfile(prior, packet(case))
            timing = run_root(case, rung)
            archived = read(PREVIOUS / f"ROOT_{case}.json")["root"]
            prior_root, rebuilt = read(verify(archived)["path"]), read(root(case, rung))
            assert rebuilt["status"] == prior_root["status"] and rebuilt["root_domains"] == prior_root["root_domains"]
            replay_roots[case] = dict(domains_equal=True, prior=archived, rebuilt=pin(root(case, rung)), child=timing)
    for case in ("A_en", "A_fi"):
        path = str(oldroot / "outputs" / f"{case}.json")
        verify(entries[path])
    verify(dev["A_fi"]["answer"])
    checkpoint("PINS", status="PASS", pinned_revision=revision, archived_report="e6a2b67bf",
               freeze=pin(freeze_path), assets=assets, rebuilt_roots=replay_roots,
               dependencies=[pin(Path("scripts") / name) for name in dependencies],
               archived_captures={case: entries[str(oldroot / "outputs" / f"{case}.json")]
                                  for case in ("A_en", "A_fi")})

    def replay_lane(case, limit):
        tag = f"replay_{case}"
        child = yield solve_job(tag, case, "A", cap=1200, limit=limit)
        checked(child)
        result = read(output(tag))
        expected = read(oldroot / "outputs" / f"{case}.json")
        certs = result["certificates"]
        assert result["status"] == "TEXT_LIMIT" and len(certs) == limit
        comparisons = [
            dict(equal_text_hash=row["text_sha256"] == prior["text_sha256"],
                 equal_text=row["witness"]["plaintext"] == prior["witness"]["plaintext"],
                 equal_witness=row["witness"] == prior["witness"],
                 equal_timing_fields=row == prior)
            for row, prior in zip(certs, expected["certificates"][:limit], strict=True)
        ]
        report = dict(certificate_count=len(certs), child=child, output=pin(output(tag)),
                      equal_text_count=sum(row["equal_text"] for row in comparisons),
                      equal_witness_count=sum(row["equal_witness"] for row in comparisons))
        if case == "A_en":
            report["first_five_equality"] = comparisons
            from cl1466_engine import load_case
            from w4c1471_grade import replay, w4_physical
            for record in certs:
                replay(load_case(packet(case)), record, w4_physical)
        else:
            graded = grade(tag, case, child, archived_answer(case), "A")
            assert graded["C1"]["correct"] == 1027
            assert report["equal_text_count"] == limit
            report["C1"] = graded["C1"]
        return report

    results = supervise(en=replay_lane("A_en", 5), fi=replay_lane("A_fi", 400))
    checkpoint("STAGE0", status="PASS", replay=results)


def commit(message, paths):
    files = [str(path) for path in paths]
    subprocess.run(["git", "add", "--", *files], check=True)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True)
    subprocess.run(["git", "diff", "--cached", "--check"], check=True)
    subprocess.run(["git", "commit", "-m", message, "--", *files], check=True)
    return git("rev-parse", "HEAD").decode().strip()


def stage1_inputs():
    from dataclasses import replace

    from cl1466_engine import load_case
    from w4c1471_inputs import encode_case
    from w4l1473_moves import move_type

    receipts = {}
    historical = read(PREVIOUS / "DEV_INPUTS.json")["cases"]
    for tag in ("A_en", "C_en"):
        case = load_case(packet(tag))
        verify(historical[tag]["answer"])
        key = archived_answer(tag)
        types = WORK / "inputs" / f"{tag}.types.json"
        labels = WORK / "inputs" / f"{tag}.labels.json"
        phases = WORK / "inputs" / f"{tag}.phases.json"
        write(types, [move_type(row) for row in key["T"]])
        write(labels, key["q"])
        write(phases, [[letter if known is None else None
                        for known, letter in zip(crib, line, strict=True)]
                       for crib, line in zip(case.crib, key["plaintext"], strict=True)])
        extended = replace(case, crib=[line.copy() for line in case.crib])
        extended.crib[4] = key["plaintext"][4]
        added = sum(x is None for x in case.crib[4])
        assert added == 77
        write(packet(tag + "_O4"), encode_case(extended))
        child = run_root(tag + "_O4", tag[0])
        receipts[tag] = dict(oracle_pins=[pin(p) for p in (types, labels, phases)], extra_crib_characters=added,
                             long_crib_packet=pin(packet(tag + "_O4")),
                             long_crib_root=pin(root(tag + "_O4", tag[0])), root_child=child)
    return receipts


def choose_fix(grid):
    plants = ("A_en", "C_en")
    arms = ("O1", "O2", "O3")
    sums = {arm: sum(grid[tag][arm]["best_correct"] or 0 for tag in plants)
            for arm in ("O0", *arms)}
    gain = max(sums[arm] for arm in arms) - sums["O0"]
    both = [arm for arm in arms if all(grid[tag][arm]["pass_98"] for tag in plants)]
    chosen = None if gain < 30 else (both[0] if both else max(arms, key=sums.get))
    fix = {"O1": "F1", "O2": "F3", "O3": "F2", None: "F2"}[chosen]
    return dict(fix=fix, qualifying_oracle=both[0] if both else None, chosen_oracle=chosen,
                sum_best=sums, max_improvement=gain,
                bottleneck={"O1": "move types", "O2": "reset labels", "O3": "suffix phases",
                            None: "not a type, label or phase problem"}[chosen])


def stage1():
    from w4l1473_moves import move_type

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    for name in ("ORACLE_RULE", "DEV_SEEDS"):
        path = OUT / f"{name}.json"
        assert path.read_bytes() == git("show", f"HEAD:{path}")
    checkpoint("STAGE1_START", status="STARTED", budget_per_arm=600, oracle_rule=pin(OUT / "ORACLE_RULE.json"))
    inputs = stage1_inputs()
    checkpoint("ORACLE_INPUTS", status="PREPARED", cases=inputs)

    def lane(case):
        answer = archived_answer(case)
        results = {}
        for arm in ("O0", "O1", "O3", "O2", "O4"):
            tag = f"{case}_{arm}"
            extra = {"O1": "types", "O2": "labels", "O3": "phases"}.get(arm)
            oracle = WORK / "inputs" / f"{case}.{extra}.json" if extra else None
            child = yield solve_job(tag, tag if arm == "O4" else case, case[0], 600, setting=arm, oracle=oracle)
            report = grade(tag, case, child, answer, case[0])
            capture = read(output(tag))
            for row in capture["certificates"]:
                witness = row["witness"]
                if arm == "O1":
                    assert list(map(move_type, witness["T"])) == list(map(move_type, answer["T"]))
                elif arm == "O2":
                    assert witness["q"] == answer["q"]
                elif arm == "O4":
                    assert witness["plaintext"][4] == answer["plaintext"][4]
            if arm in ("O0", "O3"):
                report["phased_emissions"] = capture["topology"].get("w4e_phased_emissions", 0)
            results[arm] = report
            checkpoint(f"GRADE_{tag}", **report)
        assert results["O0"]["initial_cnf"] == results["O3"]["initial_cnf"]
        return results

    comparisons = supervise(A_en=lane("A_en"), C_en=lane("C_en"))
    checkpoint("STAGE1", status="PASS", results=comparisons, selection=choose_fix(comparisons))


if __name__ == "__main__":
    setup()
    {"stage0": stage0, "stage1": stage1}[sys.argv[1]]()
