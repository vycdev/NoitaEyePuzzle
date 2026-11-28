"""Freeze and run the synthetic Separator16 comparison under awake and CPU limits."""
from argparse import ArgumentParser
from itertools import chain
import shutil
from statistics import median
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jl1966_cases import at_zero, pattern, score
from jl1966_run import receipt
import mf1956_run as supervisor
from sj1999_run import copied_packet

OUT = ROOT / "results/symbreak_2005_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/seedjoin_1999_20261128"
ANSWERS = ARCHIVE / "generated/fresh/evaluator"
DEV = ("EN1", "FI1", "EN2", "FI2")
CONTROLS = ("EN1-W4", "EN1-shuffle", "FI1-W4", "FI1-shuffle")
NEW = "js2005-v1"
OLD = "jc1966-v2"
AWAKE_RESERVE = 180
TERMINAL = {"KEY", "KEYLESS", "CAPPED"}


def checkpoint(name, status, **details):
    start = read(OUT / "START.json")
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **details)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def stage(name):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - AWAKE_RESERVE
    free_disk()
    if awake() >= deadline:
        raise TimeoutError(f"Awake deadline reached before {name}")
    checkpoint(f"{name}_START", "RUNNING", deadline_awake=deadline)
    return deadline


def crop(packet, k):
    if any(len(row) < k for row in packet["pattern"]):
        raise ValueError("The packet does not contain the requested pattern")
    cropped = pattern([row[:k] for row in packet["pattern"]], packet["reader_count"] - 1)[0]
    result = dict(packet, pattern=cropped)
    at_zero(result)
    return result


def order_size(packet):
    """Count the exact clause substitution from crib reader domains alone."""
    from cm1959_model import trie_crib
    from jc1962_model import crib_geometry, crib_sites
    from mf1956_model import opening_tree

    case = at_zero(packet)
    n, count = case["n"], case["reader_count"]
    cells, paths, _ = opening_tree(case["ciphertext"])
    labels = trie_crib(dict(case, sites=range(count)), paths)
    boards, _ = crib_geometry(cells, labels, count - 1)
    domains, _, _, _ = crib_sites(case, boards)
    absent_rows = [domains[a] for a in sorted(set(range(count - 1)) - set(labels.values()))]
    if len(absent_rows) < 2:
        return dict(anonymous_readers=len(absent_rows), old_clauses=0, new_clauses=0, new_variables=0)
    old = sum(sum(p >= q for p in left for q in right)
              for left, right in zip(absent_rows, absent_rows[1:]))
    extra_variables = sum(len(domain) - 1 for domain in absent_rows)
    new = 3 * extra_variables + sum(n - min(domain) for domain in absent_rows[1:])
    return dict(anonymous_readers=len(absent_rows), old_clauses=old,
                new_clauses=new, new_variables=extra_variables)


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    oracle = read(OUT / "ORACLE.json")
    assert oracle["status"] == "PASS" and oracle["mutations_rejected"] >= 15
    old = read(ARCHIVE / "FREEZE.json")
    archive_pins = {k: verify(old["build"][k]) for k in ("launcher", "guard")}
    BUILD.mkdir(exist_ok=True)
    build = {}
    for k, name in (("launcher", NEW), ("guard", "mf1956_vm.dylib")):
        copy = BUILD / name
        shutil.copy2(ROOT / archive_pins[k]["path"], copy)
        build[k] = verify(archive_pins[k], copy)
    packet_path = ARCHIVE / "FRESH_PACKETS.json"
    packets = read(packet_path)
    baseline_path = ARCHIVE / "STAGE2.json"
    archived = read(baseline_path)["cases"]
    draws_path = ARCHIVE / "FRESH_DRAWS.json"
    draw_rows = read(draws_path)["draws"]
    answers = {tag: verify(draw_rows[tag]["answer"], ANSWERS / f"{tag}-answer.json") for tag in DEV}
    projected = {str(k): {tag: order_size(crop(packets[tag], k)) for tag in DEV} for k in (36, 24, 30)}
    new_files = [ROOT / "scripts" / f"sb2005_{name}.py" for name in ("model", "oracle", "run", "worker")]
    freeze_path = OUT / "FREEZE.json"
    assert not freeze_path.exists()
    write(freeze_path, dict(
        solver=NEW, baseline=OLD, family="Separator16 m=16", supplied_key_components=0,
        supplied_letter_identities=0, panel=list(DEV), controls=list(CONTROLS),
        prior_freeze=verify(read(OUT / "STAGE0.json")["archive_freeze"]),
        source=[*old["source"], *(pin(path) for path in new_files)],
        backend_binary=verify(old["backend_binary"]), oracle=pin(OUT / "ORACLE.json"),
        build=build, original_build=archive_pins, packets=pin(packet_path), answers=answers,
        archived_times=pin(baseline_path), archived_draws=pin(draws_path),
        archived_cpu_seconds={tag: archived[tag]["process"]["process_cpu_seconds"] for tag in DEV},
        projected_order_formula=projected,
        change="Replace pairwise ordering clauses for anonymous readers with cumulative threshold "
               "clauses; retain space at zero and the first-occurrence equality-token normalization.",
        read_rule="First key within the per-case CPU budget, 1027/1027 after one shared renaming, "
                  "and independent all-nine replay before and after renaming.",
        pilot_rule="At least 3/4 exact reads and median reaped CPU over all four assignments no worse "
                   "than the archived median. Count caps at their nominal budget for this median.",
        development_rule="At least 3/4 exact js2005-v1 reads and all four controls proved keyless. "
                         "If fewer than 3/4 exact reads, run both readers at 30 cells and stop.",
        fresh_rule="Fresh books disjoint from earlier panels. Seal all outputs before answer "
                   "grading; at least 3/4 exact reads per language, all controls proved keyless. "
                   "Only a pass permits the informational 18-cell rung.",
        scope="Synthetic only.", budget=dict(pilot_cpu=900, development_cpu=1800,
                                          fresh_cpu=1800, diagnostic_30_cpu=1800,
                                          diagnostic_18_cpu=1800, hard_awake_seconds=14400,
                                          workers=2, solver_threads=1, max_private_vm_bytes=5 << 30,
                                          awake_closeout_reserve_seconds=AWAKE_RESERVE)))
    checkpoint("STAGE1", "FROZEN", protocol=pin(freeze_path), oracle=pin(OUT / "ORACLE.json"))


def frozen():
    target = OUT / "FREEZE.json"
    rel = str(target.relative_to(ROOT))
    assert subprocess.check_output(["git", "show", f"HEAD:{rel}"], cwd=ROOT, timeout=30) == target.read_bytes()
    plan = read(target)
    for item in [*plan["source"], plan["oracle"], plan["packets"], plan["archived_times"],
                 plan["backend_binary"], *plan["build"].values(), *plan["original_build"].values()]:
        verify(item)
    return plan


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake deadline reached before launch")
    engine, path = args
    if engine == OLD:
        build = ARCHIVE / "generated/build"
        launcher = build / "jl1966_limit"
        script, tail = "sj1999_worker.py", (path, build, 0)
    else:
        assert engine == NEW
        launcher = BUILD / NEW
        script, tail = "sb2005_worker.py", (path, BUILD, "first")
    command = [str(launcher), str(5 << 30), str(cap), sys.executable, "-B",
               str(ROOT / "scripts" / script), *map(str, tail)]
    with log.open("xb") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_jobs(jobs, deadline, cap):
    supervisor.launch = launch
    specs = [(label, (engine, path), path.with_name("worker.log"), cap)
             for label, (engine, path) in jobs.items()]
    processes = supervisor.run_batch(specs, deadline)
    rows = {}
    for label, (engine, path) in jobs.items():
        row = receipt(path, processes[label], cap)
        first = read(path.with_name("first_key_cpu.json")) if row["witness_count"] else None
        assert not row["witness_count"] or (first is not None and row["reencrypted_messages"] == 9)
        row.update(solver=engine, first_key_cpu_seconds=first)
        rows[label] = row
    return rows


def cpu(rows):
    return round(sum(row["process"].get("process_cpu_seconds", 0) for row in rows), 6)


def graded(row, tag, answers, cap):
    score(row, tag, answers)
    return (row["read"] and row["status"] == "KEY" and row["first_key_cpu_seconds"] <= cap
            and row["correct_characters"] == row["total_characters"] == 1027)


def dev_rung(stage_name, k, plan, deadline, cap, *, paired=False, controls=False):
    bundle = read(ROOT / plan["packets"]["path"])
    jobs = {}
    if controls:
        for tag in plan["controls"]:
            path = copied_packet(WORK / stage_name / NEW / tag, crop(bundle[tag], k))
            jobs[f"{NEW}/{tag}"] = (NEW, path)
    for tag in plan["panel"]:
        packet = crop(bundle[tag], k)
        for engine in ((NEW, OLD) if paired else (NEW,)):
            path = copied_packet(WORK / stage_name / engine / tag, packet)
            jobs[f"{engine}/{tag}"] = (engine, path)
    cases = run_jobs(jobs, deadline, cap)
    checkpoint(f"{stage_name}_SEALED", "SEALED", pattern_cells=k, cases=cases, cpu_seconds=cpu(cases.values()))
    for tag in plan["panel"]:
        verify(plan["answers"][tag])
    reads = {engine: sum(graded(cases[f"{engine}/{tag}"], tag, ANSWERS, cap) for tag in plan["panel"])
             for engine in ((NEW, OLD) if paired else (NEW,))}
    keyless = sum(cases[f"{NEW}/{tag}"]["status"] == "KEYLESS" for tag in plan["controls"]) if controls else None
    return dict(pattern_cells=k, cases=cases, reads=reads, controls_proved_keyless=keyless,
                cpu_seconds=cpu(cases.values()), per_case_cpu_budget=cap,
                complete=all(row["status"] in TERMINAL for row in cases.values()))


def pilot():
    deadline = stage("STAGE2")
    plan = frozen()
    cap = plan["budget"]["pilot_cpu"]
    result = dev_rung("STAGE2", 36, plan, deadline, cap)
    observed = median(min(cap, row["process"].get("process_cpu_seconds", cap))
                      if row["status"] in {"KEY", "CAPPED"} else cap
                      for row in result["cases"].values())
    archived = median(plan["archived_cpu_seconds"].values())
    passed = result["complete"] and result["reads"][NEW] >= 3 and observed <= archived
    checkpoint("STAGE2", ("PASS" if passed else "FAIL") if result["complete"] else "INCOMPLETE",
               **result, pilot_median_cpu_seconds=observed, archived_median_cpu_seconds=archived,
               archived_cpu_seconds=plan["archived_cpu_seconds"])


def development():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    plan = frozen()
    k = 24
    cap = plan["budget"]["development_cpu"]
    result = dev_rung("STAGE3", k, plan, stage("STAGE3"), cap, paired=True, controls=True)
    passed = (result["complete"] and result["reads"][NEW] >= 3
              and result["controls_proved_keyless"] == len(plan["controls"]))
    status = ("PASS" if passed else "FAIL") if result["complete"] else "INCOMPLETE"
    checkpoint("STAGE3", status, **result)
    if status == "FAIL" and result["reads"][NEW] < 3:
        diagnostic = dev_rung("STAGE3_K30", 30, plan, stage("STAGE3_K30"),
                              plan["budget"]["diagnostic_30_cpu"], paired=True)
        checkpoint("STAGE3_K30", "INFORMATION" if diagnostic["complete"] else "INCOMPLETE",
                   **diagnostic)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "pilot", "development"))
    args = parser.parse_args()
    environment(WORK)
    interruptible()
    {"freeze": freeze, "pilot": pilot, "development": development}[args.action]()
