"""Stage the practice search, historical equivalence, and frozen panel gates."""

import asyncio
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from secrets import randbits
import sys

from tk1693_runtime import (OUT, ROOT, WORK, FREEZE, START, Workers, begin, checkpoint,
                            checked, committed, pin, runtime)
from fm1577_common import GIB, awake, read, replay, utc, write
from ore1638_checks import legal_witness
from lf1672_panel import decide as old_decide
from lf1672_run import metrics
from rg1678_panel import reference_names
import pr1688_run as previous
import ps1690_run as archive
from ps1690_runtime import OUT as PREDECESSOR
import sl1685_run as baseline
from tk1693_selector import decide, references

previous.WORK = baseline.WORK = WORK
ORDER, ROLES = baseline.ORDER, baseline.ROLES
PAIR_CAP = 780
REPAIR_CAP = 900


class Pipeline(previous.Pipeline):
    async def widen(self, case, pools):
        if case.row["status"] != "COMPLETE":
            return
        refs = references(case.name, pools)
        candidate, reason = decide(case.raw, refs, self.rule)
        case.row["one_decision"] = dict(reason=reason, accepted=candidate is not None)
        source = checked(case.row.get("one_fallback", case.row)["raw"]).with_suffix(".pool")
        request = read(checked(case.raw["request"]))
        repair, record = await self.child(case, "pair", request | dict(
            stock_accepted=candidate is not None), REPAIR_CAP, source)
        case.repair = None if repair["status"] == "NO_PAIR" else repair
        fields = ("status", "elapsed_seconds", "cpu_seconds", "ranked", "witnessed_rows",
                  "stock_size", "domain", "variable_mask", "bound_search")
        case.row["repair"] = record | {field:repair[field] for field in fields if field in repair}
        if repair["status"] == "COMPLETE":
            case.row["repair"]["top"] = [{k:v for k,v in r.items() if k != "certificate"} for r in repair["top"]]
        elif repair["status"] != "NO_PAIR":
            case.row["status"] = "TWO_" + repair["status"]

    async def evaluate(self, cases):
        await asyncio.gather(*(self.empty_fallback(case) for case in cases))
        one = {case.name:case.raw for case in cases}
        await asyncio.gather(*(self.widen(case, one) for case in cases))
        self.final(cases)
        return cases

    def final(self, cases):
        effective = {case.name:case.repair if case.repair is not None else case.raw for case in cases}
        statuses = {case.name:case.row["status"] for case in cases}
        for case in cases:
            if case.row["status"] != "COMPLETE":
                continue
            if any(statuses.get(role) not in (None, "COMPLETE", "RADIUS_UNSAT")
                   for role in reference_names(case.name)):
                case.row["status"] = "REFERENCE_UNRESOLVED"
                continue
            raw, refs = effective[case.name], references(case.name, effective)
            case.row["metrics"] = metrics(raw)
            if case.repair is not None:
                case.row["metrics"]["legal_readings"] = None
                case.row["metrics"]["cardinality_class"] = raw["profiles"]["5"]["evidence"]["candidates"]
            case.row["references"] = refs
            case.picked, reason = decide(raw, refs, self.rule)
            case.row["decision"] = dict(reason=reason, selection=None)
            if case.picked is not None:
                assert legal_witness(case.packet, case.picked) == replay(case.packet, case.picked, "W4") == 9
                path = WORK/"keys"/f"{case.label}-selection.json"
                write(path, case.picked)
                case.row["decision"].update(selection=pin(path), reading_sha256=sha256(
                    b"".join(map(bytes, case.picked["plaintext"]))).hexdigest())


def historical():
    return read(checked(committed(PREDECESSOR/"FREEZE.json")))


@cache
def retained(directory):
    rows = read(checked(committed(directory/"RETENTION.json")))["kept"]
    return {ROOT/row["path"]:row for row in rows}


def archived_items(prefix):
    equivalence = read(checked(committed(PREDECESSOR/"EQUIVALENCE.json")))["details"]
    result = archive.archive_cases()
    for item in result:
        case = item.case
        tag = f"{item.rung}/{case.name}"
        request = case.raw["request"]
        original = equivalence[tag]
        case.label = f"{prefix}-{item.rung}-{case.name}"
        case.row = original["case"].copy()
        case.row.pop("repair", None)
        raw = checked(case.row["raw"])
        index = raw.with_suffix(".pool")
        checked(retained(PREDECESSOR)[index])
        case.raw = read(raw) | dict(request=request)
        assert case.raw["status"] == "COMPLETE"
    return result


def compare_scores(new, old):
    n, o = new["profiles"]["5"], old["profiles"]["5"]
    fields = ("variable_letters", "scored_letters", "best", "lead")
    checks = {key:n["evidence"][key] == o["evidence"][key] for key in fields}
    checks.update(cardinality=n["evidence"]["candidates"] == min(2, o["evidence"]["candidates"]),
                  winner_key=n["best"] == o["best"],
                  absolute_winner=new["absolute"]["eligible"] == old["absolute"]["eligible"])
    return checks


async def verify(workers):
    stop = begin("Stage 1 archived decision and key equality")
    frozen = historical()
    tag_prefix = "audit-frozen"
    cases = archived_items(tag_prefix)
    archive_reports = {rung:Pipeline(workers, frozen, rung, stop) for rung in (740, 700, 660)}
    full = {rung:{item.case.name:item.case.raw for item in cases if item.rung == rung}
            for rung in archive_reports}
    previous_receipt = read(checked(committed(PREDECESSOR/"EQUIVALENCE.json")))
    details, queue = {}, []
    for item in cases:
        case = item.case
        tag = f"{item.rung}/{case.name}"
        refs = references(case.name, full[item.rung])
        one = previous_receipt["details"][tag]["one"]
        old_one = read(checked(one["legacy"]))
        assert case.raw["profiles"] == old_one["profiles"] and case.raw["absolute"] == old_one["absolute"], tag
        assert decide(case.raw, refs, frozen) == old_decide(old_one, refs, frozen), tag
        details[tag] = dict(one_equal=True)
        old_pair = read(checked(item.effective["repair"]["raw"]))
        if old_pair["status"] in ("COMPLETE", "NO_PAIR"):
            queue.append((item, tag, old_pair))

    example = cases[0]
    known_loop = workers.run(tag_prefix+"-known-key", "known", stop, checked(example.original["packet"]),
                            checked(example.answer), cap=60)
    diag_path = ROOT/"generated/poolrepair660_1688/tmp/alternative-open700-fi0.json"
    checked(retained(archive.OLD_OUT)[diag_path])
    diag = workers.run(tag_prefix+"-fi700-diagnostic", "diagnostic", stop, diag_path, cap=480)
    result = await asyncio.gather(known_loop, diag, *(archive_reports[item.rung].widen(item.case, full[item.rung])
                    for item, _, _ in queue))
    for tag, row in zip(("known", "diagnostic"), result[:2], strict=True):
        assert row[0]["status"] == "EXIT" and row[1]["status"] == "PASS", (tag, row)
    decisions = 0
    for item, tag, old_pair in queue:
        case = item.case
        assert case.row["repair"]["status"] == old_pair["status"], (tag, case.row["repair"])
        detail = details[tag]
        detail["pair_status"] = old_pair["status"]
        assert case.row["repair"]["ranked"] == old_pair["ranked"], tag
        if old_pair["status"] == "COMPLETE":
            assert case.repair is not None
            check = compare_scores(case.repair, old_pair)
            detail["pair_scores_keys"] = check
            detail["proof"] = case.row["repair"]
            assert all(check.values()), (tag, check)
        old = item.effective
        if "decision" in old:
            raw = case.repair or case.raw
            pick, why = decide(raw, old["references"], frozen)
            selection = old["decision"]["selection"]
            assert (pick, why) == (read(checked(selection)) if selection else None, old["decision"]["reason"]), tag
            detail["archived_decision_equal"] = True
            decisions += 1
        else:
            raw = case.repair or case.raw
            assert decide(raw, [], frozen) == old_decide(old_pair if case.repair else case.raw, [], frozen), tag
            detail["recomputed_decision_equal"] = True
    write(OUT/"EQUIVALENCE.json", checkpoint("Stage 1 archived decision and key equality", "PASS",
          archived_one=len(cases), archived_pair_checks=len(queue),
          completed_pairs=sum(old["status"] == "COMPLETE" for _, _, old in queue),
          stored_decisions_equal=decisions, all_pair_decisions_equal=len(queue),
          known=result[0][1], diagnostic=result[1][1], rows=details))



async def check_both_ranks(workers):
    from sr1652_pool import opens_more_bodies

    stop = begin("Stage 1 materialized top-two scores and keys")
    cohorts = {language:[] for language in ("en", "fi")}
    data = read(OUT/"EQUIVALENCE.json")
    predecessor = read(PREDECESSOR/"REGRESSION.json")["rungs"]
    for item in archived_items("rank-audit"):
        case = item.case
        tag = f"{item.rung}/{case.name}"
        req_path = checked(case.raw["request"])
        req = read(req_path)
        stock = checked(case.row["raw"])
        common = dict(request=str(req_path))
        rows = cohorts[case.name[:2]]
        rows.append(common | dict(label=tag+"/one", pool=str(stock.with_suffix(".pool")),
                 old=str(stock), latest=not case.raw.get("stored_fallback") and
                 opens_more_bodies(req["fixed"], req["weak"])))
        detail = data["rows"][tag]
        if detail.get("pair_status") == "COMPLETE":
            old = checked(predecessor[str(item.rung)][case.name]["repair"]["raw"])
            if read(old)["profiles"]["5"]["evidence"]["candidates"] == 0:
                assert not read(checked(detail["proof"]["raw"]))["top"]
                continue
            index = checked(retained(PREDECESSOR)[old.with_suffix(".pool")])
            rows.append(common | dict(label=tag+"/pair", pool=str(index),
                       old=str(old), new=str(checked(detail["proof"]["raw"]))))

    async def run(language, rows):
        inputs = WORK/"tmp"/f"materialized-{language}.json"
        write(inputs, dict(language=language, pools=rows))
        allowlist = {Path(row[field]) for row in rows for field in ("request", "pool", "old", "new")
                     if field in row}
        job, result, _ = await workers.run(f"materialized-ranks-{language}", "materialized", stop,
                                           inputs, *sorted(allowlist), cap=320)
        assert job["status"] == "EXIT" and result["status"] == "PASS", (job, result)
        return result["cases"]

    en, fi = await asyncio.gather(*(run(language, rows) for language, rows in cohorts.items()))
    write(OUT/"TOP_SETS.json", checkpoint("Stage 1 materialized top-two scores and keys", "PASS",
          one_row=sum(label.endswith("/one") for label in en | fi),
          nonempty_pair=sum(label.endswith("/pair") for label in en | fi), cases=en | fi))

def freeze():
    assert read(OUT/"TINY.json")["status"] == read(OUT/"EQUIVALENCE.json")["status"] == "PASS"
    previous_freeze = historical()
    rng = {name:randbits(128) for name in ORDER}
    code = [pin(p) for p in sorted((ROOT/"scripts").glob("tk1693_*"))
            if p.name != "tk1693_close.py"]
    native = [pin(WORK/"tmp"/f"{name}.dylib") for name in ("top", "stock", "trace", "deadline", "diagnosis", "reopen")]
    inherited = {Path(spec["path"]).name:spec["sha256"] for spec in previous_freeze["native"]}
    assert all(spec["sha256"] == inherited[Path(spec["path"]).name] for spec in native[1:])
    source_paths = {mode:[pin(p) for p in archive.applicable_sources(mode == "sealed")]
                    for mode in ("opened", "sealed")}
    frozen = previous_freeze | dict(step=1693, utc=utc(), previous=committed(PREDECESSOR/"FREEZE.json"),
        stats_used=pin(OUT/"STATS_USED.json"), validation=pin(OUT/"EQUIVALENCE.json"), tiny=pin(OUT/"TINY.json"),
        top_sets=pin(OUT/"TOP_SETS.json"), code=code, native=native, source_reservations=source_paths,
        opened_seeds=rng, sealed_shuffle_seeds={n:randbits(128) for n in ORDER},
        sealed_null_seeds={n:{role:randbits(128) for role in ROLES} for n in ORDER},
        sealed_plant_seed_policy="Independent local secrets.randbits(128), recorded only in evaluator answers.",
        pair_rule=previous_freeze["pair_rule"], selector="v2 uses exact score mask and two distinct leaders",
        opened_gate="Both fresh plants >=1007/1027 and nine exact replays. Both full shuffles and eight matched nulls resolved silently.",
        sealed_gate="At least three of four plants >=1007/1027 and nine exact replays. Any accepted plant below this fails. All four full shuffles and sixteen matched nulls resolved silently.",
        limits=previous_freeze["limits"] | dict(total_awake_seconds=12600, repair_awake_seconds=REPAIR_CAP,
            pair_awake_seconds=PAIR_CAP, proposal_awake_seconds=300, finish_awake_seconds=600,
            child_rss_bytes=5*GIB, min_free_disk_bytes=6*GIB),
        rerun="~/eyeloop/venv/bin/python -B scripts/tk1693_run.py {verify,ranks,freeze,regression,opened,draw,solve,grade}")
    write(FREEZE, frozen)
    checkpoint("Stage 1 freeze", "FROZEN", freeze=pin(FREEZE))


def checked_rule():
    frozen = read(checked(committed(FREEZE)))
    for spec in (*frozen["code"], *frozen["native"], *frozen["models"], frozen["stats_used"],
                 frozen["previous"], frozen["validation"], frozen["tiny"], frozen["top_sets"], frozen["older_empty_fallback"]):
        checked(spec)
    return frozen


async def regression(workers, frozen):
    stop = begin("Stage 2 archived regression")
    items = archived_items("regression")
    groups = {rung:[item.case for item in items if item.rung == rung] for rung in (740, 700, 660)}
    pipelines = {rung:Pipeline(workers, frozen, rung, stop) for rung in groups}
    stock = {rung:{case.name:case.raw for case in cases} for rung, cases in groups.items()}
    prior_caps = {(700, "en0-null1-repeat"), (660, "en1")}
    queue = sorted(items, key=lambda item: (item.rung, item.case.name) not in prior_caps)
    await asyncio.gather(*(pipelines[item.rung].widen(item.case, stock[item.rung]) for item in queue))
    for rung, cases in groups.items():
        pipelines[rung].final(cases)
    results = {}
    for item in items:
        case = item.case
        if item.answer is not None:
            truth = read(checked(item.answer))
            case.row.update(baseline.exact_check(case.packet, case.picked, truth))
        else:
            case.row["silent"] = previous.silent(case.row)
        results.setdefault(str(item.rung), {})[case.name] = case.row
    exact_eight = sum(row.get("exact", False) for rung in ("740","700") for row in results[rung].values())
    silent_count = sum(row.get("silent", False) for row in results["700"].values())
    fi, en = (results["660"][name] for name in ("fi0", "en1"))
    en_result = ("exact" if en["exact"] else "wrong accept" if en["correct"] is not None
                 else "proven absent from selector" if en["status"] == "COMPLETE" else "unresolved")
    passed = exact_eight == 8 and silent_count == 20 and fi["exact"] and en_result in (
        "exact", "proven absent from selector")
    write(OUT/"REGRESSION.json", checkpoint("Stage 2 archived regression", "PASS" if passed else "STOP",
          passed=passed, exact_archived=exact_eight, silent_controls=silent_count,
          finnish_660_exact=fi["exact"], english_660=en_result, rungs=results))


def main():
    runtime.setup_dirs()
    action = sys.argv[1]
    if action == "verify":
        asyncio.run(verify(Workers()))
    elif action == "ranks":
        asyncio.run(check_both_ranks(Workers()))
    elif action == "freeze":
        freeze()
    elif action == "regression":
        asyncio.run(regression(Workers(), checked_rule()))
    else:
        import tk1693_panels as panels
        handlers = {"opened":panels.opened, "draw":panels.draw_sealed,
                    "solve":panels.solve_sealed, "grade":panels.grade_sealed}
        asyncio.run(handlers[action](Workers(), checked_rule()))


if __name__ == "__main__":
    main()
