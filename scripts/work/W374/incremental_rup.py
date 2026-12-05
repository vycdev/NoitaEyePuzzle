"""One incremental MiniSat unit engine, retaining all checked RUP additions."""

import gzip
import signal

from audit374 import eye_inputs
from certify import GEN, RESULTS, ROOT, Meter, cpu, sha_formula
from framing import digest, read, save
from onehot import clause_set, encode, independent_base, tapes
from pysat.solvers import Minisat22
from search374 import RECEIPT

RESULT = RESULTS / "incremental_audit.json"
ACCOUNT = RESULTS / "incremental_cpu.json"


def verify(clauses, top, proof, limit, prefix=0):
    def expired(_signal, _frame):
        raise TimeoutError("incremental replay CPU allowance")

    start = cpu()
    additions = deletions = 0
    before = signal.signal(signal.SIGPROF, expired)
    result = {"status": "UNKNOWN"}
    try:
        signal.setitimer(signal.ITIMER_PROF, max(0.001, limit))
        with Minisat22(bootstrap_with=clauses) as kernel, gzip.open(proof, "rt", encoding="ascii") as source:
            for number, line in enumerate(source, 1):
                tokens = line.split()
                if not tokens:
                    continue
                if tokens[0] == "d":
                    deletions += 1
                    continue
                signed = [int(token) for token in tokens]
                if signed[-1] != 0 or any(not 0 < abs(v) <= top for v in signed[:-1]):
                    raise ValueError(f"invalid proof syntax at line {number}")
                literals = signed[:-1]
                if additions < prefix:
                    if not literals:
                        raise ValueError("the checked prefix contains a closing empty clause")
                    kernel.add_clause(literals)
                    additions += 1
                    continue
                if kernel.propagate(assumptions=[-lit for lit in literals])[0]:
                    result["reason"] = f"RUP failure at addition {additions + 1}"
                    break
                additions += 1
                if not literals:
                    result["status"] = "UNSAT"
                    break
                kernel.add_clause(literals)
            else:
                result["reason"] = "missing checked empty clause"
    except TimeoutError:
        result["reason"] = "incremental replay CPU allowance"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, before)
    return {**result, "additions": additions, "checked_prefix": prefix,
            "checked_suffix": max(0, additions - prefix), "ignored_deletions": deletions,
            "cpu_seconds": cpu() - start}


def full_base(primary, physical, phase, cutoff, original):
    base, n, *_ = encode(tapes(primary, phase, cutoff))
    independent, m = independent_base(tapes(physical, phase, cutoff, independent=True))
    assert n == m and clause_set(base) == clause_set(independent)
    assert sha_formula(base) == original["formula_sha256"]
    return independent, m


def audit():
    start = cpu()
    meter = Meter(ACCOUNT)
    assert not RESULT.exists()
    with meter.charge("audit"):
        toy = [(1, 2), (-1, 2), (1, -2), (-1, -2)]
        known = verify(toy, 2, GEN / "tiny_checker_accept.rup.gz", 3)
        bad = verify(toy, 2, GEN / "tiny_checker_reject.rup.gz", 3)
        assert known["status"] == "UNSAT" and known["additions"] == 3
        assert bad["status"] == "UNKNOWN" and bad["reason"] == "RUP failure at addition 1"
        shuffle = read(RESULTS / "controls.json")["packets"][0]["shuffles"][0]
        packet = read(GEN / "controls_374000.json")["shuffle"]
        clauses, top = full_base(packet, packet, 0, 25, shuffle)
        path = ROOT / shuffle["proof"]["path"]
        assert digest(path) == shuffle["proof"]["sha256"]
        control = verify(clauses, top, path, 12)
        assert control["status"] == "UNSAT" and control["additions"] == shuffle["replay"]["additions"]
        primary, physical, _ = eye_inputs()
        report = read(RECEIPT)
        candidates = sorted((r for r in report["records"] if r["cutoff"] == 62 and r["phase"] in (1, 2)),
                            key=lambda r: r["proof"]["bytes"])
        assert len(candidates) == 2 and all(r["status"] == "UNKNOWN" for r in candidates)
        out = {"qualified": True, "control": control, "tiny_valid": known, "tiny_invalid": bad,
               "candidates": []}
        save(RESULT, out)
    for row in candidates:
        with meter.charge("audit"):
            p = row["phase"]
            clauses, top = full_base(primary, physical, p, 62, row)
            path = ROOT / row["proof"]["path"]
            assert path.parent == GEN and digest(path) == row["proof"]["sha256"]
            result = verify(clauses, top, path, min(75, 165 - (cpu() - start) - 0.3))
            out["candidates"].append({"cutoff": 62, "phase": p, "formula_sha256": row["formula_sha256"],
                                      "proof": row["proof"], "replay": result, "status": result["status"],
                                      "triplets": row["triplets"], "proof_kind": "incremental"})
            out["cpu_seconds"] = cpu() - start
            save(RESULT, out)
            print("incremental audit", p, result["status"], result["additions"], flush=True)


if __name__ == "__main__":
    audit()
