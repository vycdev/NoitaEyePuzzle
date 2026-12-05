"""Use the same absolute-likelihood objective on the original-sized fit."""

import argparse
from pathlib import Path
from shutil import copyfile
from time import perf_counter

import absolute395 as absolute


DRIVER = absolute.DRIVER
PARENT_BULK, PARENT_RESULTS, NOTE = absolute.PARENT_BULK, absolute.PARENT_RESULTS, absolute.NOTE
BULK, RESULTS = PARENT_BULK / "absolute_primary", PARENT_RESULTS / "absolute_primary"


def frozen_inputs(rules):
    return {"script": rules.sha(Path(__file__)), "objective": rules.sha(Path(absolute.__file__)),
            "primary_freeze": rules.sha(PARENT_RESULTS / "freeze.json"),
            "primary_audit": rules.sha(PARENT_RESULTS / "audit.json")}


def prepare(drivers):
    rules, checker = drivers["protocol"], drivers["replay395"]
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up J", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up J" + content,
                "inputs": frozen_inputs(rules)})
    panels, _ = checker.read_sealed(PARENT_BULK, PARENT_RESULTS)
    hashes = {}
    for stage in absolute.STAGES:
        filename = f"transfer_{stage}.json"
        copyfile(PARENT_BULK / filename, BULK / filename)
        hashes[filename] = rules.sha(BULK / filename)
    amount = len(panels["training"])
    rules.store(RESULTS / "generation.json", {"sha256": hashes, "tickets": amount})
    rules.store(RESULTS / "transfer_registration_input.json",
                {"sha256": hashes["transfer_registration.json"], "tickets": amount})


def audit(drivers):
    began = perf_counter()
    rules, checker, packets = (drivers[name] for name in ("protocol", "replay395", "packets395"))
    panels, chosen = checker.read_sealed(BULK, RESULTS)
    previous_panels, old = checker.read_sealed(PARENT_BULK, PARENT_RESULTS)
    assert panels == previous_panels
    defined = PARENT_BULK / "quartets.json"
    receipt = rules.read(PARENT_RESULTS / "generation.json")
    assert rules.sha(defined) == receipt["sha256"][defined.name]
    cases, graded, seen = rules.read(defined)["cases"], [], set()
    for case in cases:
        row = {"language": case["language"], "index": case["index"], "status": case["status"]}
        graded.append(row)
        if case["status"] != "complete":
            continue
        for arm, token in case["tickets"].items():
            assert token not in seen
            seen.add(token)
            selected = chosen["selection"][token]
            row[arm] = {"status": selected["status"]}
            if selected["status"] == "complete":
                previous = old["selection"][token]
                assert previous["status"] == "complete"
                shards = [panels[stage][token] for stage in absolute.STAGES]
                assert sum(map(len, shards[0])) == 533
                row[arm] = absolute.details(shards, selected, chosen["registration"][token], chosen["score"][token],
                                            previous, case, drivers)
    assert chosen["selection"].keys() == seen
    summary = checker.grade(graded)
    for lang in packets.EDITIONS:
        for arm in packets.ARMS:
            completed = [row[arm] for row in graded if row["language"] == lang
                         and row.get(arm, {}).get("status") == "complete"]
            values = summary[lang]["arms"][arm]
            values["absolute_exact_fit_masks"] = sum(row["exact_fit_mask"] for row in completed)
            values["gain_exact_fit_masks"] = sum(row["earlier_exact_fit_mask"] for row in completed)
    rules.store(RESULTS / "audit.json", {"summary": summary, "cases": graded, "seconds": perf_counter() - began})
    print({"qualification": {lang: summary[lang]["qualification"] for lang in packets.EDITIONS},
           "paired": {lang: summary[lang]["arms"]["paired"] for lang in packets.EDITIONS}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "select", "register", "score", "audit"))
    stage = parser.parse_args().stage
    BULK.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    drivers["predictor"].BULK = drivers["replay"].BULK = PARENT_BULK
    absolute.BULK, absolute.RESULTS = BULK, RESULTS
    rules = drivers["protocol"]
    if stage == "prepare":
        prepare(drivers)
    else:
        assert rules.read(RESULTS / "freeze.json")["inputs"] == frozen_inputs(rules)
        previous = rules.read(PARENT_RESULTS / "freeze.json")
        for name, digest in previous["source"].items():
            assert rules.sha(DRIVER["ROOT"] / name) == digest
        for name, digest in previous["binaries"].items():
            assert rules.sha(PARENT_BULK / name) == digest
        operations = {"select": absolute.select, "register": lambda _: drivers["transfer"].register(),
                      "score": lambda _: drivers["transfer"].score(), "audit": audit}
        operations[stage](drivers)


if __name__ == "__main__":
    main()
