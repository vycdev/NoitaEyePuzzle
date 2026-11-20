"""Recheck toys and the archived 1492 natural-text control before the new freeze."""
from random import Random

import ro30b_1496_common as run
import numpy as np
from ds1484_packets import replay
from ro30_1492_plants import PILOT, PILOT_SEED
from sg1470_packets import normalized_hash


def reproduce_pilot(menu):
    frozen = run.read(run.PARENT / "STAGE1.json")
    book = run.read(run.PARENT / "SOURCES.json")["books"][0]
    rng = Random(PILOT_SEED)
    chosen = rng.sample(run.read(run.PARENT / "FAMILY.json")["non_default"], len(PILOT))
    assert chosen[0] == frozen["plan"][0]["layout"] and book["case"] == "en0"
    folder = run.WORK / "inputs" / "regenerated1492"
    folder.mkdir(exist_ok=True)
    row = menu[chosen[0]]
    path, answer = run.plants.stage_plant(folder, "en0", row, book, rng.getrandbits(64),
                                         rng.getrandbits(64), run.plants.public_model())
    old_input = run.pipe.checked(frozen["cases"]["en0"]["input"])
    actual, expected = run.read(path), run.read(old_input["path"])
    assert actual == expected | {key: actual[key] for key in ("lm", "source_model")}
    case = run.pipe.withheld(path)
    answer_file = run.WORK / "answers" / "pilot1492_en0.json"
    run.write(answer_file, answer["answer"])
    return case, row, answer_file, dict(input=run.pin(path), archived_input=old_input,
                                       answer_sha256=normalized_hash(answer), layout=row["id"])


def supplied_witness(case, layout, answer_file):
    directory = run.WORK / "inputs" / "regenerated1492" / "supplied"
    packet, root, receipt = yield from run.prior.root_for(run.pipe.clamped(case, layout), directory, "archive_key")
    witness = yield from run.prior.job_result("archive_key", "witness", 180, packet, root, answer_file)
    assert witness["status"] == "SAT" and witness["messages"] == 9
    return dict(witness, root=receipt)


def archived_selectors(menu):
    historical = run.read(run.PARENT / "STAGE1.json")["cases"]
    result = {}
    for tag in PILOT:
        old = historical[tag]
        case = run.pipe.withheld(run.pipe.checked(old["input"])["path"])
        searches = old["searches"]
        for item in searches.values():
            run.pipe.checked(item["native"])
        _, pool = run.pipe.pools(case, menu, searches)
        decision = run.decisions(pool, searches, old["layout_survivors"])
        key = run.read(run.PRIOR_WORK / "answers" / "pilot" / f"{tag}.json")["answer"]
        truth = np.frombuffer(replay(run.pipe.clamped(case, menu[old["true_layout"]]).packet(), key), dtype=np.uint8)
        result[tag] = run.grade(pool, decision, truth)
    assert result["en0"]["certificates"] == 28 and result["en0"]["U"] is None
    assert result["fi0"]["certificates"] == 1 and result["fi0"]["U"]["correct"] == 1027
    assert result["fi0"]["route"] == "U" and result["en0"]["route"] == "C1"
    return result


def checks():
    run.checkpoint("STAGE0_START", status="CHECKING_REUSE")
    pins = run.blobs()
    assets = run.assets()
    menu, legal = run.family()
    case, layout, answer, regeneration = reproduce_pilot(menu)
    tasks = [(f"toy_{n}_{seed}", run.prior.job_result(f"toy_{n}_{seed}", "toy", 120, n, seed))
             for n in (7, 9) for seed in (0, 2, 5)]
    tasks.extend((
        ("supplied", supplied_witness(case, layout, answer)),
        ("refute", run.pipe.refute(case, list(menu.values()), run.WORK / "inputs" / "old_scan", "old_scan")),
    ))
    results = run.prior.run_tasks(tasks)
    supplied, scan = results.pop("supplied"), results.pop("refute")
    wrong = [row["id"] for row in scan["rows"] if row["id"] in legal and row["id"] != layout["id"]
             and row["status"] == "UNSAT" and row["layer"] != "identity"]
    assert scan["survivors"] == [layout["id"]] and wrong
    run.checkpoint("STAGE0_CHECKS", status="PASS", pins=pins, assets=assets, toys=results,
                   regenerated=regeneration, supplied=supplied, wrong_layouts_unsat=wrong,
                   archived_refuter=run.scan_summary(scan), archive_selectors=archived_selectors(menu))


if __name__ == "__main__":
    run.setup()
    checks()
