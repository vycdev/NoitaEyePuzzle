"""Use the bridge score to repair a supplied site guess on a synthetic deck."""

from collections import Counter
from resource import RUSAGE_CHILDREN, getrusage
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import Child, ROOT, environment, pin, read, verify, write
from sp1862_scores import BridgeFit, PROBE_EPSILON, candidates, one_site
from sp1862_siteprop import (ARCHIVE, CASES, EXACT_CPU, OUT, WORK, begin, checkpoint, configure,
                            opened, remaining)

READER_CAP = 120
CASE_CAP = 3600
ROOT_ALLOWANCE = 100
PROPOSAL_ALLOWANCE = 180


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def try_exact(runner, runtime, packet, sites, label, balance):
    from lw1780_layout import check_packet
    from s83_1739_work import proposal_inputs

    reader_cap = min(READER_CAP, balance - ROOT_ALLOWANCE - PROPOSAL_ALLOWANCE)
    if reader_cap <= runner.CAP_RESERVE + 5:
        return dict(status="CASE_CPU_RESERVE", exact_attempted=False)
    case = packet | dict(sites=sites, lm="-", source_model="-")
    check_packet(case, 83)
    path = WORK / "inputs" / f"{label}.packet.json"
    write(path, case)
    root, timing = runtime.export_root(label, path)
    record = dict(root_cpu_seconds=timing["cpu_seconds"], proposal_cpu_seconds=0.0)
    native_worker = runner.worker
    reserve = runner.CAP_RESERVE

    def capped_worker(tag, phase, cap, args, *, cpu_ceiling):
        return native_worker(tag, phase, min(cap, reader_cap - reserve), args,
                             cpu_ceiling=min(cpu_ceiling, reader_cap))

    if read(root)["root_consistent"]:
        prefix, _ = proposal_inputs((path, root), WORK / "inputs" / f"{label}.prefix.json")
        output = WORK / "solve" / f"{label}.bridge-start.json"
        job = runtime.worker(label, "proposal", None, (prefix, root, output, 16),
                             cpu_ceiling=PROPOSAL_ALLOWANCE)
        charged = runtime.wait(job)
        record["proposal_cpu_seconds"] = charged["cpu_seconds"]
        if charged["status"] != "FINISHED":
            return record | dict(status=charged["status"], exact_attempted=False)
        selection = runner.proposal_row(prefix, output, 16, charged)
        with patch.object(runner, "worker", capped_worker):
            job, output = runner.reader_job(label, path, root, selection, [output], EXACT_CPU)
        record["proposal_hits"] = selection["hits"]
    else:
        first = WORK / "solve" / f"{label}.first.json"
        sources = WORK / "solve" / f"{label}.reader-input.json"
        write(first, {})
        write(sources, dict(menus=[], reader_cpu=EXACT_CPU, pair_cpu=EXACT_CPU - 350))
        with patch.object(runner, "worker", capped_worker):
            job, output = runner.exact_job(label, "reader", path, root, first, sources, EXACT_CPU)

    result = runner.result(job, output, runtime.wait(job), path)
    if result["witness"]:
        from sw1853_reader import certify

        witness = read(ROOT / result["witness"]["path"])
        record["exact_nine_message_replay"] = certify(packet, witness | dict(sites=sites))
    return record | {k: result[k] for k in ("status", "method", "reader_cpu_seconds", "witness", "solver")} | {
        "exact_attempted": True,
        "reader_cap_cpu_seconds": reader_cap,
    }


def repair_worker(label, manifest, destination):
    from jl1778_signal import Residual

    runner, runtime = configure()
    config = read(manifest)
    verify(config["packet"])
    packet = read(ROOT / config["packet"]["path"])
    anchor = config["anchor"]
    sites = config["sites"]
    letters = sorted(set(x for body in packet["crib"] for x in body if x is not None) - {anchor})
    budget = config["case_cpu_seconds"]
    started = cpu()
    state = dict(status="RUNNING", starting_sites=sites, anchor=anchor, changes=[], sweep=0,
                 final_sites=sites, measured_cpu_seconds=0.0)
    fit = BridgeFit(packet)
    residual = Residual(packet) if config["restricted"] else None
    visited = {tuple(sites)}

    def save(status, **fields):
        state.update(status=status, final_sites=sites, measured_cpu_seconds=cpu() - started, **fields)
        write(destination, state)

    while remaining() > 240 and cpu() - started < budget:
        state["sweep"] += 1
        baseline = fit.scores(sites, letters)
        order = sorted(letters, key=lambda x: (baseline[x]["loss"] is None,
                                               -(baseline[x]["loss"] or 0), x))
        changed = False
        for letter in order:
            if remaining() <= 240 or budget - (cpu() - started) <= ROOT_ALLOWANCE + PROPOSAL_ALLOWANCE + 20:
                break
            current = sites[letter]
            old = baseline[letter]["loss"]
            if old is None:
                continue
            menu = candidates(sites, letter, residual, (current,))
            rows = one_site(fit, sites, letter, menu, {current: {"site": current, **baseline[letter]}})
            best = rows[0]
            if best["loss"] is None or best["loss"] >= old - PROBE_EPSILON:
                continue
            trial = sites.copy()
            trial[letter] = best["site"]
            if tuple(trial) in visited:
                continue
            if budget - (cpu() - started) <= ROOT_ALLOWANCE + PROPOSAL_ALLOWANCE + 20:
                break
            changed = True
            sites = trial
            visited.add(tuple(sites))
            change = dict(letter=letter, old_site=current, new_site=sites[letter], old_loss=old,
                          new_loss=best["loss"], sites=sites, candidates=rows)
            state["changes"].append(change)
            save("RUNNING")
            attempt = f"sp1862_{label}.change{len(state['changes']):02}"
            change["exact"] = try_exact(runner, runtime, packet, sites, attempt, budget - (cpu() - started))
            save("RUNNING")
            if change["exact"].get("exact_nine_message_replay"):
                save("CERTIFIED", exact=change["exact"])
                return
            # A new layout changes every conditional score.
            break
        if not changed:
            reason = ("AWAKE_LIMIT" if remaining() <= 240 else
                      "CPU_RESERVE" if budget - (cpu() - started) <= ROOT_ALLOWANCE + PROPOSAL_ALLOWANCE + 20
                      else "NO_IMPROVING_UNVISITED_SITE")
            save(reason)
            return
    save("AWAKE_LIMIT" if remaining() <= 240 else "CPU_CAP")


def case_manifest(label, packet_pin, sites, anchor, restricted):
    path = WORK / "inputs" / f"sp1862_stage3_{label}.json"
    write(path, dict(packet=packet_pin, sites=sites, anchor=anchor, restricted=restricted,
                     case_cpu_seconds=CASE_CAP))
    return path


def run_case(label, manifest):
    from time import sleep

    dest = WORK / "solve" / f"sp1862_repair_{label}.json"
    log = WORK / "logs" / f"sp1862_repair_{label}.log"
    child = Child("sp1862_repair.py", ("worker", label, manifest, dest), log, remaining() - 225)
    try:
        while (timing := child.poll()) is None:
            sleep(.5)
        assert timing["returncode"] == 0 and timing["reaped"], timing
    finally:
        if child.result is None:
            child.poll(stop="controller_exit")
    return read(dest) | dict(raw=pin(dest), timing=timing)


def grade(case, packet, key):
    n = packet["n"]
    anchor = case["anchor"]
    true = [(s - key["sites"][anchor]) % n for s in key["sites"]]
    used = sorted(set(x for body in packet["crib"] for x in body if x is not None))

    def mismatch(sites):
        all_sites = [x for x, y in enumerate(sites) if y != true[x]]
        return dict(used=sum(x in used for x in all_sites), all=len(all_sites), used_total=len(used))

    change_log = [{k: row[k] for k in ("letter", "old_site", "new_site", "old_loss", "new_loss", "exact")}
                  | dict(distance=mismatch(row["sites"])) for row in case["changes"]]
    return dict(status=case["status"], wall_and_worker_timing=case["timing"],
                measured_cpu_seconds=case["measured_cpu_seconds"], exact=case.get("exact"),
                initial_distance=mismatch(case["starting_sites"]), final_distance=mismatch(case["final_sites"]),
                changes=change_log, raw=case["raw"])


def protocol():
    return dict(initial_layout="1853 rank-one guess and its most-frequent-letter rotation anchor.",
                order="Highest current bridge loss first. Propose the best legal site for that letter. "
                "Accept only a strict bridge score improvement to an unvisited layout. Recompute all "
                "conditional scores after each change. Keep every other site and the anchor fixed.",
                proposals="One complete 1791 start 16 to seed exact repair when the sound root is "
                "consistent. The exact reader uses the 840-letter schedule and a 120 CPU-second outer cap.",
                case_cpu_seconds=CASE_CAP, exact_cpu_seconds=READER_CAP,
                root_reservation=ROOT_ALLOWANCE, proposal_reservation=PROPOSAL_ALLOWANCE,
                truth="Only the separate grader sees the planted layouts. All distance grades follow search.",
                code=[pin(ROOT / "scripts" / f) for f in
                      ("sp1862_siteprop.py", "sp1862_scores.py", "sp1862_repair.py")],
                stage2=pin(OUT / "STAGE2.json"))


def stage3():
    second = read(OUT / "STAGE2.json")
    assert second["status"] == "PASS"
    freeze = OUT / "STAGE3_PROTOCOL.json"
    assert read(freeze) == protocol()
    begin("STAGE3", protocol=pin(freeze))
    old = read(ARCHIVE / "STAGE2_SEALED.json")["cases"]
    results = {}
    for label in CASES:
        source = old[label]["decision"]
        first = min(source["guesses"], key=lambda g: g["rank"])
        manifest = case_manifest(label, source["packet"], first["sites"], source["anchor"], second["restricted"])
        raw = run_case(label, manifest)
        packet, truth, _ = opened(label)
        results[label] = checkpoint(f"STAGE3_{label}", **grade(raw, packet, truth))
    solved = sum(row["status"] == "CERTIFIED" for row in results.values())
    checkpoint("STAGE3", status="PASS" if solved == 2 else "POWER_STOP", qualified=solved,
               cases={label: pin(OUT / f"STAGE3_{label}.json") for label in results})


if __name__ == "__main__":
    environment(WORK / "sp1862_tmp")
    mode, *args = sys.argv[1:]
    if mode == "worker":
        from pathlib import Path

        repair_worker(args[0], Path(args[1]), Path(args[2]))
    elif mode == "stage3":
        write(OUT / "STAGE3_PROTOCOL.json", protocol())
        stage3()
