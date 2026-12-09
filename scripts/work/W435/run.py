"""Run the W435 schedule and accept only independently checked results."""

import argparse
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import combinations, pairwise, product
from time import perf_counter

from prepare import GEN, HOME, OLD, OUT, ROOT
import support
from calibrate import as_packet
from guarded import engine, model_holds, proof_lines
from onehot import decode, encode, independent_base, replay
from repair import Restoration, boundary, fixed_memberships, masks
from support import ANCHOR, clause_set, complete_witness, cpu, load, prefix_check, rows, save, sha, sha_formula
from pysat.solvers import Minisat22
from w435_grades import ARMS, PHASES, decision, stats

SEARCH_CAP = 4200
REPLAY_CAP = 650


def clock():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def literal(frame, chart):
    for row in frame.values():
        legal = False
        for path in product(range(3), repeat=len(row) + 1):
            if all(
                all(sum(chart[g] == c for g in word) == 1 + (a == c) - (b == c)
                    for c in range(3))
                for (_, word), (a, b) in zip(row, pairwise(path), strict=True)
            ):
                legal = True
                break
        if not legal:
            return False
    return True


def linked_case():
    labels = (0, 1, 2, 3, 4, ANCHOR)
    planted = dict(zip(labels, (1, 2, 1, 0, 2, 0), strict=True))
    edges = [(ANCHOR, 0), (0, 1), (ANCHOR, 1), (2, 3), (2, 4), (3, 4)]
    late = {f"0:{i}": ((3 * i, (a, b, a)),) for i, (a, b) in enumerate(edges)}
    new = (18, (0, 2, 0))
    target = {**late, "0:6": (new,)}
    assert literal(late, planted) and not literal(target, planted)
    base, _, flags, _ = encode(target, labels)
    expected = []
    with Minisat22(bootstrap_with=base) as solver:
        for release in masks(target, [new]):
            works = solver.solve(assumptions=fixed_memberships(flags, planted, release))
            expected.append(works)
        assert solver.solve()
    assert expected == [False, False, True]

    palette = (0, 1, 2, ANCHOR)
    clique = {
        f"0:{i}": ((3 * i, (a, b, a)),)
        for i, (a, b) in enumerate(combinations(palette, 2))
    }
    primary, top, *_ = encode(clique, palette)
    rebuilt, checked_top = independent_base(clique, palette)
    assert top == checked_top and clause_set(primary) == clause_set(rebuilt)
    assert not any(literal(clique, dict(zip(palette, (*tail, 0), strict=True)))
                   for tail in product(range(3), repeat=3))
    proof = GEN / "tiny_unrestricted.rup"
    with engine(primary) as solver:
        assert not solver.solve()
        proof.write_text("\n".join(proof_lines(solver)) + "\n")
    checked = support.check_rup(rebuilt, top, proof, 4, "tiny_unrestricted")
    assert checked["status"] == "UNSAT"
    return {"boundary_then_two_expansions": expected, "unrestricted": True,
            "clique_proof": checked}


def qualify():
    start = cpu()
    labels = (0, 1, 2, ANCHOR)
    charts = [dict(zip(labels, (*tail, 0), strict=True)) for tail in product(range(3), repeat=3)
              if {0, *tail} == {0, 1, 2}]
    checks = Counter()
    damaged = None
    for length in (3, 6):
        for word in product(labels, repeat=length):
            if any(a == b for a, b in pairwise(word)):
                continue
            for phase in PHASES:
                target = rows(((word,),), phase, 0)
                late = rows(((word,),), phase, phase + 1)
                primary, top, flags, states = encode(target, labels)
                rebuilt, size = independent_base(target, labels)
                assert top == size and clause_set(primary) == clause_set(rebuilt)
                guard = Restoration(target, labels)
                expected_target = [literal(target, chart) for chart in charts]
                expected_late = [literal(late, chart) for chart in charts]
                with Minisat22(bootstrap_with=primary) as global_solver, Minisat22(
                    bootstrap_with=guard.formula.clauses
                ) as guarded:
                    for chart, full, suffix in zip(charts, expected_target, expected_late, strict=True):
                        fixed = fixed_memberships(flags, chart, set())
                        assert global_solver.solve(assumptions=fixed) == full
                        assert guarded.solve(assumptions=[*guard.units(target), *fixed]) == full
                        assert guarded.solve(assumptions=[*guard.units(late), *fixed]) == suffix
                        checks["fixed_assignments"] += 1
                        if late and suffix and not full and any(expected_target):
                            checks["legal_late_charts_requiring_change"] += 1
                    assert global_solver.solve() == any(expected_target)
                    assert guarded.solve(assumptions=guard.units(late)) == any(expected_late)
                    checks["tiny_phase_settings"] += 1
                    if late:
                        wrongly_fixed = next((chart for chart, full, suffix in zip(
                            charts, expected_target, expected_late, strict=True
                        ) if suffix and not full), None)
                        if wrongly_fixed is not None:
                            added = [entry for _, entry in boundary(target, late)]
                            for release in masks(target, added):
                                expected = any(ok and all(
                                    chart[g] == wrongly_fixed[g] for g in labels if g not in release
                                ) for chart, ok in zip(charts, expected_target, strict=True))
                                fixed = fixed_memberships(flags, wrongly_fixed, release)
                                assert global_solver.solve(assumptions=fixed) == expected
                                assert guarded.solve(assumptions=[*guard.units(target), *fixed]) == expected
                                checks["release_masks"] += 1
                                if any(expected_target) and not expected:
                                    checks["local_contradictions_with_global_witness"] += 1
                    if damaged is None and target and any(expected_target):
                        assert global_solver.solve()
                        witness = decode(global_solver.get_model(), flags, states)
                        complete_witness(target, witness, labels)
                        path = next(iter(witness["states"].values()))
                        path[-1] = (path[-1] + 1) % 3
                        try:
                            prefix_check(target, witness)
                        except AssertionError:
                            pass
                        else:
                            raise AssertionError("corrupted row state passed prefix replay")
                        try:
                            replay(target, witness["chart"], witness["states"], labels, ANCHOR)
                        except ValueError:
                            pass
                        else:
                            raise AssertionError("corrupted row state passed transition replay")
                        damaged = "rejected by both replay routes"
    assert checks["legal_late_charts_requiring_change"] > 0 and damaged
    linked = linked_case()
    return {**checks, "corrupted_witness": damaged, "linked_rows": linked,
            "cpu_seconds": cpu() - start}


def schedules(original, supplied):
    nulls = {
        arm: [ticket for ticket, state in original[f"{arm}_62"].items() if state == "UNKNOWN"][:4]
        for arm in ARMS
    }
    assert all(len(menu) == 4 for menu in nulls.values())
    original_null_order = [(ticket, phase)
                           for pair in zip(*(nulls[arm] for arm in ARMS), strict=True)
                           for ticket in pair for phase in PHASES]
    positives = [(ticket, source["phase"]) for ticket, source in sorted(supplied.items())]
    return positives + original_null_order, original_null_order + positives


def replay_result(candidate, physical, child_path, allowance):
    start = cpu()
    answer = {"status": "UNKNOWN"}
    status = candidate["status"]
    if status in ("SAT_CANDIDATE", "UNSAT_CANDIDATE"):
        ticket, phase = candidate["packet"], candidate["phase"]
        if status == "SAT_CANDIDATE":
            if allowance < 0.02:
                return {"status": "UNKNOWN", "reason": "aggregate replay cap",
                        "replay_cpu_seconds": 0.0}
            target = rows(physical[ticket], phase, 62)
            if not candidate.get("original_physical_cnf_checked"):
                base, _ = independent_base(target)
                assert candidate["formula_sha256"] == sha_formula(base)
                model_holds(base, (), candidate["model"])
            witness = candidate["witness"]
            witness_result = complete_witness(target, witness)
            path = OUT / f"{ticket}_p{phase}_witness.json"
            save(path, {"packet": ticket, "phase": phase, "cutoff": 62, **witness})
            digest = sha(path)
            sealed = load(path)
            assert sha(path) == digest
            assert complete_witness(target, sealed) == witness_result
            answer.update(status="SAT", replay=witness_result, witness=path.name, witness_sha256=digest)
        else:
            assert candidate["trace"][-1]["stage"] == "target_unrestricted"
            assert candidate["trace"][-1]["fixed_memberships"] == []
            proof = child_path.with_suffix(".rup.gz")
            assert proof.name == candidate["proof"]
            answer.update(proof=proof.name, proof_sha256=candidate["proof_sha256"],
                          proof_bytes=proof.stat().st_size)
            if allowance >= 2.5:
                assert sha(proof) == candidate["proof_sha256"]
                target = rows(physical[ticket], phase, 62)
                base, top = independent_base(target)
                assert candidate["formula_sha256"] == sha_formula(base)
                checked = support.check_rup(base, top, proof,
                                            min(75, allowance - (cpu() - start)), child_path.stem)
                answer.update(status=checked["status"], reason=checked.get("reason"),
                              replay=checked)
            else:
                answer["reason"] = "aggregate replay cap"
    return {**answer, "replay_cpu_seconds": cpu() - start}


def call_phase(ticket, phase, retry, limit):
    child_path = GEN / f"{ticket}_p{phase}_pass{retry}.json"
    assert not child_path.exists()
    started = perf_counter()
    command = [sys.executable, "-B", str(HOME / "repair.py"), ticket, str(phase), str(retry), str(limit)]
    try:
        completed = subprocess.run(command, capture_output=True, text=True, timeout=220)
    except subprocess.TimeoutExpired:
        candidate = load(child_path) if child_path.exists() else {"trace": []}
        candidate.update(status="UNKNOWN", reason="phase process wall cap")
        return candidate, child_path, perf_counter() - started
    candidate = load(child_path) if child_path.exists() else {"status": "UNKNOWN", "trace": []}
    if completed.returncode != 0:
        if completed.returncode not in (-9, -24):
            raise RuntimeError(f"{ticket}/{phase} worker failed: {completed.stderr}")
        candidate["status"] = "UNKNOWN"
        candidate["reason"] = "phase process CPU cap"
    assert candidate.get("packet", ticket) == ticket and candidate.get("phase", phase) == phase
    return candidate, child_path, perf_counter() - started


def run(stop_before, prior_cpu_allowance, resume=False):
    start, wall = cpu(), perf_counter()
    support.GEN, support.CHECKER = GEN, GEN / "root_rup"
    tempfile.tempdir = str(GEN)
    run_path = OUT / "campaign.json"
    assert run_path.exists() == resume
    preflight = load(OUT / "preflight.json")
    physical_path = GEN / "physical_packets.json"
    assert sha(physical_path) == preflight["physical_sha256"]
    physical = {ticket: as_packet(packet) for ticket, packet in load(physical_path).items()}
    assert sha(GEN / "supplied_histories.json") == preflight["supplied_sha256"]
    supplied = load(GEN / "supplied_histories.json")
    old = load(OLD / "summary.json")
    phases = {(r["packet"], r["phase"]): r["status"] for r in old["phase_outcomes"] if r["cutoff"] == 62}
    assert len(phases) == 120
    first, revisit = schedules(old["final_packet_status"], supplied)
    assert all(phases[ticket, phase] == "UNKNOWN"
               for ticket, phase in first if not ticket.startswith("positive_"))
    if resume:
        result = load(run_path)
        assert result["state"] == "running"
        assert result["first_schedule"] == [list(key) for key in first]
        assert result["revisit_schedule"] == [list(key) for key in revisit]
        search_setup = result["search_preflight_cpu_seconds"] + prior_cpu_allowance
        previous_replay = result["replay_cpu_seconds"]
        previous_wall = result["wall_seconds"]
        for key in phases:
            ticket, phase = key
            phases[key] = result["phase_status"][f"{ticket}:{phase}"]
        result.setdefault("resume_utc", []).append(clock())
    else:
        subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                        str(ROOT / "scripts/work/W415/chart_walk.cpp"), "-o", str(GEN / "chart_walk")],
                       check=True)
        result = {"qualification": qualify(), "first_schedule": first, "revisit_schedule": revisit,
                  "records": [], "started_utc": clock(), "state": "running"}
        search_setup = preflight["cpu_seconds"] + prior_cpu_allowance
        previous_replay = previous_wall = 0.0
    replay_seconds = previous_replay
    attempted = {(r["packet"], r["phase"], r["pass"]) for r in result["records"]}

    def search_used():
        return search_setup + cpu() - start - (replay_seconds - previous_replay)

    def checkpoint():
        result.update(
            search_preflight_cpu_seconds=search_used(), replay_cpu_seconds=replay_seconds,
            wall_seconds=previous_wall + perf_counter() - wall, updated_utc=clock(),
            arms=stats(phases), phase_status={f"{t}:{p}": v for (t, p), v in sorted(phases.items())},
        )
        save(run_path, result)

    checkpoint()
    print("Qualification:", result["qualification"], flush=True)
    for retry in range(8):
        if retry and all(phases[key] != "UNKNOWN" for key in revisit):
            result["state"] = "reserved panel-phase menu fully decided"
            break
        for ticket, phase in first if retry == 0 else revisit:
            if decision(stats(phases)) != "open":
                result["state"] = decision(stats(phases))
                break
            if clock() >= stop_before:
                result["state"] = "wall closeout reserve"
                break
            if (ticket, phase, retry) in attempted or (retry and phases[ticket, phase] != "UNKNOWN"):
                continue
            limit = min(75, int(SEARCH_CAP - search_used()) - 4)
            if limit < 10:
                result["state"] = "search/preflight CPU cap"
                break
            before = cpu()
            candidate, path, elapsed = call_phase(ticket, phase, retry, limit)
            search = cpu() - before
            before_replay = cpu()
            replay_reserve = 0.02 if resume else 0.5
            checked = replay_result(candidate, physical, path, REPLAY_CAP - replay_seconds - replay_reserve)
            replay_seconds += cpu() - before_replay
            if checked["status"] != "UNKNOWN":
                previous = phases[ticket, phase]
                assert previous in ("UNKNOWN", checked["status"])
                phases[ticket, phase] = checked["status"]
            trace = candidate["trace"]
            exact = next((item for item in trace if item["stage"] == "target_unrestricted"), None)
            target_calls = [item for item in trace if item["stage"].startswith("target_")]
            result["records"].append({
                "packet": ticket, "phase": phase, "pass": retry, "search_cpu_seconds": search,
                "phase_limit": limit, "phase_wall_seconds": elapsed,
                "worker_status": candidate["status"], "source": candidate.get("source"),
                "target_attempts": len(target_calls), "restored": len(candidate.get("restored", [])),
                "boundary_triplets": len(candidate.get("initial_boundary", [])),
                "unrestricted": exact["status"] if exact else (
                    "UNKNOWN" if "membership_assumptions_at_last_target" in candidate else None
                ),
                "scoped_unsat": sum(t["status"] == "UNSAT" and bool(t["fixed_memberships"]) for t in trace),
                "trace_sha256": sha(path) if path.exists() else None,
                "trace": path.name if path.exists() else None,
                "formula_sha256": candidate.get("formula_sha256"), "walk": candidate.get("walk"),
                "worker_reason": candidate.get("reason"), **checked,
            })
            checkpoint()
            print(ticket, phase, "pass", retry, checked["status"], f"{search:.2f} CPU s",
                  "restored", result["records"][-1]["restored"],
                  "unrestricted", result["records"][-1]["unrestricted"], flush=True)
        if result["state"] != "running":
            break
    if result["state"] == "running":
        result["state"] = "fixed revisit sweep ceiling"
    checkpoint()
    print("Campaign:", result["state"], result["arms"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--stop-before", required=True, help="UTC time reserved for writeup")
    parser.add_argument("--prior-cpu-allowance", type=float, default=0,
                        help="previously charged search/setup CPU seconds")
    parser.add_argument("--resume", action="store_true", help="continue completed phase receipts in place")
    settings = parser.parse_args()
    run(settings.stop_before, settings.prior_cpu_allowance, settings.resume)
