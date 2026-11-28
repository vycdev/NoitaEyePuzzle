"""Freeze, run and price the 24- and 27-cell practice-only cube sweeps."""
from collections import Counter, deque
from itertools import chain
from random import Random
import math
import subprocess
import sys
import time

from cd1917_intake import encode
from jc1962_cases import absent_letters, replay
from jl1966_cases import at_zero
from lc2045_cubes import BANDS, ORDER, canonical_truth, key_parts, split
from lc2045_runtime import Child, LANE1, OUT, ROOT, SB, WORK
from lc2045_runtime import check, checkpoint, init, install_interrupts, pin, read, verify, write
from sb2005_run import crop

FREEZE = OUT / "FREEZE.json"
CASES = ("EN1", "FI1", "EN2", "FI2")
CONTROLS = ("EN1-W4", "FI1-shuffle")
RUNGS = (24, 27)
BUDGET = 1200
MAX_PRICE = 50000
BOOTSTRAPS = 10000
BOOTSTRAP_SEED = 20451128
PILOT = WORK / "pilot"


def freeze():
    check()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert read(OUT / "STAGE1_RESTART_FULL.json")["status"] == "PASS"
    assert not FREEZE.exists()
    checkpoint("STAGE2_FREEZE_START", "RUNNING")
    earlier = read(LANE1 / SB / "FREEZE.json")
    verified = verify(earlier["packets"], LANE1 / earlier["packets"]["path"])
    bundle = read(LANE1 / verified["path"])
    archive = read(LANE1 / SB / "STAGE3.json")["cases"]
    inputs = {}
    for rung in RUNGS:
        for tag in CASES + (CONTROLS if rung == RUNGS[0] else ()):
            key = f"K{rung}-{tag}"
            path = PILOT / key / "input.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            packet = crop(bundle[tag], rung)
            if rung == 24:
                archived = archive[f"js2005-v1/{tag}"]["input"]
                verify(archived, LANE1 / archived["path"])
                assert packet == read(LANE1 / archived["path"])
            assert len(packet["ciphertext"]) == 9
            assert sum(map(len, packet["ciphertext"])) == 1027
            assert all(a != b for row in packet["ciphertext"] for a, b in zip(row, row[1:]))
            write(path, packet)
            token, bands = split(at_zero(packet))
            assert len(bands) == BANDS
            inputs[key] = dict(input=pin(path), rung=rung, tag=tag, token=token, bands=bands,
                               role="plant" if tag in CASES else tag.split("-", 1)[1])
    order = [f"K{rung}-{tag}" for tag in CASES for rung in RUNGS] + [f"K24-{tag}" for tag in CONTROLS]
    build = read(OUT / "STAGE0.json")["build"]
    write(FREEZE, dict(step=2045, reader="js2005-v1", scope="Synthetic practice only",
                      cases=inputs, order=order, inputs_bundle=verified,
                      answers=earlier["answers"], intake=pin(OUT / "STAGE0.json"),
                      correctness=pin(OUT / "STAGE1.json"),
                      restart_audit=pin(OUT / "STAGE1_RESTART_FULL.json"),
                      dependency_pins=build["source"], binaries=build["binaries"], backend=build["backend"],
                      sources=[pin(path) for path in sorted((ROOT / "scripts").glob("lc2045_*.py"))],
                      rules=dict(
                          cube="First nonspace opening token's site, eight nonempty nearly equal "
                               "contiguous bands over sites 1..82. Use bit reversal by band index.",
                          order=list(ORDER), cold_cube=True, sheet_budget_cpu_seconds=BUDGET,
                          prefix_probe="Try complement assumptions in 1000-conflict chunks for up "
                                       "to 5 CPU seconds. Prefix UNSAT proves the guard redundant "
                                       "and triggers a cold unmodified join. Otherwise keep the "
                                       "required guard at all horizons.",
                          workers=2, hard_memory_private_bytes=5 << 30,
                          cube_budget="At each launch divide remaining sheet process CPU equally among "
                                      "remaining cubes. Keep every cap. Continue after a key to price "
                                      "the rest of the partition. Stop each cube at its first legal "
                                      "witness or proof of UNSAT.",
                          controls="K24 W4 and prefix-preserving shuffle must be UNSAT in all cubes. "
                                   "Any cap leaves keylessness unresolved.",
                          timing="Price includes per-cube build, SAT, replay and model teardown. "
                                 "Sheet guard and measured process CPU include interpreter overhead.",
                          projection="Known exhaustive sweep cost is the sum of cube CPU costs. "
                                     "For complete sweeps, report descriptive 5th and 95th percentiles "
                                     "of 10000 bootstrap totals from the observed closure times. "
                                     "For partial sweeps, keep closed costs fixed, and impute each "
                                     "censored cost from observed completed durations strictly above "
                                     "its own observed lower bound. Use the simulation mean and "
                                     "5th/95th percentiles. If any censored cube lacks a donor, report "
                                     "no finite projection, the observed lower bound, and an "
                                     "unbounded upper end. An unvisited cube is censored at zero.",
                          closed_only_diagnostic="When any cube closes, also report eight times the "
                                                 "closed mean and the 5th/95th percentiles of totals "
                                                 "of eight draws from the closed costs. This excludes "
                                                 "capped observations and cannot qualify for Gate J.",
                          uncertainty="Intervals are descriptive and conditional on these 8 cubes "
                                      "and empirical tail support. They do not certify a population "
                                      "time limit. Capped durations alone are never closure times.",
                          gate="Lowest rung with finite estimated exhaustion CPU <= 50000 on at "
                               "least 3 of 4 plants, exact planted key in every reached true cube, "
                               "and both K24 controls proved keyless. True cube bookkeeping is "
                               "postseal and cannot influence times or projection.",
                          exact_key="Compare q, separator_row and all sites in the space-zero, "
                                    "crib-token, lexicographically ordered anonymous reader gauge; "
                                    "require independent nine-body re-encryption."),
                      bootstrap=dict(draws=BOOTSTRAPS, seed=BOOTSTRAP_SEED)))
    checkpoint("STAGE2_FREEZE", "FROZEN", protocol=pin(FREEZE))


def local_protocol():
    path = str(FREEZE.relative_to(ROOT))
    frozen = subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT, timeout=30)
    assert frozen == FREEZE.read_bytes()
    remote = subprocess.check_output(["git", "show", f"origin/main:{path}"], cwd=ROOT, timeout=30)
    assert remote == frozen
    plan = read(FREEZE)
    for item in plan["sources"] + plan["dependency_pins"] + list(plan["binaries"].values()):
        verify(item)
    verify(plan["backend"])
    return plan


def sweep_cases(plan, *, await_stage=True):
    queue, active, results = deque(plan["order"]), {}, {}
    try:
        while queue or active:
            if await_stage:
                check()
            while queue and len(active) < 2:
                key = queue.popleft()
                root = PILOT / key
                active[key] = free_launch(plan, key, root)
            for key, child in list(active.items()):
                if (result := child.poll()) is None:
                    continue
                root = PILOT / key
                write(root / "PROCESS.json", result)
                results[key] = result
                del active[key]
                print(key, "finished", result["cpu_seconds"], "CPU seconds", flush=True)
            if active:
                time.sleep(.25)
    finally:
        for key, child in active.items():
            if child.outcome is None:
                outcome = child.poll(kill=True)
                write(PILOT / key / "PROCESS.json", outcome)
    return results


def free_launch(plan, key, root):
    path = ROOT / verify(plan["cases"][key]["input"])["path"]
    return Child("lc2045_worker.py", (path, root, BUDGET, 0, "fair"),
                 root / "worker.log", BUDGET + 2)


def quantile(sorted_samples, proportion):
    pos = (len(sorted_samples) - 1) * proportion
    left, right = math.floor(pos), math.ceil(pos)
    return sorted_samples[left] + (pos - left) * (sorted_samples[right] - sorted_samples[left])


def price(rows, total, index):
    complete = [r["cpu_seconds"] for r in rows if r["status"] in {"KEY", "UNSAT"}]
    censored = [r["cpu_seconds"] for r in rows if r["status"] == "CAPPED"] + [0] * (total - len(rows))
    assert len(complete) + len(censored) == total
    lower = sum(complete) + sum(censored)
    donors = [[x for x in complete if x > threshold] for threshold in censored]
    base = dict(observed_lower_bound=lower, cpu_per_closed_cube=complete, censored_cpu=censored,
                closed_only_diagnostic=None)
    rng = Random(BOOTSTRAP_SEED + index)
    if complete:
        closed_totals = sorted(sum(rng.choices(complete, k=total)) for _ in range(BOOTSTRAPS))
        base["closed_only_diagnostic"] = dict(
            estimate=total * sum(complete) / len(complete),
            interval90=[quantile(closed_totals, p) for p in (.05, .95)])
    if any(not values for values in donors):
        return dict(**base, estimate=None, interval90=[None, None], finite_tail_supported=False)
    if censored:
        draws = [sum(complete) + sum(rng.choice(values) for values in donors)
                 for _ in range(BOOTSTRAPS)]
        estimate = sum(draws) / len(draws)
    else:
        estimate = sum(complete)
        draws = closed_totals
    draws.sort()
    return dict(**base, estimate=estimate, interval90=[quantile(draws, p) for p in (.05, .95)],
                finite_tail_supported=True)


def seal(plan, processes):
    rows = {}
    for index, key in enumerate(plan["order"]):
        root = PILOT / key
        packet = read(ROOT / plan["cases"][key]["input"]["path"])
        case = at_zero(packet)
        token, bands = split(case)
        files = sorted(root.glob("cube-*.json"))
        results = list(map(read, files))
        assert [r["rank"] for r in results] == list(range(1, len(results) + 1))
        for result in results:
            if result["status"] == "KEY":
                assert replay(case, result["witness"]) == 9
                assert result["witness"]["sites"][token] in bands[result["rank"] - 1]
            else:
                assert result["witness"] is None
        rows[key] = dict(process=processes[key], process_pin=pin(root / "PROCESS.json"),
                         cubes=[dict(rank=r["rank"], status=r["status"], cpu_seconds=r["cpu_seconds"],
                                     build_and_probe_cpu_seconds=r["build_and_probe_cpu_seconds"],
                                     complement_refuted=r["complement_refuted"], artifact=pin(f))
                                for f, r in zip(files, results, strict=True)],
                         price=price(results, len(bands), index),
                         all_eight_keyless=len(results) == len(bands)
                         and all(r["status"] == "UNSAT" for r in results)
                         and processes[key]["returncode"] == 0)
    return checkpoint("PILOT_SEAL", "SEALED", cases=rows, protocol=pin(FREEZE),
                      worker_cpu_seconds=round(sum(p["cpu_seconds"] for p in processes.values()), 6))


def agreement(case, found, planted):
    """Grade readable practice text after one crib-anchored reader renaming."""
    from scipy.optimize import linear_sum_assignment

    counts = Counter(zip(chain.from_iterable(found["plaintext"]),
                         chain.from_iterable(planted["plaintext"]), strict=True))
    names = list(range(case["reader_count"]))
    symbols = sorted(absent_letters(case))
    if symbols:
        left, right = linear_sum_assignment([[counts[a, b] for b in symbols]
                                             for a in symbols], maximize=True)
        for a, b in zip(left, right, strict=True):
            names[symbols[a]] = symbols[b]
    text = [[names[a] for a in line] for line in found["plaintext"]]
    sites = [None] * len(names)
    for a, b in enumerate(names):
        sites[b] = found["sites"][a]
    rows = [list(range(case["n"]))] * (len(sites) - 1) + [found["separator_row"]]
    assert encode(sites, found["q"], rows, text) == case["ciphertext"]
    return sum(counts[a, b] for a, b in enumerate(names))


def grade(plan, sealed):
    check()
    graded = {}
    for key in plan["order"]:
        spec, row = plan["cases"][key], sealed["cases"][key]
        tag = spec["tag"]
        if spec["role"] != "plant":
            graded[key] = {"proved_keyless": row["all_eight_keyless"],
                           "legal_keys": sum(r["status"] == "KEY" for r in row["cubes"])}
            continue
        planted = plan["answers"][tag]
        opened = LANE1 / planted["path"]
        verify(planted, opened)
        packet = read(ROOT / spec["input"]["path"])
        proof = canonical_truth(packet, read(opened))
        site = proof["sites"][spec["token"]]
        true_rank, = [i for i, band in enumerate(spec["bands"], 1) if site in band]
        journal = next((r for r in row["cubes"] if r["rank"] == true_rank), None)
        reached = (PILOT / key / f"attempts-{true_rank:02d}.json").exists()
        found = None if journal is None else read(ROOT / verify(journal["artifact"])["path"])["witness"]
        exact = found is not None and key_parts(found) == key_parts(proof)
        keyed = [r for r in row["cubes"] if r["status"] == "KEY"]
        scores = {str(r["rank"]): agreement(at_zero(packet),
                  read(ROOT / verify(r["artifact"])["path"])["witness"], proof) for r in keyed}
        graded[key] = dict(true_cube_rank=true_rank, reached=reached,
                           true_cube_result=journal["status"] if journal else None,
                           exact_planted_key=exact, any_key=len(keyed), agreement_by_rank=scores,
                           readable=any(correct >= 1007 for correct in scores.values()))
    controls_pass = all(graded[f"K24-{tag}"]["proved_keyless"] for tag in CONTROLS)
    rungs = {}
    for rung in RUNGS:
        keys = [f"K{rung}-{tag}" for tag in CASES]
        eligible = [key for key in keys if (p := sealed["cases"][key]["price"]["estimate"]) is not None
                    and p <= MAX_PRICE and sealed["cases"][key]["process"]["returncode"] == 0]
        correct = all(not graded[key]["reached"] or graded[key]["exact_planted_key"] for key in keys)
        rungs[str(rung)] = dict(affordable_sheets=eligible, all_reached_true_cubes_read=correct,
                               controls_keyless=controls_pass, passed=len(eligible) >= 3 and correct and controls_pass)
    selected = next((rung for rung in RUNGS if rungs[str(rung)]["passed"]), None)
    checkpoint("STAGE2", "PASS" if selected else "FAIL", chosen_rung=selected,
               rungs=rungs, grades=graded, seal=pin(OUT / "PILOT_SEAL.json"))


def main():
    init()
    install_interrupts()
    if sys.argv[1] == "freeze":
        freeze()
    elif sys.argv[1] == "run":
        check()
        plan = local_protocol()
        checkpoint("STAGE2_START", "RUNNING")
        processes = sweep_cases(plan)
        sealed = seal(plan, processes)
        grade(plan, sealed)
    else:
        raise ValueError(sys.argv[1])


if __name__ == "__main__":
    main()
