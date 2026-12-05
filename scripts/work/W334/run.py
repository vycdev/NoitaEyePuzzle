"""Freeze, run, independently replay, and reveal the W334 synthetic comparison."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from time import perf_counter, process_time

from cohort import ANSWERS, COMMIT, GEN, INPUTS, NOTE, PRIOR_NOTE, RESULTS, ROOT, TICKETS, generate, lead_with_66
from audit334 import audit_packet, qualify
from lift import METHODS, NATIVE, PROOFS, RADIUS, reference, search
from mod3_316 import match
from packets316 import digest, dump, nominal, prior, read, utc
from verify316 import replay_full, streaming_tapes

PROTOCOL = GEN / "protocol.md"
QUALIFICATION = RESULTS / "qualification.json"
OUTPUT = GEN / "outputs.json"
OUTPUT_SEAL = GEN / "outputs_seal.json"
AUDIT = GEN / "audit.json"
AUDIT_SEAL = GEN / "audit_seal.json"


def require_absent(path):
    if path.exists():
        raise FileExistsError(f"stage is already frozen: {path.name}")


def check_digest(path, expected):
    if digest(path) != expected:
        raise ValueError(f"digest changed: {path.name}")


def source_pins():
    paths = {Path(module.__file__).resolve() for module in list(sys.modules.values())
             if getattr(module, "__file__", None)}
    paths.add(Path(prior.w049().__file__).resolve())
    paths.update((PRIOR_NOTE, ROOT / "notes/work/WORK_W298.md", ROOT / "scripts/work/W236/witness.cpp",
                  ROOT / "scripts/work/W316/radius316.cpp"))
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)
            if p.is_relative_to(ROOT / "scripts") or p in (PRIOR_NOTE, ROOT / "notes/work/WORK_W298.md")}


def create():
    require_absent(COMMIT)
    registered = utc()
    PROTOCOL.write_bytes(NOTE.read_bytes())
    pins = {"registered_utc": registered, "note_sha256": digest(PROTOCOL), "qualification_sha256": digest(QUALIFICATION),
            "native_sha256": digest(NATIVE), "radius_sha256": digest(RADIUS), "sources": source_pins(),
            "python": sys.version.split()[0], "ticket_count": TICKETS}
    dump(GEN / "predraw.json", pins)
    packets, truth = generate(secrets.token_hex(32))
    ANSWERS.parent.mkdir(exist_ok=True)
    dump(INPUTS, packets)
    dump(ANSWERS, truth)
    dump(COMMIT, {**pins, "packets": len(packets), "sealed_utc": utc(), "packets_sha256": digest(INPUTS),
                  "answers_sha256": digest(ANSWERS)})
    print(f"sealed {len(packets)} opaque packets", flush=True)


def inputs():
    commitment = read(COMMIT)
    for path, key in ((INPUTS, "packets_sha256"), (PROTOCOL, "note_sha256"), (NATIVE, "native_sha256"),
                      (RADIUS, "radius_sha256"), (QUALIFICATION, "qualification_sha256")):
        check_digest(path, commitment[key])
    for source, expected in commitment["sources"].items():
        check_digest(ROOT / source, expected)
    return read(INPUTS)


def run():
    require_absent(OUTPUT_SEAL)
    packets = inputs()
    rows = read(OUTPUT) if OUTPUT.exists() else []
    if [row["id"] for row in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("checkpoint escaped the frozen packet order")
    started = perf_counter()
    for number, packet in enumerate(packets[len(rows):], start=len(rows)):
        command = [sys.executable, "-B", __file__, "packet"]
        if number % 2:
            command.append("--reverse")
        job = subprocess.run(command, input=json.dumps(packet), capture_output=True, text=True, check=True)
        row = json.loads(job.stdout)
        rows.append(row)
        dump(OUTPUT, rows)
        outcomes = " / ".join(f"{method} {'full' if row[method]['full'] else 'UNKNOWN'} {row[method]['cpu']:.3f}s"
                              for method in METHODS)
        print(f"{number + 1}/{len(packets)} {packet['id']} {outcomes}", flush=True)
    dump(OUTPUT_SEAL, {"utc": utc(), "sha256": digest(OUTPUT), "packets": len(rows),
                       "wall_this_invocation": perf_counter() - started})


def sealed():
    packets = inputs()
    seal = read(OUTPUT_SEAL)
    check_digest(OUTPUT, seal["sha256"])
    rows = read(OUTPUT)
    if [row["id"] for row in rows] != [p["id"] for p in packets] or seal["packets"] != len(packets):
        raise ValueError("the paired menu was not fully sealed")
    return packets, rows, seal


def audit():
    require_absent(AUDIT_SEAL)
    packets, rows, seal = sealed()
    start, wall = process_time(), perf_counter()
    audited = {}
    for index, (packet, row) in enumerate(zip(packets, rows, strict=True), start=1):
        audited[packet["id"]] = audit_packet(packet, row, METHODS)
        print(f"audit {index}/{len(packets)} {packet['id']}", flush=True)
    dump(AUDIT, {"utc": utc(), "output_seal": seal, "rows": audited,
                 "cpu": process_time() - start, "wall": perf_counter() - wall})
    dump(AUDIT_SEAL, {"utc": utc(), "sha256": digest(AUDIT)})


def compact_arm(raw):
    return {**raw, "lifts": [{**row, "queries": [
        {k: v for k, v in query.items() if k != "model"}
        for query in row.get("queries", [])]} for row in raw["lifts"]]}


def reveal():
    target = RESULTS / "benchmark.json"
    require_absent(target)
    packets, rows, seal = sealed()
    audit_seal = read(AUDIT_SEAL)
    check_digest(AUDIT, audit_seal["sha256"])
    audit_data = read(AUDIT)
    if audit_data["output_seal"] != seal:
        raise ValueError("independent audit did not cover the sealed outputs")
    commitment = read(COMMIT)
    check_digest(ANSWERS, commitment["answers_sha256"])
    truth = read(ANSWERS)
    regenerated, expected = generate(truth["seed"])
    if regenerated != packets or json.dumps(expected, sort_keys=True) != json.dumps(truth, sort_keys=True):
        raise ValueError("sealed tickets did not regenerate exactly")
    bodies = {p["id"]: p["bodies"] for p in packets}
    raw = {row["id"]: row for row in rows}
    audited = audit_data["rows"]
    methods = {method: Counter() for method in METHODS}
    transitions, matched, filters = defaultdict(Counter), Counter(), Counter()
    for row in truth["sets"]:
        names = row["ids"]
        if row.get("missing"):
            matched[f"missing_{row['missing']}"] += 1
            transitions["positive"]["00"] += 1
            if any(name in bodies for name in names.values()):
                raise ValueError("an incomplete pair reached the benchmark")
            continue
        positive = bodies[names["positive"]]
        negative = bodies[names["negative"]]
        natural, _ = nominal(row["source_seed"], row["phase_mode"], row["type"])
        lead_with_66(natural)
        row["matching_replay"] = match(natural, positive, negative, row)
        matched.update(row["matching_replay"])
        matched["pairs"] += 1
        row["plant_replay"] = replay_full(streaming_tapes(positive), row["witness"])
        for role, name in names.items():
            grades = audited[name]["methods"]
            filters.update(audited[name]["filter"])
            bits = []
            for method in METHODS:
                metrics = methods[method]
                witness = grades[method]["grade"] == "WITNESS"
                metrics[f"{role}_witnesses"] += witness
                metrics["wrong_certified"] += witness and role == "negative"
                metrics[f"{role}_unknown"] += not witness
                metrics["full_lift_calls"] += sum(r["status"] != "RADIUS_PRUNED" for r in raw[name][method]["lifts"])
                bits.append("1" if witness else "0")
            transitions[role]["".join(bits)] += 1
        # Any known feasible chart inside an attempted scope must survive all
        # reductions for that scope, including the forced W1/E2 phases.
        known = row["witness"]
        known_members = reference(known)
        p_row = raw[names["positive"]]
        for branch in p_row["coupled"]["lifts"]:
            ref = reference(p_row["proposals"][branch["slot"]]["candidate"])
            flips = sorted(ref ^ known_members)
            if len(flips) > 2 or branch["pair"] != known["phases"][1:3] or branch.get("census") != "CHECKED":
                continue
            filters["in_scope_plant_checks"] += 1
            if flips not in [f for f, _ in branch["survivors"]] or flips in branch["removed"]:
                methods["coupled"]["wrong_certified"] += 1
    baseline = methods["baseline"]["positive_witnesses"]
    coupled = methods["coupled"]["positive_witnesses"]
    passed = coupled >= 18 and coupled - baseline >= 5 and not any(g["wrong_certified"] for g in methods.values())
    totals = {method: {k: sum(row[method][k] for row in rows) for k in ("cpu", "lift_cpu", "wall")}
              for method in METHODS}
    proposal = {"cpu": sum(row["proposal_cpu"] for row in rows), "wall": sum(row["proposal_wall"] for row in rows),
                "slots": sum(len(row["proposals"]) for row in rows),
                "flips": sum(slot["proposals"] or 0 for row in rows for slot in row["proposals"])}
    result = {"utc": utc(), "commitment": commitment, "output_seal": seal, "audit_seal": audit_seal,
              "audit_timing": {k: audit_data[k] for k in ("cpu", "wall")}, "truth": truth,
              "counts": methods, "transitions": transitions, "matched": matched, "totals": totals,
              "filter": filters, "proposal": proposal, "passed": passed,
              "packets": {row["id"]: {**{method: compact_arm(row[method]) for method in METHODS},
                                       "audit": audited[row["id"]]} for row in rows}}
    dump(target, result)
    print(json.dumps({k: result[k] for k in ("counts", "transitions", "matched", "totals", "filter", "proposal", "passed")},
                     sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "create", "run", "packet", "audit", "reveal"))
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    PROOFS.mkdir(exist_ok=True)
    if args.stage == "packet":
        print(json.dumps(search(json.load(sys.stdin), args.reverse)))
    elif args.stage == "qualify":
        require_absent(QUALIFICATION)
        print(qualify(QUALIFICATION), flush=True)
    else:
        {"create": create, "run": run, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
