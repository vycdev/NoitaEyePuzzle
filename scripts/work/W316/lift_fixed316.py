"""Finish sealed companion candidates by supplying exact in-radius memberships."""

import argparse
from collections import Counter
from pathlib import Path
import tempfile
from time import perf_counter, process_time

import mod3_316 as companion
from packets316 import GEN, NOTE, RESULTS, digest, dump, read, utc
from radius316 import BINARY, DIRECTORY as RADIUS, fixed, full_lift, verify_freeze
from verify316 import streaming_tapes

WORK = GEN / "fixed_memberships"
SOURCE = RADIUS / "mod3.json"


def run():
    verify_freeze()
    seal = read(RADIUS / "mod3_seal.json")
    if digest(SOURCE) != seal["sha256"]:
        raise ValueError("the companion's exact census changed")
    WORK.mkdir(parents=True, exist_ok=True)
    target = WORK / "output.json"
    if target.exists():
        raise FileExistsError("fixed membership follow-up has already run")
    protocol = WORK / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    registered = {"utc": utc(), "source_sha256": digest(Path(__file__)), "protocol_sha256": digest(protocol),
                  "radius_sha256": digest(SOURCE), "radius_native_sha256": digest(BINARY)}
    dump(WORK / "registered.json", registered)

    start, wall = process_time(), perf_counter()
    packets = {p["id"]: p["bodies"] for p in companion.inputs()}
    choices = []
    for row in read(SOURCE)["rows"]:
        pair = row["pair"]
        survivors = [(flips, masks) for flips, masks in row["survivors"] if fixed(masks, pair)]
        if len(survivors) != row["memberships_fixed"]:
            raise ValueError("recorded same-pair membership count changed")
        if not survivors:
            continue
        scoped = [(flips, [1 << pair[i - 1] if i in (1, 2) else mask for i, mask in enumerate(masks)])
                  for flips, masks in survivors]
        center = {"id": row["id"], "method": row["method"], "slot": row["slot"], "pair": pair,
                  "count": len(survivors)}
        evidence = full_lift(streaming_tapes(packets[row["id"]]), row["center"], scoped)
        if "witness" in evidence and evidence["witness"]["phases"][1:3] != pair:
            raise ValueError("the fixed-pair lift selected a different phase pair")
        choices.append({**center, "lift": evidence})
        print(row["id"], row["method"], len(survivors), bool(evidence.get("witness")), flush=True)
    dump(target, {"utc": utc(), "registered": registered, "rows": choices,
                  "cpu": process_time() - start, "wall": perf_counter() - wall})
    dump(WORK / "seal.json", {"utc": utc(), "sha256": digest(target)})


def summary():
    target = WORK / "output.json"
    seal = read(WORK / "seal.json")
    if digest(target) != seal["sha256"]:
        raise ValueError("companion fixed-membership results changed before reveal")
    result = read(target)
    registered = read(WORK / "registered.json")
    if (result["registered"] != registered or digest(SOURCE) != registered["radius_sha256"]
            or digest(Path(__file__)) != registered["source_sha256"]
            or digest(WORK / "protocol.md") != registered["protocol_sha256"]):
        raise ValueError("fixed-membership source or protocol changed")
    receipts = read(RESULTS / "mod3.json")
    if digest(companion.ANSWERS) != receipts["cohort"]["answers_sha256"]:
        raise ValueError("companion answers differ from the checked cohort")
    roles = {identifier: role for case in receipts["truth"]["sets"] for role, identifier in case["ids"].items()}
    original = {r["id"] for rows in receipts["raw"].values() for r in rows if r.get("full")}
    totals = Counter()
    rescued = set()
    for row in result["rows"]:
        role = roles[row["id"]]
        row["role"] = role
        witness = row["lift"].get("witness")
        totals[f"{row['method']}/{role}/centers"] += 1
        if role == "negative":
            if witness:
                raise ValueError("a companion negative produced an exact full witness")
            continue
        totals["legal_centers"] += 1
        totals["legal_witnesses"] += bool(witness)
        if witness:
            totals[f"{row['method']}/{role}/full"] += 1
            rescued.add(row["id"])
    totals["distinct_legal_packets"] = len(rescued)
    totals["new_union_legal_packets"] = len(rescued - original)
    passed = len(rescued) >= 3 and 2 * totals["legal_witnesses"] >= totals["legal_centers"]
    dump(RESULTS / "fixed_memberships.json", {**result, "summary_utc": utc(), "seal": seal,
                                               "counts": totals, "pass": passed})
    print(totals, "pass", passed, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "summary"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    {"run": run, "summary": summary}[args.stage]()


if __name__ == "__main__":
    main()
