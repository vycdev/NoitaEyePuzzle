"""Run the frozen three-phase test on masked controls and audit its certificates."""

import gzip
import shutil
from itertools import pairwise, product
from time import perf_counter

from support import (
    ANCHOR, CHECKER, GEN, LABELS, OUT, check_rup, clause_set, complete_witness, cpu, encode,
    independent_base, load, rows, save, sha, sha_formula,
)
from guarded import engine, model_holds, proof_lines, timed_solve
from long_windows import admitted, suggestions
from onehot import decode
from pysat.solvers import Minisat22


def as_packet(items):
    return tuple(tuple(tuple(word) for word in panel) for panel in items)


def frames(packet, cutoffs):
    return {(c, p): rows(packet, p, c) for c in cutoffs for p in (0, 1, 2)}


def literal_all(frame, labels):
    """Decide tiny cases by explicit chart and state-tape enumeration."""
    for tail in product(range(3), repeat=len(labels) - 1):
        chart = dict(zip(labels, (0, *tail), strict=True))
        if set(chart.values()) != {0, 1, 2}:
            continue
        for tape in frame.values():
            counts = [[sum(chart[g] == c for g in triple) for c in range(3)] for _, triple in tape]
            legal = any(
                all(all(profile[c] == 1 + (a == c) - (b == c) for c in range(3))
                    for profile, (a, b) in zip(counts, pairwise(path), strict=True))
                for path in product(range(3), repeat=len(tape) + 1)
            )
            if not legal:
                break
        else:
            return True
    return False


def bases(frame, labels=LABELS):
    primary, top, flags, states = encode(frame, labels)
    independent, other_top = independent_base(frame, labels)
    assert top == other_top and clause_set(primary) == clause_set(independent)
    lemmas = admitted(independent, suggestions(frame, flags))
    return primary, independent, top, flags, states, lemmas


def qualify():
    start = cpu()
    labels = (ANCHOR, 0, 1, 2)
    patterns = [(word,) for word in product(labels, repeat=3)]
    for word in product(labels[:3], repeat=9):
        if all(a != b for a, b in pairwise(word)):
            patterns.extend(((word,), (word[:3], word[3:]), (word[:6], word[6:])))
    checks = proven = 0
    for panel in patterns:
        for phase in (0, 1, 2):
            for cutoff in (0, 1):
                frame = rows((panel,), phase, cutoff)
                _, independent, _, _, _, lemmas = bases(frame, labels)
                with Minisat22(bootstrap_with=independent + lemmas) as solver:
                    assert solver.solve() == literal_all(frame, labels)
                checks += 1
                proven += len(lemmas)
    return {"cases": checks, "packets": len(patterns), "long_window_clauses": proven,
            "cpu_seconds": cpu() - start}


def measure(frame, name, cap, check_cap):
    start = cpu()
    primary, independent, top, flags, states, lemmas = bases(frame)
    receipt = {"triplets": sum(map(len, frame.values())), "rows": len(frame),
               "variables": top, "clauses": len(primary), "long_window_clauses": len(lemmas),
               "base_sha256": sha_formula(independent), "status": "UNKNOWN",
               "search_cap": cap}
    check_seconds = 0.0
    with engine(primary + lemmas) as solver:
        solve_start = cpu()
        answer = timed_solve(solver, [], cap)
        receipt["solve_cpu_seconds"] = cpu() - solve_start
        receipt["solver_stats"] = solver.accum_stats()
        if answer is None:
            receipt["reason"] = "search CPU cap"
        elif answer:
            audit_start = cpu()
            model = solver.get_model()
            model_holds(independent, (), model)
            witness = decode(model, flags, states)
            receipt["replay"] = complete_witness(frame, witness)
            target = GEN / f"{name}_witness.json"
            save(target, witness)
            receipt.update(status="SAT", witness=target.name, witness_sha256=sha(target))
            check_seconds = cpu() - audit_start
        else:
            receipt["reason"] = "proof CPU allowance"
            proof = GEN / f"{name}.rup"
            with proof.open("w") as handle:
                for clause in lemmas:
                    handle.write(" ".join(map(str, (*clause, 0))) + "\n")
                for line in proof_lines(solver):
                    handle.write(line + "\n")
            audit_start = cpu()
            if check_cap >= 2:
                checked = check_rup(independent, top, proof, check_cap, name)
                receipt.update(status=checked["status"], reason=checked.get("reason"), replay=checked)
            check_seconds = cpu() - audit_start
            packed = proof.with_suffix(".rup.gz")
            with proof.open("rb") as source, gzip.open(packed, "wb", compresslevel=1) as target:
                shutil.copyfileobj(source, target, 1024 * 1024)
            proof.unlink()
            receipt.update(proof=packed.name, proof_sha256=sha(packed), proof_bytes=packed.stat().st_size)
    total = cpu() - start
    return {**receipt, "search_cpu_seconds": total - check_seconds, "check_cpu_seconds": check_seconds}


def reusable(frame, prior_frame, prior):
    if frame == prior_frame:
        result = {"status": prior["status"], "same_tape_as": prior["cutoff"]}
        if prior["status"] == "SAT":
            result["replay"] = complete_witness(frame, load(GEN / prior["witness"]))
        return result
    assert all(
        key in frame and frame[key][-len(word):] == word
        for key, word in prior_frame.items()
    )
    if prior["status"] == "UNSAT":
        return {"status": "UNSAT", "certified_suffix_unsat_cutoff": prior["cutoff"]}
    return None


def schedule():
    for index in range(16):
        for role in ("hist", "euler", "positive"):
            if role != "positive" or index < 8:
                for phase in (0, 1, 2):
                    yield f"{role}_{index:02}", 62, phase
    for index in range(16):
        for role in ("hist", "euler"):
            for phase in (0, 1, 2):
                yield f"{role}_{index:02}", 61, phase


def main():
    start = cpu()
    wall = perf_counter()
    target = OUT / "screen.json"
    assert CHECKER.exists() and not target.exists()
    packet_file = GEN / "masked_packets.json"
    pins = load(OUT / "packets.json")
    assert sha(packet_file) == pins["packet_sha256"]
    packets = {name: as_packet(value) for name, value in load(packet_file).items()}
    frames_by_packet = {
        name: frames(packet, (62,) if name.startswith("positive_") else (61, 62))
        for name, packet in packets.items()
    }
    qualification = qualify()
    result = {"packet_sha256": pins["packet_sha256"], "qualification": qualification, "queries": []}
    by_key = {}
    search_seconds = check_seconds = 0.0

    def checkpoint():
        result.update(cpu_seconds=cpu() - start, wall_seconds=perf_counter() - wall,
                      search_cpu_seconds=search_seconds, check_cpu_seconds=check_seconds)
        save(target, result)

    checkpoint()
    print("qualified", qualification, flush=True)
    for name, cutoff, phase in schedule():
        key = (name, cutoff, phase)
        prior = by_key.get((name, 62, phase)) if cutoff == 61 else None
        if name not in packets:
            record = {"status": "UNKNOWN", "reason": "packet generation cap"}
        else:
            frame = frames_by_packet[name][cutoff, phase]
            record = (reusable(frame, frames_by_packet[name][62, phase], prior)
                      if prior is not None else None)
            remaining = 2720 - (cpu() - start - check_seconds)
            if record is None:
                if remaining < 4:
                    record = {"status": "UNKNOWN", "reason": "screen aggregate search cap"}
                else:
                    record = measure(frame, f"{name}_c{cutoff}_p{phase}",
                                     min(14, remaining - 3), min(12, 600 - check_seconds))
        search_seconds += record.get("search_cpu_seconds", 0)
        check_seconds += record.get("check_cpu_seconds", 0)
        query = {"packet": name, "phase": phase, "cutoff": cutoff, **record}
        by_key[key] = query
        result["queries"].append(query)
        checkpoint()
        if "same_tape_as" not in record:
            print(name, cutoff, phase, record["status"], record.get("reason") or "",
                  f'{record.get("solve_cpu_seconds", 0):.2f}', flush=True)


if __name__ == "__main__":
    main()
