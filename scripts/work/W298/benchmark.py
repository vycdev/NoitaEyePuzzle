"""Run one arm using only sealed public packet data."""

import argparse
import gzip
from time import perf_counter, process_time

from fixtures import (
    ANCHOR, ARM_SECONDS, CHOICES, GENERATED, LABELS, MENU, digest, dump, init, prior, read, utc, w252,
)
from models import (
    branch_menu, branch_name, branch_rules, lift_assumptions, projection, projection_witness, scope,
)
from split_reset import formula_hash


def solve(clauses, deadline, assumptions=(), save=None):
    began = process_time()
    model = proof = None
    status = "UNKNOWN"
    if began >= deadline:
        return {"status": status, "cpu": 0.0, "conflicts": 0}, model
    with w252.Glucose42(bootstrap_with=clauses, with_proof=save is not None) as kernel:
        verdict = None
        while process_time() < deadline:
            kernel.conf_budget(512)
            kernel.prop_budget(35_000)
            verdict = kernel.solve_limited(assumptions=list(assumptions))
            if verdict is not None:
                break
        conflicts = kernel.accum_stats()["conflicts"]
        if verdict is True and process_time() < deadline:
            status, model = "SAT", kernel.get_model()
        elif verdict is False and process_time() < deadline:
            status = "UNSAT_CANDIDATE"
            if save is not None:
                # A root contradiction may yield no emitted lines.
                proof_lines = ["0"] if not kernel.get_proof() else kernel.get_proof()
                save.write_bytes(gzip.compress(("\n".join(proof_lines) + "\n").encode("ascii"), mtime=0))
                proof = {"file": save.name, "sha256": digest(save), "bytes": save.stat().st_size,
                         "lines": len(proof_lines)}
    cpu = process_time() - began
    if began + cpu > deadline:
        status, model, proof = "UNKNOWN", None, None
    return {"status": status, "cpu": cpu, "conflicts": conflicts, "proof": proof}, model


def share(deadline, left):
    now = process_time()
    return now + max(0, deadline - now) / left


def search(packet, method, cap=ARM_SECONDS):
    started = process_time()
    deadline = started + cap
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    project = projection(tapes, method)
    menu = branch_menu(method)
    rows, lifts, witnesses = [], [], []
    now = process_time()
    projection_deadline = now + 0.45 * max(0, deadline - now)
    for index, branch in enumerate(menu):
        limit = share(projection_deadline, len(menu) - index)
        clauses = [*project.clauses, *branch_rules(project, method, branch)]
        path = GENERATED / "proofs" / f"{method}_{packet['id']}_{branch_name(branch)}.cnfproof.gz"
        row, model = solve(clauses, limit, save=path)
        row["branch"] = branch_name(branch)
        if model is not None:
            witness = projection_witness(project, model, method, branch, tapes)
            prior.replay_witness(tapes, witness, 1, LABELS)
            witnesses.append((branch, witness))
            row["witness"] = witness
        if row.get("proof"):
            row["formula_sha256"] = formula_hash(clauses)
        rows.append(row)
    projected_cpu = process_time() - started

    def result(witness=None):
        cpu = process_time() - started
        return {"id": packet["id"], "cpu": cpu, "projection_cpu": projected_cpu, "cap": cap,
                "projection_variables": project.size, "projection_clauses": len(project.clauses),
                "projection": rows, "lift": lifts, "full": witness if cpu <= cap else None,
                "packet_deadline_exceeded": cpu > cap}

    if all(row["status"] == "UNSAT_CANDIDATE" for row in rows) or process_time() >= deadline:
        return result()

    full = prior.assemble(tapes, LABELS, classes=3, anchor=ANCHOR)

    def try_lift(branch, limit, tag, assumptions=()):
        clauses = [*full.clauses, *branch_rules(full, method, branch)]
        row, model = solve(clauses, limit, assumptions)
        row.update(branch=branch_name(branch), mode=tag)
        lifts.append(row)
        if model is None:
            return None
        witness = full.witness(model)
        scope(witness, tapes, method, branch)
        prior.replay_witness(tapes, witness, 3, LABELS)
        return {"branch": branch_name(branch), "witness": witness, "mode": tag}

    lift_beginning = process_time()
    lift_deadline = lift_beginning + 0.4 * max(0, deadline - lift_beginning)
    for index, (branch, witness) in enumerate(witnesses):
        for offset, fixed in enumerate((True, False)):
            limit = share(lift_deadline, 2 * (len(witnesses) - index) - offset)
            tag = "projected_chart_and_phases" if fixed else "projected_phases"
            lifted = try_lift(branch, limit, tag, lift_assumptions(full, witness, fixed))
            if lifted:
                return result(lifted)
    for index, branch in enumerate(menu):
        limit = share(deadline, len(menu) - index)
        lifted = try_lift(branch, limit, "branch_only")
        if lifted:
            return result(lifted)
    return result()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=MENU)
    args = parser.parse_args()
    init()
    method = args.method
    commitment = read(GENERATED / "commitment.json")
    input_path = GENERATED / "packets.json"
    if digest(input_path) != commitment["packets_sha256"]:
        raise ValueError("solver input changed after sealing")
    checkpoint = GENERATED / f"{method}.json"
    seal_path = GENERATED / f"{method}_seal.json"
    if seal_path.exists():
        raise FileExistsError("this method already completed the frozen cohort")
    packets = read(input_path)
    if method == "two_phase":
        packets.reverse()
    if checkpoint.exists():
        state = read(checkpoint)
        if state["packets_sha256"] != commitment["packets_sha256"]:
            raise ValueError("checkpoint belongs to a different cohort")
    else:
        state = {"method": method, "started_utc": utc(),
                 "packets_sha256": commitment["packets_sha256"], "rows": []}
    rows = state["rows"]
    if [row["id"] for row in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("checkpoint sequence does not agree with the sealed input order")
    for number, packet in enumerate(packets[len(rows):], start=len(rows) + 1):
        wall = perf_counter()
        row = search(packet, method)
        row["wall"] = perf_counter() - wall
        rows.append(row)
        dump(checkpoint, state)
        print(f"{method} {number:02d}/{len(packets)} {packet['id']} "
              f"projected_sat={sum(r['status'] == 'SAT' for r in row['projection'])} "
              f"projected_unsat={sum(r['status'] == 'UNSAT_CANDIDATE' for r in row['projection'])} "
              f"full={bool(row['full'])} cpu={row['cpu']:.3f}", flush=True)
    dump(seal_path, {"finished_utc": utc(), "rows": len(rows),
                     "sha256": digest(checkpoint), "method": method})


if __name__ == "__main__":
    main()
