"""Freeze and run the bounded width-four practice-puzzle repair."""

import asyncio
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys

from pr1688_runtime import (FREEZE, LIMIT, OLD, OUT, PRIOR, ROOT, START, WORK, Workers,
                            begin, checked, checkpoint, committed, pin)
from br1619_prefix import independent_positions
from fm1577_common import awake, read, replay, utc, write
from lf1672_panel import decide
from lf1672_run import metrics
from pr1688_search import CASE_SECONDS, PAIR_SECONDS, READING_CAP, ROW_LIMIT, stock_readings
from rg1678_freeze import eligibility
from rg1678_panel import references
from sl1685_run import ORDER, ROLES, Solver, crop, exact_check
from sr1652_panel import exact_in_pool, reading_hash
import sl1685_runtime as runtime

ONE_RULE = ROOT / "results/emptypool780_1681_20261123/FALLBACK_RULE.json"


@dataclass
class Case:
    name: str
    label: str
    packet: dict
    row: dict
    raw: dict | None
    answer: dict | None = None
    repair: dict | None = None
    picked: dict | None = None


def freeze():
    stop = begin("Stage 0 freeze", 2400, read(START)["start_awake"])
    diagnosis = read(OUT / "DIAGNOSIS.json")
    assert diagnosis["status"] == "PASS" and not FREEZE.exists()
    assert read(OUT/"DIAGNOSIS_POOLS.json")["complete_pool_exact_memberships"] >= 2
    prior = read(PRIOR / "FREEZE.json")
    for spec in (*prior["models"], *prior["runner"], *prior["native"]):
        checked(spec)
    pool = read(checked(prior["predecessor_pool"]))
    prefix = read(checked(prior["predecessor_prefix"]))
    from sf1683_run import validate_frozen
    validate_frozen(prefix)
    for spec in pool["code"]:
        checked(spec)
    assert round(prior["threshold"], 6) == 1.574744
    for path in ("OPENED.json", "DECISIONS.json", "INPUT_SEAL.json", "GRADE.json"):
        committed(PRIOR / path)
    assert awake() < stop
    value = dict(
        step=1688, status="FROZEN", utc=utc(), diagnosis=pin(OUT/"DIAGNOSIS.json"),
        prior=pin(PRIOR/"FREEZE.json"), predecessor_pool=prior["predecessor_pool"],
        prior_grade=pin(PRIOR/"GRADE.json"), older_empty_fallback=pin(ONE_RULE),
        reach_checks=pin(OUT/"DIAGNOSIS_POOLS.json"),
        candidate_rule="Take the earliest first application after a supplied crop among suffix-only rows "
                       "seen by the crop key, ties by row number, if present. Fill remaining slots with "
                        "the lowest positive supplied counts among rows with a completed literal proof of "
                       "an alternative at fixed reset and fixed other rows, ties by row number. "
                       "Cap the answer-free prefix probe at 25 awake seconds.",
        row_limit=ROW_LIMIT, pair_limit=ROW_LIMIT*(ROW_LIMIT-1)//2,
        trigger="Always attempt the ranked pair after the completed effective one-row pool. "
                "The effective one-row pool includes the 1681 fallback when stock completed empty. "
                "If the candidate probe yields fewer than two rows, retain the one-row result.",
        pair_rule="Try each unordered pair once in candidate order. Hold reset, readers and other rows "
                  "fixed. Always retain all supplied letters. When one witnessed row is paired with "
                  "a positive-sighting row without a witness after a one-row acceptance, free the "
                  "originally pinned hidden suffix strictly after the witnessed row's first crop-key "
                  "application in each body. Otherwise retain the original stock template. Project exact SAT W4 "
                  "solutions by independently replayed full reading. For one suffix-only row, "
                  "enumerate the supplied row's exact SAT domain through the supplied crop and "
                  "any pinned extension preceding the suffix-only row's first application, then sweep its "
                  "complete W4 catalogue. Include the effective one-row "
                  "pool and deduplicate. Score against the union of the effective one-row and repair masks.",
        limits=dict(per_pair_awake_seconds=PAIR_SECONDS, per_repair_awake_seconds=CASE_SECONDS,
                    complete_distinct_readings=READING_CAP, opened_awake_seconds=3600,
                    total_awake_seconds=12600, max_workers=2, threads_per_worker=1,
                    child_rss_bytes=LIMIT, min_free_disk_bytes=LIMIT),
        caps="A cap, error or overflow abstains and fails a control adjudication. A completed "
             "radius-six refutation resolves silently.",
        references="Determine triggers from the completed effective one-row pools. Score final candidates "
                   "against complete final reference pools using the same matched roles. If a required "
                   "reference capped, treat its dependent case as unresolved unless its prefix refuted.",
        stock=prior["stock"], threshold=prior["threshold"], absolute=prior["absolute"],
        models=prior["models"], eligibility=prior["eligible_controls"],
        regression="The eight archived exact reads must remain exact and all twenty archived controls "
                   "must resolve silently. Reuse the independently replayed archived crop keys and "
                   "verified stock pools. No wrong accepts.",
        opened_gate="Fresh 2+2 at 660. Require >=3 exact, no wrong accepts, silent random proposal, "
                    "full shuffle and four matched nulls. With time for the same limits, try 620 "
                    "for the curve; advance at 620 only with 4/4 exact and silent controls.",
        sealed_gate="Fresh disjoint 2+2 at selected rung. Require >=3 exact legal reads, no wrong accepts "
                    "and all four shuffles and sixteen matched nulls silent. Every selected key must "
                    "re-encrypt all nine bodies. Zero actual-input authorization.",
        source_candidates={"en":[962,1165,123,4276,6053,514,135,1981,204,110,2814,2087,3008],
                           "fi":[56733,26141,76119,26503,14292,42054,61594,55956,50388,53549,13319,14614,13627,
                                 14113,14116,14308]},
        source_rule="First two eligible public works per language. Opened books may repeat prior opened "
                    "books and must avoid all sealed reservations. Sealed books must also be disjoint "
                    "from all source works used in steps 1676–1688. Follow the 1685 framing and normalization.",
        opened_seeds={str(r): [1688000+r*10+i for i in range(4)] for r in (660,620)},
        sealed_plant_seed_policy="System 128-bit plant seeds sealed with the evaluator answers after freeze.",
        control_random_seed=168829,
        sealed_shuffle_seeds={p:1688250+i for i,p in enumerate(ORDER)},
        sealed_null_seeds={p:{role:1688400+4*i+j for j,role in enumerate(ROLES)}
                           for i,p in enumerate(ORDER)},
        code=[pin(path) for path in sorted((ROOT/"scripts").glob("pr1688_*"))],
        native=[pin(WORK/"tmp"/f"{name}.dylib") for name in
                ("sweep", "replay", "trace", "deadline", "reopen", "diagnosis")],
        native_setup=[
            "Copy sweep.dylib and replay.dylib from the pinned 1685 generated/tmp directory.",
            "clang++ -O3 -std=c++17 -dynamiclib scripts/pr1688_trace.cpp -o generated/poolrepair660_1688/tmp/trace.dylib",
            "clang++ -O3 -std=c++17 -dynamiclib scripts/cw1656_deadline.cpp -o generated/poolrepair660_1688/tmp/deadline.dylib",
            "clang++ -O3 -std=c++17 -dynamiclib scripts/ep1681_sweep.cpp scripts/ep1681_replay.cpp "
            "scripts/cw1656_deadline.cpp -o generated/poolrepair660_1688/tmp/reopen.dylib",
            "clang++ -O3 -std=c++17 -dynamiclib scripts/ep1681_sweep.cpp -o generated/poolrepair660_1688/tmp/diagnosis.dylib"],
        rerun="~/eyeloop/venv/bin/python -B scripts/pr1688_run.py {regression,opened,draw,solve,grade}",
    )
    write(FREEZE, value)
    checkpoint("Stage 0 freeze", "FROZEN", freeze=pin(FREEZE), reachable=diagnosis["reached"])


def frozen():
    result = read(checked(committed(FREEZE)))
    for spec in (*result["code"], *result["models"], *result["native"],
                 result["prior"], result["predecessor_pool"], result["older_empty_fallback"]):
        checked(spec)
    return result


class Pipeline:
    def __init__(self, workers, rule, rung, stop):
        self.workers, self.rule, self.rung, self.stop = workers, rule, rung, stop
        self.baseline = Solver(workers, rule, rung, stop)
        self.one_rule = read(checked(rule["older_empty_fallback"]))
        self.backbones = {}

    async def parent(self, name, label, packet, method="smooth"):
        row, raw, setup = await self.baseline.case(label, packet, name[:2], method=method)
        return Case(name, label, packet, row, raw), setup

    async def null(self, name, label, packet, parent, setup):
        if setup is None:
            return Case(name, label, packet, dict(status=parent.row["status"],
                        parent=parent.name, shared_refutation=parent.row["status"] == "RADIUS_UNSAT"), None)
        key, fixed, weak = setup
        cropped = crop(packet, self.rung)
        assert cropped == crop(parent.packet, self.rung)
        assert independent_positions(cropped, key | dict(plaintext=cropped["crib"])) == parent.row["prefix"]["independent_replay"]
        result, raw = await self.baseline.pool(label, packet, key, fixed, weak, name[:2])
        return Case(name, label, packet, result | dict(parent=parent.name, shared_verified_prefix=True), raw)

    async def child(self, case, mode, request, cap, *files):
        raw_path = WORK/"outputs"/f"{case.label}-{mode}.json"
        path = WORK/"tmp"/f"{case.label}-{mode}-input.json"
        write(path, request)
        run, raw, _ = await self.workers.run(f"{case.label}-{mode}", mode, self.stop, path,
                                             *files, cap=cap, output=raw_path)
        if run["status"] != "EXIT":
            raw["status"] = run["status"]
        return raw, dict(run=run, request=pin(path), raw=pin(raw_path) if raw_path.is_file() else None)

    async def empty_fallback(self, case):
        if case.raw is None or case.raw["status"] != "COMPLETE":
            return
        count = metrics(case.raw)["legal_readings"]
        case.row["stock_pool_size"] = count
        case.row["one_row_pool_size"] = count
        if count:
            return
        original = read(checked(case.raw["request"]))
        source = dict(packet=crop(case.packet, self.rung), key=original["key"],
                      per_row_seconds=self.one_rule["backbone_per_row_seconds"])
        digest = sha256(json.dumps(source, sort_keys=True).encode()).digest()
        if digest not in self.backbones:
            used = len({x for line in source["packet"]["crib"] for x in line})
            cap = source["per_row_seconds"]*used + 90
            self.backbones[digest] = asyncio.create_task(self.child(case, "backbone", source, cap))
        backbone, proof = await self.backbones[digest]
        case.row["backbone"] = proof
        if not backbone.get("complete") or proof["run"]["status"] != "EXIT":
            case.raw = dict(status="BACKBONE_TIME_CAP")
            case.row["status"] = case.raw["status"]
            case.row["one_row_pool_size"] = None
            return
        assert set(map(int, backbone["rows"])) == set(backbone["expected_rows"])
        one, receipt = await self.child(case, "one", original | dict(
            backbone=backbone, row_limit=self.one_rule["row_limit"],
            row_seconds=self.one_rule["row_seconds"]), self.one_rule["total_reopen_seconds"])
        case.row["one_fallback"] = receipt
        case.raw = one | dict(request=case.raw["request"])
        case.row["one_row_pool_size"] = metrics(one)["legal_readings"]
        if one["status"] != "COMPLETE":
            case.row["status"] = "ONE_" + one["status"]

    async def widen(self, case, pools):
        if case.row["status"] != "COMPLETE":
            return
        refs = references(case.name, pools)
        candidate, reason = decide(case.raw, refs, self.rule)
        case.row["one_decision"] = dict(reason=reason, accepted=bool(candidate))
        spec = case.row.get("one_fallback", case.row)["raw"]
        request = read(checked(case.raw["request"]))
        repair, record = await self.child(case, "pair", request | dict(stock_accepted=candidate is not None),
                                          CASE_SECONDS, checked(spec))
        case.repair = None if repair["status"] == "NO_PAIR" else repair
        case.row["repair"] = record | {field: repair[field] for field in
                             ("status", "elapsed_seconds", "ranked", "witnessed_rows", "pairs", "new_readings", "union_size")
                             if field in repair}
        case.row["two_row_pool_size"] = repair.get("union_size") if repair["status"] == "COMPLETE" else None
        members = (ROOT / record["raw"]["path"]).with_suffix(".members") if record["raw"] else None
        if members and members.is_file():
            case.row["membership"] = pin(members)
        if repair["status"] not in ("COMPLETE", "NO_PAIR"):
            case.row["status"] = "TWO_" + repair["status"]

    async def evaluate(self, cases):
        from rg1678_panel import reference_names

        await asyncio.gather(*(self.empty_fallback(case) for case in cases))
        stock = {case.name:case.raw for case in cases}
        await asyncio.gather(*(self.widen(case, stock) for case in cases))
        effective = {case.name:case.repair if case.repair is not None else case.raw for case in cases}
        statuses = {case.name:case.row["status"] for case in cases}
        for case in cases:
            if case.row["status"] != "COMPLETE":
                continue
            if any(statuses.get(ref) not in (None, "COMPLETE", "RADIUS_UNSAT")
                   for ref in reference_names(case.name)):
                case.row["status"] = "REFERENCE_UNRESOLVED"
                continue
            raw = effective[case.name]
            refs = references(case.name, effective)
            case.row["metrics"] = metrics(raw)
            case.row["references"] = refs
            case.row["guard_check"] = eligibility(raw, refs, self.rule)
            case.picked = self.baseline.decide(case.label, case.packet, case.row, raw, refs)
        return cases


def membership(case, truth):
    if case.raw is None or case.raw["status"] != "COMPLETE":
        return dict(exact_in_one_row=None, exact_in_two_row=None)
    if case.row.get("one_fallback"):
        source = read(checked(case.raw["request"]))
        witness = tuple(map(bytes, truth["plaintext"]))
        exact_one = witness in stock_readings(case.packet, source["key"], source["fixed"], source["weak"],
                                             case.raw, checked(case.row["one_fallback"]["raw"]))
    else:
        exact_one = exact_in_pool(case.raw, truth["plaintext"])
    receipt = case.row.get("membership")
    exact_union = None
    if receipt:
        target = bytes.fromhex(reading_hash(truth))
        with checked(receipt).open("rb") as stream:
            for block in iter(lambda: stream.read(33), b""):
                if block[1:] == target:
                    exact_union = True
                    break
        if exact_union is None and case.repair["status"] == "COMPLETE":
            exact_union = False
    return dict(exact_in_one_row=exact_one, exact_in_two_row=exact_union)


def silent(row):
    return row["status"] in ("COMPLETE", "RADIUS_UNSAT") and not row.get("decision", {}).get("selection")


def archive_case(name, label, source, answer, rung, parent=None):
    packet = read(checked(source["packet"]))
    raw_path = checked(source["raw"])
    raw = read(raw_path)
    request = OLD/"tmp"/f"{label}-pool-input.json"
    setup = read(request)
    assert setup["packet"] == packet
    from_row = (parent or source)["prefix"]
    crop_key = read(checked(from_row["crop_key"]))
    assert (crop_key["q"], crop_key["T"]) == (setup["key"]["q"], setup["key"]["T"])
    assert independent_positions(crop(packet, rung), crop_key) == from_row["independent_replay"]
    assert replay(crop(packet, rung), crop_key, "W4") == 9
    for spec in raw["streams"]:
        checked(spec)
    case = Case(name, "reg-"+label, packet,
                dict(status=source["status"], raw=pin(raw_path), packet=source["packet"],
                     archived_crop_key=from_row["crop_key"], archived_selection=source["decision"]["selection"]),
                raw | dict(request=pin(request)), answer)
    return case


async def regression(workers, rule):
    stop = begin("Stage 1 correctness and regression")
    run, tiny, tiny_path = await workers.run("tiny-pairs", "tiny-pair", stop, cap=120)
    assert run["status"] == "EXIT" and tiny["status"] == "PASS", run
    checkpoint("Stage 1 tiny enumeration", "PASS", literal_keys=tiny["literal_keys"])
    write(OUT/"TINY.json", tiny | dict(run=run, detailed=pin(tiny_path)))
    opened = read(checked(committed(PRIOR/"OPENED.json")))["rungs"]["740"]["plants"]
    old = read(checked(committed(PRIOR/"DECISIONS.json")))["cases"]
    old_inputs = read(checked(committed(PRIOR/"INPUT_SEAL.json")))["packets"]
    assert read(checked(rule["prior_grade"]))["passed"]
    upper = [archive_case(name, "open740-"+name, row, read(checked(row["answer"])), 740)
             for name, row in opened.items()]
    lower = [archive_case(name, name, row,
                          read(checked(old_inputs[name]["answer"])) if name in ORDER else None, 700,
                          parent=old[name.partition("-")[0]] if name.endswith(ROLES) else None)
             for name, row in old.items()]
    all_rows = {}
    gates = True
    for rung, cohort in ((740, upper), (700, lower)):
        pipeline = Pipeline(workers, rule, rung, stop)
        await pipeline.evaluate(cohort)
        cases = {}
        for case in cohort:
            if case.answer is not None:
                grade = exact_check(case.packet, case.picked, case.answer)
                assert case.row["archived_selection"] is not None
                case.row.update(grade)
                gates &= grade["exact"]
            else:
                case.row["silent"] = silent(case.row)
                gates &= case.row["silent"]
            cases[case.name] = case.row
        all_rows[str(rung)] = cases
        checkpoint(f"Stage 1 regression {rung}", "PASS" if gates else "STOP",
                   plants=sum(row.get("exact",False) for row in cases.values()),
                   controls_silent=sum(row.get("silent",False) for row in cases.values()))
        if not gates:
            break
    write(OUT/"REGRESSION.json", checkpoint("Stage 1 regression", "PASS" if gates else "STOP",
                                           passed=gates, rungs=all_rows))


def main():
    runtime.setup_dirs()
    workers = Workers()
    action = sys.argv[1]
    if action == "freeze":
        freeze()
        return
    rule = frozen()
    if action == "regression":
        asyncio.run(regression(workers, rule))
    else:
        import pr1688_panels as panels

        commands = dict(opened=panels.opened, draw=panels.sealed_draw, solve=panels.sealed_solve)
        if action == "grade":
            panels.sealed_grade(rule)
        else:
            asyncio.run(commands[action](workers, rule))


if __name__ == "__main__":
    main()
