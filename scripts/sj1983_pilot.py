"""Freeze and run the supplied, partial and withheld Separator16 practice tests."""
from importlib.metadata import version
from random import Random, SystemRandom
import subprocess
import sys

from cb1978_metrics import check
from cm1959_run import CONTROLS, PARENT_INPUTS, PILOT
from cz1759_model import prefix_lengths
from ft1578_runtime import awake, environment, interruptible, pin, read, verify, write
from jl1966_cases import score
from jl1966_run import frozen_packet, receipt
from sj1983_run import LAUNCHER, LANE2, OUT, ROOT, WORK, batch, checkpoint, run_native, stage

SCRIPTS = ROOT / "scripts"
CAPS = dict(ceiling=300, partial=600, probe=120, unsupplied=1200, control=120, fresh=1200)
PARENT = ROOT / "results/joinlow_1966_20261128"
PREVIOUS = ROOT / "results/supportbranch_1982_20261128"
FREEZE = OUT / "FREEZE.json"
WORKER = SCRIPTS / "sj1983_worker.py"


def git(end, *args, capture=False):
    result = run_native(["git", *args], end, stdout=subprocess.PIPE if capture else None,
                        text=True)
    return result.stdout.strip() if capture else None


def publish(end, message, paths):
    git(end, "add", "--", *map(str, paths))
    run_native([sys.executable, "-B", "scripts/check_artifact_budget.py"], end)
    git(end, "commit", "-m", message)
    while True:
        try:
            git(end, "push", "origin", "main")
            return git(end, "rev-parse", "HEAD", capture=True)
        except subprocess.CalledProcessError:
            before = git(end, "rev-parse", "HEAD", capture=True)
            git(end, "pull", "--rebase", "origin", "main")
            if git(end, "rev-parse", "HEAD", capture=True) == before:
                raise


def reserve(folder, packet, cap, *, inside=(), outside=(), relative=True, truth=None):
    disclosure = packet.with_name("support.json")
    write(disclosure, dict(support_in=list(inside), support_out=list(outside),
                           relative_support=relative))
    return dict(packet=pin(packet), disclosure=pin(disclosure), truth=truth,
                cap=cap, group=folder)


def prepare(plan_path):
    old = read(PREVIOUS / "PILOT_FREEZE.json")
    recorded = {row["tag"]: row for row in old["cases"]}
    grades = read(PREVIOUS / "STAGE1.json")["cases"]
    plan = dict(ceiling={}, partial={}, probes={}, unsupplied={}, controls={}, k18={})
    grading = {}
    for label in PILOT:
        spec = next(s for s in old["input_pins"] if s["path"].endswith(f"/{label}-answer.json"))
        original = LANE2 / spec["path"]
        verify(spec, original)
        answer_path = PARENT_INPUTS / f"{label}-answer.json"
        answer = read(answer_path)
        old_answer = read(original)
        assert all(answer[k] == old_answer[k] for k in ("sites", "separator_row", "q", "plaintext"))
        grading[label] = pin(answer_path)
        n = len(answer["separator_row"])
        raw = [p for p, src in enumerate(answer["separator_row"]) if p != src]
        outside = sorted(set(range(n)) - set(raw))
        anchor = answer["sites"][-1]
        relative = sorted((p - anchor) % n for p in raw)
        packet = frozen_packet(WORK / "ceiling" / label, 24, label)
        plan["ceiling"][label] = reserve("ceiling", packet, CAPS["ceiling"], inside=relative,
                                         outside=sorted(set(range(n)) - set(relative)), truth=label)
        for size in ((8, 4, 12) if label == "EN1" else (8, 4)):
            name = f"{label}-s{size}"
            old_case = recorded[name]
            ins = old_case["support_in"]
            assert old_case["support_out"] == [] and len(ins) == size and set(ins) <= set(raw)
            packet = frozen_packet(WORK / "partial" / name, 24, label)
            plan["partial"][name] = reserve("partial", packet, CAPS["partial"],
                                             inside=ins, relative=False, truth=label)
            old_grade = grades[name]
            plan["partial"][name]["sb1982"] = {k: old_grade[k] for k in
                                                ("status", "cpu_seconds", "conflicts", "read")}
        for number in (1, 2):
            name = f"{label}-partial-wrong-{number}"
            rng = Random(f"sj1983-v1/{label}/partial-wrong-{number}")
            ins = (recorded[f"{label}-partial-wrong"]["support_in"] if number == 1
                   else sorted(rng.sample(raw, 7) + rng.sample(outside, 1)))
            assert len(ins) == 8 and len(set(ins) & set(raw)) == 7
            packet = frozen_packet(WORK / "probes" / name, 24, label)
            plan["probes"][name] = reserve("probes", packet, CAPS["probe"], inside=ins,
                                            relative=False, truth=label)
            plan["probes"][name]["design"] = ("Exact step 1982 probe" if number == 1 else
                                              f"Random('sj1983-v1/{label}/partial-wrong-{number}')")
        for name, k in (("unsupplied", 24), ("k18", 18)):
            packet = frozen_packet(WORK / name / label, k, label)
            plan[name][label] = reserve(name, packet, CAPS["unsupplied"], truth=label)
    for label in PILOT:
        baseline = read(ROOT / plan["unsupplied"][label]["packet"]["path"])
        for kind in CONTROLS:
            name = f"{label}-{kind}"
            path = frozen_packet(WORK / "controls" / name, 24, label, kind)
            if kind == "shuffle":
                assert prefix_lengths(read(path)["ciphertext"]) == prefix_lengths(baseline["ciphertext"])
            plan["controls"][name] = reserve("controls", path, CAPS["control"])

    source_names = ("sj1983_run.py", "sj1983_pilot.py", "sj1983_worker.py", "sj1983_model.py",
                    "sj1983_toys.py", "cb1978_model.py", "cb1978_metrics.py", "jl1966_model.py",
                    "jc1962_model.py", "mf1956_model.py", "cm1959_model.py", "ss1981_score.py",
                    "jl1966_limit.c", "sh1723_limit.c", "jl1966_cases.py", "jl1966_run.py",
                    "jl1966_fresh.py", "jc1962_cases.py", "ft1578_runtime.py", "mf1956_run.py",
                    "jc1962_toys.py", "cb1978_validate.py")
    historical = read(PARENT / "FREEZE.json")
    fresh = {name: historical[name] for name in ("frame", "source_plan", "fresh_books", "fresh_labels")}
    for spec in [*fresh["fresh_books"].values(), fresh["frame"], fresh["source_plan"]]:
        verify(spec)
    write(plan_path, dict(
        solver="jc1983-v1", family="Separator16", crib="pattern and known space class",
        cases=plan, answers=grading, budgets=CAPS, max_workers=2,
        hard_awake_seconds=10800, stage_awake_seconds=[900, 3600, 3600, 2700],
        disk_launch_floor=6 << 30, memory_limit_bytes=5 << 30,
        source=[pin(SCRIPTS / name) for name in source_names],
        validation=[pin(OUT / f"{name}.json") for name in ("STAGE0", "TOYS")],
        previous=pin(PREVIOUS / "PILOT_FREEZE.json"), launcher=pin(LAUNCHER),
        python=sys.version, python_sat=version("python-sat"), scipy=version("scipy"),
        metrics_precheck=check(), opening_tree_clauses=False, fresh=fresh,
        coordinates=("The ceiling uses 83 units relative to the space reader. Cardinality and arrow "
                     "clauses apply to 83 support literals in the same gauge in every arm. Stage 2 "
                     "uses the archived absolute subsets with an existential space offset, as in "
                     "1982. Only positive membership is supplied in those arms."),
        sampling=("Stop at the first physical key. Hash outputs before evaluating any worker's "
                  "witness. Require 1027/1027 after one global crib-anchored bijection and nine "
                  "re-encrypted messages. A CPU cap does not establish absence of keys."),
        gates=dict(
            ceiling="Both K24 pilots must read.",
            partial=("Any exact partial read from a case 1982 capped, including either s=8 trial, "
                     "opens the withheld trial."),
            unsupplied=("Run the four controls on the first reading deck in EN1, FI1 order. Only "
                        "keyless or capped controls open K18. Run four fresh plants at the lowest K "
                        "reading both pilots. At least 3 of 4 exact reads pass opened feasibility.")),
        eye_input=False))


def terminal(specs, end, label, plan, *, scoring=PARENT_INPUTS):
    jobs = []
    for name, spec in specs.items():
        path = ROOT / verify(spec["packet"])["path"]
        verify(spec["disclosure"], path.with_name("support.json"))
        jobs.append((name, (WORKER, path, spec["cap"]), path.with_name("worker.log"), spec["cap"]))
    processes = batch(jobs, end)
    seals = {}
    for name, spec in specs.items():
        folder = (ROOT / spec["packet"]["path"]).parent
        seals[name] = {key: pin(folder / file) for key, file in (
            ("status", "status.json"), ("witnesses", "witnesses.json"),
            ("timeline", "timeline.json"), ("log", "worker.log")) if (folder / file).exists()}
    checkpoint(f"{label}_SEAL", status="SEALED_BEFORE_SCORING", cases=seals)

    cases = {}
    for name, spec in specs.items():
        path = ROOT / spec["packet"]["path"]
        process = processes[name]
        row = receipt(path, process, spec["cap"])
        row["disclosure"] = spec["disclosure"]
        row["root_initial"] = (read(path.with_name("timeline.json")) or [None])[0]
        for side in ("sb1982", "design"):
            if side in spec:
                row[side] = spec[side]
        if row["witness_count"]:
            found = read(path.with_name("witnesses.json"))[0]["separator_row"]
            moved = {p for p, src in enumerate(found) if src != p}
            disclosed = read(path.with_name("support.json"))
            offsets = (0,) if disclosed["relative_support"] else range(len(found))
            assert any({(p - d) % len(found) for p in disclosed["support_in"]} <= moved
                       and not {(p - d) % len(found) for p in disclosed["support_out"]} & moved
                       for d in offsets)
        if spec["truth"]:
            if scoring == PARENT_INPUTS:
                verify(plan["answers"][spec["truth"]])
            score(row, spec["truth"], scoring)
            row["read"] = row["read"] and row["status"] == "KEY" and row["reencrypted_messages"] == 9
        cases[name] = row
        print(name, row["status"], process.get("process_cpu_seconds"),
              row["progress"].get("solver", {}).get("conflicts"), row.get("read"), flush=True)
    return cases


def fresh(end, plan, k):
    from jl1966_fresh import generate
    from jl1966_cases import make_pattern

    spec = plan["fresh"]
    seeds = {label: SystemRandom().getrandbits(128) for label in spec["fresh_labels"]}
    seed_path = OUT / "FRESH_SEEDS.json"
    write(seed_path, dict(seeds=seeds, k=k, rule="3 of 4 exact reads", freeze=pin(FREEZE)))
    commit = publish(end, "Freeze step 1983 fresh Separator16 practice seeds", [seed_path])
    packets, evaluator, drawn = generate(spec, seeds, WORK / "fresh-draw", k)
    checkpoint("FRESH_DRAWS", status="DRAWN", cases=drawn, seed_commit=commit)
    jobs = {tag: reserve("fresh", make_pattern(WORK / "fresh" / tag / "input.json", read(path)),
                         CAPS["fresh"], truth=tag) for tag, path in packets.items()}
    rows = terminal(jobs, end, "FRESH", plan, scoring=evaluator)
    reads = sum(row["read"] for row in rows.values())
    return dict(k=k, reads=reads, passed=reads >= 3, cases=rows)


def experiment():
    plan = read(FREEZE)
    end = read(OUT / "STAGE1_START.json")["deadline_awake"]
    for spec in [*plan["source"], *plan["validation"], plan["previous"], plan["launcher"]]:
        verify(spec)
    commit = git(end, "log", "-1", "--format=%H", "--", str(FREEZE.relative_to(ROOT)), capture=True)
    git(end, "fetch", "origin", "main")
    git(end, "merge-base", "--is-ancestor", commit, "FETCH_HEAD")
    git(end, "diff", "--exit-code", commit, "--", str(FREEZE.relative_to(ROOT)))
    interruptible()
    cases = plan["cases"]
    ceiling = terminal(cases["ceiling"], end, "STAGE1", plan)
    passed = all(row["read"] for row in ceiling.values())
    checkpoint("STAGE1", status="PASS" if passed else "GATE_STOP", cases=ceiling, freeze_commit=commit)
    if not passed:
        checkpoint("STAGE2", status="GATED_AT_STAGE1")
        checkpoint("STAGE3", status="GATED_AT_STAGE1")
        return
    end = stage(2, 3600)
    ordered = [name for size in (8, 4, 12) for label in PILOT
               if (name := f"{label}-s{size}") in cases["partial"]]
    ladder = terminal({name: cases["partial"][name] for name in ordered}, end, "LADDER", plan)
    probes = terminal(cases["probes"], end, "PROBES", plan)
    passed = any(row["read"] and not row["sb1982"]["read"] for row in ladder.values())
    checkpoint("STAGE2", status="PASS" if passed else "GATE_STOP", ladder=ladder, probes=probes)
    if not passed:
        checkpoint("STAGE3", status="GATED_AT_STAGE2")
        return
    end = stage(3, 2700)
    no_support = terminal(cases["unsupplied"], end, "UNSUPPLIED", plan)
    chosen = next((tag for tag in PILOT if no_support[tag]["read"]), None)
    checkpoint("UNSUPPLIED", status="READ" if chosen else "NO_READ", cases=no_support)
    if not chosen:
        checkpoint("STAGE3", status="GATE_STOP_NO_UNSUPPLIED_READ", unsupplied=no_support)
        return
    controls = terminal({name: spec for name, spec in cases["controls"].items()
                         if name.startswith(chosen + "-")}, end, "CONTROLS", plan)
    quiet = all(row["status"] in {"KEYLESS", "CAPPED"} and row["witness_count"] == 0
                for row in controls.values())
    checkpoint("CONTROLS", status="QUIET" if quiet else "CONTROL_GATE_STOP", cases=controls)
    if not quiet:
        checkpoint("STAGE3", status="CONTROL_GATE_STOP", unsupplied=no_support, controls=controls)
        return
    eighteen = terminal(cases["k18"], end, "K18", plan)
    checkpoint("K18", status="COMPLETE", cases=eighteen)
    k = next((k for k, rows in ((18, eighteen), (24, no_support))
              if all(row["read"] for row in rows.values())), None)
    if k is None:
        checkpoint("STAGE3", status="NO_DUAL_READ", unsupplied=no_support, controls=controls, k18=eighteen)
        return
    replication = fresh(end, plan, k) if end - awake() >= 15 else dict(status="AWAKE_LIMIT", k=k)
    checkpoint("STAGE3", status="COMPLETE", unsupplied=no_support,
               controls=controls, k18=eighteen, fresh=replication)


if __name__ == "__main__":
    environment(WORK)
    if sys.argv[1:] == ["freeze"]:
        prepare(FREEZE)
    elif sys.argv[1:] == ["run"]:
        experiment()
    else:
        raise SystemExit("Expected freeze or run")
