"""Remove the supplied word while preserving the original sealed observations."""

import argparse
import time
from collections import Counter, defaultdict

from literal import witness
from score_packets import assess
from setup_w266 import (BOUNDARY, CAPS, RESULTS, SITES, SOURCE_WIDTH, WORK,
                        load, record, save, utc)


def score():
    start, clock = utc(), time.perf_counter()
    seal = load(RESULTS / "seal.json")
    assert seal["packets"] == record(WORK / "packets.json")
    outputs = {}
    for ident, packet in load(WORK / "packets.json").items():
        outputs[ident] = assess({**packet, "word": ""}, ident)
    receipt = {"decisions": save(WORK / "no_word_decisions.json", outputs, compact=True),
               "original_packets": seal["packets"], "start_utc": start, "end_utc": utc(),
               "seconds": time.perf_counter() - clock}
    save(RESULTS / "no_word_seal.json", receipt)
    print(receipt)


def grade():
    start, clock = utc(), time.perf_counter()
    control_seal = load(RESULTS / "no_word_seal.json")
    original_seal = load(RESULTS / "seal.json")
    assert control_seal["decisions"] == record(WORK / "no_word_decisions.json")
    assert original_seal["decisions"] == record(WORK / "decisions.json")
    assert control_seal["original_packets"] == record(WORK / "packets.json")
    stages = ("packets", "decisions", "no_word_decisions")
    packets, before, after = (load(WORK / f"{stage}.json") for stage in stages)
    grades = load(RESULTS / "grades.json")["cases"]
    summary, effects, counters = defaultdict(Counter), {}, Counter()
    for ident, old in before.items():
        new = after[ident]
        case = grades[ident]
        packet = {**packets[ident], "word": ""}
        edits = {}
        for stage, count in (("two", 2), ("three", 3)):
            extra, unresolved = [], []
            for pinned, unpinned in zip(old[stage], new[stage]):
                assert pinned["script"] == unpinned["script"]
                if pinned["status"] == "viable":
                    assert unpinned["status"] == "viable" or unpinned["status"] in CAPS
                if unpinned["status"] == "viable":
                    counters["replayed_registered_cells"] += witness(
                        packet, unpinned["witness"], count, SOURCE_WIDTH, BOUNDARY, SITES)
                    counters["witnesses_" + stage] += 1
                    if pinned["status"] not in CAPS | {"viable"}:
                        extra.append(unpinned["script"])
                if unpinned["status"] in CAPS:
                    unresolved.append(unpinned["script"])
            if extra or unresolved:
                edits[stage] = {"additional_witnesses": extra, "caps": unresolved}
        for field in ("two_call", "shared_call", "call"):
            goal = case["expected"]
            block = summary[case["language"], case["arm"], field]
            block["cases"] += 1
            block["old_exact"] += goal is not None and old[field] == goal
            block["no_word_exact"] += goal is not None and new[field] == goal
            block["no_word_false"] += new[field] is not None and new[field] != goal
            block["lost_original_call"] += old[field] is not None and new[field] is None
            if old[field] != new[field]:
                edits[field] = {"original": old[field], "no_word": new[field]}
        if edits:
            effects[ident] = edits
    report = {"summary": {".".join(key): value for key, value in summary.items()},
              "checks": counters, "changed": effects, "start_utc": start, "end_utc": utc(),
              "seconds": time.perf_counter() - clock}
    save(RESULTS / "no_word_grades.json", report)
    print({"summary": report["summary"], "checks": counters, "changed_cases": len(effects)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("score", "grade"))
    {"score": score, "grade": grade}[parser.parse_args().stage]()
