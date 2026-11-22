"""Verify the running job's sealed records without writing to its copy."""

import argparse
from pathlib import Path

from nj1606_common import (DECK, LR, OLD_DATA, OLD_OUT, OUT, ROOT, SLOT, WORK, awake,
                           grade, mask, pin, protected_positions, read, record, replay,
                           setup, shuffle, stage, verify, write)

GRADE = OUT / "grade_partial"


def old_input(unit, role):
    spec = read(OLD_OUT / "INPUTS.json")["units"][unit][role]
    return OLD_OUT.parents[1] / spec["path"]


def pin_old_unit(unit):
    manifest = read(OLD_OUT / "INPUTS.json")
    return {role: verify(spec, old_input(unit, role))
            for role, spec in manifest["units"][unit].items()}


def stage0():
    deadline = stage(0, 900)
    try:
        lr = read(LR / "STAGE0.json")
        assert lr["status"] == "PASS"
        pins = dict(history=[pin(LR / name) for name in
                             ("STAGE0.json", "PLAN.md", "SOURCE_PINS.json", "RUN_29_EN.json")],
                    dormant_job=pin(SLOT / "JOB.json"))
        sources = read(LR / "SOURCE_PINS.json")
        pins["engine"] = [verify(spec) for spec in sources["source"]]
        pins["native"] = verify(sources["native"])
        pins["previous_freeze"] = verify(sources["previous_freeze"])
        pins["w4_inputs"] = {
            label: (verify(lr[label], ROOT.parent / lr[label]["path"]) if label == "en29" else {
                k: verify(v, ROOT.parent / v["path"]) for k, v in lr[label].items()
            }) for label in ("en29", "en33", "fi33")
        }
        pins["running_job_manifest"] = verify(
            read(OLD_DATA / "LEDGER.json")["frozen"]["input_manifest"], OLD_OUT / "INPUTS.json")
        pins["running_job_inputs"] = {unit: pin_old_unit(unit) for unit in ("43-en-full", "43-fi-null")}
        cert_spec = read(LR / "RUN_29_EN.json")["certificate"]
        witness = verify(cert_spec, ROOT.parent / cert_spec["path"])
        packet = read(ROOT.parent / lr["en29"]["path"])
        checked = replay(packet, read(ROOT / witness["path"]), "W4")
        assert awake() < deadline
    except Exception as error:
        record("STAGE0", status="STAGE0-FAIL", error=repr(error))
        return False
    record("STAGE0", status="PASS", pins=pins, witness=witness, replay=checked)
    return True


def confirm_null():
    historical = read(DECK / "NULL_INPUT.json")
    pinned = pin_old_unit("43-fi-null")
    reference = read(DECK / "STAGE0.json")
    plant = reference["plants"]["43-fi"]
    full = read(ROOT / verify(plant["modes"]["full"]["files"]["packet"])["path"])
    truth = read(ROOT / verify(plant["answer"])["path"])
    replay(full, truth, "L1249")
    masked = mask(full, reference["partial_prefixes"])
    null = read(old_input("43-fi-null", "packet"))
    root = old_input("43-fi-null", "root")
    assert pinned["packet"] == verify(historical["packet"], old_input("43-fi-null", "packet"))
    verify(plant["modes"]["7_8"]["files"]["root"], root)
    verify(historical["root"], root)
    protected = protected_positions()
    assert len(protected) == historical["geometry_protected_cells"]
    assert plant["seeds"]["shuffle"] == historical["shuffle_seed"]
    regenerated, checks = shuffle(masked, reference["partial_prefixes"], protected, historical["shuffle_seed"])
    assert regenerated == null and checks == historical["changed_by_message"]
    return dict(root_plant=plant["modes"]["full"]["files"]["packet"],
                root_key=plant["answer"], matched_root_domains=pinned["root"],
                construction=pin(DECK / "NULL_INPUT.json"), seed=historical["shuffle_seed"],
                unchanged_prefix_letters=sum(reference["partial_prefixes"]),
                protected_positions=len(protected), changed_by_message=checks)


def finished(unit, row):
    inputs = pin_old_unit(unit)
    # The ledger stores paths relative to the running copy.
    spec = row["snapshot"]
    snapshot_path = OLD_OUT.parents[1] / spec["path"]
    snapshot = verify(spec, snapshot_path)
    raw = read(snapshot_path)
    timing = row["timing"]
    assert timing["reaped"] and raw["status"] == row["solver_status"]
    output = dict(unit=unit, status=row["outcome"], timing=timing, inputs=inputs,
                  snapshot=snapshot, solver_status=raw["status"], conflicts=raw["sat"]["conflicts"])
    if unit == "43-fi-null":
        assert row["outcome"] == raw["status"] == "UNSAT"
        assert timing["returncode"] == 0 and not timing["watchdog"]
        assert not raw["certificates"] and not raw["replay_rejections"]
        output["shuffle"] = confirm_null()
    elif row["outcome"] == "CERTIFIED":
        assert timing["returncode"] == 0 and not timing["watchdog"]
        assert raw["certificates"] and not raw["replay_rejections"]
        packet, truth = (read(old_input(unit, role)) for role in ("packet", "answer"))
        assert truth["plaintext"] == packet["crib"]
        output["grades"] = []
        for cert in raw["certificates"]:
            key = cert["witness"]
            result = grade(packet, truth, key, "L1249")
            assert result["correct"] == result["total"] and result["text_sha256"] == cert["text_sha256"]
            output["grades"].append(dict(result, witness={k: key[k] for k in ("q", "T")}))
        output["planted_key"] = {k: truth[k] for k in ("q", "T")}
    else:
        assert not raw["certificates"] and not raw["replay_rejections"], row["outcome"]
        output["grade"] = "No full-text certificate to replay"
    return output


def stage1(closeout=False):
    deadline = None if closeout else stage(1, 1800)
    ledger = read(OLD_DATA / "LEDGER.json")
    units = ("57-fi-full",) if closeout else ("43-en-full", "43-fi-null", "57-fi-full")
    grades = {}
    for unit in units:
        try:
            if deadline is not None and awake() >= deadline:
                raise TimeoutError("Stage 1 awake limit reached")
            if unit in ledger["finished"]:
                result = finished(unit, ledger["finished"][unit])
            elif unit == "57-fi-full":
                live = ledger["attempts"].get(unit, [{}])[-1]
                result = dict(unit=unit, status="STILL_RUNNING", sample_utc=read(OLD_DATA / "PROGRESS.json")["utc"],
                              active={k: live.get(k) for k in
                                      ("awake_seconds", "cap_awake_seconds", "conflicts", "peak_rss_bytes")})
            else:
                raise ValueError("Expected a finished unit in the live ledger")
        except Exception as error:
            result = dict(unit=unit, status="GRADE-ALARM", error=repr(error))
        suffix = "-closeout" if closeout else ""
        path = GRADE / f"{unit}{suffix}.json"
        write(path, result)
        grades[unit] = dict(status=result["status"], receipt=pin(path))
    status = "GRADE-ALARM" if any(row["status"] == "GRADE-ALARM" for row in grades.values()) else "PASS"
    record("GRADE_CLOSEOUT" if closeout else "STAGE1", status=status, units=grades)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("pins", "grade", "closeout"))
    opts = parser.parse_args()
    setup(WORK / "tmp")
    if opts.phase == "pins":
        raise SystemExit(0 if stage0() else 1)
    stage1(closeout=opts.phase == "closeout")
