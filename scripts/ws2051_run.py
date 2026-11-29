"""Bound, seal and grade the Separator16 reader-site practice stages."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
from itertools import chain
import os
from pathlib import Path
from random import Random
import shutil
import signal
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write

from ws2051_checks import check_banks, check_keys
import ws2051_frozen as frozen
from ws2051_sites import banks_from_probe, initial_ranks, SeparatedBanks
from ws2051_worker import sorted_witness, unpack


OUT = ROOT / "results/sitecube_2051_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
OLD = ROOT / "results/windowcrib_2048_20261128"
PLANTS = ("EN1", "EN2", "FI1", "FI2")
DONORS = ("EN1", "FI1")
CONTROL = ("wrong-EN1", "wrong-FI1", "shuffle-EN1", "shuffle-FI1")
RUNGS = (27, 9, 3, 1)
CLOSEOUT = 180
SEED = 205120261129


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), f"{elapsed:.2f} awake s", flush=True)
    return row


def start():
    begun = awake()
    stamp = datetime.now(timezone.utc)
    return dict(start_utc=stamp.isoformat(timespec="milliseconds"), start_awake=begun,
                hard_awake_seconds=12600, stage0_limit_awake_seconds=1800,
                stage1_limit_awake_seconds=2400, worker_processes=2, threads_per_worker=1)


def begin(stage):
    begun = awake()
    data = read(OUT / "START.json")
    total = data["start_awake"] + data["hard_awake_seconds"]
    deadline = total - CLOSEOUT
    if stage == 0:
        deadline = min(deadline, data["start_awake"] + data["stage0_limit_awake_seconds"])
    if stage == 1:
        deadline = min(deadline, begun + data["stage1_limit_awake_seconds"])
    if deadline <= begun:
        raise TimeoutError(f"No measured awake time left for stage {stage}")
    path = OUT / f"STAGE{stage}_START.json"
    if path.exists():
        return read(path)["deadline_awake"]
    checkpoint(f"STAGE{stage}_START", status="START", deadline_awake=deadline)
    return deadline


def case_path(stage, label, data=None, original=None):
    path = WORK / stage / label / "input.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists(), path
    if original:
        shutil.copyfile(original, path)
    else:
        write(path, data)
    return path


def run(paths, action, cap, deadline, extra=(), entry="ws2051_worker.py", stage=None):
    pending = list(paths)
    active = {}
    rows = {}
    try:
        while pending or active:
            if awake() >= deadline:
                for label in pending:
                    rows[label] = dict(status="AWAKE_LIMIT_BEFORE_LAUNCH", input=pin(paths[label]))
                pending.clear()
            while pending and len(active) < 2:
                label = pending.pop(0)
                path = paths[label]
                log = path.with_name("worker.log")
                cmd = [str(BUILD / "limit"), str(5 << 30), str(cap), sys.executable, "-B",
                       str(ROOT / "scripts" / entry), str(BUILD), action, str(path), *map(str, extra)]
                with log.open("xb") as stream:
                    child = subprocess.Popen(cmd, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
                active[label] = child, awake()
            for label, (child, launched) in list(active.items()):
                stop = awake() >= deadline
                if stop:
                    child.kill()
                pid, state, usage = os.wait4(child.pid, 0 if stop else os.WNOHANG)
                if not pid:
                    continue
                del active[label]
                child.returncode = os.waitstatus_to_exitcode(state)
                path = paths[label]
                status_path = path.with_name("status.json")
                progress = read(status_path) or {}
                witness = path.with_name("witnesses.json")
                status = progress.get("status", "ERROR")
                if stop:
                    status = "AWAKE_LIMIT"
                elif child.returncode in (-signal.SIGPROF, -signal.SIGXCPU):
                    status = "CAPPED"
                elif child.returncode != 0 or status == "SEARCHING":
                    status = "ERROR"
                cpu = round(usage.ru_utime + usage.ru_stime, 6)
                rows[label] = dict(status=status, cpu_seconds=cpu, cpu_budget=cap,
                                   awake_seconds=round(awake() - launched, 3), pid=pid,
                                   exit_code=child.returncode, peak_rss_bytes=usage.ru_maxrss,
                                   input=pin(path), log=pin(path.with_name("worker.log")),
                                   status_file=pin(status_path) if status_path.exists() else None,
                                   witness=pin(witness) if witness.exists() else None)
                if stage:
                    write(WORK / f"{stage}-progress.json", rows)
                print(stage or action, label, status, f"{cpu:.3f} CPU s", flush=True)
            if active:
                sleep(0.5)
    finally:
        for child, _ in active.values():
            child.kill()
            child.wait()
    return rows


def status_of(row):
    return read(ROOT / row["status_file"]["path"]) if row.get("status_file") else None


def stage0():
    deadline = begin(0)
    old_freeze = read(OLD / "FREEZE.json")
    for item in [old_freeze["geometry"], *old_freeze["build"]["sources"],
                 *old_freeze["worker_pins"], *old_freeze["source_pins"]]:
        verify(item)
    binaries = [verify(item, BUILD / Path(item["path"]).name) for item in old_freeze["build"]["binaries"]]
    packages = {name: version(name) for name in old_freeze["package_versions"]}
    assert packages == old_freeze["package_versions"]
    original = WORK / "precheck"
    wrong = read(original / "wrong-EN1/status.json")
    historical = read(OLD / "generated/P/wrong-EN1/status.json")
    for field in ("status", "window_core", "solver", "shape"):
        assert wrong[field] == historical[field], field
    first_run = read(original / "k00-EN1/status.json")
    path = case_path("precheck-ws", "k00-EN1", original=original / "k00-EN1/input.json")
    ws = run({"k00-EN1": path}, "solve", 4, deadline, stage="precheck-ws")
    assert ws["k00-EN1"]["status"] == "CAPPED"
    first = read(path.with_name("first.json"))
    fingerprint = ("status", "solver", "shape", "rejected_relaxations", "window_core")
    for key in fingerprint:
        assert first_run[key] == first[key], key
    checks, counts = check_keys(frozen), check_banks()
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", ledger=dict(
        checked=["notes/IDEAS.md", "data/research-map.json"], exact_repeat=False,
        distinctions=["Steps 1791, 1853 and 1858 use W4 with substantial supplied plaintext.",
                      "The freesite series uses L1249 with substantial supplied plaintext.",
                      "Step 2048 does not use a site oracle or reader-site cubes."]),
        rebuilt=binaries, package_versions=packages, frozen_worker=pin(ROOT / "scripts/ws2051_frozen.py"),
        wrong_geometry=dict(archived_cpu_seconds=1.381, archived_status=pin(OLD / "generated/P/wrong-EN1/status.json"),
                            replay=pin(original / "wrong-EN1/status.json"), solver=wrong["solver"],
                            status=wrong["status"], window_core=wrong["window_core"]),
        first_checkpoint=dict(case="k00-EN1", origin="Re-executed frozen worker. The archived status was overwritten at later checkpoints.",
                              frozen_replay=pin(original / "k00-EN1/status.json"),
                              ws=pin(path.with_name("first.json")), fingerprint={k: first[k] for k in fingerprint}),
        key_toys=checks, count_crosschecks=counts)


def retained(tag):
    name = f"k00-{tag}" if tag in PLANTS else tag
    return ROOT / verify(read(OLD / "P_PACKETS.json")["cases"][name])["path"]


def truth_for(tag):
    path = OLD / "generated/P/evaluator" / f"{tag}-answer.json"
    # The parent sealed the synthetic outputs before writing these answers.
    return read(path)


def canonical_positions(truth):
    n = len(truth["q"])
    offset = truth["sites"][-1]
    return [(p - offset) % n for p in truth["sites"]]


def stage1():
    deadline = begin(1)
    paths = {tag: case_path("probe", tag, original=retained(tag)) for tag in (*PLANTS, *CONTROL)}
    rows = run(paths, "probe", 60, deadline, ("--seconds", 55), stage="probe")
    checkpoint("STAGE1_SEALED", status="SEALED_BEFORE_ANSWER_GRADING", cases=rows)
    results = {}
    for tag, row in rows.items():
        stats = status_of(row)
        result = {"process": row, "probe": stats}
        results[tag] = result
        if row["status"] == "KEYLESS":
            result["legal_k_subsets"] = dict.fromkeys(("1", "2", "3"), 0)
            assert tag in CONTROL, tag
        elif row["status"] == "PROBED" and tag in PLANTS:
            bank = canonical_positions(truth_for(tag))
            ranked = sorted(bank[:-1]) + [0]
            assert all(p in d for p, d in zip(ranked, stats["surviving_ranks"], strict=True))
            assert set(stats["forced_occupied"]) <= set(bank)
            assert set(stats["forced_empty"]).isdisjoint(bank)
            assert all(p not in bank or q not in bank for p, q in stats["forbidden_gap_two"])
            projector = banks_from_probe(stats)
            assert projector.extends(ranked[:-1])
            result.update(legal_k_subsets=projector.counts(), planted_facts_all_true=True,
                          fixed_classes={a: d[0] for a, d in enumerate(stats["surviving_ranks"]) if len(d) == 1},
                          excluded_values_per_class=[stats["cards"] - len(d) for d in stats["surviving_ranks"]])
    status = "COMPLETE" if all(rows[tag]["status"] == "PROBED" for tag in PLANTS) and all(
        rows[tag]["status"] in {"KEYLESS", "PROBED"} for tag in CONTROL) else "INCOMPLETE"
    checkpoint("STAGE1", status=status, cases=results,
               counts_meaning="Exact extensions under space zero, cyclic separation and the recorded propagation facts. Unresolved SAT constraints can reduce these counts.",
               controls="Retained twelve-cell controls, unchanged.")


def finish_ranks():
    deadline = begin(1)
    prior = read(OUT / "STAGE1.json")
    assert prior["status"] == "COMPLETE"
    assert all(prior["cases"][tag]["process"]["cpu_seconds"] <= 56.8 for tag in PLANTS)
    paths = {tag: case_path("rank-probe", tag, original=retained(tag)) for tag in PLANTS}
    rows = run(paths, "probe-ranks", 3, deadline, ("--seconds", 2.72), stage="rank-probe")
    checkpoint("RANK_PROBES_SEALED", status="SEALED_BEFORE_ANSWER_GRADING", cases=rows)
    for tag, row in rows.items():
        recorded = prior["cases"][tag]
        cpu = row["cpu_seconds"] + recorded["process"]["cpu_seconds"]
        assert cpu <= 60
        ranks = status_of(row)
        recorded.update(rank_worker=row, rank_probe=ranks, total_probe_cpu_seconds=cpu)
        if row["status"] != "PROBED":
            continue
        base = recorded["probe"]
        base["surviving_ranks"] = [sorted(set(a) & set(b)) for a, b in
                                   zip(base["surviving_ranks"], ranks["surviving_ranks"], strict=True)]
        bank = canonical_positions(truth_for(tag))
        ranked = sorted(bank[:-1]) + [0]
        assert all(p in d for p, d in zip(ranked, base["surviving_ranks"], strict=True))
        projector = banks_from_probe(base)
        assert projector.extends(ranked[:-1])
        recorded.update(legal_k_subsets=projector.counts(),
                        fixed_classes={a: d[0] for a, d in enumerate(base["surviving_ranks"]) if len(d) == 1},
                        excluded_values_per_class=[base["cards"] - len(d) for d in base["surviving_ranks"]])
    checkpoint("STAGE1_FINAL", status="COMPLETE", cases=prior["cases"],
               initial_occupancy_probe=pin(OUT / "STAGE1.json"),
               ranks_seal=pin(OUT / "RANK_PROBES_SEALED.json"),
               all_rank_checks_complete=all(bool(status_of(row) and status_of(row).get("complete"))
                                            for row in rows.values()),
               counts_meaning=prior["counts_meaning"], controls=prior["controls"])


def freeze():
    from wc2048_run import source_closure

    path = OUT / "FREEZE.json"
    assert not path.exists()
    parent = read(OLD / "FREEZE.json")
    code = source_closure("ws2051_run", "ws2051_worker")
    books = {tag: verify(parent["inputs"]["G"][tag]["local"]) for tag in DONORS}
    write(path, dict(
        utc=utc(), engine="ws2051-v1", parent="wc2048-v1", family="Separator16, 83 cards, 27 separated cyclic reader sites",
        design="Unit advance on each read, space applies a move with exactly 16 moved cards, reset per body, 246 published coordinate-only copy pairs and shared glyph-opening tree.",
        retained_packets={tag: pin(retained(tag)) for tag in PLANTS},
        historical_commit="673eb453a", parent_freeze=pin(OLD / "FREEZE.json"),
        geometry=verify(parent["geometry"]), stage0=pin(OUT / "STAGE0.json"),
        stage1=pin(OUT / "STAGE1_FINAL.json"), code=list(map(pin, code)),
        build=[pin(BUILD / name) for name in ("limit", "mf1956_vm.dylib")],
        package_versions=parent["package_versions"], python=sys.version,
        known_letters=0, opening_pattern_cells=0, seed=SEED,
        ladder=dict(rungs=RUNGS, plant_cpu_seconds=600, control_cpu_seconds=600, control_donors=DONORS,
                    selection="Count the planted non-space classes across all bodies. Select the most frequent k, breaking ties by increasing space-zero coordinate. Sort the chosen positions and give only the coordinates, never class names or counts. The k=27 rung includes the space gauge and supplies 26 ordinary coordinates. Lower rungs count ordinary coordinates plus the gauge separately.",
                    symmetry="At k=0 use the unchanged global increasing order. At k>0 the first k ordinary classes are sorted chosen positions and the free classes are sorted among themselves. This represents every bank containing the cube exactly once at this label split.",
                    wrong="For each control use the first seeded legal bank or extendable subset whose sorted coordinates all differ positionwise and which contains at least one nonplanted position. EN1 and FI1 get a wrong cube at every reached rung.",
                    stop="Skip only plants whose preceding rung capped or had a technical failure. Always run controls for every attempted rung."),
        grade="Exact class requires the planted space-zero deck and move, the same space-zero reader position at every character, and exact replay of all nine bodies. Any unused positions may have a different legal completion. The independent replay uses two physical engines. Anonymous character accuracy uses one global bijection with space anchored.",
        gate_s="Require at least three exact key classes among four retained plants at the same k no larger than 3, all reached wrong-shift controls keyless, and eight measured keyless random wrong cubes at the lowest qualifying k.",
        price="At the lowest qualifying k choose two seeded wrong cubes uniformly without replacement per sheet among Stage 1 extendable k-subsets that contain a nonplanted position. Run each at 600 CPU s. If all eight are keyless, take the median whole-process CPU and multiply by each sheet's exact Stage 1 count.",
        fresh=dict(cases=["EN-fresh", "FI-fresh", "shuffle"], budget_cpu_seconds=3000,
                   books=books, root_seed=str(SEED), source_rule=parent["source_rule"],
                   shuffle="Use the inherited Step 2048 window- and opening-preserving generator on the fresh Finnish sheet.",
                   rule="Launch only on Gate S pass and max projected cost at most 3000 CPU s. Try all surviving anonymous coordinate subsets in lexicographic order using the unchanged ladder solver, stop at the first full witness, seal all outcomes, then grade. Both plants need exact anonymous plaintext and nine exact replays. Shuffle must be exhausted as keyless."),
        seal="Pin worker inputs and outputs before grading. Worker files contain only ciphertext, geometry, empty pattern, and anonymous site coordinates when applicable.",
        workers=2, threads_per_worker=1, hard_awake_seconds=12600, closeout_awake_reserve=CLOSEOUT))
    return pin(path)


def supplied(truth, k):
    sites = canonical_positions(truth)
    if k == 27:
        return tuple(sorted(sites[:-1]))
    counts = Counter(chain.from_iterable(truth["plaintext"]))
    best = sorted(range(len(sites) - 1), key=lambda a: (-counts[a], sites[a]))
    return tuple(sorted(sites[a] for a in best[:k]))


def shifted(truth, k, tag):
    true = supplied(truth, k)
    planted = set(canonical_positions(truth))
    n = len(truth["q"])
    ordinary = len(planted) - 1
    rng = Random(f"{SEED}/shift/{k}/{tag}")
    # Inserting a one-site gap after each compressed coordinate samples legal banks.
    for _ in range(10000):
        base = sorted(rng.sample(range(2, n - ordinary), ordinary))
        bank = [p + i for i, p in enumerate(base)]
        cube = tuple(sorted(rng.sample(bank, len(true))))
        if all(a != b for a, b in zip(cube, true, strict=True)) and not set(cube) <= planted:
            assert SeparatedBanks(n, initial_ranks(n, ordinary)).extends(cube)
            return cube
    raise ValueError(f"No legal wrong shift for {tag} at {k}")


def with_sites(path, cube):
    data = read(path)
    return dict(data, site_cube=cube)


def grade(row, truth=None):
    from jc1962_cases import replay
    from jl1966_cases import rotate
    from nj1775_model import separated
    from scipy.optimize import linear_sum_assignment
    from wj1969_windows import agrees, equalities

    if not row.get("witness"):
        return {}
    original = read(ROOT / row["input"]["path"])
    found = read(ROOT / row["witness"]["path"])[0]
    cube = original.get("site_cube", status_of(row).get("witness_cube", []))
    assert found["sites"][:len(cube)] == cube
    case = unpack(original)
    assert separated(found["sites"], case["n"])
    assert agrees(found["plaintext"], equalities(original["windows"]))
    replays = replay(case, sorted_witness(found))
    assert replays == 9
    if truth is None:
        return dict(legal_key=True, reencrypted_messages=replays)
    space = len(truth["sites"]) - 1
    planted = rotate(truth, truth["sites"][-1])
    predicted_tokens = list(chain.from_iterable(found["plaintext"]))
    planted_letters = list(chain.from_iterable(planted["plaintext"]))
    pairs = Counter(zip(predicted_tokens, planted_letters, strict=True))
    lhs, rhs = linear_sum_assignment([[pairs[a, b] for b in range(space)] for a in range(space)],
                                     maximize=True)
    correct = sum(pairs[int(a), int(b)] for a, b in zip(lhs, rhs, strict=True)) + pairs[space, space]
    differences = sum(found["sites"][a] != planted["sites"][b]
                      for a, b in zip(predicted_tokens, planted_letters, strict=True))
    exact_deck = found["q"] == planted["q"]
    exact_move = found["separator_row"] == planted["separator_row"]
    exact_text = correct == len(planted_letters)
    return dict(legal_key=True, reencrypted_messages=replays, exact_key_class=exact_deck and exact_move and differences == 0,
                exact_anonymous_plaintext=exact_text, after_global_renaming_correct=correct,
                plaintext_characters=len(planted_letters), reader_trace_differences=differences,
                deck_exact=exact_deck, move_exact=exact_move, names_supplied=0)


def stage2():
    from statistics import median

    deadline = begin(2)
    assert read(OUT / "STAGE1_FINAL.json")["status"] == "COMPLETE"
    protocol = freeze()
    checkpoint("STAGE2_FREEZE", status="FROZEN_BEFORE_ORACLE_PACKET_PREPARATION", protocol=protocol)
    truths = {tag: truth_for(tag) for tag in PLANTS}
    eligible = set(PLANTS)
    controls_ok = True
    rungs = {}
    complete = {"KEY", "KEYLESS", "CAPPED"}
    for k in RUNGS:
        name = f"k{k:02d}"
        if not eligible:
            break
        checkpoint(f"LADDER_{name.upper()}_START", status="START", eligible=sorted(eligible))
        paths = {tag: case_path(name, tag, with_sites(retained(tag), supplied(truths[tag], k)))
                 for tag in PLANTS if tag in eligible}
        paths.update({f"wrong-{tag}": case_path(name, f"wrong-{tag}",
                                              with_sites(retained(tag), shifted(truths[tag], k, tag)))
                      for tag in DONORS})
        rows = run(paths, "solve", 600, deadline, stage=name)
        sealed = checkpoint(f"LADDER_{name.upper()}_SEALED", status="SEALED_BEFORE_GRADE", cases=rows)
        graded = {tag: row | grade(row, truths.get(tag)) for tag, row in rows.items()}
        controls_ok = controls_ok and all(graded[f"wrong-{tag}"]["status"] == "KEYLESS" for tag in DONORS)
        count = sum(bool(graded.get(tag, {}).get("exact_key_class")) for tag in PLANTS)
        rungs[str(k)] = dict(exact_count=count, cases=graded, sealed_utc=sealed["utc"])
        checkpoint(f"LADDER_{name.upper()}", status="GRADED", **rungs[str(k)])
        eligible = {tag for tag in eligible if rows[tag]["status"] in complete - {"CAPPED"}}

    candidates = [k for k in (1, 3) if rungs.get(str(k), {}).get("exact_count", 0) >= 3]
    projected = None
    wrong_median = None
    timing = {}
    selected = min(candidates, default=None)
    if controls_ok and selected is not None:
        checkpoint("PRICING_START", status="START", k=selected)
        stage1_cases = read(OUT / "STAGE1_FINAL.json")["cases"]
        paths = {}
        for tag in PLANTS:
            planted = set(canonical_positions(truths[tag]))
            candidates = [c for c in banks_from_probe(stage1_cases[tag]["probe"]).cubes(selected) if not set(c) <= planted]
            rng = Random(f"{SEED}/price/{selected}/{tag}")
            for i, cube in enumerate(rng.sample(candidates, 2), 1):
                label = f"{tag}-{i}"
                paths[label] = case_path("pricing", label, with_sites(retained(tag), cube))
        rows = run(paths, "solve", 600, deadline, stage="pricing")
        checkpoint("PRICING_SEALED", status="SEALED", cases=rows)
        timing = {tag: row | grade(row) for tag, row in rows.items()}
        if all(row["status"] == "KEYLESS" for row in timing.values()):
            wrong_median = median(row["cpu_seconds"] for row in timing.values())
            projected = {tag: wrong_median * stage1_cases[tag]["legal_k_subsets"][str(selected)] for tag in PLANTS}
    lowest = {tag: min((int(k) for k, rung in rungs.items()
                        if rung["cases"].get(tag, {}).get("exact_key_class")), default=None) for tag in PLANTS}
    incomplete = any(row["status"] not in complete for rung in rungs.values() for row in rung["cases"].values())
    passed = not incomplete and controls_ok and projected is not None
    return checkpoint("STAGE2", status="PASS" if passed else ("INCOMPLETE" if incomplete else "FAIL"),
                      rungs=rungs, controls_keyless=controls_ok, lowest_read=lowest, chosen_k=selected,
                      wrong_cube_timing=timing, wrong_cube_median_cpu_seconds=wrong_median,
                      projected_cpu_seconds=projected)


def stage3():
    deadline = begin(3)
    gate = read(OUT / "STAGE2.json")
    if gate["status"] != "PASS":
        checkpoint("STAGE3", status="GATED", reason="Gate S did not pass",
                   projected_cpu_seconds=gate["projected_cpu_seconds"], fresh_packets_generated=0)
        return
    projected = gate["projected_cpu_seconds"]
    if max(projected.values()) > 3000:
        checkpoint("STAGE3", status="LONG_JOB_PROPOSAL_ONLY", reason="Projected cost exceeds 3000 CPU s",
                   projected_cpu_seconds=projected, fresh_packets_generated=0)
        return

    from wc2048_sheets import Lexicon, draw_key, draw_source, shuffled
    from wj1969_cases import packet
    from wl2011_cases import source_parts

    protocol = read(OUT / "FREEZE.json")
    layout = read(ROOT / verify(protocol["geometry"])["path"])
    parts = source_parts(layout)
    root = protocol["fresh"]["root_seed"]
    truths, paths, draws = {}, {}, {}

    def check():
        if awake() >= deadline:
            raise TimeoutError("Stage 3 awake deadline")

    for tag in DONORS:
        label = "EN-fresh" if tag.startswith("EN") else "FI-fresh"
        book = ROOT / verify(protocol["fresh"]["books"][tag])["path"]
        max_word = 12 if label == "EN-fresh" else 16
        text, draws[label] = draw_source(layout, Lexicon(book, max_word), parts, root, label, max_word, check)
        cipher, truths[label], retries = draw_key(layout, text, root, label, check)
        draws[label]["move_retries"] = retries
        paths[label] = case_path("fresh", label, packet(cipher, text, 0, layout["windows"]))
        if label == "FI-fresh":
            mixed, draws["shuffle"] = shuffled(layout, cipher, root, "fresh/shuffle", check)
            paths["shuffle"] = case_path("fresh", "shuffle", packet(mixed, text, 0, layout["windows"]))
    checkpoint("FRESH_PACKETS", status="FROZEN", cases={tag: pin(path) for tag, path in paths.items()}, draws=draws)
    k = gate["chosen_k"]
    rows = run(paths, "split", 3000, deadline, ("--k", k, "--seconds", 2995), stage="fresh")
    checkpoint("FRESH_SEALED", status="SEALED_BEFORE_GRADING", cases=rows)
    evaluator = WORK / "fresh-evaluator"
    evaluator.mkdir()
    graded = {}
    for tag, row in rows.items():
        truth = truths.get(tag)
        if truth:
            write(evaluator / f"{tag}-answer.json", truth)
        graded[tag] = row | grade(row, truth)
    passed = all(graded[tag].get("exact_anonymous_plaintext") for tag in truths) and graded["shuffle"]["status"] == "KEYLESS"
    checkpoint("STAGE3", status="PASS" if passed else "FAIL", projected_cpu_seconds=projected,
               fresh_packets_generated=3, cases=graded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "ranks", "2", "3"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "START.json").exists():
        write(OUT / "START.json", start())
    environment(WORK / "tmp")
    interruptible()
    {"0": stage0, "1": stage1, "ranks": finish_ranks, "2": stage2, "3": stage3}[args.stage]()


if __name__ == "__main__":
    main()
