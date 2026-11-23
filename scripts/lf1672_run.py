"""Recheck and calibrate the 840-letter puzzle selector in a single-worker run."""

import json
from pathlib import Path
import sys
from unittest.mock import patch

from fm1577_common import ROOT, awake, read, replay, write
from se1669_run import (CUTS, OUT as PILOT, committed, crop,
                        preflight as preflight_pilot)
import ca1670_calibrate as calibration
from ore1638_checks import legal_witness
from ps1648_selector import load_model
import s770_1650_panel as shape
import sr1652_panel as stack
from sr1652_rule import REFERENCE_LIFT, candidate_score, select
import sr1652_runtime as runtime

WORK = ROOT / "generated/lift840_1672"
OUT = ROOT / "results/lift840_1672_20261123"
SHUFFLES = ("trial-fi0-shuffle", "trial-en1-shuffle", "trial-fi1-shuffle", "trial-en0-shuffle")
ROLES = ("null0", "null1")
PROTOCOL = calibration.OUT / "PROTOCOL.json"
PREFIX_CAP, POOL_CAP, RESERVE = 900, 300, 180
checked, pin = runtime.checked, runtime.pin


def configure():
    with patch.multiple(calibration, WORK=WORK, OUT=OUT):
        calibration.configure()
    stack.worker = worker


def worker(label, script, cap, arguments):
    modes = {"sr1652_prefix": "prefix", "sr1652_pool": "pool"}
    assert cap == {"sr1652_prefix": PREFIX_CAP, "sr1652_pool": POOL_CAP}[script]
    return runtime.child(label, lambda stop, budget: [
        sys.executable, "-B", "scripts/lf1672_worker.py", modes[script],
        *arguments(stop, budget)], cap, uses_deadline=True, allowed_cap=True)


def leader(result):
    return (result.get("absolute") or {}).get("eligible")


def lifted_select(result, references, rule, mean_floor, threshold):
    """Apply the original stock/fallback guards with only the pool margin removed."""
    if result["status"] != "COMPLETE":
        return None, "unresolved pool"
    candidate, reason, branch = select(result, references, rule | {"min_lift": float("-inf")}, mean_floor)
    if candidate is None:
        return None, reason
    scores = leader(result)
    assert scores is not None and candidate == scores["certificate"]
    if scores["score"] < mean_floor:
        return None, "absolute mean below floor"
    if scores["lift"] < max(threshold, REFERENCE_LIFT):
        return None, "absolute shuffle lift below floor"
    return candidate, branch


def metrics(result):
    row = result.get("profiles", {}).get("5", {}).get("evidence", {})
    absolute = leader(result) or {}
    return dict(legal_readings=row.get("candidates"), fivegram_score=row.get("best"),
                margin_bits=row.get("lift"), absolute_lift_bits=absolute.get("lift"),
                absolute_mean_log2=absolute.get("score"))


def stages(name, cap=None):
    from contextlib import contextmanager

    @contextmanager
    def bounded():
        deadline = min(runtime.STOP - RESERVE, awake() + cap) if cap else runtime.STOP - RESERVE
        prior = runtime.STOP
        with runtime.stage(name):
            try:
                runtime.STOP = deadline + RESERVE
                yield deadline
            finally:
                runtime.STOP = prior
    return bounded()


def stage0(deadline):
    prior = read(checked(committed(PROTOCOL)))
    for spec in prior["scripts"]:
        checked(spec)
    with (patch("se1669_run.WORK", WORK), patch("se1669_run.OUT", OUT),
          patch("se1669_run.write") as capture):
        preflight_pilot()
    (_, checked_protocol), _ = capture.call_args
    for field in ("prior_freeze", "direct_pins_verified", "prefix", "models", "stock", "absolute",
                  "row_pool", "law", "known_key_toy"):
        assert json.loads(json.dumps(checked_protocol[field])) == prior[field], field
    assert (prior["direct_pins_verified"], prior["prefix"]["code_pins_verified"], len(prior["models"])) == (26, 87, 2)
    models = {}
    rows = {}
    for label in ("trial-fi0", "trial-en1", "trial-fi1", "trial-en0"):
        old_pilot = label == "trial-en0"
        old_out = PILOT if old_pilot else calibration.OUT
        old_work = ROOT / ("generated/sealed840_1669" if old_pilot else "generated/calib840_1670")
        path = old_out / ("PILOT_EN0.json" if old_pilot else f"RUN_{label}.json")
        doc = read(checked(committed(path)))
        name, panels = ("pilot-" + label, doc["outcome"]) if old_pilot else (label, doc)
        language = prior["cases"][label]["language"]
        if language not in models:
            model = next(spec for spec in prior["models"] if f"model_{language}" in spec["path"])
            models[language] = load_model(checked(model))[5]
        results = {}
        for role in ("query", *ROLES):
            assert awake() < deadline
            receipt = panels["pools"][role]
            request = read(checked(receipt["request"]))
            raw_path = old_work / "tmp" / f"{name}-{role}-pool-output.json"
            raw = read(raw_path)
            assert raw["status"] == receipt["status"] == "COMPLETE"
            assert raw["streams"] == receipt["streams"]
            for spec in raw["streams"]:
                checked(spec)
            assert stack.summary(raw)["absolute"] == receipt["absolute"]
            assert raw["profiles"]["5"]["evidence"] == receipt["stock"]
            result = dict(raw=pin(raw_path), **metrics(raw))
            candidate = leader(raw)
            if candidate:
                packet, fixed = request["packet"], request["fixed"]
                cert = candidate["certificate"]
                assert legal_witness(packet, cert) == replay(packet, cert, "W4") == 9
                opened = [i for i, body in enumerate(fixed) if None in body]
                computed = candidate_score(models[language], packet, cert, opened)
                expected = receipt["absolute"]["eligible"]
                assert computed["bodies"] and len(computed["bodies"]) == len(expected["bodies"])
                for metric in ("lift", "score"):
                    assert abs(computed[metric] - expected[metric]) <= 1e-6
                result["recomputed"] = computed
                if role == "query":
                    grading = (read(checked(committed(PILOT / "PILOT_REPLAY.json")))[
                        "unselected_fivegram_leader_grade"] if old_pilot else receipt["leader_grade"])
                    assert grading["qualified"] and grading["reading_sha256"] == stack.reading_hash(cert)
                    result["correct"] = grading["correct"]
            else:
                assert role != "query" and result["legal_readings"] == 0
            results[role] = result
        rows[label] = dict(results=results, receipt=pin(path))
    write(OUT / "PRECHECK.json", dict(status="PASS", protocol=pin(PROTOCOL),
          direct_pins=26, prefix_pins=87, models=prior["models"], toy=prior["known_key_toy"],
          free_disk_bytes=checked_protocol["free_disk_bytes"], replay=rows))


def stage1(deadline):
    prior = read(checked(read(OUT / "PRECHECK.json")["protocol"]))
    mean_floor = prior["absolute"]["min_mean_log2_bits"]
    rows = {}
    for label in SHUFFLES:
        if awake() >= deadline:
            rows[label] = dict(status="NOT_RUN_STAGE_LIMIT")
            continue
        with runtime.stage("Stage 1 " + label):
            item = prior["cases"][label]
            packet = read(checked(item["packet"]))
            prefix, key = stack.prefix(label, packet)
            row = dict(prefix=prefix, status=prefix["solver_status"])
            if key is not None and awake() < deadline:
                with patch.object(shape, "CUTS", CUTS):
                    fixed, weak, _ = stack.constraints(packet, key, item["language"])
                raw = stack.pool(label + "-query", packet, key, fixed, weak, item["language"])
                choice, reason, branch = select(raw, [], prior["stock"]["rule"], mean_floor)
                row.update(status=raw["status"], **metrics(raw), stock_fired=bool(choice),
                           stock_reason=reason, stock_branch=branch, weak_body=weak+1,
                           dependent_nulls="optional; not evaluated", pool=stack.summary(raw),
                           raw=pin(WORK / "tmp" / f"{label}-query-pool-output.json")
                           if (WORK / "tmp" / f"{label}-query-pool-output.json").exists() else None)
            elif key is not None:
                row.update(status="NOT_RUN_STAGE_LIMIT")
            rows[label] = row
            write(OUT / "SHUFFLES.json", rows)
    write(OUT / "SHUFFLES.json", rows)


if __name__ == "__main__":
    configure()
    name, action, limit = {
        "precheck": ("Stage 0 precheck", stage0, 900 - (awake()-runtime.START["start_awake"])),
        "calibration": ("Stage 1 full shuffle queries", stage1, 3600),
    }[sys.argv[1]]
    with stages(name, limit) as stop:
        action(stop)
