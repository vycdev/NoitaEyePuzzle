"""Freeze, run, and grade the withheld-reader W4 practice experiment."""
from importlib.metadata import version
from pathlib import Path
import sys

import pysolvers

from fm1577_common import ROOT, awake, read, replay, seen_entries, write
from sc1409_replay_io import pin, verify
from wr1580_pins import OUT, WORK, stamp
from wr1580_plants import (ARCHIVE, CASES, CONTRACT, PARTIAL_CUTS, SEEDS, SHUFFLE_CUTS,
                           SHUFFLE_SEED, generate, layouts, relpin)
from wr1580_runtime import (CLOSEOUT, HIDDEN_CAP, PER_LAYOUT_CAP, PER_PLANT_CPU, PILOT_CAP,
                            REFUTE_CAP, begin, job, launch, remaining, setup)

LAYOUTS = {item["id"]: item for item in layouts()}
SOURCE_FILES = (
    "scripts/cr1413_common.py", "scripts/cr1558_rules.py", "scripts/eg1279_common.py",
    "scripts/eg1279_priors.py", "scripts/eg1279_generator.py", "scripts/tt1554_sources.py",
    "scripts/lf1458_family.py", "scripts/lf1458_refute.py", "scripts/rs1455_solve.py",
    "results/eyegeom_1279_20261110/EYE_GEOMETRY.json",
    "results/easyplant360_1561_20261121/STAGE0_INVENTORY.json",
    "results/layoutfam_1458_20261119/FAMILY.json",
    "results/layoutfam_1458_20261119/REFUTE_family_fi0.json",
)


def freeze():
    historical = read(ROOT / "results/freemove29_1577_20261122/STAGE1.json")
    stock = [verify(spec) for spec in historical["files"] if spec["path"].startswith("scripts/")]
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "TOYS.json")["status"] == "PASS"
    archive = read(ARCHIVE)
    sources = {}
    for lang, book in archive["books"].items():
        local = verify(book["body"] | {"path": str(WORK / "sources" / f"{lang}.txt")})
        sources[lang] = book | {"local_body": relpin(Path(local["path"]))}
    scripts = sorted((ROOT / "scripts").glob("wr1580_*.py"))
    files = [*scripts, OUT / "PLAN.md", OUT / "TOYS.json", OUT / "STAGE0.json",
             ARCHIVE, CONTRACT, *(ROOT / f for f in SOURCE_FILES)]
    layouts_path = OUT / "LAYOUTS.json"
    write(layouts_path, [row | {"W4_legal": True} for row in LAYOUTS.values()])
    files.append(layouts_path)
    stamp("STAGE1", status="FROZEN", sources=sources, layouts=len(LAYOUTS),
          files=[*stock, *map(relpin, files)], seeds=SEEDS, shuffle_seed=SHUFFLE_SEED,
          shuffle_cuts=SHUFFLE_CUTS, partial_cuts=PARTIAL_CUTS,
          python=sys.version, numpy=version("numpy"), python_sat=version("python-sat"),
          native=pin(pysolvers.__file__))


def packet(case):
    return read(WORK / "inputs" / f"{case}.json")


def refute_group(cases, deadline=None):
    bases = {case: packet(case) for case in cases}
    rows = {case: [] for case in cases}
    for layout in LAYOUTS.values():
        cap = REFUTE_CAP if deadline is None else min(REFUTE_CAP, deadline-awake()-.2)
        if cap < 1 or remaining() < CLOSEOUT+2:
            break
        tasks = [job("refute", "refute", case, bases[case], layout, cap) for case in cases]
        for run in launch(tasks):
            rows[run["case"]].append(run)
    records = {}
    for case in cases:
        attempted = {run["layout"]: run for run in rows[case]}
        survivors = [name for name in LAYOUTS
                     if name not in attempted or attempted[name]["status"] not in {"UNSAT", "UNSAT_ROOT"}]
        record = dict(rows=rows[case], survivors=survivors, layouts=len(LAYOUTS),
                      unscanned=[name for name in LAYOUTS if name not in attempted],
                      refuter_cpu_seconds=sum(run["timing"]["cpu_seconds"] for run in rows[case]))
        stamp(f"REFUTE_{case}", **record)
        records[case] = record
    return records


def solve_group(cases, survivors, phase, total_cpu, per_layout, deadline=None, gib=4):
    bases = {case: packet(case) for case in cases}
    runs = {case: [] for case in cases}
    used = dict.fromkeys(cases, 0.0)
    for i in range(max((len(names) for names in survivors.values()), default=0)):
        live = min(remaining()-CLOSEOUT, float("inf") if deadline is None else deadline-awake()-.2)
        tasks = []
        for case in cases:
            if i < len(survivors[case]):
                cap = min(live, total_cpu-used[case]-.2, per_layout)
                if cap >= 1:
                    layout = LAYOUTS[survivors[case][i]]
                    tasks.append(job(phase, "solve", case, bases[case], layout, cap, gib=gib))
        if not tasks:
            break
        for run in launch(tasks):
            runs[run["case"]].append(run)
            used[run["case"]] += run["timing"]["cpu_seconds"]
    result = {}
    for case in cases:
        missed = survivors[case][len(runs[case]):]
        record = dict(runs=runs[case], cpu_seconds=used[case], untried_layouts=missed,
                      cpu_cap_seconds=total_cpu if total_cpu != float("inf") else None)
        stamp(f"SEAL_{phase}_{case}", **record)
        result[case] = record
    return result


def check_grade(base, truth, cert):
    readers = cert["readers"]
    assert replay(base | {"sites": readers}, cert, "W4") == 9
    slots = seen_entries(truth, truth["readers"])
    visible = sum(cert["T"][x][site] == truth["T"][x][site] for x, site in slots)
    correct_reset = sum(x == y for x, y in zip(truth["q"], cert["q"], strict=True))
    hidden = [(x, y)
              for a, b, given in zip(cert["plaintext"], truth["plaintext"], base["crib"], strict=True)
              for x, y, know in zip(a, b, given, strict=True) if know is None]
    match = cert["layout"] == truth["layout"] and readers == truth["readers"]
    return dict(layout=cert["layout"], true_layout=match, replayed=9, visible_matches=visible,
                visible_total=len(slots), reset_matches=correct_reset, full_key=(
                    match and cert["q"] == truth["q"] and cert["T"] == truth["T"]),
                full_text=cert["plaintext"] == truth["plaintext"],
                hidden_correct=sum(x == y for x, y in hidden), hidden_total=len(hidden),
                passes=match and correct_reset == 29 and visible == len(slots))


def grade(case, results, refutations, truth_case=None):
    base = packet(case)
    truth = read(WORK / "answers" / f"{truth_case or case}.json")
    certs = []
    for run in results["runs"]:
        if "certificate" in run:
            certificate = read(ROOT / verify(run["certificate"])["path"])
            certs.append(check_grade(base, truth, certificate) | {
                "timing_seconds": run["solver"].get("first_model_seconds"),
                "peak_rss_bytes": run["timing"]["peak_rss_bytes"],
                "run_status": run["status"],
            })
    assert truth["layout"] in refutations["survivors"], (case, "refuter dropped its own legal layout")
    return dict(layout=truth["layout"], true_retained=True,
                retained=refutations["survivors"], certs=certs,
                exact_layouts=[c["layout"] for c in certs], passes=any(c["passes"] for c in certs),
                ambiguous=len(certs) >= 2,
                cpu_seconds=results["cpu_seconds"], untried_layouts=results["untried_layouts"],
                run_statuses={run["layout"]: run["status"] for run in results["runs"]})


def pilot():
    already = OUT / "PILOT.json"
    if already.exists():
        return read(already)
    layout = read(WORK / "inputs/pilot_layout.json")["layout"]
    [result] = launch([job("pilot", "solve", "en0", packet("en0"), LAYOUTS[layout], PILOT_CAP)])
    passed = result["status"] == "SAT" and result.get("replayed_messages") == 9
    stamp("PILOT", status="CERTIFIED" if passed else "FAILED", run=result)
    return read(already)


def refutations_for(cases):
    if all((OUT / f"REFUTE_{case}.json").exists() for case in cases):
        return {case: read(OUT / f"REFUTE_{case}.json") for case in cases}
    return refute_group(cases)


def panel(pilot_pass):
    begin("STAGE3", pilot_pass=pilot_pass, per_layout_cap=PER_LAYOUT_CAP, plant_cpu=PER_PLANT_CPU)
    all_refs, graded, drops = {}, {}, {}
    for group in (CASES[:2], CASES[2:]):
        refs = refutations_for(group)
        all_refs.update(refs)
        if not pilot_pass:
            for case in group:
                truth = read(WORK / "answers" / f"{case}.json")
                assert truth["layout"] in refs[case]["survivors"], case
                graded[case] = dict(layout=truth["layout"], true_retained=True, retained=refs[case]["survivors"],
                                    certs=[], passes=False, ambiguous=False, run_statuses={},
                                    untried_layouts=refs[case]["survivors"], reason="pilot failed")
            continue

        skip = group == CASES[2:] and remaining() < PER_PLANT_CPU+600+CLOSEOUT
        if skip:
            drops["second_pair"] = "Remaining awake time could not reserve the second pair and 600 seconds for the control."
            continue
        deadline = awake() + max(0, remaining()-CLOSEOUT-600)
        results = solve_group(group, {case: refs[case]["survivors"] for case in group},
                              "full", PER_PLANT_CPU, PER_LAYOUT_CAP, deadline)
        for case in group:
            graded[case] = grade(case, results[case], refs[case])
        stamp(f"PANEL_{group[0]}", cases={case: graded[case] for case in group})

    null = dict(status="SKIPPED_PILOT_FAILED")
    if pilot_pass:
        time_for_control = remaining()-CLOSEOUT
        if time_for_control < 600:
            null = dict(status="SKIPPED_DEADLINE")
        else:
            cap = 900 if time_for_control >= 901 else 600
            begin("CONTROL", cap=cap)
            started = awake()
            deadline = started + cap
            refs = refute_group(("null",), deadline)["null"]
            results = solve_group(("null",), {"null": refs["survivors"]}, "control",
                                  float("inf"), cap, deadline)["null"]
            certificates = [run["certificate"] for run in results["runs"] if "certificate" in run]
            incomplete = bool(refs["unscanned"] or results["untried_layouts"]
                              or any(run["status"] in {"ERROR", "TIME_CAP", "MEMORY_CAP"}
                                     for run in results["runs"]))
            null = dict(status="CERTIFIED" if certificates else
                        "NO_CERTIFICATE_INCOMPLETE" if incomplete else "ALL_LAYOUTS_REFUTED",
                        budget=cap, awake_seconds=awake()-started, survivors=refs["survivors"],
                        certificates=certificates, runs=results["runs"])
            stamp("CONTROL", **null)

    count = sum(row["passes"] for row in graded.values())
    wrong = [(case, cert["layout"]) for case, row in graded.items()
             for cert in row["certs"] if not cert["true_layout"]]
    if not pilot_pass:
        verdict = "W4F-SLOW"
    elif any(row["ambiguous"] for row in graded.values()):
        verdict = "W4F-AMBIG"
    elif count >= 3 and not wrong:
        verdict = "W4F-READS"
    elif count:
        verdict = "W4F-PARTIAL"
    else:
        verdict = "W4F-WALL"
    stamp("STAGE3", verdict=verdict, passes=count, wrong_layout_certificates=wrong,
          cases=graded, survivor_counts={case: len(ref["survivors"]) for case, ref in all_refs.items()},
          unscanned={case: ref["unscanned"] for case, ref in all_refs.items()}, control=null, drops=drops)
    return read(OUT / "STAGE3.json")


def hidden(stage3):
    selected = next((case for case in ("en0", "en1")
                     if stage3["cases"].get(case, {}).get("certs")), None)
    if not selected:
        stamp("STAGE4", status="NO_ELIGIBLE_ENGLISH_CERTIFICATE")
        return
    if remaining() < HIDDEN_CAP+CLOSEOUT+2:
        stamp("STAGE4", status="DROPPED_DEADLINE", parent=selected)
        return
    begin("STAGE4", parent=selected, cap=HIDDEN_CAP, known=sum(PARTIAL_CUTS),
          split=relpin(WORK / "inputs/split.json"))
    crib = packet(selected)["crib"]
    partial = packet(selected) | {"crib": [line[:end] + [None]*(len(line)-end)
                                          for line, end in zip(crib, PARTIAL_CUTS, strict=True)]}
    label = f"{selected}-hidden"
    path = WORK / "inputs" / f"{label}.json"
    write(path, partial)
    refs = read(OUT / f"REFUTE_{selected}.json")
    result = solve_group((label,), {label: refs["survivors"]}, "hidden", float("inf"),
                         HIDDEN_CAP, awake()+HIDDEN_CAP, gib=5)[label]
    grades = grade(label, result, refs, truth_case=selected)
    stamp("STAGE4", status="CERTIFIED" if grades["certs"] else "NO_CERTIFICATE",
          known=sum(PARTIAL_CUTS), hidden_total=1027-sum(PARTIAL_CUTS),
          packet=relpin(path), parent=selected, **grades)


def main():
    setup()
    if sys.argv[1:] == ["freeze"]:
        freeze()
        return
    assert not sys.argv[1:]
    frozen = read(OUT / "STAGE1.json")
    assert frozen["status"] == "FROZEN"
    for item in frozen["files"]:
        verify(item)
    verify(frozen["native"])
    if not (OUT / "PLANTS.json").exists():
        begin("STAGE2", pilot_cap=PILOT_CAP)
        stamp("PLANTS", status="PASS", **generate())
    pilot_result = pilot()
    stamp("STAGE2", status=pilot_result["status"])
    panel_result = read(OUT / "STAGE3.json") if (OUT / "STAGE3.json").exists() else panel(
        pilot_result["status"] == "CERTIFIED")
    if not (OUT / "STAGE4.json").exists():
        hidden(panel_result)


if __name__ == "__main__":
    main()
