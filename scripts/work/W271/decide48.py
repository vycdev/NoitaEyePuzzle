"""Decide five coupled projections and save checkable 48-site certificates."""

from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import os
import resource
import sys
import time

from geometry import (BULK, CELL_SECONDS, CUT_CAP, LENGTHS, MENU, ORIGIN_SECONDS,
                      PROJECTION_SECONDS, RESULTS, archived_cuts, confirm_archive, first_conflict,
                      frame, independent_premises, origin_search, prior, proof_files, read_json,
                      setup, validate_cuts, w251, w251_run, write_receipt)
from membership import (Glucose4, Membership, Premises, build_formula, inspect_member, model_member,
                        replay_cnf, solve, try_exact_branch)
from qualification import qualify

cpu = w251_run.cpu
MAX_TRACE_BYTES = 80_000_000


def projection(ticks, caps, native, stack, deadline, receipt):
    model = Membership(ticks, LENGTHS, native, stack, deadline)
    prior.complete_rows(model, caps, receipt)
    cliques = model.clique_rows(caps)
    lifted = sorted(key for key in model.extra if key[0] == "quartet_block")
    keys = model.initial_rows(caps) + cliques
    return model, keys, cliques + lifted


def add_cut(model, formula, solver, keys, caps, key):
    keys.append(key)
    model.extra.add(key)
    before = len(formula.clauses)
    formula.append_row(model.coefficients(key, caps))
    solver.append_formula(formula.clauses[before:])


def select(model, caps, keys, engines, extra, labels, times, five, archive, deadline, receipt,
           checkpoint):
    indices = {label: row for row, label in enumerate(labels)}
    hint = prior.read("split_0")
    if hint["status"] != prior.SURVIVOR or hint["frame_sha256"] != receipt["frame_sha256"]:
        raise ValueError("Archived phase preference uses an unrelated demand frame")
    warm = [set(group) for group in hint["witness"]]
    phases = [(group * len(labels) + index + 1) * (1 if label in warm[group] else -1)
              for group in range(2) for index, label in enumerate(labels)]
    formula = build_formula(model, keys, caps)
    cuts = {}
    receipt["base"] = {"rows": len(keys), "variables": formula.top, "clauses": len(formula.clauses)}
    with Glucose4(bootstrap_with=formula.clauses, with_proof=True) as solver:
        solver.set_phases(phases)
        sat, rounds = solve(solver, deadline)
        receipt["initial_selector"] = {"sat": sat, "chunks": rounds}
        if sat:
            members = model_member(solver, len(labels))
            initial_checks = inspect_member(members, LENGTHS, caps, engines, extra, deadline)
            receipt["initial_selector"].update(
                checks=initial_checks, membership=[[labels[x] for x in group] for group in members]
            )
            cuts, archive_checks = confirm_archive(engines, indices, archive)
            receipt["archive"] = archive_checks
            for key in cuts:
                add_cut(model, formula, solver, keys, caps, key)
            if cuts:
                sat, rounds = solve(solver, deadline)
        checkpoint()
        for ordinal in range(CUT_CAP + 1):
            if not sat:
                receipt["terminal_selector"] = {"sat": False, "chunks": rounds,
                                                "stats": solver.accum_stats()}
                if os.fstat(solver.prfile.fileno()).st_size > MAX_TRACE_BYTES:
                    return cuts, formula, None, "Solver proof exceeds 80 MB", None
                return cuts, formula, solver.get_proof(), None, None
            members = model_member(solver, len(labels))
            options = tuple(tuple(labels[x] for x in group) for group in members)
            checks = inspect_member(members, LENGTHS, caps, engines, [*extra, *cuts], deadline)
            row = {"ordinal": ordinal + 1, "membership": options, "checks": checks,
                   "chunks": rounds, "status": "SWEEP_PENDING"}
            receipt["candidates"].append(row)
            checkpoint()
            key, sweeps = first_conflict(five, times, labels, members, engines, deadline)
            row["sweeps"] = sweeps
            if key is None:
                row["status"] = "FIVE_LABEL_SURVIVOR"
                receipt["terminal_selector"] = {"sat": True, "chunks": rounds,
                                                "stats": solver.accum_stats()}
                return cuts, formula, None, None, options
            if key in cuts:
                raise ValueError("Selector ignored an already included cut")
            _, group, *chosen = key
            actual = [labels[x] for x in chosen]
            cover = engines[group].cover(tuple(chosen))
            report = {"length": LENGTHS[group], "ceiling": caps[group], "labels": actual,
                      "covers": [{"labels": actual, **cover}]}
            row.update(status="QUINTUPLET_INCOMPATIBLE", conflict=report, added=ordinal < CUT_CAP)
            if ordinal == CUT_CAP:
                receipt["terminal_selector"] = {"sat": True, "chunks": rounds,
                                                "stats": solver.accum_stats()}
                checkpoint()
                return cuts, formula, None, "Twelve new cuts used; final member fails a further quintuplet", None
            cuts[key] = report
            add_cut(model, formula, solver, keys, caps, key)
            checkpoint()
            sat, rounds = solve(solver, deadline)
    raise RuntimeError("Membership stage did not report its terminal state")


def check_proof(index, caps, model, keys, engines, cuts, formula, raw, receipt, times, labels,
                checker, deadline):
    premise_audit = independent_premises(times, labels, caps, engines, cuts, model, keys, deadline - 3)
    rebuilt = build_formula(model, keys, caps)
    if rebuilt.top != formula.top or rebuilt.clauses != formula.clauses:
        raise ValueError("Regenerated base CNF differs from the solver's incremental clauses")
    cnf = BULK / f"split_{index}.cnf"
    proof_files.write_cnf(cnf, rebuilt.clauses, rebuilt.top)
    if raw is not None:
        lines = [line for line in raw if not line.startswith("d ")]
        try:
            rup = replay_cnf(rebuilt.clauses, raw, rebuilt.top, deadline - 2)
            result_size = sum(len(line) + 1 for line in lines)
            location = RESULTS if result_size < 850_000 else BULK
            proof = location / f"split_{index}.rup"
            proof_files.write_rup(proof, lines)
            audit = proof_files.run_checker(checker, cnf, proof,
                                            timeout=min(45, prior.guard(deadline)))
            if (not rup["empty_clause"] or audit["additions"] != rup["rup_additions"]
                    or not audit["proof_indices"] or audit["proof_indices"][-1] != len(lines) - 1):
                raise ValueError("Independent proof replays disagree on the complete proof")
        except (ValueError, TimeoutError) as error:
            if "proof" in locals():
                proof.unlink()
            receipt["rup_failure"] = str(error)
        else:
            return {"method": "RUP", "premises": premise_audit, "cnf": proof_files.file_pin(cnf),
                    "proof": {"name": proof.name, "storage": location.name,
                              "compact": location == RESULTS, **proof_files.file_pin(proof)},
                    "clauses": len(rebuilt.clauses), "variables": rebuilt.top, **rup,
                    "standalone_base_slice": len(audit["premise_indices"]),
                    "standalone_proof_slice": len(audit["proof_indices"])}
    access = Premises(times, labels, caps, engines, cuts, deadline - 3)
    proof, counts, stats = try_exact_branch(model, caps, access, deadline - 3)
    # Replay from a second instance with all cuts checked again as literal
    # origin covers. The proof makes no use of floating point values.
    validate_cuts(cuts, engines, labels)
    independent = Premises(times, labels, caps, engines, cuts, deadline - 2)
    replayed = Counter()
    independent.verify(proof, {}, replayed)
    if dict(replayed) != counts:
        raise ValueError("Exact integer replay changed the leaf census")
    trace = w251_run.save_proof(f"split_{index}_weighted.json", proof)
    return {"method": "integer weighted branches", "premises": premise_audit,
            "cnf": proof_files.file_pin(cnf), "proof": trace, "leaves": counts, "search": stats}


def screen(index, times, traces, panels, digest, libraries):
    native, literal, five, supports, alternate, checker = libraries
    begin, wall = cpu(), time.monotonic()
    projection_deadline = time.process_time() + PROJECTION_SECONDS - 5
    caps = MENU[index]
    labels = sorted(times)
    ticks = [times[label] for label in labels]
    receipt = {"index": index, "split": index, "status": "UNKNOWN", "ceilings": [10, *caps],
               "frame_sha256": digest, "cut_cap": CUT_CAP, "candidates": [],
               "aggregate_cpu_cap": CELL_SECONDS}

    def checkpoint():
        write_receipt(f"split_{index}", receipt)

    try:
        with ExitStack() as stack:
            engines = [stack.enter_context(w251.LiteralOrigins(literal, ticks, length, cap))
                       for length, cap in zip(LENGTHS, caps, strict=True)]
            model, keys, extra = projection(ticks, caps, native, stack, projection_deadline,
                                            receipt)
            # Report the generated family sizes from the actual formula.
            receipt["projection_rows"] = dict(Counter(key[0] for key in keys))
            cuts, formula, raw, cause, member = select(
                model, caps, keys, engines, extra, labels, times, five, archived_cuts(),
                projection_deadline, receipt, checkpoint
            )
            receipt["projection_cpu_seconds"] = cpu() - begin
            if member is not None:
                # The origin reserve is independent of projection time saved.
                allowance = min(ORIGIN_SECONDS, CELL_SECONDS - (cpu() - begin))
                result = origin_search(times, traces, panels, member, caps, supports, alternate,
                                       time.process_time() + allowance - 2)
                receipt["simultaneous"] = result
                if result["status"] == "FEASIBLE_48":
                    receipt["status"] = result["status"]
                else:
                    receipt["reason"] = result["status"] + " on the selected membership"
            elif receipt.get("terminal_selector", {}).get("sat") is False:
                receipt["certificate"] = check_proof(
                    index, caps, model, keys, engines, cuts, formula, raw, receipt, times, labels,
                    checker, time.process_time() + CELL_SECONDS - (cpu() - begin) - 5
                )
                receipt["status"] = "EXCLUDED_SPLIT"
            else:
                receipt["reason"] = cause or "Selector did not produce an accepted decision"
    except (TimeoutError, RecursionError) as error:
        receipt["reason"] = str(error)
    receipt.update(cpu_seconds=cpu() - begin, wall_seconds=time.monotonic() - wall,
                   utc=prior.placement.stamp())
    if receipt["cpu_seconds"] > CELL_SECONDS:
        receipt["overrun_status"] = receipt["status"]
        receipt["status"] = "UNKNOWN"
        receipt["reason"] = "Aggregate CPU ceiling exceeded"
    checkpoint()
    print(f"{[10, *caps]} {receipt['status']} {receipt['cpu_seconds']:.2f} CPU s", flush=True)
    return receipt


def main():
    if sys.argv[1:] not in ([], ["qualify"]):
        raise SystemExit("usage: decide48.py [qualify]")
    RESULTS.mkdir(parents=True, exist_ok=True)
    BULK.mkdir(parents=True, exist_ok=True)
    resource.setrlimit(resource.RLIMIT_CPU, (2400, 2400))
    began, wall = cpu(), time.monotonic()
    libraries = setup()
    qualification = qualify(libraries)
    qualification.update(cpu_seconds=cpu() - began, wall_seconds=time.monotonic() - wall,
                         utc=prior.placement.stamp())
    write_receipt("qualification", qualification)
    print(f"Qualified in {qualification['cpu_seconds']:.2f} CPU s", flush=True)
    if sys.argv[1:]:
        return
    times, traces, panels, digest = frame()
    report = {"frame_sha256": digest, "labels": len(times), "suffix_lengths": list(map(len, panels)),
              "events": sum(map(len, panels)), "checked_inverse_tape_events": sum(map(len, traces)),
              "tested": []}
    for index, caps in enumerate(MENU):
        row = screen(index, times, traces, panels, digest, libraries)
        report["tested"].append({"index": index, "ceilings": [10, *caps], "status": row["status"],
                                 "cpu_seconds": row["cpu_seconds"]})
        if row["status"] == "FEASIBLE_48":
            break
    report["open"] = [row["ceilings"] for row in report["tested"] if row["status"] == "UNKNOWN"]
    states = {row["status"] for row in report["tested"]}
    report["decision"] = ("ATTAINS_48" if "FEASIBLE_48" in states else
                          "FLOOR_49" if states == {"EXCLUDED_SPLIT"} else "FLOOR_48")
    report.update(cpu_seconds=cpu() - began, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    write_receipt("frontier", report)


if __name__ == "__main__":
    main()
