"""Check the archived synthetic W4 decks and run the gated release experiment."""

from pathlib import Path
from random import Random
from shutil import copy2
import os
import signal
import sys
from time import sleep

from ft1578_runtime import (ROOT, Child, awake, environment, free_disk, interruptible,
                            pin, read, utc, verify, write)

WORK = ROOT / "generated/release720_1819"
OUT = ROOT / "results/release720_1819_20261126"
PRIOR = ROOT / "results/lazysuffix_1812_20261126"
FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
MISSES = ("en600-floor", "en720-floor", "en720-nonadj")
REGRESSIONS = ("fi600-floor", "fi720-nonadj")
SHUFFLES = {"shuffle600-floor": MISSES[0], "shuffle720-nonadj": MISSES[2]}
ARCHIVES = {
    "en600-floor": ("w4low_1796_20261125/OPENED_PACKETS", "answers", "opened-en0"),
    "en720-floor": ("sealw4na2_1791_20261125/FLOOR_SEALED", "answer_commitments", "floor-en0"),
    "en720-nonadj": ("sealw4na720_1801_20261126/PILOT_PACKETS", "answer_commitments", "pilot-en"),
    "fi600-floor": ("w4low_1796_20261125/OPENED_PACKETS", "answers", "opened-fi0"),
    "fi720-nonadj": ("sealw4na720_1801_20261126/PILOT_PACKETS", "answer_commitments", "pilot-fi"),
}
ENTRY = "rl1819_reader.py"
BUDGET = 1500
CPU_RESERVE = 4
STAGE_SECONDS = (1200, 3600, 5400, 3600)


def checked(spec):
    return ROOT / verify(spec)["path"]


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def start_stage(stage):
    name = f"STAGE{stage}_START"
    previous = read(OUT / f"{name}.json")
    if previous:
        assert previous["deadline_awake"] > awake()
        free_disk()
        return previous["deadline_awake"]
    start = read(OUT / "START.json")
    now = awake()
    begin = start["start_awake"] if stage == 0 else now
    end = min(begin + STAGE_SECONDS[stage], start["start_awake"] + start["hard_awake_seconds"])
    assert end > now
    checkpoint(name, status="RUNNING", deadline_awake=end, free_disk_bytes=free_disk())
    return end


def answer(tag):
    archive, col, name = ARCHIVES[tag]
    spec = read(ROOT / f"results/{archive}.json")[col][name]
    return spec, read(checked(spec))


def proposal_path(tag):
    return WORK / "inputs" / f"{tag}.guess.json"


def layout(tag):
    return "floor" if tag.endswith("-floor") else "Eye-like non-adjacent"


def run_panel(jobs, end):
    pending = iter(jobs)
    active = {}
    finished = {}
    try:
        while len(finished) < len(jobs):
            if awake() < end - 2:
                while len(active) < 2 and (tag := next(pending, None)) is not None:
                    config, budget = jobs[tag]
                    request = WORK / "solve" / f"{tag}.scope.json"
                    output = WORK / "solve" / f"{tag}.json"
                    assert not output.exists()
                    write(request, config | {"assets": str(WORK / "assets")})
                    log = WORK / "logs" / f"{tag}.log"
                    child = Child(ENTRY, ("launch", request, output, end - 1, os.getpid(), budget - CPU_RESERVE),
                                  log, end - awake())
                    active[tag] = (child, output, budget)
            if not active:
                break
            for tag, (child, output, budget) in list(active.items()):
                # The pre-exec profile limit is the primary CPU guard.
                stop = "stage_time" if awake() >= end else None
                timing = child.poll(stop)
                if timing is None:
                    continue
                del active[tag]
                raw = read(output) or {}
                rc = timing["returncode"]
                watchdog = timing["watchdog"]
                if watchdog == "memory":
                    status = "MEMORY_CAP"
                elif watchdog in {"stage_time", "time"}:
                    status = "AWAKE_CAP"
                elif rc in {-signal.SIGPROF, -signal.SIGXCPU}:
                    status = "CPU_CAP"
                elif rc == -signal.SIGKILL:
                    status = "KILLED_CAUSE_UNCONFIRMED"
                elif rc != 0:
                    status = "ERROR"
                elif raw.get("status") == "TIME_CAP":
                    status = "AWAKE_CAP"
                else:
                    status = raw["status"]
                assert timing["peak_sampled_threads"] <= 1, timing
                row = dict(status=status, budget_cpu_seconds=budget,
                           launcher_cpu_seconds=budget - CPU_RESERVE, timing=timing,
                           log=pin(child.log), candidate=pin(output) if raw.get("key") else None,
                           reader={k: v for k, v in raw.items() if k != "key"})
                finished[tag] = row
                checkpoint(f"CASE_{tag}", **row)
            if active:
                sleep(.25)
    finally:
        for child, _, _ in active.values():
            child.poll("interrupted")
    for tag in jobs.keys() - finished.keys():
        finished[tag] = dict(status="AWAKE_CAP_BEFORE_LAUNCH", timing=None, candidate=None)
    return finished


def config(case, proposal, active):
    return dict(packet=str(ROOT / case["packet"]["path"]), root=str(ROOT / case["root"]["path"]),
                proposal=str(proposal), active=sorted(active))


def grade(tag, row, case):
    from wr1784_checks import grade as physical_grade

    if not row["candidate"]:
        return dict(status=row["status"], read=False)
    raw = read(checked(row["candidate"]))
    certificate = physical_grade(read(checked(case["packet"])), raw["key"], answer(tag)[1])
    return dict(status="PASS" if certificate["qualifies"] else "LEGAL_KEY_BELOW_THRESHOLD",
                read=certificate["qualifies"], certificate=certificate)


def stage0():
    from collections import Counter

    from lw1780_layout import check_packet, physical
    from ls1812_windows import rare_rows
    from wt1694_solver import stock
    from lw1780_layout import install

    end = start_stage(0)
    frozen = read(FREEZE)
    code = {x["path"]: x for x in frozen["code"] + frozen["inherited_code"]}
    for spec in code.values():
        checked(spec)
    assets = []
    for spec in read(PRIOR / "BUILD.json")["assets"]:
        source = checked(spec)
        destination = WORK / "assets" / source.name
        copy2(source, destination)
        assets.append(verify(spec, destination))

    install()
    archive = read(PRIOR / "DEV_PROTOCOL.json")["inputs"]
    inputs = {}
    for tag in (*MISSES, *REGRESSIONS, *SHUFFLES):
        item = archive[tag]
        packet_path = checked(item["packet"])
        packet = read(packet_path)
        check_packet(packet)
        checked(item["root"])
        original = read(checked(item["proposal"]))
        if tag in MISSES:
            receipt = PRIOR / f"DEV_{tag}.json"
            selected_spec = read(receipt)["last_candidate"]
            selected = read(checked(selected_spec))
            assert selected["T"] == original["T"] and selected["q"] == original["q"]
        else:
            selected_spec, selected = item["proposal"], original
        guess = {key: selected[key] for key in ("T", "q")}
        path = proposal_path(tag)
        write(path, guess)
        case = stock.load_case(packet_path)
        rare = rare_rows(case)
        common = set(range(case.a)) - rare - case.moves.keys()
        summary = inputs[tag] = dict(packet=item["packet"], root=item["root"], guess=pin(path),
                                     archived_guess=selected_spec, rare=sorted(rare),
                                     common=sorted(common), layout=layout(tag),
                                     supplied=sum(x is not None for line in case.crib for x in line))
        if tag in ARCHIVES:
            spec, truth = answer(tag)
            summary.update(answer=spec, planted_replay=physical(packet, truth, frozen_law=False))
        else:
            original_packet = read(checked(inputs[SHUFFLES[tag]]["packet"]))
            assert packet["crib"] == original_packet["crib"] and packet["sites"] == original_packet["sites"]
            cuts = [sum(x is not None for x in line) for line in case.crib]
            assert all(a[:cut] == b[:cut] and Counter(a[cut:]) == Counter(b[cut:])
                       for a, b, cut in zip(packet["ciphertext"], original_packet["ciphertext"],
                                            cuts, strict=True))
            assert packet["ciphertext"] != original_packet["ciphertext"]
            summary["control"] = "Same supplied prefix, same per-message suffix glyph counts, changed order."

    checkpoint("INPUTS", status="PINNED", cases=inputs, reader_freeze=pin(FREEZE),
               frozen_code_files=len(code), reader_assets=assets)
    known = {}
    for tag in (*MISSES, *REGRESSIONS):
        _, truth = answer(tag)
        item = inputs[tag]
        guess = read(checked(item["guess"]))
        path = WORK / "inputs" / f"{tag}.all-pinned.json"
        # Supply only the rows. The reset phase starts from the archived guess.
        write(path, dict(T=truth["T"], q=guess["q"]))
        packet = read(checked(item["packet"]))
        active = set(range(packet["a"])) - dict(packet["moves"]).keys()
        known[f"known-{tag}"] = (config(item, path, active), 90)

    results = run_panel(known, end)
    checks = {}
    for label, row in results.items():
        tag = label.removeprefix("known-")
        checks[tag] = grade(tag, row, inputs[tag])
        assert checks[tag]["read"], (tag, row, checks[tag])
    checkpoint("STAGE0", status="PASS", inputs=pin(OUT / "INPUTS.json"), controls=checks,
               free_disk_bytes=free_disk(),
               overlap=dict(exact_repeat=False, prior_1798="Relisted released rows into finite menus.",
                            prior_1812="Sparse suffix search released rows while learning its own clauses.",
                            prior_1815="Ranked release on a different law with sites withheld at 840."))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = start_stage(1)
    cases = read(OUT / "INPUTS.json")["cases"]
    jobs, releases = {}, {}
    for tag in MISSES:
        case = cases[tag]
        guess = read(checked(case["guess"]))
        _, truth = answer(tag)
        common = set(case["common"])
        wrong = {row for row in common if guess["T"][row] != truth["T"][row]}
        archived = read(PRIOR / f"SPLIT_{tag}.json")
        assert sorted(wrong) == archived["found_common_wrong"]
        assert case["rare"] == archived["rare_rows"]
        releases[tag] = sorted(wrong)
        jobs[tag] = (config(case, checked(case["guess"]), common - wrong), BUDGET)
    tag = MISSES[0]
    variant = f"{tag}-plus3"
    correct_held = jobs[tag][0]["active"]
    extra = Random(181906003).sample(correct_held, 3)
    releases[variant] = sorted(set(releases[tag]) | set(extra))
    jobs[variant] = (jobs[tag][0] | {"active": sorted(set(correct_held) - set(extra))}, BUDGET)
    checkpoint("ORACLE_SCOPES", status="FROZEN_BEFORE_RUN", released=releases,
               extra_rows=sorted(extra), extra_seed=181906003,
               oracle_knowledge="Exactly which archived common rows differ from the planted rows.",
               solver="5abe84da8 RepairPuzzle.query_rows, implicit full W4 domains for every free row.",
               jobs={tag: value[0] for tag, value in jobs.items()})
    trials = run_panel(jobs, end)
    grades = {tag: grade(tag.removesuffix("-plus3"), row, cases[tag.removesuffix("-plus3")])
              for tag, row in trials.items()}
    reads = sum(grades[tag]["read"] for tag in MISSES)
    checkpoint("STAGE1", status="PASS" if reads >= 2 else "FAIL", reads=reads, required=2,
               total=3, grades=grades,
               results={tag: dict(status=row["status"],
                                  cpu_seconds=(row["timing"] or {}).get("cpu_seconds"),
                                  released=releases[tag]) for tag, row in trials.items()})
    if reads < 2:
        for stage in (2, 3):
            checkpoint(f"STAGE{stage}", status="GATED", searches=0,
                       blocker=f"Stage 1 required two reads from the three oracle-release misses. It got {reads}.")


def main():
    environment(WORK / "tmp")
    interruptible()
    for name in ("assets", "inputs", "logs", "solve"):
        (WORK / name).mkdir(exist_ok=True)
    for action in sys.argv[1:]:
        {"stage0": stage0, "stage1": stage1}[action]()


if __name__ == "__main__":
    main()
