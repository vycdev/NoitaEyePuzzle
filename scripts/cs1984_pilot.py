"""Freeze, run, and score the Separator16 cube pilot and its gated continuation."""

from collections import deque
from hashlib import sha256
import gzip
from io import TextIOWrapper
import json
from math import fsum
from random import Random
from statistics import median
import subprocess
from time import sleep

from cs1984_cubes import LEVELS, CubePlan, pattern_key
from cs1984_run import (BINARY, CAP, DECKS, OUT, ROOT, SH, SOURCE, WORK, begin, case_paths,
                        check_launch, checkpoint, command, native)
from cs1984_toys import validate
from ft1578_runtime import awake, pin, read, verify, write
from sb1982_pilot import grade_branch, plant
from sb1982_run import make_packet
from ss1981_score import InconsistentOpening

FREEZE = OUT / "FREEZE.json"
CONTROL_CAP = 30


def build():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin(1)
    from su1981_run import COMPILE

    native([*COMPILE, SOURCE, "-o", BINARY], end)
    rows = validate(end)
    checkpoint("TOYS", status="PASS", cases=rows, toys=len(rows),
               cubes=sum(a["cubes"] for r in rows for a in r["levels"].values()),
               source=pin(SOURCE), binary=pin(BINARY))


def practice(deck, k, kind="plant"):
    original, answer = plant(deck, kind)
    packet, truth = make_packet(original["ciphertext"], answer["plaintext"],
                                original["n"], original["a"], 16, k, "pattern")
    return packet, truth, answer


def save_cube_list(path, cubes):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as packed:
            with TextIOWrapper(packed, encoding="ascii") as stream:
                for values in cubes:
                    stream.write(" ".join(map(str, values)) + "\n")
    return pin(path)


def load_cube_list(spec):
    path = ROOT / verify(spec)["path"]
    with gzip.open(path, "rt", encoding="ascii") as stream:
        for line in stream:
            yield tuple(map(int, line.split()))


def prepare_case(folder, tag, plan, level, values, cap=CAP, **info):
    paths = plan.prepare(folder / tag, level, values)
    return dict(tag=tag, level=level, cube=values, cap=cap,
                pins={k: pin(paths[k]) for k in ("input", "wire")}, **info)


def sample_wrong(cubes, true, deck, level, k):
    assert len(cubes) == len(set(cubes)) and true in cubes
    rng = Random(f"cs1984-v1/{deck}/{level}/K{k}/wrong")
    return rng.sample([cube for cube in cubes if cube != true], min(5, len(cubes) - 1))


def freeze():
    end = begin(1)
    assert not FREEZE.exists()
    toys = read(OUT / "TOYS.json")
    assert toys["status"] == "PASS" and toys["toys"] >= 12
    verify(toys["binary"])
    verify(toys["source"])
    catalog, rows = {}, []
    for deck in DECKS:
        check_launch(end)
        packet, _, answer = practice(deck, 24)
        plan = CubePlan(packet)
        key = pattern_key(answer, 24, plan.space)
        folder = WORK / "pilot"
        plain_packet = WORK / "base" / f"{deck}-K24.json"
        plain_packet.parent.mkdir(parents=True, exist_ok=True)
        write(plain_packet, packet)
        catalog[deck] = dict(base_packet=pin(plain_packet), levels={})
        for level in LEVELS:
            cubes = list(plan.cubes(level))
            true = plan.classify(level, key)
            wrong = sample_wrong(cubes, true, deck, level, 24)
            assert len(wrong) == 5
            if level == "C":
                assert len(cubes) <= 82
            cube_list = save_cube_list(WORK / "lists" / f"{deck}-{level}-K24.txt.gz", cubes)
            catalog[deck]["levels"][level] = dict(count=len(cubes), list=cube_list,
                                                  variables=plan.variables(level), true=true, wrong=wrong)
            for i, values in enumerate([true, *wrong]):
                tag = f"{deck}-{level}-{i}"
                rows.append(prepare_case(folder, tag, plan, level, values, deck=deck, draw=i))
    # Exercise every true cube first, then give every family the same number
    # of wrong trials before moving on to the next random draw.
    rows.sort(key=lambda r: (r["draw"], LEVELS.index(r["level"]), DECKS.index(r["deck"])))
    source_names = (
        "cs1984_run.py", "cs1984_pilot.py", "cs1984_cubes.py", "cs1984_toys.py", "ft1578_runtime.py",
        "sb1982_pilot.py", "sb1982_run.py", "sb1982_opening.py", "sb1982_toys.py",
        "ss1981_score.py", "su1981_run.py", "su1981_toys.py", "jl1966_cases.py",
        "bc1958_run.py", "bi1954_run.py", "cc1976_run.py", "sf1965_run.py",
    )
    prior = read(SH / "STAGE0.json")["plants"]
    input_pins = [spec for deck in DECKS for spec in (
        prior[deck]["answer"], *(prior[deck]["packets"][name] for name in ("plant", "W4", "shuffle")))]
    for spec in input_pins:
        verify(spec)
    write(FREEZE, dict(
        solver="cs1984-v1", k=24, crib="Equality pattern in the first 24 cells of each message",
        source=pin(SOURCE), binary=pin(BINARY), sources=[pin(ROOT / "scripts" / p) for p in source_names],
        input_pins=input_pins, validation=[pin(OUT / f"{name}.json") for name in ("STAGE0", "TOYS")],
        catalog=catalog, cases=rows, workers=2, cpu_cap=CAP, witness_limit=1,
        geometry=("Gauge: space reader at zero. Exact pure-advance returns within a word or across "
                  "branches with identical prior space clocks tie component offsets. Nonadjacency "
                  "and different glyphs eliminate incompatible relative placements. These domains "
                  "may retain geometrically impossible cubes and are decoded by the native solver."),
        A=("Choose the j highest-frequency crib tokens in distinct still-unfixed components, "
           "ties by token number. Supply the selected site and all sites tied to it. "
           "Enumerate projected domains and their exact pairwise compatibility."),
        B=("Choose c sites ranked by expected endpoint touches per distinct one-space comparison "
           "over geometrically compatible placements, counting a common endpoint once and breaking "
           "ties by site. Enumerate every binary in/out pattern consistent with support size."),
        C=("Supply push[n-1] for the glyph at the space reader immediately after shared advance. "
           "Restrict candidate destinations with one-space glyph equalities and inequality against "
           "a singleton projected endpoint. Retain identity when allowed. CA1 also binds A1 "
           "before applying the same landing exclusions."),
        sampling=("One planted cube per deck and level, five uniformly sampled distinct other cubes. "
                  "Seed strings in the runner. Cubes and native wires receive no planted facts "
                  "beyond the chosen literal values. The cover uses no planted information."),
        execution=("Run true cubes first, then each wrong draw in round-robin family/deck order. "
                   "A native caps at 120 CPU seconds or the stage awake deadline. "
                   "Seal outputs before grading. Inspect only the first mechanical key per cube."),
        grading=("Verify every witness physically against all messages and the cube, then score "
                 "against the synthetic answer under one crib-anchored bijective renaming. A read "
                 "means 1,027/1,027. Wrong means different planted coordinates, and is not a "
                 "logical proof of infeasibility. A cap is unresolved."),
        projection=("Cube count times arithmetic mean of all five wrong CPU times, with CPU caps "
                    "charged as 120. Report median separately. Awake-capped or unrun cases are "
                    "excluded from projections that would require all five trials."),
        gate=("At least one true K24 cube reads within 120 CPU seconds and the same deck/level "
              "projects at most 96 CPU hours. Choose the lowest projected deck/level cost, "
              "break ties by level order then deck. No recovery-gate credit or Eye fit."),
        stage2=("At <=2 projected CPU hours enumerate the winning deck's full list in list order "
                "with no early stop, at 120 CPU seconds and one witness per cube. Test matched W4 "
                "and glyph-shuffle K24 controls with 50 distinct randomly drawn cubes each "
                "(census if the exact candidate set is smaller, including empty). Control cap "
                "30 CPU seconds per cube, no mechanical witness allowed, and report caps. "
                "On a read, run the K18 true cube and five random wrong cubes at 120 CPU seconds "
                "(or a census if fewer). Use the same deck and family and derive fresh crib-only "
                "lists. If the winning projected cost exceeds two CPU hours, specify the "
                "unsubmitted job with its exact list, cap and matched controls."),
        control_seed="cs1984-v1/{deck}/{level}/K24/{kind}/controls",
    ))
    print(f"Froze {len(rows)} cubes across {len(DECKS)} synthetic decks", flush=True)


def pushed(end):
    relative = FREEZE.relative_to(ROOT)
    commit = native(["git", "log", "-1", "--format=%H", "--", relative], end,
                    stdout=subprocess.PIPE, text=True).stdout.strip()
    assert commit, "The pilot freeze must be committed and pushed"
    native(["git", "diff", "--exit-code", commit, "--", relative], end)
    native(["git", "fetch", "origin", "main"], min(end, awake() + 90))
    native(["git", "merge-base", "--is-ancestor", commit, "FETCH_HEAD"], end)
    return commit


def run_jobs(folder, specs, end):
    """Yield completed jobs and always reap both owned native children."""
    jobs = iter(specs)
    active = {}
    pending = True
    try:
        while pending or active:
            while pending and len(active) < 2 and awake() < end - 1:
                spec = next(jobs, None)
                if spec is None:
                    pending = False
                    break
                tag = spec["tag"]
                paths = case_paths(folder / tag)
                for pin_row in spec["pins"].values():
                    verify(pin_row)
                if read(paths["receipt"]) is not None:
                    yield spec, paths, None
                    continue
                check_launch(end)
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, spec["cap"], end - 0.5, 1),
                                             cwd=ROOT, stderr=errors)
                active[child] = (spec, paths)
            if not active:
                break
            for child, (spec, paths) in list(active.items()):
                code = child.poll()
                if code is None:
                    continue
                del active[child]
                error = None if code == 0 and read(paths["receipt"]) else f"Native exit {code}"
                yield spec, paths, error
            if awake() >= end:
                break
            if active:
                sleep(min(0.2, max(0, end - awake())))
    finally:
        for child in active:
            if child.poll() is None:
                child.kill()
            child.wait()
    for spec, paths in active.values():
        yield spec, paths, "Awake deadline killed child"


def sealed_case(paths):
    return {field: pin(paths[field]) for field in ("keys", "receipt", "errors") if paths[field].exists()}


def grade(spec, paths, pins, truth, error=None):
    fields = {k: spec[k] for k in ("deck", "tag", "level", "cube", "cap")}
    for pin_row in pins.values():
        verify(pin_row)
    if error:
        return fields | dict(status="INCOMPLETE", error=error, read=False)
    result = grade_branch(paths, truth)
    packet, status = read(paths["input"]), read(paths["receipt"])
    root = status["root"]
    if root:
        literal_in = set(packet["support_in"])
        for dst, src in enumerate(packet["separator_row"]):
            if src >= 0 and dst != src:
                literal_in.update((dst, src))
        fields["root"] = dict(required_in=root["required_move_support"],
                              newly_forced_in=root["required_move_support"] - len(literal_in),
                              possible_in=root["possible_move_support"],
                              learned_arrows=root["learned_move_arrows"],
                              bound_read_sites=root["bound_read_sites"])
    else:
        fields["root"] = None
    return fields | result


def summary(plan, rows):
    result = {}
    for deck in DECKS:
        for level in LEVELS:
            tag = f"{deck}-{level}"
            true = rows[tag + "-0"]
            wrong = [rows[f"{tag}-{i}"] for i in range(1, 6)]
            cpu = [CAP if row["cap_reason"] == "CPU" else row["cpu_seconds"]
                   for row in wrong if "cpu_seconds" in row and row["cap_reason"] != "AWAKE"]
            size = plan["catalog"][deck]["levels"][level]["count"]
            projected = size * (fsum(cpu) / len(cpu)) / 3600 if len(cpu) == 5 else None
            result[tag] = dict(deck=deck, level=level, cube_count=size, true_status=true["status"],
                               true_cpu=true.get("cpu_seconds"), true_nodes=true.get("nodes"),
                               true_read=true["read"], true_root=true.get("root"),
                               wrong_trials=len(cpu), wrong_keyless=sum(r["status"] == "KEYLESS" for r in wrong),
                               wrong_capped=sum(r["status"] == "CAPPED" for r in wrong),
                               wrong_median_cpu=median(cpu) if cpu else None,
                               projected_cpu_hours=projected,
                               gate=true["read"] and true["cpu_seconds"] <= CAP
                               and projected is not None and projected <= 96)
    return result


def pilot():
    end = begin(1)
    commit = pushed(end)
    plan = read(FREEZE)
    for spec in [plan["source"], plan["binary"], *plan["sources"], *plan["input_pins"], *plan["validation"]]:
        verify(spec)
    for deck in plan["catalog"].values():
        verify(deck["base_packet"])
        for row in deck["levels"].values():
            verify(row["list"])
    folder = WORK / "pilot"
    complete = {}
    for spec, paths, error in run_jobs(folder, plan["cases"], end):
        tag = spec["tag"]
        complete[tag] = (paths, error, sealed_case(paths))
        status = read(paths["receipt"]) or {}
        print(tag, status.get("status", error), status.get("cpu_seconds"), status.get("nodes"), flush=True)
    checkpoint("PILOT_SEAL", status="SEALED", freeze_commit=commit,
               outputs={tag: pins for tag, (_, _, pins) in complete.items()})
    truths = {deck: practice(deck, 24)[1] for deck in DECKS}
    rows = {}
    for spec in plan["cases"]:
        tag = spec["tag"]
        paths, error, pins = complete.get(tag, ({}, "Awake deadline before launch", {}))
        rows[tag] = grade(spec, paths, pins, truths[spec["deck"]], error)
    summaries = summary(plan, rows)
    passing = sorted((row for row in summaries.values() if row["gate"]),
                     key=lambda r: (r["projected_cpu_hours"], LEVELS.index(r["level"]), DECKS.index(r["deck"])))
    incomplete = [tag for tag, r in rows.items()
                  if r["status"] == "INCOMPLETE" or r.get("cap_reason") == "AWAKE"]
    checkpoint("STAGE1", status="PASS" if passing else "TIME_LIMIT" if incomplete else "GATED",
               freeze_commit=commit, qualifying=passing, incomplete=incomplete, summary=summaries, cases=rows)


def report_group(name, folder, specs, end, truth, expected):
    logged = []
    seals = []
    for spec, paths, error in run_jobs(folder, specs, end):
        seals.append(sealed_case(paths))
        logged.append((spec, paths, error))
    # Durable output commitment precedes opening the synthetic grading reference.
    checkpoint(name + "_SEAL", status="SEALED",
               outputs={spec["tag"]: seal for (spec, _, _), seal in zip(logged, seals, strict=True)})
    answer = truth() if truth else None
    rows = [grade(spec, paths, seal, answer, error)
            for (spec, paths, error), seal in zip(logged, seals, strict=True)]
    return dict(expected=expected, completed=len(rows), cases=rows,
                cpu_seconds=fsum(row.get("cpu_seconds", 0) for row in rows),
                caps=sum(row["status"] == "CAPPED" for row in rows),
                keys=sum(row.get("mechanical_keys", 0) for row in rows),
                reads=[row["tag"] for row in rows if row["read"]],
                complete=len(rows) == expected and all(row["status"] != "INCOMPLETE"
                                                        and row.get("cap_reason") != "AWAKE" for row in rows))


def conquer():
    selected = read(OUT / "STAGE1.json")["qualifying"]
    assert selected, "Stage 2 is gated by the pilot"
    end = begin(2)
    deck, level = selected[0]["deck"], selected[0]["level"]
    projected = selected[0]["projected_cpu_hours"]
    freeze_row = read(FREEZE)["catalog"][deck]["levels"][level]
    group = WORK / "conquer"

    controls = {}
    for kind in ("W4", "shuffle"):
        base, _, _ = practice(deck, 24, kind)
        try:
            plan = CubePlan(base)
            candidates = list(plan.cubes(level))
        except InconsistentOpening as exc:
            controls[kind] = dict(count=0, draws=[], geometry_conflict=str(exc))
            continue
        rng = Random(f"cs1984-v1/{deck}/{level}/K24/{kind}/controls")
        controls[kind] = dict(count=len(candidates),
                              draws=rng.sample(candidates, min(50, len(candidates))))
    spec = dict(deck=deck, level=level, cube_count=freeze_row["count"], cube_list=freeze_row["list"],
                projected_cpu_hours=projected, cpu_cap=CAP, control_cap=CONTROL_CAP, controls=controls)
    checkpoint("CONQUER_PLAN", status="FROZEN", **spec)
    if projected > 2:
        checkpoint("STAGE2", status="LONG_JOB_SPEC", **spec)
        return

    base, _, _ = practice(deck, 24)
    plan = CubePlan(base)
    specs = (prepare_case(group, f"all-{i:06}", plan, level, values, deck=deck)
             for i, values in enumerate(load_cube_list(freeze_row["list"])))
    main = report_group("ALL", group, specs, end, lambda: practice(deck, 24)[1], freeze_row["count"])
    checkpoint("CONQUER_MAIN", status="DONE" if main["complete"] else "TIME_LIMIT", **main)

    control_rows = {}
    for kind, control in controls.items():
        draws = control["draws"]
        if draws:
            control_plan = CubePlan(practice(deck, 24, kind)[0])
            control_cases = (prepare_case(group, f"{kind}-{i:02}", control_plan, level, values,
                                          cap=CONTROL_CAP, deck=deck)
                             for i, values in enumerate(draws))
            control_rows[kind] = report_group(kind.upper(), group, control_cases, end, None, len(draws))
        else:
            control_rows[kind] = dict(expected=0, complete=True, keys=0, cases=[], caps=0, cpu_seconds=0)
    k18 = None
    if main["reads"] and awake() < end - 1:
        packet, truth, answer = practice(deck, 18)
        plan = CubePlan(packet)
        cubes = list(plan.cubes(level))
        true = plan.classify(level, pattern_key(answer, 18, plan.space))
        values = [true, *sample_wrong(cubes, true, deck, level, 18)]
        specs = [prepare_case(group, f"K18-{i}", plan, level, cube, deck=deck)
                 for i, cube in enumerate(values)]
        checkpoint("K18_PLAN", status="FROZEN", cases=specs)
        k18 = report_group("K18", group, specs, end, lambda: truth, len(specs))
    complete = main["complete"] and all(row["complete"] for row in control_rows.values()) and (
        not main["reads"] or (k18 and k18["complete"]))
    checkpoint("STAGE2", status="DONE" if complete else "TIME_LIMIT", main=main,
               controls=control_rows, k18=k18, control_witnesses=sum(row["keys"] for row in control_rows.values()))
