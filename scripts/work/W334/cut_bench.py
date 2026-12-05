"""Compare proof effort on fixed memberships where class 0 is feasible."""

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter, process_time
from unittest.mock import patch

from cohort import GEN, NOTE, RESULTS, TICKETS
from coupled import scope
import cut_control
from full_links import assemble_links, witness as link_witness
import lift
from packets316 import CHOICES, digest, dump, prior, read, utc
from run316 import prove
from split_reset import formula_hash
from verify316 import replay_full, streaming_tapes

DIRECTORY = GEN / "cut_bench"
PROOFS = DIRECTORY / "proofs"


def formula_for(tapes, packet):
    framed = scope(tapes, packet["candidate"]["phases"][1:3])
    formula = assemble_links(framed)
    members = set(packet["members"])
    formula.clauses.extend((bits[0] if g in members else -bits[0],) for g, bits in formula.glyphs.items())
    return formula, framed


def packet_query(packet):
    start = process_time()
    all_tapes = prior.make_tapes(packet["bodies"], CHOICES)
    formula, framed = formula_for(all_tapes, packet)
    query, model = prove(formula.clauses, start + 1.6, PROOFS / f"{packet['id']}.gz")
    if query.get("proof"):
        query["formula_sha256"] = formula_hash(formula.clauses)
        query["checked"] = lift.proof_check(formula, query, start + 2)
    if model is not None:
        witness = link_witness(formula, model, framed)
        if process_time() <= start + 2:
            query["witness"] = witness
    return {"id": packet["id"], "direct": query, "cpu": process_time() - start}


def freeze():
    PROOFS.mkdir(parents=True, exist_ok=True)
    path = DIRECTORY / "freeze.json"
    cut_control.require_absent(path)
    packets, _, seal = cut_control.sealed()
    protocol = DIRECTORY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    dump(path, {"utc": utc(), "note": digest(protocol), "source": digest(Path(__file__)),
                "input_seal": seal, "packet_ids": [p["id"] for p in packets]})


def inputs():
    meta = read(DIRECTORY / "freeze.json")
    cut_control.check(DIRECTORY / "protocol.md", meta["note"])
    cut_control.check(Path(__file__), meta["source"])
    packets, relaxed, seal = cut_control.sealed()
    if seal != meta["input_seal"] or [p["id"] for p in packets] != meta["packet_ids"]:
        raise ValueError("different cut-control source seal")
    return packets, relaxed, meta


def run():
    path = DIRECTORY / "output.json"
    seal = DIRECTORY / "seal.json"
    cut_control.require_absent(seal)
    packets, _, meta = inputs()
    rows = read(path) if path.exists() else []
    if [r["id"] for r in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("fixed proof comparison resumed with different packets")
    wall = perf_counter()
    for packet in packets[len(rows):]:
        job = subprocess.run([sys.executable, "-B", __file__, "packet"], input=json.dumps(packet),
                             text=True, capture_output=True, check=True)
        rows.append(json.loads(job.stdout))
        dump(path, rows)
    dump(seal, {"utc": utc(), "sha256": digest(path), "root": meta, "wall": perf_counter() - wall})
    print(f"sealed {len(rows)} direct proof outcomes", flush=True)


def outputs():
    packets, relaxed, meta = inputs()
    path = DIRECTORY / "output.json"
    seal = read(DIRECTORY / "seal.json")
    cut_control.check(path, seal["sha256"])
    rows = read(path)
    if seal["root"] != meta or [r["id"] for r in rows] != [p["id"] for p in packets]:
        raise ValueError("fixed proof outputs left their sealed input order")
    return packets, relaxed, rows, seal


def audit():
    packets, _, rows, seal = outputs()
    path = DIRECTORY / "audit.json"
    cut_control.require_absent(path)
    start = process_time()
    checked = {}
    for packet, row in zip(packets, rows, strict=True):
        tapes = streaming_tapes(packet["bodies"])
        query = row["direct"]
        grade = {"status": "UNKNOWN"}
        if query.get("checked", {}).get("status") == "UNSAT" and row["cpu"] <= 2:
            formula, _ = formula_for(tapes, packet)
            result = lift.proof_check(formula, query, lift.cpu_now() + 60)
            if result["status"] != "UNSAT":
                raise ValueError("a direct fixed-membership proof failed independent replay")
            grade = {"status": "REJECT_MEMBERSHIP", "verified_additions": result["verified_additions"]}
        elif "witness" in query and row["cpu"] <= 2:
            witness = query["witness"]
            if lift.reference(witness) != set(packet["members"]) or witness["phases"][1:3] != packet["candidate"]["phases"][1:3]:
                raise ValueError("direct witness left its fixed scope")
            grade = {"status": "WITNESS", "replay": replay_full(tapes, witness)}
        checked[packet["id"]] = grade
    dump(path, {"utc": utc(), "checked": checked, "root": seal, "cpu": process_time() - start})
    dump(DIRECTORY / "audit_seal.json", {"utc": utc(), "sha256": digest(path)})


def summarize():
    target = RESULTS / "cut_cost.json"
    cut_control.require_absent(target)
    _, relaxed, rows, seal = outputs()
    seal_obj = read(DIRECTORY / "audit_seal.json")
    cut_control.check(DIRECTORY / "audit.json", seal_obj["sha256"])
    audit_ = read(DIRECTORY / "audit.json")
    if audit_["root"] != seal:
        raise ValueError("direct proof replay has a different seal")
    control = read(RESULTS / "cut_control.json")
    role = {g: kind for row in control["truth"]["sets"] for kind, g in row["ids"].items()}
    controls = control["audit"]["rows"]
    counts = Counter()
    ratios = []
    times = {"relaxed": [], "direct": []}
    proofs = {"relaxed": [], "direct": []}
    for row, original in zip(rows, relaxed, strict=True):
        identifier = row["id"]
        if original["id"] != identifier:
            raise ValueError("fixed membership comparison lost pairing")
        rd = audit_["checked"][identifier]["status"]
        rc = controls[identifier]["fixed_status"]
        if role[identifier] == "negative":
            counts["relaxed_rejects"] += rc == "REJECT_MEMBERSHIP"
            counts["direct_rejects"] += rd == "REJECT_MEMBERSHIP"
            counts["wrong"] += (rc == "PROJECTION") + (rd == "WITNESS")
            if rc == rd == "REJECT_MEMBERSHIP":
                ratios.append(original["fixed"]["cpu_total"] / row["cpu"])
                times["relaxed"].append(original["fixed"]["cpu_total"])
                times["direct"].append(row["cpu"])
                proofs["relaxed"].append(original["fixed"]["proof"]["bytes"])
                proofs["direct"].append(row["direct"]["proof"]["bytes"])
        else:
            counts["relaxed_positive_projections"] += rc == "PROJECTION"
            counts["direct_positive_witnesses"] += rd == "WITNESS"
            counts["wrong"] += (rc == "REJECT_MEMBERSHIP") + (rd == "REJECT_MEMBERSHIP")
    ratio = median(ratios) if ratios else None
    passed = (min(counts["relaxed_rejects"], counts["direct_rejects"]) >= 22 and not counts["wrong"]
              and ratio is not None and ratio <= 0.75)
    result = {"utc": utc(), "counts": counts, "audit_seal": seal_obj, "outcome_seal": seal, "pairs": len(ratios),
              "registered_pairs": TICKETS, "median_relaxed_to_direct_cpu": ratio, "passed": passed,
              "median_cpu": {k: median(v) if v else None for k, v in times.items()},
              "median_proof_bytes": {k: median(v) if v else None for k, v in proofs.items()},
              "audit": audit_, "rows": rows}
    dump(target, result)
    print({k: result[k] for k in ("counts", "median_cpu", "median_proof_bytes", "median_relaxed_to_direct_cpu", "passed")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run", "packet", "audit", "summarize"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    with patch.object(lift, "PROOFS", PROOFS):
        if args.stage == "packet":
            print(json.dumps(packet_query(json.load(sys.stdin))))
        else:
            {"freeze": freeze, "run": run, "audit": audit, "summarize": summarize}[args.stage]()


if __name__ == "__main__":
    main()
