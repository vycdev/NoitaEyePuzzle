"""Validate a short original lift followed by a wider fallback at equal cost."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter, process_time
from unittest.mock import patch

from cohort import GEN, NOTE, RESULTS
import lift
from packets316 import CHOICES, digest, dump, prior, read, utc
from run316 import choose_candidates
from verify316 import check_witness_arm, replay_full, streaming_tapes

spec = importlib.util.spec_from_file_location("w334_prospective", Path(__file__).with_name("prospective.py"))
wide = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wide)
primary = wide.primary
DIRECTORY = GEN / "hybrid"
METHODS = wide.METHODS


def pins():
    return {"source": digest(Path(__file__)), "wide_source": digest(Path(wide.__file__))}


def create():
    DIRECTORY.mkdir(exist_ok=True)
    target = DIRECTORY / "schedule_freeze.json"
    primary.require_absent(target)
    protocol = DIRECTORY / "schedule.md"
    protocol.write_bytes(NOTE.read_bytes())
    dump(target, {"utc": utc(), "schedule": digest(protocol), **pins()})
    wide.create()


def authenticate():
    frozen = read(DIRECTORY / "schedule_freeze.json")
    if any(frozen[k] != expected for k, expected in pins().items()):
        raise ValueError("a hybrid schedule source changed")
    primary.check_digest(DIRECTORY / "schedule.md", frozen["schedule"])
    return frozen


def search(packet, reverse):
    start = lift.cpu_now()
    tapes = prior.make_tapes(packet["bodies"], CHOICES)
    proposals, ranked = lift.propose(packet, tapes, start)
    cost = lift.cpu_now() - start
    result = {"id": packet["id"], "proposals": proposals, "proposal_cpu": cost}
    if not reverse:
        result["baseline"] = lift.run_arm(packet, tapes, proposals, ranked, cost, "baseline")
    with patch.object(lift, "PROPOSER_CAP", 2):
        quick = lift.run_arm(packet, tapes, proposals, ranked, cost, "baseline")
    quick.pop("rows")
    result["quick"] = quick
    quick_cost = quick["lift_cpu"]
    if quick["full"]:
        picked = dict(quick["full"], bucket="quick_fixed")
        for name in METHODS[1:]:
            result[name] = {"cpu": quick["cpu"], "lift_cpu": quick_cost, "full": picked, "centers": []}
        result.update(census_cpu=0, census=[])
    else:
        survivors, census_cost = wide.radius_census(tapes, ranked)
        result.update(census_cpu=census_cost, census=survivors)
        virtual_charge = max(15, cost) + quick_cost
        for name in (METHODS[2:0:-1] if reverse else METHODS[1:]):
            stage = wide.wide_arm(tapes, ranked, survivors, virtual_charge, census_cost, name == "wide_coupled")
            stage["lift_cpu"] += quick_cost
            stage["cpu"] = cost + stage["lift_cpu"]
            result[name] = stage
    if reverse:
        result["baseline"] = lift.run_arm(packet, tapes, proposals, ranked, cost, "baseline")
    result["baseline"].pop("rows")
    return result


def run():
    schedule = authenticate()
    packets, freeze = wide.inputs()
    path = DIRECTORY / "outputs.json"
    seal = DIRECTORY / "outcome_seal.json"
    primary.require_absent(seal)
    data = read(path) if path.exists() else []
    if [r["id"] for r in data] != [p["id"] for p in packets[:len(data)]]:
        raise ValueError("hybrid checkpoint packet order changed")
    started = perf_counter()
    for i, packet in enumerate(packets[len(data):], start=len(data)):
        command = [sys.executable, "-B", __file__, "packet"]
        if i % 2:
            command.append("--reverse")
        job = subprocess.run(command, input=json.dumps(packet), capture_output=True, text=True, check=True)
        row = json.loads(job.stdout)
        data.append(row)
        dump(path, data)
        status = " / ".join(f"{name} {'full' if row[name]['full'] else 'UNKNOWN'} {row[name]['cpu']:.3f}s"
                            for name in METHODS)
        print(f"hybrid {i + 1}/{len(packets)} {packet['id']} {status}", flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(path), "freeze": freeze, "schedule": schedule,
                "wall": perf_counter() - started})


def audit():
    schedule = authenticate()
    packets, rows, seal = wide.sealed()
    if seal["schedule"] != schedule:
        raise ValueError("hybrid outcomes use a different allocation schedule")
    path = DIRECTORY / "audit.json"
    seal_path = DIRECTORY / "audit_seal.json"
    primary.require_absent(seal_path)
    start, wall = process_time(), perf_counter()
    audited = {}
    for i, (packet, row) in enumerate(zip(packets, rows, strict=True), start=1):
        tapes = streaming_tapes(packet["bodies"])
        proposals = row["proposals"]
        quick = check_witness_arm("unsplit", tapes, dict(row["quick"], rows=proposals))
        baseline = check_witness_arm("unsplit", tapes, dict(row["baseline"], rows=proposals))
        results = {"baseline": baseline}
        ranked = choose_candidates(proposals)
        if quick["grade"] == "WITNESS":
            if row["quick"]["lift_cpu"] > 2 or row["census"]:
                raise ValueError("hybrid short lift consumed outside its fixed allocation")
            for method in METHODS[1:]:
                if row[method]["full"] != dict(row["quick"]["full"], bucket="quick_fixed"):
                    raise ValueError("hybrid quick result changed between arms")
                results[method] = {"grade": "WITNESS", "bucket": "quick_fixed", "replay": quick["evidence"]}
        else:
            census, _ = wide.radius_census(tapes, ranked)
            if json.dumps(census) != json.dumps(row["census"]):
                raise ValueError("hybrid fallback census failed independent replay")
            menus = {slot: (pair, lift.reference(candidate), wide.buckets(surv, pair))
                     for (slot, pair, candidate), surv in zip(ranked, census, strict=True)}
            for method in METHODS[1:]:
                attempt_ = row[method]
                for center in attempt_["centers"]:
                    pair, origin, menu = menus[center["slot"]]
                    for bucket, attempts in center["attempts"].items():
                        if len(attempts) > len(menu[bucket]):
                            raise ValueError("hybrid fallback exceeded its ordered bucket")
                        for attempt, (flips, masks) in zip(attempts, menu[bucket]):
                            if list(flips) != attempt["flips"] or list(masks) != attempt["masks"]:
                                raise ValueError("hybrid fallback changed its ordered membership query")
                            if "witness" in attempt:
                                selected = attempt["witness"]
                                phases_fixed = tuple(selected["phases"][1:3]) == pair
                                if (lift.reference(selected) != origin ^ set(flips)
                                        or phases_fixed == bucket.endswith("released")
                                        or attempt["replay"] != replay_full(tapes, selected)):
                                    raise ValueError("hybrid fallback witness escaped its scope or failed replay")
                selected = attempt_["full"]
                if selected is not None and attempt_["cpu"] <= 30 and attempt_["lift_cpu"] <= 15:
                    results[method] = {"grade": "WITNESS", "bucket": selected["bucket"],
                                       "replay": replay_full(tapes, selected["witness"])}
                else:
                    results[method] = {"grade": "UNKNOWN"}
        audited[packet["id"]] = results
        print(f"hybrid audit {i}/{len(packets)} {packet['id']}", flush=True)
    dump(path, {"utc": utc(), "root": seal, "rows": audited, "cpu": process_time() - start,
                "wall": perf_counter() - wall})
    dump(seal_path, {"utc": utc(), "sha256": digest(path)})


def reveal():
    target = RESULTS / "hybrid.json"
    primary.require_absent(target)
    schedule = authenticate()
    frozen = wide.sealed()
    if frozen[2]["schedule"] != schedule:
        raise ValueError("hybrid reveal used a different schedule")
    dest = DIRECTORY / "summary"
    dest.mkdir(exist_ok=True)
    with patch.object(wide, "sealed", return_value=frozen), patch.object(wide, "RESULTS", dest):
        wide.reveal()
    dump(target, read(dest / "prospective.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "run", "packet", "audit", "reveal"))
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    with patch.object(wide, "DIRECTORY", DIRECTORY):
        if args.stage == "packet":
            print(json.dumps(search(json.load(sys.stdin), args.reverse)))
        else:
            {"create": create, "run": run, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
