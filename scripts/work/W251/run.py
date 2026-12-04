"""Run W251 with bounded membership separation and auditable origin covers."""

from contextlib import ExitStack
import json
from itertools import combinations
import os
import resource
import subprocess
import sys
import time

from controls import qualify
from membership import (Glucose4, Membership, Premises, build_formula, inspect_member, model_member,
                        replay_cnf, solve, try_exact_branch)
from origins import (BULK, CEILINGS, HOLD, LENGTHS, ROOT, LiteralOrigins, cycle_at_origins, eye_frame,
                     first_block, first_primary, load_literal_library, physical_emit, prior, prior_five,
                     simultaneous, simultaneous_origins)
import origin_width_replay

RESULTS = ROOT / "results/work/W251"
CUT_CAP = 24
CPU_CAP = 1800
ORIGINS_CPU_CAP = 600
PREFLIGHT_CPU_RESERVE = 30


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def write_receipt(name, receipt):
    encoded = json.dumps(receipt, separators=(",", ":"), allow_nan=False) + "\n"
    if len(encoded.encode()) >= 1_048_576:
        raise ValueError(f"Oversize compact receipt: {name}")
    path = RESULTS / f"{name}.json"
    temp = BULK / f"{name}.tmp"
    temp.write_text(encoded)
    temp.replace(path)


def save_proof(name, proof):
    path = BULK / name
    with path.open("w") as stream:
        if isinstance(proof, list):
            stream.writelines(f"{line}\n" for line in proof)
        else:
            json.dump(proof, stream, separators=(",", ":"))
            stream.write("\n")
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
            "sha256": prior.placement.sha(path)}


def load_offsets(force=False):
    BULK.mkdir(parents=True, exist_ok=True)
    prior.BULK = BULK
    target = BULK / "offsets.dylib"
    if force or not target.is_file():
        subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib",
                        str(prior.prior.SOURCE_FILES["offsets"]), "-o", str(target)], check=True)
    return prior.load_native()


def load_libraries():
    prior_five.BULK = BULK
    simultaneous.BULK = BULK
    origin_width_replay.BULK = BULK
    return (load_literal_library(), load_offsets(force=True), prior_five.load_native(),
            simultaneous.load_support_search(), origin_width_replay.load_alternate())


def seed_rows(engines, label_index):
    archived_five = prior.read("five")
    archived_blocks = prior.read("conflict_packing")
    if (archived_five["ceilings"] != [10, *CEILINGS]
            or archived_five["split"] != 0 or archived_blocks["split"] != 0):
        raise ValueError("Archived quintuples use a different split or ceiling")
    rows = {}
    for group, (engine, census, packing) in enumerate(zip(
            engines, archived_five["cycles"], archived_blocks["cycles"], strict=True)):
        if (census["length"], census["ceiling"]) != (engine.period, engine.ceiling):
            raise ValueError("Archived block uses a different cycle")
        for labels in [*packing["blocks"], census["first_conflict"]]:
            labels = tuple(sorted(labels))
            key = ("quint", group, *(label_index[x] for x in labels))
            rows[key] = {"length": engine.period, "ceiling": engine.ceiling, "labels": labels,
                         "covers": [{"labels": subset, **engine.cover(tuple(label_index[x] for x in subset))}
                                    for subset in combinations(labels, 5)]}
    return rows


def prior_width(selected, times, traces, panels):
    receipt = prior.read("origin_width")
    if receipt["split"] != 0:
        raise ValueError("Archived width evidence uses a different split")
    cycles = [cycle_at_origins(members, row["best_origins"])
              for members, row in zip(selected, receipt["cycles"], strict=True)]
    others = sorted(set(times).difference(*selected))
    cycles += [others[i:i + 2] for i in range(0, len(others), 2)]
    _, use = physical_emit(cycles, traces, HOLD, (26, 29, 2, 2, 2, 2, 2), panels)
    if use != receipt["physical"]["used_counts"]:
        raise ValueError("Archive's supplied larger-width witness did not replay")
    return {"events": sum(map(len, panels)), "read_sites": use}


def inherited_projection(model, reference, deadline):
    inherited = {"split": 0}
    prior.complete_rows(model, CEILINGS, inherited)
    for key in ("triples", "quartets", "lifted"):
        if json.loads(json.dumps(inherited[key])) != reference[key]:
            raise ValueError(f"W232's inherited {key} menu changed")
    cliques = model.clique_rows(CEILINGS)
    lifted = sorted(key for key in model.extra if key[0] == "quartet_block")
    keys = model.initial_rows(CEILINGS) + cliques
    prior.guard(deadline)
    return keys, cliques + lifted, inherited


def sweep(five, times, labels, members, engines, deadline):
    results = []
    for group, (items, engine) in enumerate(zip(members, engines, strict=True)):
        actual = tuple(labels[x] for x in items)
        with prior_five.FiveOrbits([times[x] for x in actual], five) as native:
            original, examined = first_primary(native, items, CEILINGS[group], deadline)
        independent, replay_count = first_block(engine, items, deadline)
        if original != independent or examined != replay_count:
            raise ValueError("Independent lexicographic quintuplet sweeps disagree")
        results.append({"length": LENGTHS[group], "examined": examined})
        if original is not None:
            return ("quint", group, *original), results
    return None, results


def closure(solver, model, formula, keys, access, deadline):
    try:
        proof_bytes = os.fstat(solver.prfile.fileno()).st_size
        if proof_bytes > 80_000_000:
            raise ValueError("Boolean proof exceeds the bounded replay buffer")
        proof = solver.get_proof()
        premises = access.all_rows(keys, model, CEILINGS)
        rebuilt = build_formula(model, keys, CEILINGS)
        if rebuilt.top != formula.top or rebuilt.clauses != formula.clauses:
            raise ValueError("Proof premises and incremental solver clauses disagree")
        replay = replay_cnf(rebuilt.clauses, proof, rebuilt.top, deadline - 5)
        return {"method": "Glucose DRUP / MiniSat unit propagation", "premises": premises,
                "replay": replay, "trace": save_proof("closure.drup", proof)}
    except ValueError as error:
        failure = str(error)
    proof, counts, stats = try_exact_branch(model, CEILINGS, access, deadline - 5)
    return {"method": "exact integer weighted branches", "boolean_replay_failure": failure,
            "leaf_replay": counts, "search": stats, "trace": save_proof("closure_weighted.json", proof)}


def membership_stage(native, five, literal, deadline, receipt):
    times, traces, panels = eye_frame()
    labels = sorted(times)
    label_index = dict(zip(labels, range(len(labels)), strict=True))
    ticks = [times[x] for x in labels]
    reference = prior.read("split_0")
    frame_digest = prior.prior.times_digest(times)
    width = prior_width(reference["witness"], times, traces, panels)
    if (reference["status"] != prior.SURVIVOR or reference["ceilings"] != [10, *CEILINGS]
            or reference["frame_sha256"] != frame_digest):
        raise ValueError("W232 membership is from another scope")
    receipt["frame"] = {"suffix_lengths": list(map(len, panels)), "events": sum(map(len, panels)),
                        "time_sets_sha256": frame_digest, "prior_width": width}
    write_receipt("primary", receipt)
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        engines = [stack.enter_context(LiteralOrigins(literal, ticks, period, ceiling))
                   for period, ceiling in zip(LENGTHS, CEILINGS, strict=True)]
        keys, inherited_extra, menu = inherited_projection(model, reference, deadline)
        cuts = seed_rows(engines, label_index)
        archived = tuple(tuple(label_index[x] for x in group) for group in reference["witness"])
        receipt["prior_member_replay"] = inspect_member(
            archived, LENGTHS, CEILINGS, engines, inherited_extra, deadline)
        receipt["inherited_menu"] = menu
        receipt["seed_cuts"] = list(cuts.values())
        keys += list(cuts)
        model.extra.update(cuts)
        formula = build_formula(model, keys, CEILINGS)
        phases = [column + 1 if x in archived[g] else -(column + 1)
                  for g in range(2) for x in range(len(labels))
                  for column in (g * len(labels) + x,)]
        print(json.dumps({"milestone": "projection prepared", "rows": len(keys),
                          "clauses": len(formula.clauses), "seed_cuts": len(cuts)}), flush=True)
        with Glucose4(bootstrap_with=formula.clauses, with_proof=True) as solver:
            solver.set_phases(phases)
            for attempt in range(1, CUT_CAP + 1):
                begun = cpu()
                sat, rounds = solve(solver, deadline - 20)
                if not sat:
                    access = Premises(times, labels, CEILINGS, engines, cuts, deadline - 8)
                    receipt["solver_status"] = "UNSAT"
                    receipt["exclusion"] = closure(solver, model, formula, keys, access, deadline)
                    receipt["status"] = "EXCLUDED_SPLIT"
                    return None

                members = model_member(solver, len(labels))
                local = inspect_member(members, LENGTHS, CEILINGS, engines,
                                       [*inherited_extra, *cuts], deadline)
                options = tuple(tuple(labels[x] for x in group) for group in members)
                candidate = {"number": attempt, "memberships": options,
                             "subset_checks": local, "solver_chunks": rounds}
                key, per_cycle = sweep(five, times, labels, members, engines, deadline)
                candidate["sweeps"] = per_cycle
                if key is None:
                    candidate["cpu_seconds"] = cpu() - begun
                    receipt["candidates"].append(candidate)
                    receipt["status"] = "FIVE_LABEL_SURVIVOR"
                    return options, times, traces, panels
                if key in cuts:
                    raise ValueError("Previously certified cut appeared again")
                _, group, *chosen = key
                actual = [labels[x] for x in chosen]
                cover = engines[group].cover(tuple(chosen))
                cut = {"length": LENGTHS[group], "ceiling": CEILINGS[group], "labels": actual,
                       "covers": [{"labels": actual, **cover}]}
                cuts[key] = cut
                keys.append(key)
                model.extra.add(key)
                offset = len(formula.clauses)
                formula.append_row(model.coefficients(key, CEILINGS))
                solver.append_formula(formula.clauses[offset:])
                candidate.update(cut=cut, cpu_seconds=cpu() - begun)
                receipt["candidates"].append(candidate)
                receipt["solver_stats"] = solver.accum_stats()
                receipt["final_model"] = {"rows": len(keys), "variables": formula.top,
                                          "clauses": len(formula.clauses)}
                write_receipt("primary", receipt)
                print(json.dumps({"candidate": attempt, "new_cut": actual, "length": LENGTHS[group],
                                  "sweeps": per_cycle, "cpu_seconds": candidate["cpu_seconds"]}), flush=True)
    receipt["reason"] = "24 newly certified cuts"
    return None


def main():
    mode = sys.argv[1:] or ["eye"]
    if mode not in (["eye"], ["controls"]):
        raise SystemExit("usage: run.py [controls|eye]")
    RESULTS.mkdir(parents=True, exist_ok=True)
    BULK.mkdir(parents=True, exist_ok=True)
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP + ORIGINS_CPU_CAP + 5,) * 2)
    begin_cpu, begin_wall = cpu(), time.monotonic()
    primary = {"status": "UNKNOWN", "ceilings": [10, *CEILINGS], "candidates": [],
               "cut_cap": CUT_CAP, "aggregate_cpu_cap": CPU_CAP}
    try:
        literal, native, five, support, alternate = load_libraries()
        # A controls-only invocation may save qualification before opening the Eye files.
        # Only the main invocation is credited, and it repeats the same checks.
        control = qualify(literal, native, support, alternate, time.process_time() + 180)
        control.update(cpu_seconds=cpu() - begin_cpu, utc=prior.placement.stamp())
        write_receipt("controls", control)
        print(json.dumps({"milestone": "controls passed", "cpu_seconds": control["cpu_seconds"]}), flush=True)
        if mode == ["controls"]:
            return
        deadline = time.process_time() + CPU_CAP - PREFLIGHT_CPU_RESERVE - (cpu() - begin_cpu) - 5
        witness = membership_stage(native, five, literal, deadline, primary)
    except TimeoutError as error:
        primary["reason"] = str(error)
        witness = None
    primary.update(cpu_seconds=cpu() - begin_cpu, wall_seconds=time.monotonic() - begin_wall,
                   preflight_cpu_reserve=PREFLIGHT_CPU_RESERVE,
                   utc=prior.placement.stamp())
    write_receipt("primary", primary)
    if witness is not None:
        origin_cpu, origin_wall = cpu(), time.monotonic()
        try:
            result = simultaneous_origins(*witness, time.process_time() + ORIGINS_CPU_CAP - 10)
        except TimeoutError as error:
            result = {"status": "UNKNOWN", "reason": str(error)}
        result.update(cpu_seconds=cpu() - origin_cpu, wall_seconds=time.monotonic() - origin_wall,
                      utc=prior.placement.stamp())
        write_receipt("simultaneous", result)


if __name__ == "__main__":
    main()
