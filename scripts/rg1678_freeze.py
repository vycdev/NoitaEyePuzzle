"""Replay archived selector decisions and freeze the new calibration rule."""

from math import inf
from pathlib import Path
from sys import argv

from fm1577_common import awake, read, utc, write
import lf1672_run as prior
from ps1648_selector import Profile, decide as stock_decide
import rg1676_panel as development
import rg1676_run as opened
from rg1678_run import (FREEZE, INPUTS, OUT, PLANTS, ROLES, ROOT, SHUFFLES, checked,
                        configure, pin)
from sr1652_panel import refs_for
from sr1652_rule import REFERENCE_LIFT

WORKS = {
    "en": (145, 158, 768, 599, 4217, 2701, 219),
    "fi": (54956, 61617, 13564, 13445, 76292, 62510, 39261, 13682, 50135, 57053, 50784),
}
PASS_RULE = ("All four plants and all twenty controls must be adjudicated after sealing. "
             "At least three plants must be accepted with at least 1007 correct letters and a "
             "legal exact re-encryption of all nine ciphertext bodies, certifying every difference. "
             "Every control must resolve silently. A cap or unrun control fails this rule.")


def eligibility(raw, refs, frozen):
    """Use the pinned selector, lifting only the calibrated cutoff for the gap."""
    rule = frozen["stock"]
    floor = frozen["absolute"]["min_mean_log2_bits"]
    candidate, first = prior.lifted_select(raw, refs, rule, floor, -inf)
    row = prior.metrics(raw)
    five = raw["profiles"]["5"]
    profile = Profile(**five["evidence"], winner=0 if five["best"] is not None else None)
    _, stock_reason = stock_decide(profile, refs, rule | {"min_lift": -inf})
    reference = [ref["best"] for ref in refs if ref["best"] is not None]
    mean = row["absolute_mean_log2"]
    lift = row["absolute_lift_bits"]
    guards = []
    if not profile.candidates:
        guards.append("empty pool")
    else:
        if profile.winner is None:
            guards.append("tied top score")
        if profile.candidates > 1 and reference and profile.best is not None:
            if profile.best <= max(reference) + rule["null_margin"]:
                guards.append("top score within matched null envelope")
        if profile.candidates > 1 and profile.lead is not None and profile.lead < rule["min_lead"]:
            guards.append("top two candidates too close")
        if mean is not None and mean < floor:
            guards.append("absolute mean below floor")
        if lift is not None and lift < REFERENCE_LIFT:
            guards.append("absolute shuffle lift below inherited 1-bit minimum")
    return row | dict(eligible=candidate is not None, prethreshold_result=first,
                      stock_result=stock_reason, informative_references=len(reference),
                      failed_guards=guards, eligible_lift=lift if candidate is not None else None)


def archived():
    receipts, cases, qualified = {}, {}, {}
    review_leaders, review_controls, source_pins = development.historical_scores()
    receipts.update({row["path"]: row for row in source_pins})

    def receipt(directory, name):
        spec = prior.committed(directory / name)
        receipts[spec["path"]] = spec
        return read(checked(spec))

    def add(tag, raw, refs, is_plant, correct):
        assert tag not in cases
        if raw["status"] == "COMPLETE":
            cases[tag] = (raw, refs, is_plant)
            if correct is not None:
                assert is_plant and correct >= 1007
                qualified[tag] = correct

    precheck = receipt(prior.OUT, "PRECHECK.json")
    for name, record in precheck["replay"].items():
        raw = {role: read(checked(row["raw"])) for role, row in record["results"].items()}
        for role, pool in raw.items():
            refs = refs_for(raw, [other for other in prior.ROLES if other != role])
            add(f"{name}/{role}", pool, refs, role == "query", record["results"][role].get("correct"))
    for name, row in receipt(prior.OUT, "SHUFFLES.json").items():
        if row["status"] == "COMPLETE":
            add(name, read(checked(row["raw"])), [], False, None)
    grade = receipt(prior.OUT, "GRADE.json")
    sealed = receipt(prior.OUT, "DECISIONS.json")
    for group in ("queries", "nulls"):
        for name, row in sealed[group].items():
            plant = group == "queries" and name in PLANTS
            leader = (grade["plants"][name]["leader"] or {}) if plant else {}
            if row["status"] == "COMPLETE":
                add(f"1672/{name}", read(checked(row["raw"])), row["selection_references"],
                    plant, leader.get("correct") if leader.get("qualified") else None)
    dev = receipt(opened.OUT, "DEVELOPMENT.json")
    for group in ("queries", "nulls"):
        for name, row in dev[group].items():
            plant = group == "queries" and name in PLANTS
            leader = row["leader_grade"] or {}
            if row["status"] == "COMPLETE":
                add(f"800/{name}", read(checked(row["raw"])), row["references"],
                    plant, leader.get("correct") if plant and leader.get("qualified") else None)

    review = receipt(opened.OUT, "CALIBRATION.json")
    assert review_leaders.items() <= review["opened_leaders"].items()
    assert review_controls.items() <= review["completed_controls"].items()
    assert {name: prior.metrics(raw)["absolute_lift_bits"]
            for name, (raw, _, plant) in cases.items() if not plant} == review["completed_controls"]
    assert {name: prior.metrics(cases[name][0])["absolute_lift_bits"]
            for name in qualified} == review["opened_leaders"]
    return cases, qualified, list(receipts.values())


def freeze(deadline):
    assert not FREEZE.exists() and not INPUTS.exists()
    precheck = read(OUT / "PRECHECK.json")
    parent = read(checked(precheck["parent"]))
    inherited = read(checked(precheck["freeze_1676"]))
    cases, qualified, receipts = archived()
    records = {}
    current = parent["threshold"]
    for name, (raw, refs, plant) in cases.items():
        records[name] = eligibility(raw, refs, parent) | dict(
            correct_opened_leader=qualified.get(name), kind="plant" if plant else "control")
    leaders = sorted((records[name]["absolute_lift_bits"], name) for name in qualified)
    controls = {name: row for name, row in records.items() if row["kind"] == "control"}
    eligible_lifts = [(row["eligible_lift"], name) for name, row in controls.items()
                      if row["eligible_lift"] is not None]
    weakest = leaders[0]
    strongest = max(eligible_lifts, default=(0.0, None))
    gap = weakest[0] - strongest[0]
    triggers = ([f"{name} reached the inherited cutoff" for lift, name in eligible_lifts if lift >= current]
                + [f"{name} fell below the inherited cutoff" for lift, name in leaders if lift < current])
    threshold = (weakest[0] + strongest[0]) / 2 if gap >= 1 and triggers else current
    for name, (raw, refs, _) in cases.items():
        row = records[name]
        for key, cutoff in (("inherited", current), ("final", threshold)):
            selection, reason = prior.lifted_select(
                raw, refs, parent["stock"], parent["absolute"]["min_mean_log2_bits"], cutoff)
            row[key] = dict(accepted=bool(selection), reason=reason)
    accepted = [name for name, row in controls.items() if row["final"]["accepted"]]
    stopped = gap < 1 or bool(accepted)
    review = OUT / "CALIBRATION.json"
    write(review, dict(utc=utc(), status="STOP" if stopped else "READY", receipt_pins=receipts,
          weakest_opened_leader=weakest, strongest_eligible_control=strongest, gap_bits=gap,
          threshold_inherited=current, threshold=threshold, midpoint_triggers=triggers,
          completed_controls=len(controls), eligible_defined_controls=len(eligible_lifts),
          opened_correct_leaders=len(leaders), accepted_controls=accepted, rows=records))

    extra = ("w4gatepack_1581_20261122/SOURCE_AUDIT_SUPPLEMENT.json",
             "singleton770_1652_20261123/SOURCE_HEADER_REPAIRS.json",
             "singleton770_1652_20261123/SOURCE_METADATA_RECOVERY.json",
             "rung800_1676_20261123/DEV_INPUTS.json")
    refs = inherited["reservations"] + [prior.committed(ROOT / "results" / name) for name in extra]
    scripts = [pin(ROOT / "scripts" / f"rg1678_{name}.py")
               for name in ("run", "worker", "freeze", "panel")]
    preserved = ("stock", "decision", "absolute", "row_pool", "models", "versions",
                 "removed_guard", "law", "generator", "crop_rule", "full_shuffle")
    assert awake() < deadline
    write(FREEZE, {field: inherited[field] for field in preserved} | dict(
        step=1678, utc=utc(), synthetic_only=True, status="STOP" if stopped else "READY",
        gap_rule="Subtract the strongest defined lift among completed controls that pass all "
                 "inherited stock, fallback and absolute mean guards with the calibrated lift cutoff omitted, "
                 "from the weakest opened correct leader. Use zero if no qualifying control lift is defined. "
                 "Keep the inherited cutoff unless an eligible control reaches it or a correct leader falls below it. "
                 "On either trigger take the midpoint if the gap is at least one bit. "
                 "Do not draw a panel with a gap below one bit or any full-selector control accept.",
        parent_1672=precheck["parent"], parent_1676=precheck["freeze_1676"],
        precheck=pin(OUT / "PRECHECK.json"), start=pin(OUT / "START.json"),
        calibration=pin(review), native=precheck["native"], code=inherited["code"] + scripts,
        threshold=threshold, gap_bits=gap, reservations=refs, source_candidates=WORKS,
        plant_order=PLANTS, shuffle_order=SHUFFLES, null_roles=ROLES,
        shuffle_seeds={name: 1678250+i for i, name in enumerate(PLANTS)},
        null_seeds={name: dict(zip(ROLES, (1678400+4*i+j for j in range(4)), strict=True))
                    for i, name in enumerate(PLANTS)},
        matched_nulls="Use both 1652 seeded null roles twice, with two independent seeds per role. "
                      "Seal the repeat-free one-body suffix shuffles for every possible weak body. "
                      "Reuse the independently verified parent prefix for the identical crop and retain its fixed bodies.",
        references="Preserve the 1672 reference sets: each plant sees its primary pair, each matched "
                   "null sees the other null of its own pair, and a full shuffle sees no reference. "
                   "The second pair adds two independently scored controls per plant.",
        null_order="Plant order, then null0, null1, null0-repeat and null1-repeat.",
        budgets=dict(hard_awake=12600, stage0=900, stage1=1200, stage2=1800, prefix=900,
                     pool=300, workers=1, closeout_reserve=180, optional_min_remaining=3000),
        pass_rule=PASS_RULE,
        answer_policy="Separate answer and source files from worker requests. Audit hooks deny their "
                      "access in the solver and both workers. Publish the freeze, packet and answer "
                      "hashes, and output seal in order, and reveal only in the post-seal evaluator."))


if __name__ == "__main__":
    assert argv[1:] == ["freeze"]
    configure()
    with prior.stages("Stage 1 calibration and freeze", 1200) as stop:
        freeze(stop)
