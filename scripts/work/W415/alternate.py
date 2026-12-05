"""Try an alternate proof-producing CDCL engine on fixed capped settings."""

import argparse
import gzip
import resource
import subprocess
import sys

from support import GEN, LABELS, OUT, check_rup, complete_witness, cpu, load, save, sha, sha_formula
from calibrate import as_packet, bases, frames
from guarded import model_holds, proof_lines
from onehot import decode
from pysat.solvers import Cadical300


def child(formula_path, out, raw):
    data = load(formula_path)
    with Cadical300(bootstrap_with=data["clauses"] + data["lemmas"], with_proof=True) as kernel:
        satisfiable = kernel.solve()
        if satisfiable:
            result = {"status": "SAT", "model": kernel.get_model()}
        else:
            result = {"status": "UNSAT"}
            with raw.open("w") as proof:
                for clause in data["lemmas"]:
                    proof.write(" ".join(map(str, (*clause, 0))) + "\n")
                for line in proof_lines(kernel):
                    proof.write(line + "\n")
        save(out, {**result, "solver_stats": kernel.accum_stats()})


def attempt(frame, stem, search_limit, check_limit, labels=None):
    start = cpu()
    primary, independent, top, flags, states, lemmas = bases(frame, labels or LABELS)
    proof = GEN / f"{stem}.rup"
    data = GEN / f"{stem}_formula.json"
    out = GEN / f"{stem}_child.json"
    save(data, {"clauses": primary, "lemmas": lemmas})
    limit = max(1, int(search_limit - (cpu() - start)))

    def cap():
        resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))

    result = {"status": "UNKNOWN", "base_sha256": sha_formula(independent)}
    check_cpu = 0.0
    try:
        try:
            run = subprocess.run(
                [sys.executable, "-B", __file__, "--child", str(data), str(out), str(proof)],
                capture_output=True, text=True, timeout=max(30, 7 * limit), preexec_fn=cap
            )
        except subprocess.TimeoutExpired:
            result["reason"] = "alternate solver wall cap"
        else:
            if run.returncode != 0:
                result["reason"] = run.stderr.strip() or "alternate solver CPU cap"
            else:
                reply = load(out)
                result["solver_stats"] = reply["solver_stats"]
                audit_start = cpu()
                if reply["status"] == "SAT":
                    model_holds(independent, (), reply["model"])
                    witness = decode(reply["model"], flags, states)
                    result["replay"] = (complete_witness(frame, witness) if labels is None
                                        else complete_witness(frame, witness, labels))
                    path = GEN / f"{stem}_witness.json"
                    save(path, witness)
                    result.update(status="SAT", witness=path.name, witness_sha256=sha(path))
                else:
                    checked = check_rup(independent, top, proof, check_limit, stem)
                    result.update(status=checked["status"], reason=checked.get("reason"), replay=checked)
                    packed = proof.with_suffix(".rup.gz")
                    with proof.open("rb") as source, gzip.open(packed, "wb", compresslevel=1) as archive:
                        archive.writelines(source)
                    result.update(proof=packed.name, proof_sha256=sha(packed), proof_bytes=packed.stat().st_size)
                check_cpu = cpu() - audit_start
    finally:
        data.unlink(missing_ok=True)
        out.unlink(missing_ok=True)
        proof.unlink(missing_ok=True)
    total = cpu() - start
    return {**result, "cpu_seconds": total, "search_cpu_seconds": total - check_cpu,
            "check_cpu_seconds": check_cpu}


def qualify():
    from itertools import combinations
    labels = (0, 1, 2, 64)
    legal = {"0:0": ((0, (0, 1, 2)),)}
    clique = {f"0:{i}": ((3 * i, (a, b, a)),)
              for i, (a, b) in enumerate(combinations(labels, 2))}
    result = {name: attempt(frame, f"alternate_tiny_{name}", 5, 5, labels)
              for name, frame in (("sat", legal), ("unsat", clique))}
    assert result["sat"]["status"] == "SAT" and result["unsat"]["status"] == "UNSAT"
    return result


def pack_status(records, name):
    phases = [records[name, p]["status"] for p in (0, 1, 2)]
    if "SAT" in phases:
        return "SAT"
    if all(state == "UNSAT" for state in phases):
        return "UNSAT"
    return "UNKNOWN"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", nargs=3)
    parser.add_argument("--qualify", action="store_true")
    args = parser.parse_args()
    if args.child:
        from pathlib import Path
        child(*map(Path, args.child))
        return
    start = cpu()
    qualification_path = OUT / "alternate_qualification.json"
    if args.qualify:
        tested = qualify()
        save(qualification_path, {"cases": tested, "cpu_seconds": cpu() - start})
        print({name: row["status"] for name, row in tested.items()}, flush=True)
        return
    target = OUT / "alternate.json"
    assert not target.exists()
    screen = load(OUT / "screen.json")
    assert len(screen["queries"]) == 216
    pinned = load(OUT / "eye_replay.json")
    qualifications = load(qualification_path)
    qualification_other = (load(OUT / "chart_walk_qualification.json")["cpu_seconds"]
                           + qualifications["cpu_seconds"])
    late = load(OUT / "later.json")["cpu_seconds"]
    existing = sum(load(OUT / f"{name}.json")["cpu_seconds"] for name in ("packets", "euler_orbit"))
    extra_search = max(0, min(115, 2800 - (screen["cpu_seconds"] - screen["check_cpu_seconds"])
                              - late - qualification_other - existing - 5))
    sealed = load(OUT / "sealed.json")
    rest = (4200 - screen["cpu_seconds"] - pinned["cpu_seconds"] - late - qualification_other
            - existing - sealed["cpu_seconds"])
    report = {"qualification": qualifications["cases"], "search_cap": extra_search, "queries": []}
    audit_used = search_used = 0.0

    def snapshot():
        report.update(cpu_seconds=cpu() - start, search_cpu_seconds=search_used,
                      check_cpu_seconds=audit_used)
        save(target, report)

    packet_file = GEN / "masked_packets.json"
    assert sha(packet_file) == screen["packet_sha256"]
    packets = load(packet_file)
    table = {name: frames(as_packet(packet), (62,)) for name, packet in packets.items()}
    roster = {(r["packet"], r["phase"]): r for r in screen["queries"] if r["cutoff"] == 62}
    for checked in sealed["queries"]:
        if checked["status"] == "UNSAT" and checked["cutoff"] == 62:
            roster[checked["packet"], checked["phase"]] = checked

    if extra_search < 6 or rest - (cpu() - start) < 25:
        snapshot()
        return
    touched = set()
    for arm in ("positive", "hist", "euler", "positive"):
        left = min(extra_search - search_used, rest - (cpu() - start) - 25)
        if left < 6:
            break
        names = sorted(name for name in packets if name.startswith(arm) and name not in touched
                       and pack_status(roster, name) == "UNKNOWN")
        if not names:
            continue
        name = names[0]
        phase = next(p for p in range(3) if roster[name, p]["status"] == "UNKNOWN")
        touched.add(name)
        trial = attempt(table[name][62, phase], f"alternate_{name}_p{phase}", min(22, left - 0.5),
                        min(16, 120 - audit_used))
        search_used += trial["search_cpu_seconds"]
        audit_used += trial["check_cpu_seconds"]
        report["queries"].append({"packet": name, "phase": phase, "cutoff": 62,
                                   "from": "CaDiCaL 3.0.0", **trial})
        snapshot()
        print(name, phase, trial["status"], trial.get("reason"), trial["cpu_seconds"], flush=True)
    snapshot()


if __name__ == "__main__":
    main()
