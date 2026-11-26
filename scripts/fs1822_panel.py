"""Prepare the reduced-input panel, seal decisions and grade legal replay."""
from collections import Counter
from hashlib import sha256
from random import Random
from unittest.mock import patch

import fs1817_panels as frozen_panels
from fs1817_stages import DEV, commit, grade, push
from fs1822_run import (CUTS, FREEZE_REV, OPENED_REV, OUT, PREV, WORK, checked, checkpoint,
                        configure, copy_opened, run_reader, tracked)
from ft1578_runtime import pin, read, write

FRESH = ("opened-en0", "opened-fi0", "opened-fi1", "opened-en1")
PILOT = ("pilot-shuffle", "opened-fi0", "opened-fi1", "dev-en-1", "dev-fi-1",
         "dev-en-2", "dev-fi-3", "opened-en0", "opened-en1")
SHUFFLE_SEED = int.from_bytes(sha256(b"freesite8_1822/pilot-shuffle").digest()[:8], "big")


def truncate(packet):
    lengths = tuple(map(len, packet["crib"]))
    crib = []
    for row, cut in zip(packet["crib"], CUTS, strict=True):
        assert all(value is not None for value in row[:cut])
        crib.append(row[:cut] + [None] * (len(row) - cut))
    assert lengths == tuple(map(len, crib)) and sum(CUTS) == 720
    assert "sites" not in packet
    return packet | {"crib": crib}


def shuffle(packet, seed):
    rng = Random(seed)
    crib = []
    for row, cut in zip(packet["crib"], CUTS, strict=True):
        letters = row[:cut]
        rng.shuffle(letters)
        assert letters != row[:cut] and Counter(letters) == Counter(row[:cut])
        assert all(x is None for x in row[cut:])
        crib.append(letters + row[cut:])
    return packet | {"crib": crib}


def get_setup():
    freeze = tracked(PREV / "PANEL_FREEZE.json", FREEZE_REV)
    rule = checked(freeze["rule"])
    return freeze, rule


def save_packet(tag, packet):
    path = WORK / "inputs" / f"fs1822-{tag}.blind.json"
    write(path, packet)
    return pin(path)


def pilot_inputs():
    sources, packets = {}, {}
    for tag in (*DEV, *FRESH):
        stage = 4 if tag in DEV else 3
        decision = tracked(PREV / f"STAGE{stage}_DECISION_{tag}.json", OPENED_REV)["decision"]
        sources[tag] = copy_opened(decision["input"])
        data = checked(sources[tag])
        assert sum(x is not None for row in data["packet"]["crib"] for x in row) == 840
        packets[tag] = save_packet(tag, truncate(data["packet"]))
    packets["pilot-shuffle"] = save_packet(
        "pilot-shuffle", shuffle(checked(packets["opened-en0"]), SHUFFLE_SEED))
    return checkpoint("PILOT_INPUTS", status="PINNED_BEFORE_SEARCH", cuts=CUTS, sources_840=sources,
                      packets=packets, order=PILOT, shuffle_seed=SHUFFLE_SEED,
                      matched_shuffle={"pilot-shuffle": "opened-en0"},
                      preparation="Refit banks, move proposals and settled sites from 720 letters",
                      pilot_gate={"reads": 5, "of": 8, "shuffle": "PROVED_KEYLESS"})


def search_panel(h, fit, freeze, rule, stage, intake):
    decisions, preparation = {}, {}
    for tag in intake["order"]:
        name = f"STAGE{stage}_DECISION_{tag}"
        if saved := read(OUT / f"{name}.json"):
            decisions[tag], preparation[tag] = saved["decision"], saved["preparation"]
            continue
        try:
            h.require_time()
            checkpoint(f"STAGE{stage}_CURRENT", status="RUNNING", case=tag, phase="prepare")
            with patch.object(frozen_panels, "WORK", WORK):
                data, prep = frozen_panels.prepare(h, fit, freeze, "fs1822-" + tag,
                                                   checked(intake["packets"][tag]), rule)
            h.require_time()
            checkpoint(f"STAGE{stage}_CURRENT", status="RUNNING", case=tag, phase="reader")
            decision = run_reader(h, "fs1822-" + tag, data | {"rule": rule})
        except TimeoutError:
            break
        decisions[tag], preparation[tag] = decision, prep
        checkpoint(name, status="DECIDED", case=tag, decision=decision, preparation=prep)
        if decision["status"] in {"SESSION_LIMIT", "AWAKE_LIMIT", "TIMEOUT"}:
            break
    return decisions, preparation


def seal_panel(stage, intake, decisions, preparation):
    path = OUT / f"STAGE{stage}_SEALED.json"
    checkpoint(path.stem, status="SEALED_BEFORE_GRADING", decisions=decisions, preparation=preparation,
               unstarted=[tag for tag in intake["order"] if tag not in decisions])
    return commit(f"Seal step 1822 stage {stage} synthetic reader decisions", [path])


def wrong_coverage(trace, wrong):
    wrong_ids = {row["id"] for row in wrong}
    return [dict(units=c["units"], released=c["released"], wrong_still_held=sorted(
        wrong_ids - set(c["released"])), prefix_verdict=c["verdict"], full_verdict=c.get("full_verdict"),
        fixed_prefix_verdict=c.get("fixed_prefix_verdict"), continued=c.get("continued", False),
        continued_verdict=c.get("continued_verdict")) for c in trace.get("candidates", [])]


def grade_plant(old, tag, decision, answer, *, reference="planted"):
    from fs1808_diagnose import rotated_witness

    data = checked(decision["input"])
    (anchor,) = [i for i, menu in enumerate(data["menus"]) if menu == [0]]
    truth = rotated_witness(data["packet"], answer, anchor)
    result = grade(old, decision, truth)
    result["pin_comparison"] = reference
    trace = checked(decision["output"]) if decision["output"] else {}
    result["attempts"] = wrong_coverage(trace, result["wrong_pins"])
    return result


def pilot_grade(old, intake, decisions):
    from fs1822_eval import opened_grade

    dev = tracked(PREV / "DEVELOPMENT_INPUTS.json", OPENED_REV)
    results = {}
    for tag, decision in decisions.items():
        if tag in intake["matched_shuffle"]:
            results[tag] = grade(old, decision)
        elif tag in dev["answers"]:
            answer = dev["answers"][tag]
            results[tag] = grade_plant(old, tag, decision,
                                       dict(packet=checked(answer["packet"]), key=checked(answer["evaluator"])))
        else:
            results[tag] = opened_grade(old, tag, decision, intake["sources_840"][tag])
    return results


def summarize(stage, intake, decisions, grades, revision, minimum):
    null, = intake["matched_shuffle"]
    cases = [tag for tag in intake["order"] if tag != null]
    missing = [tag for tag in intake["order"] if tag not in decisions or decisions[tag]["status"] in
               {"SESSION_LIMIT", "AWAKE_LIMIT", "TIMEOUT"}]
    passed = sum(grades.get(tag, {}).get("qualified", False) for tag in cases)
    keyless = grades.get(null, {}).get("qualified", False)
    status = "PASS" if passed >= minimum and keyless else "STOP"
    return checkpoint(f"STAGE{stage}", status=status, qualified=passed, total_plants=len(cases),
                      shuffle_keyless=keyless, incomplete=missing, cases=grades, seal_commit=revision,
                      reader_cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in decisions.values()),
                      gate_credit=False)


def run(stage, end):
    freeze, rule = get_setup()
    h, fit, old = configure(end - 45 if stage == 2 else end)
    if stage == 2:
        assert read(OUT / "STAGE1.json"), "Complete the evaluator-guided replay first"
        intake = read(OUT / "PILOT_INPUTS.json") or pilot_inputs()
        decisions, prep = search_panel(h, fit, freeze, rule, stage, intake)
        seal_panel(stage, intake, decisions, prep)
        revision = push()
        grades = pilot_grade(old, intake, decisions)
        return summarize(stage, intake, decisions, grades, revision, 5)
    assert stage == 3 and read(OUT / "STAGE2.json")["status"] == "PASS"
    from fs1822_fresh import run_fresh
    return run_fresh(end, h, fit, old, freeze, rule)
