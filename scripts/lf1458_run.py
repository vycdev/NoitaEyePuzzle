"""Run the frozen structured-reader pilot, panel, and known-prefix curve."""
from collections import deque
import os
import signal
import subprocess
import sys
import time

from lb1394_common import READERS, parse_packet
from lf1458_build import REFILL
from lf1458_common import (ASSETS, CASES, IN, LIMIT, NULL, OFF, OPENED, OUT,
                           PACKETS, PYTHON, ROOT, WORK, awake, checkpoint, guard,
                           load, pin, setup, succeeded, verify_pin, write)
from lf1458_refute import FRACTIONS, format_rows, graph, scan
from sc1409_replay_io import parse


def frozen():
    from hashlib import sha256

    protocol = OUT / "PROTOCOL.json"
    files = load(protocol)["files"]
    for spec in files:
        verify_pin(spec)
    for row in load(OUT/"STAGE0.json")["adapters"]["builds"]:
        for name in ("binary", "source"):
            verify_pin(row[name])
    for asset in load(OUT/"STAGE0_PINS.json")["assets"]:
        verify_pin(asset)
    for group in (load(OUT/"STAGE0_PINS.json")["inputs"], load(OUT/"STAGE0.json")["out_of_family"],
                  {k: v["files"] for k, v in load(OUT/"STAGE1.json")["replants"].items()}):
        for paths in group.values():
            for spec in paths.values() if isinstance(paths, dict) else paths:
                verify_pin(spec)
    remote = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"],
                                     cwd=ROOT, timeout=30).decode().split()[0]
    relative = protocol.relative_to(ROOT)
    commit = subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "--", str(relative)], cwd=ROOT,
        timeout=15).decode().strip()
    # Recent concurrent pushes may advance origin after this clone's last read.
    # The published remote tip or the fetched origin tip must contain the freeze.
    for ref in (remote, "origin/main"):
        if subprocess.run(["git", "merge-base", "--is-ancestor", commit, ref],
                          cwd=ROOT, capture_output=True, timeout=15).returncode == 0:
            published = subprocess.check_output(["git", "show", f"{commit}:{relative}"],
                                                cwd=ROOT, timeout=15)
            assert sha256(published).hexdigest() == pin(protocol)["sha256"]
            return commit
    raise RuntimeError("The frozen protocol has not reached origin/main")


def pilot(layouts, commit):
    checkpoint("STAGE2_START", published_freeze=commit)
    results = []
    for label in ("en0", "family_en0"):
        result = scan(label, FRACTIONS[0], WORK/"pilot"/label, layouts)
        assert result["true_rank"] is not None and result["known"] == 449
        results.append(result)
        write(OUT / f"PILOT_{label}.json", result)
    small = all(len(row["survivors"]) <= 12 or len(row["survivors"]) <= .10*len(layouts)
                for row in results)
    checkpoint("STAGE2", status="GO" if small else "STOP",
               cases=[{k:v for k,v in r.items() if k != "rows"} for r in results])
    return small


def runtime(label, readers, budget, directory):
    directory.mkdir(parents=True, exist_ok=True)
    filename = PACKETS / f"{label}.txt"
    case = parse(filename)
    states, edges, obs = graph(case, readers)
    n, a = case.n, case.a
    native = directory / "input.txt"
    original = filename.read_text().splitlines()
    header = original[0].split()
    header[3:5] = str(budget), "0"
    records = [" ".join(header), *original[1:2+a]]
    records += format_rows([(states, len(edges), len(obs)), *edges, *obs]).splitlines()
    tail = 3+a+len(edges)+len(obs)
    assert original[tail].strip() == "0"
    records += original[tail:]
    language = parse_packet(filename)["language"]
    records[-6] = str((ASSETS/f"lm_{language}.bin").relative_to(ROOT))
    records[-3] = str((ASSETS/f"S_{language}.bin").relative_to(ROOT))
    native.write_text("\n".join(records)+"\n")
    if tuple(readers) == READERS:
        from fg1412_common import runtime_packet
        reference = directory / "reference.txt"
        runtime_packet(filename, reference, budget, language, ASSETS)
        assert reference.read_bytes() == native.read_bytes()
    layouts = directory / "readers.txt"
    layouts.write_text(format_rows([readers]))
    return native, layouts


def run_solvers(todo, record_path):
    """Advance each case in layout-rank order with two concurrent solver slots."""
    active, done = {}, {case: [] for case in todo}
    pending = deque(case for case in todo if todo[case])
    try:
        while pending or active:
            while len(active) < 2 and pending:
                case = pending.popleft()
                job = todo[case].popleft()
                where, output = job.pop("directory"), ROOT / job["output"]
                infile, readers = runtime(case, job["readers"], job["budget"], where)
                child = guard.start_child([REFILL, infile, output, "--reader-layout", readers],
                                          where, job["budget"]+8)
                active[case] = child, job
            for case, (item, job) in list(active.items()):
                child, where, started, launch = item
                rss = guard.rss(child.pid) if child.poll() is None else None
                job["sampled_peak_running"] = max(job.get("sampled_peak_running", 0), rss or 0)
                if child.poll() is None and (rss or 0) < 4*guard.GIB and awake()-started < launch["cap_seconds"]:
                    continue
                # The common guard logs the watchdog and reaps this child.
                outcome = guard.wait_children([item])[where]
                outcome["sampled_peak_rss"] = max(outcome["sampled_peak_rss"],
                                                  job.pop("sampled_peak_running"))
                write(where/"child.json", outcome)
                if outcome["returncode"] and outcome["watchdog"] != "AWAKE_TIMEOUT":
                    raise RuntimeError(f"Refill failed for {case}/{job['id']}: {outcome}")
                output = ROOT / job["output"]
                report = load(output) if output.exists() else {}
                fields = ("status", "elapsed_seconds", "expanded", "distinct_texts",
                          "first_certificate_seconds", "peak_rss_bytes")
                done[case].append(dict(job, child=outcome, native={k: report[k] for k in fields if k in report}))
                del active[case]
                if todo[case]:
                    pending.appendleft(case)
                write(record_path, done)
            if active:
                time.sleep(.25)
    finally:
        for item, _ in active.values():
            child = item[0]
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            child.wait()
    return done


def panel_refutations(layouts):
    results = {}
    for label in CASES:
        reuse = OUT / f"PILOT_{label}.json"
        if reuse.is_file():
            result = load(reuse)
        else:
            result = scan(label, FRACTIONS[0], WORK/"refute"/label, layouts)
        results[label] = result
        # Keep each receipt independently of the rest of the panel.
        write(OUT / f"REFUTE_{label}.json", result)
    return results


def panel(layouts):
    checkpoint("STAGE3_START")
    by_id = {layout["id"]: layout for layout in layouts}
    refutations = panel_refutations(layouts)
    plans = {}
    for label, result in refutations.items():
        eligible = result["survivors"][:10]
        plans[label] = 1200 // len(eligible) if eligible else 0
    pending = list(CASES)
    dropped = []
    for label in (OFF[1], OPENED[3]):
        # At most two case streams are active. This bound covers every
        # survivor hitting its full child cap, with time left for the curve.
        available = LIMIT-guard.elapsed()-420
        worst = 1240 * ((sum(bool(plans[k]) for k in pending)+1)//2)
        if worst <= available:
            break
        pending.remove(label)
        dropped.append(label)
    jobs = {}
    for label in pending:
        jobs[label] = deque()
        for layout in refutations[label]["survivors"][:10]:
            where = WORK / "panel" / label / layout
            jobs[label].append(dict(id=layout, readers=by_id[layout]["readers"], budget=plans[label],
                                    directory=where, output=str((where/"native.json").relative_to(ROOT))))
    completed = run_solvers(jobs, WORK/"PANEL_PROGRESS.json")
    graded = {}
    for label, records in completed.items():
        directory = WORK/"panel"/label
        directory.mkdir(parents=True, exist_ok=True)
        manifest, outcome = directory/"jobs.json", directory/"grade.json"
        write(manifest, records)
        clock = succeeded([PYTHON, "-B", ROOT/"scripts/lf1458_grade.py", label, manifest, outcome],
                          directory/"grader", 90)
        result = load(outcome)
        account = refutations[label]
        graded[label] = dict(**result, search=records, grader=clock, true_layout=account["true_layout"],
                             true_rank=account["true_rank"], survivors=account["survivors"],
                             refute_seconds=account["seconds"],
                             search_seconds=sum(r["child"]["awake_seconds"] for r in records))
        write(OUT/f"PANEL_{label}.json", graded[label])
    opened = sum(graded.get(label, {}).get("passes", False) for label in OPENED)
    replants = sum(graded.get(label, {}).get("passes", False) for label in IN)
    off_clean = all(label in graded and (graded[label]["C1"] == "abstain" or graded[label]["passes"])
                    for label in OFF)
    null_clean = graded[NULL]["C1"] == "abstain" and graded[NULL]["readable"] == 0
    checkpoint("STAGE3", status="PASS" if opened >= 3 and replants >= 1 and off_clean and null_clean else "FAIL",
               opened_pass=opened, family_pass=replants, off_family_clean=off_clean,
               null_clean=null_clean, dropped=dropped, cases=list(graded))


def curve(layouts):
    checkpoint("STAGE4_START")
    counts = {}
    for label in ("en0", "family_en0"):
        counts[label] = {}
        for fraction in FRACTIONS:
            directory = WORK/"curve"/label/fraction.replace("/", "_")
            path = OUT/f"CURVE_{label}_{fraction.replace('/', '_')}.json"
            result = load(OUT/f"PILOT_{label}.json") if fraction == FRACTIONS[0] else scan(label, fraction, directory, layouts)
            write(path, result)
            counts[label][fraction] = {k: result[k] for k in
                                      ("survivors", "seconds", "true_rank", "known", "input_positions")}
    checkpoint("STAGE4", status="COMPLETE", cases=counts)


def main():
    setup()
    command, = sys.argv[1:]
    commit = frozen()
    layouts = load(OUT/"FAMILY.json")["29"]
    if command == "pilot":
        pilot(layouts, commit)
    elif command == "panel":
        assert load(OUT/"STAGE2.json")["status"] == "GO"
        panel(layouts)
    elif command == "curve":
        assert load(OUT/"STAGE2.json")["status"] in ("GO", "STOP")
        curve(layouts)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main()
