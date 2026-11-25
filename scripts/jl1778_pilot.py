"""Test wrong reader sites in a shortened whole-text practice solver."""

from contextlib import contextmanager
import subprocess
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, pin, read, write
from jl1778_data import OUT, PILOT, WORK, input_files, packet_for, setup, used_counts
from jl1778_signal import PERTURB_SEED, Residual, perturbations
from lr1776_data import physical
from lr1776_width import python_readers
import w83_1758_runtime as runtime

SCHEDULE = ROOT / "results/multistart43_1705_20261123/FREEZE.json"
REPAIR = ROOT / "results/exacthit57_1708_20261123/FREEZE.json"
STAGE_CAP = 3600
CAPS = dict(root=20, proposal=95, exact=120, ranked=40)
START_INDEX = 1
ITERATIONS = 64


def checked_timing(label, args, cap, deadline):
    original = subprocess.Popen

    def launch(command, **options):
        assert command[5] == str(ROOT / "scripts/w83_1758_worker.py")
        command[5] = str(ROOT / "scripts/jl1778_worker.py")
        return original(command, **options)

    with patch.object(runtime.subprocess, "Popen", launch):
        worker = runtime.Worker(label, args, cap, awake_cap=min(deadline - awake(), 2 * cap + 5))
    result = worker.wait()
    if result["status"] == "ERROR":
        log = ROOT / result["log"]["path"]
        raise RuntimeError(f"{label}: {log.read_text()[-4500:]}")
    return result


def l1249_shape(row):
    moved = [i for i, old in enumerate(row) if i != old]
    return len(moved) in (0, 3) or (len(moved) == 4 and all(row[row[i]] == i for i in moved))


def grade_certificate(packet, key, law):
    checked = physical(packet, key, "W4")
    assert key["plaintext"] == packet["crib"]
    legal = law == "W4" or all(l1249_shape(row) for row in key["T"])
    return dict(exact_reencryption=True, legal_key=legal, physical=checked,
                rows_outside_l1249=sum(not l1249_shape(row) for row in key["T"]))


def journal_stats(path):
    import json

    entries = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    cores = {tuple(core) for entry in entries for core in entry.get("cores", ())}
    cores.update(tuple(entry["core"]) for entry in entries if "core" in entry)
    return dict(entries=len(entries), cores=[list(core) for core in sorted(cores)],
                journal=pin(path) if path.exists() else None)


def solve(label, packet, law, deadline, *, caps=CAPS, schedule=None):
    from ss1686_moves import prefix_hits
    from wt1713_worker import margins

    schedule = schedule or WORK / "assets/pilot_schedule.json"
    packet_path, root_path = input_files(label)
    folder = WORK / "solve"
    proposal = folder / f"{label}.proposal.json"
    first = folder / f"{label}.first.json"
    config = folder / f"{label}.repair.json"
    journal = folder / f"{label}.cores.jsonl"
    started = process_time()
    timing = {}
    result = dict(legal_key=False, exact_reencryption=False, proposal_mismatches=None)
    write(packet_path, packet)

    def run(mode, *args):
        if awake() >= deadline:
            return False
        timing[mode] = checked_timing(f"{label}-{mode}", (mode, 4, packet_path, root_path, *args),
                                      caps[mode], deadline)
        return timing[mode]["status"] == "FINISHED"

    def finish(status):
        cpu = process_time() - started
        return dict(result, status=status, cpu_seconds=cpu + sum(row["cpu_seconds"] for row in timing.values()),
                    controller_cpu_seconds=cpu, workers=timing, packet=pin(packet_path))

    if not run("root"):
        return finish(timing.get("root", {}).get("status", "STAGE_TIME_LIMIT"))
    root = read(root_path)
    result["root"] = dict(status=root["status"], root_complete=root["root_complete"],
                          fixed=sum(x.bit_count() == 1 for x in root["root_domains"]))
    if root["status"] == "UNSAT":
        return finish("ROOT_UNSAT")
    assert root["root_complete"] and root["root_consistent"]
    if not run("proposal", schedule, proposal, START_INDEX):
        return finish(timing.get("proposal", {}).get("status", "STAGE_TIME_LIMIT"))

    guess = read(proposal)
    with python_readers():
        hits = prefix_hits(packet, guess)
    assert hits == guess["prefix_hits"]
    result["proposal_mismatches"] = sum(map(len, packet["crib"])) - hits
    result["proposal"] = dict(pin=pin(proposal), iterations=guess["stats"]["iterations"],
                              loss=guess["stats"]["best_surrogate_loss"])
    if result["proposal_mismatches"] == 0:
        graded = grade_certificate(packet, guess | {"plaintext": packet["crib"]}, law)
        result.update(graded)
        if graded["legal_key"]:
            return finish("PROPOSAL_CERTIFIED")

    write(first, dict(guess={k: guess[k] for k in ("q", "T")}, margins=margins(proposal, guess)))
    write(config, dict(read(REPAIR)["settings"], schedule=[["A", .88 * caps["exact"]], ["B", caps["exact"]]]))
    verdict = "STAGE_TIME_LIMIT"
    result["repair"] = {}
    for mode in ("exact", "ranked"):
        output = folder / f"{label}.{mode}.json"
        args = (first, config, output, journal) if mode == "exact" else (proposal, output)
        ran = run(mode, *args, caps[mode])
        summary = read(output) or {}
        verdict = summary.get("status", timing.get(mode, {}).get("status", "STAGE_TIME_LIMIT"))
        result["repair"][mode] = {k: summary[k] for k in ("status", "lower_bound", "build_seconds", "counts",
                                                        "certificate_branch", "certificate_seconds") if k in summary}
        if summary.get("certificate") is not None:
            key = summary["certificate"]
            result.update(grade_certificate(packet, key, law))
            result["witness"] = pin(output)
            if result["legal_key"]:
                verdict = f"{mode.upper()}_CERTIFIED"
                break
            verdict = "W4_CERTIFICATE_OUTSIDE_L1249"
        if ran and summary.get("status") in {"HARD_UNSAT", "UNSAT", "BASE_ROOT_UNSAT"}:
            break
    result["core_stats"] = journal_stats(journal)
    if result["exact_reencryption"] and not result["legal_key"]:
        verdict = "W4_CERTIFICATE_OUTSIDE_L1249"
    return finish(verdict)


def rank_tests(packet, letters, variants):
    start = process_time()
    residual = Residual(packet)
    tests = []
    for letter, single in zip(letters[:2], ("k1a", "k1b"), strict=True):
        sites = variants[single]
        truth = variants["true"][letter]
        scores = residual.rank(sites, letter)
        score = next((h, s) for h, s, site in scores if site == truth)
        tests.append(dict(variant=single, letter=letter, frequency=used_counts(packet)[letter],
                          true_site=truth, wrong_site=sites[letter], legal_candidates=len(scores),
                          best_site=scores[0][2], true_rank=1 + sum((h, s) < score for h, s, _ in scores),
                          tied_with_truth=sum((h, s) == score for h, s, _ in scores), scores=scores))
    assert residual.score(variants["true"])[0] == 0
    return dict(terms=residual.terms, tests=tests, layouts={v: residual.score(s) for v, s in variants.items()},
                cpu_seconds=process_time() - start)


def main():
    setup()
    runtime.WORK, runtime.OUT, runtime.ASSETS = WORK, OUT, WORK / "assets"
    runtime.begin("STAGE1")
    deadline = min(awake() + STAGE_CAP, awake() + runtime.remaining() - runtime.RESERVE)
    schedule = dict(read(SCHEDULE))
    schedule["starts"][START_INDEX]["iterations"] = ITERATIONS
    write(WORK / "assets/pilot_schedule.json", schedule)
    protocol = dict(cpu_caps=CAPS, start=START_INDEX, iterations=ITERATIONS, fixed_width=4,
                    gate="Planted site unique first on at least 3 of these 4 single-site tests",
                    seed=PERTURB_SEED, stage_awake_cap=STAGE_CAP, inputs=pin(OUT / "STAGE0.json"),
                    proposal_schedule=pin(SCHEDULE), repair=pin(REPAIR),
                    code=[pin(ROOT / "scripts" / f"jl1778_{name}.py")
                          for name in ("data", "signal", "worker", "pilot")])
    write(OUT / "PILOT_PROTOCOL.json", protocol)

    ranking, cells = {}, {}
    for index, tag in enumerate(PILOT):
        truth = read(WORK / "inputs" / f"{tag}.truth.json")
        packet = packet_for(tag, truth["sites"])
        law = "L1249" if tag.endswith("l1249") else "W4"
        letters, variants = perturbations(packet, truth["sites"], PERTURB_SEED + index)
        ranking[tag] = rank_tests(packet, letters, variants)
        write(OUT / "PILOT_RANKS.json", ranking)
        for variant, sites in variants.items():
            label = f"{tag}-{variant}"
            cell = solve(label, dict(packet, sites=sites), law, deadline)
            moved = [x for x in letters if sites[x] != truth["sites"][x]]
            cell["moved_sites"] = [[x, truth["sites"][x], sites[x]] for x in moved]
            cell["used_layout_errors"] = min(sum((sites[x] + d) % 83 != truth["sites"][x]
                                                 for x in used_counts(packet)) for d in range(83))
            cell["cores_touching_moved_letters"] = sum(bool(set(core).intersection(moved))
                for core in cell.get("core_stats", {}).get("cores", ()))
            cell["layout_residual"] = ranking[tag]["layouts"][variant]
            cells[label] = cell
            write(OUT / "PILOT_CELLS.json", cells)
            print(label, cell["status"], round(cell["cpu_seconds"], 3), flush=True)

    first = sum(row["true_rank"] == row["tied_with_truth"] == 1
                for case in ranking.values() for row in case["tests"])
    runtime.checkpoint("STAGE1", status="POWER_PASS" if first >= 3 else "POWER_STOP", unique_first=first,
                       required=3, tests=4, cells=pin(OUT / "PILOT_CELLS.json"),
                       ranks=pin(OUT / "PILOT_RANKS.json"), stage_awake_remaining=deadline-awake(),
                       pipeline_cpu_seconds=sum(row["cpu_seconds"] for row in cells.values()),
                       rank_cpu_seconds=sum(row["cpu_seconds"] for row in ranking.values()))


if __name__ == "__main__":
    main()
