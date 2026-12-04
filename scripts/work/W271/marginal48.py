"""Exact one-cycle supports after proof-carrying anchor restrictions."""

from contextlib import ExitStack
import ctypes
from itertools import combinations
from math import comb
import os
from pathlib import Path
import subprocess
import sys
import time

from decide48 import MAX_TRACE_BYTES, cpu, projection
from geometry import (BULK, HOLD, LENGTHS, MENU, PROJECTION_SECONDS, RESULTS, frame,
                      independent_premises, prior, proof_files, read_json, read_sites, replay_sites,
                      same_projection, setup, w251, write_receipt)
from membership import Glucose4, build_formula, replay_cnf, solve
from qualification import TICKS, TINY_LENGTHS, exhaustive_menu
from replay48 import open_orbits, restore_cuts


def load_engine(build=True):
    source = Path(__file__).with_name("marginal_supports.cpp")
    target = BULK / "marginal_supports.dylib"
    if build:
        subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17", "-dynamiclib",
                        str(source), "-o", str(target)], check=True)
    routine = ctypes.CDLL(str(target)).marginal_supports
    routine.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                        ctypes.POINTER(ctypes.c_uint64), ctypes.c_int, ctypes.c_double,
                        ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_int)]
    routine.restype = ctypes.c_int
    return routine


class MarginalSupports:
    def __init__(self, ticks, length, routine):
        self.length = length
        self.residues = [{tick % length for tick in demand} for demand in ticks]
        self.bits = (ctypes.c_uint64 * len(ticks))(
            *(sum(1 << site for site in row) for row in self.residues)
        )
        self.routine = routine

    def anchor(self, index, cap, direction, seconds):
        sites = len(self.residues[index])
        total = comb(self.length - sites, cap - sites) if sites <= cap else 0
        counts = (ctypes.c_uint64 * 2)()
        solution = (ctypes.c_int * self.length)()
        result = self.routine(self.length, len(self.residues), cap, index, self.bits, direction,
                              seconds, counts, solution)
        status = {-1: "UNKNOWN", 0: "EXHAUSTED", 1: "MARGINAL_WITNESS"}[result]
        row = {"anchor_rank": index, "status": status, "supports": counts[0], "possible_supports": total,
               "built_graphs": counts[1]}
        if status == "EXHAUSTED" and counts[0] != total:
            raise ValueError("Support exhaustion omitted some anchored supports")
        if status == "MARGINAL_WITNESS":
            order = list(solution)
            if (order[0] != index or any(not index < label < len(self.residues) for label in order[1:])
                    or len(set(order)) != self.length):
                raise ValueError("Marginal assignment violates anchored membership")
            use = {(residue + origin) % self.length
                   for origin, label in enumerate(order) for residue in self.residues[label]}
            if len(use) > cap:
                raise ValueError("Marginal matching exceeds the read support")
            row.update(order=order, used_sites=sorted(use))
        return row

    def traverse(self, prefix, cap, direction, deadline):
        rows = []
        for index in range(prefix):
            if time.process_time() >= deadline:
                return {"status": "UNKNOWN", "anchors": rows, "next_anchor_rank": index}
            row = self.anchor(index, cap, direction, max(0.01, deadline - time.process_time()))
            rows.append(row)
            if row["status"] != "EXHAUSTED":
                return {"status": row["status"], "anchors": rows}
        return {"status": "EXHAUSTED", "anchors": rows}


def ranking(labels, demands, length):
    return sorted(labels, key=lambda x: (-len({tick % length for tick in demands[x]}), x))


def qualification(routine):
    widths = exhaustive_menu(TICKS, TINY_LENGTHS)
    rows = []
    for period, minima, caps in zip(TINY_LENGTHS, widths, ((0, 5, 6, 7), (0, 1, 2)), strict=True):
        order = ranking(range(len(TICKS)), TICKS, period)
        chosen = MarginalSupports([TICKS[x] for x in order], period, routine)
        cases = 0
        positives = 0
        empty_prefix = chosen.traverse(0, caps[0], 0, time.process_time() + 1)
        if empty_prefix != {"status": "EXHAUSTED", "anchors": []}:
            raise ValueError("Empty anchor domain did not exhaust")
        for cap in caps:
            for rank in range(len(order) - period + 1):
                expected = any(minima[tuple(sorted((order[rank], *other)))] <= cap
                               for other in combinations(order[rank + 1:], period - 1))
                first = chosen.anchor(rank, cap, 0, 2)
                second = chosen.anchor(rank, cap, 1, 2)
                status = "MARGINAL_WITNESS" if expected else "EXHAUSTED"
                if first["status"] != status or second["status"] != status:
                    raise ValueError("Anchored matching disagrees with exhaustive tiny memberships and origins")
                cases += 1
                positives += expected
        if not positives or positives == cases:
            raise ValueError("Tiny menu lacks either an exact positive or exact negative")
        singleton = MarginalSupports([{0}] * period, period, routine)
        matching = []
        for direction in (0, 1):
            fail = singleton.anchor(0, period - 1, direction, 2)
            fit = singleton.anchor(0, period, direction, 2)
            if (fail["status"] != "EXHAUSTED" or fail["supports"] != period - 1
                    or fit["status"] != "MARGINAL_WITNESS" or len(fit["used_sites"]) != period):
                raise ValueError("Support enumerator accepts a Hall-deficient origin matching")
            matching.append({"direction": direction, "rejected_supports": fail["supports"],
                             "saturated_sites": len(fit["used_sites"])})
        rows.append({"length": period, "memberships": comb(len(TICKS), period), "thresholds": cases,
                     "positives": positives, "negatives": cases - positives,
                     "empty_prefix_exhausted": True, "matching_controls": matching})
    return rows


def find_prefix(clauses, length, rank, indices, group, deadline):
    low, high = 0, len(rank) - length + 1
    probes = []
    with Glucose4(bootstrap_with=clauses) as solver:
        while high - low > 1:
            midpoint = (high + low) // 2
            absent = [-(group * len(rank) + indices[label] + 1) for label in rank[:midpoint]]
            answer = None
            chunks = 0
            while answer is None and time.process_time() < deadline:
                solver.prop_budget(2_000_000)
                answer = solver.solve_limited(assumptions=absent)
                chunks += 1
            probes.append({"prefix": midpoint, "sat_without_prefix": answer, "chunks": chunks})
            if answer is None:
                break
            if answer:
                low = midpoint
            else:
                high = midpoint
    return high, probes


def certify_prefix(index, proposed, rank, indices, group, formula, times, labels, caps, engines,
                   cuts, model, keys, checker, deadline):
    units = [[-(group * len(rank) + indices[label] + 1)] for label in rank[:proposed]]
    clauses = formula.clauses + units
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        sat, chunks = solve(solver, deadline - 3)
        if sat:
            raise ValueError("Proposed forced prefix admits another membership")
        if os.fstat(solver.prfile.fileno()).st_size > MAX_TRACE_BYTES:
            raise TimeoutError("Anchor proof exceeds bounded buffer")
        lines = [line for line in solver.get_proof() if not line.startswith("d ")]
        if not lines or lines[-1] != "0":
            lines.append("0")
    audited = independent_premises(times, labels, caps, engines, cuts, model, keys, deadline - 2)
    rup = replay_cnf(clauses, lines, formula.top, deadline - 1)
    cnf = BULK / f"anchors_{index}.cnf"
    scratch = BULK / f"anchors_{index}.rup"
    proof_files.write_cnf(cnf, clauses, formula.top)
    proof_files.write_rup(scratch, lines)
    independent = proof_files.run_checker(checker, cnf, scratch, timeout=min(20, prior.guard(deadline)))
    if not rup["empty_clause"] or independent["additions"] != rup["rup_additions"]:
        raise ValueError("Independent anchor checkers disagree on the full proof")
    trace = scratch
    if scratch.stat().st_size < 650_000:
        trace = RESULTS / scratch.name
        trace.write_bytes(scratch.read_bytes())
    return {"size": proposed, "source": "CHECKED_RUP", "solver_chunks": chunks,
            "absence_units": units, "premises": audited, "additions": independent["additions"],
            "cnf": proof_files.file_pin(cnf), "proof": {
                "path": str(trace.relative_to(prior.ROOT)), **proof_files.file_pin(trace)
            }}


def anchor_bound(index, saved, times, labels, caps, group, rank, libraries, deadline):
    native, literal, _, _, _, checker = libraries
    ticks = [times[label] for label in labels]
    indices = {label: row for row, label in enumerate(labels)}
    width = LENGTHS[group]
    universal = len(labels) - width + 1
    result = {"size": universal, "source": "EXACT_OCCUPANCY"}
    try:
        with ExitStack() as stack:
            engines = open_orbits(stack, literal, ticks, caps)
            menu = {"split": f"anchors_{index}"}
            model, keys, _ = projection(ticks, caps, native, stack, deadline - 5, menu)
            if not same_projection(menu, saved):
                raise ValueError("Forced-prefix query has a different projection")
            cuts = restore_cuts(saved, labels)
            keys += list(cuts)
            formula = build_formula(model, keys, caps)
            probe_end = min(deadline - 20, time.process_time() + 18)
            proposed, probes = find_prefix(formula.clauses, width, rank, indices, group, probe_end)
            result["probes"] = probes
            if proposed == universal:
                return result
            try:
                proof = certify_prefix(index, proposed, rank, indices, group, formula, times,
                                       labels, caps, engines, cuts, model, keys, checker,
                                       min(deadline, time.process_time() + 40))
            except (TimeoutError, ValueError) as error:
                result["reason"] = str(error)
            else:
                result.update(proof)
    except TimeoutError as error:
        result["reason"] = str(error)
    return result


def verify_witness(times, traces, panels, rank, order, group, cap):
    long_cycle = [rank[index] for index in order]
    other_group = 1 - group
    leftovers = sorted(set(times).difference(long_cycle))
    other_cycle = leftovers[:LENGTHS[other_group]]
    short = leftovers[LENGTHS[other_group]:]
    orders = [long_cycle, other_cycle] if group == 0 else [other_cycle, long_cycle]
    orders += [short[index:index + 2] for index in range(0, len(short), 2)]
    limits = list(LENGTHS) + [2] * 5
    limits[group] = cap
    _, uses = w251.physical_emit(orders, traces, HOLD, limits, panels)
    sites = read_sites(orders, traces)
    _, direct = replay_sites(orders, sites, HOLD, limits, panels)
    if uses != direct or sum(map(len, sites)) != 906:
        raise ValueError("Certified marginal order failed padded physical replay")
    return {"cycle": long_cycle, "used_sites": uses[group], "padded_replay_uses": uses,
            "padded_replay_events": 906}


def check_split(index, saved, times, traces, panels, libraries, routine, allowance):
    begun = cpu()
    caps = MENU[index]
    group = min(range(2), key=lambda x: (caps[x], LENGTHS[x]))
    ceiling = caps[group]
    length = LENGTHS[group]
    rank = ranking(times, times, length)
    result = {"index": index, "length": length, "ceiling": ceiling,
              "aggregate_followup_allowance": allowance, "status": "UNKNOWN"}
    deadline = time.process_time() + allowance - 0.8
    try:
        anchor_deadline = min(deadline - 3, time.process_time() + allowance * 0.55)
        anchor = anchor_bound(index, saved, times, sorted(times), caps, group, rank, libraries,
                              anchor_deadline)
        prefix = anchor["size"]
        result["anchor_bound"] = {**anchor, "labels": rank[:prefix],
                                  "residue_counts": [len({t % length for t in times[x]})
                                                     for x in rank[:prefix]]}
        engine = MarginalSupports([times[x] for x in rank], length, routine)
        support_deadline = deadline - 0.15
        middle = time.process_time() + prior.guard(support_deadline) / 2
        first = engine.traverse(prefix, ceiling, 0, middle)
        alternate = (None if first["status"] == "MARGINAL_WITNESS"
                     else engine.traverse(prefix, ceiling, 1, support_deadline))
        result.update(primary=first, independent=alternate)
        engines = [row for row in (first, alternate) if row is not None]
        if {row["status"] for row in engines} == {"MARGINAL_WITNESS", "EXHAUSTED"}:
            raise ValueError("Independent search contradicts full marginal exhaustion")
        if all(row["status"] == "EXHAUSTED" for row in engines):
            if first["anchors"] and len(first["anchors"]) != prefix:
                raise ValueError("Anchor-complete proof covers the wrong prefix")
            result["status"] = "EXCLUDED_SPLIT"
        elif any(row["status"] == "MARGINAL_WITNESS" for row in engines):
            selected = next(row["anchors"][-1] for row in engines if row["status"] == "MARGINAL_WITNESS")
            result["witness"] = verify_witness(times, traces, panels, rank, selected["order"], group,
                                               ceiling)
            result["status"] = "MARGINAL_WITNESS"
        else:
            result["reason"] = "At least one exact support traversal capped"
    except TimeoutError as error:
        result["reason"] = str(error)
    result["cpu_seconds"] = cpu() - begun
    if result["cpu_seconds"] > allowance:
        result["status"] = "UNKNOWN"
        result["reason"] = "Projection-side aggregate CPU ceiling exceeded"
    return result


def main():
    args = sys.argv[1:]
    begun, wall = cpu(), time.monotonic()
    routine = load_engine()
    controls = qualification(routine)
    if args == ["qualify"]:
        write_receipt("marginal_controls", {"cases": controls, "cpu_seconds": cpu() - begun,
                                           "utc": prior.placement.stamp()})
        return
    libraries = setup(BULK / "marginal_check")
    times, traces, panels, digest = frame()
    if args:
        requested = [int(value) for value in args]
        if requested != sorted(set(requested)) or any(not 0 <= index < len(MENU) for index in requested):
            raise SystemExit("Pass unique allocation indices in primary order")
        tested = [read_json(RESULTS / f"split_{index}.json") for index in requested]
        if any("cpu_seconds" not in row for row in tested):
            raise ValueError("Requested split is still in progress")
    else:
        frontier = read_json(RESULTS / "frontier.json")
        tested = frontier["tested"]
    census = read_json(RESULTS / "quartet_census.json")
    spent_census = {row["index"]: row["cpu_seconds"] for row in census["allocations"]}
    destination = RESULTS / "marginal_frontier.json"
    old = read_json(destination) if destination.is_file() else {"frame_sha256": digest, "tested": []}
    if old["frame_sha256"] != digest:
        raise ValueError("Marginal checkpoints use a different demand frame")
    rows = {row["index"]: row for row in old["tested"]}
    report = {"controls": controls, "frame_sha256": digest, "tested": old["tested"]}
    for item in tested:
        index = item["index"]
        if item["status"] != "UNKNOWN" or index in rows:
            continue
        saved = read_json(RESULTS / f"split_{index}.json")
        before = saved.get("projection_cpu_seconds", saved["cpu_seconds"]) + spent_census[index]
        preflight = 75 if index == 0 else 0
        before += preflight
        allowance = min(180 - preflight, PROJECTION_SECONDS - before)
        if allowance > 5 and "quartets" in saved:
            row = check_split(index, saved, times, traces, panels, libraries, routine, allowance)
        else:
            row = {"index": index, "status": "UNKNOWN", "cpu_seconds": 0,
                   "reason": "Insufficient projection time or incomplete primary menu"}
        row["charged_preflight_cpu_seconds"] = preflight
        row["projection_cpu_seconds_through_marginal"] = before + row["cpu_seconds"]
        rows[index] = row
        report["tested"] = [rows[key] for key in sorted(rows)]
        write_receipt("marginal_frontier", report)
        print(f"{[10, *MENU[index]]} {row['status']} {row['cpu_seconds']:.2f} CPU s", flush=True)
    if not args:
        checked = {row["index"] for row in report["tested"] if row["status"] == "EXCLUDED_SPLIT"}
        report["still_open"] = [row["ceilings"] for row in tested
                                if row["status"] == "UNKNOWN" and row["index"] not in checked]
        report["decision"] = ("FLOOR_49" if not report["still_open"] and frontier["decision"] == "FLOOR_48"
                              else frontier["decision"])
    report.update(cpu_seconds=cpu() - begun + old.get("cpu_seconds", 0),
                  wall_seconds=time.monotonic() - wall + old.get("wall_seconds", 0),
                  utc=prior.placement.stamp())
    write_receipt("marginal_frontier", report)


if __name__ == "__main__":
    main()
