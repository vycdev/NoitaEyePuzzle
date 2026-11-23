"""Run the frozen practice-puzzle gates, using one watched child at a time."""

import asyncio
from hashlib import sha256
import sys

from rf1706_archive import BLOCKERS
from rf1706_runtime import FREEZE, OUT, WORK, Workers, begin, checked, checkpoint, committed, pin
from fb1701_selector import resolve
from fm1577_common import read, replay, write
from lf1672_run import metrics
from ore1638_checks import legal_witness
from tk1693_selector import decide, references
import pr1688_run as previous
import sl1685_run as baseline
from rf1706_validate import rank_digest

previous.WORK = baseline.WORK = WORK


def checked_rule():
    rule = read(checked(committed(FREEZE)))
    for spec in (*rule["code"], *rule["inherited_code"], *rule["native"], *rule["models"],
                 rule["input_index"], rule["previous"], rule["validation"], rule["older_empty_fallback"]):
        checked(spec)
    return rule


class Pipeline(previous.Pipeline):
    async def widen(self, case, pools):
        if case.row["status"] != "COMPLETE":
            return
        refs = references(case.name, pools)
        pick, reason = decide(case.raw, refs, self.rule)
        case.row["one_decision"] = dict(reason=reason, accepted=pick is not None)
        source = checked(case.row.get("one_fallback", case.row)["raw"]).with_suffix(".pool")
        request = read(checked(case.raw["request"]))
        repair, record = await self.child(case, "pair", request | dict(stock_accepted=pick is not None), 900, source)
        case.repair = None if repair["status"] == "NO_PAIR" else repair
        fields = ("status", "elapsed_seconds", "cpu_seconds", "ranked", "witnessed_rows",
                  "stock_size", "domain", "bound_search", "floor_proof")
        if repair["status"] == "NO_PAIR" and repair.get("floor_proof"):
            case.raw = case.raw | dict(floor_proof=repair["floor_proof"])
        case.row["repair"] = record | {field:repair[field] for field in fields if field in repair}
        if repair["status"] == "COMPLETE":
            case.row["repair"]["top"] = rank_digest(repair)
        case.row["status"] = {"COMPLETE":"COMPLETE", "NO_PAIR":"COMPLETE",
                              "FLOOR_SILENT":"FLOOR_SILENT"}.get(repair["status"], "TWO_"+repair["status"])

    @staticmethod
    def maps(cases):
        return ({c.name:c.repair if c.repair is not None else c.raw for c in cases},
                {c.name:c.row["status"] for c in cases})

    async def evaluate(self, cases):
        await asyncio.gather(*(self.empty_fallback(case) for case in cases))
        one = {case.name:case.raw for case in cases}
        await asyncio.gather(*(self.widen(case, one) for case in cases))
        self.final(cases)
        return cases

    def final(self, cases):
        effective, statuses = self.maps(cases)
        for case in cases:
            if case.row["status"] not in ("COMPLETE", "FLOOR_SILENT"):
                continue
            raw = effective[case.name]
            case.picked, reason, missing = resolve(case.name, raw, effective, statuses, self.rule)
            case.row["resolution"] = case.row["status"]
            case.row["references"] = references(case.name, effective)
            case.row["decision"] = dict(reason=reason, selection=None)
            if missing:
                case.row.update(status="REFERENCE_UNRESOLVED", unresolved_references=missing)
                continue
            if raw["status"] == "COMPLETE":
                case.row["metrics"] = metrics(raw)
            if case.picked is not None:
                assert legal_witness(case.packet, case.picked) == replay(case.packet, case.picked, "W4") == 9
                path = WORK/"keys"/f"{case.label}-selection.json"
                write(path, case.picked)
                case.row["decision"].update(selection=pin(path), reading_sha256=sha256(
                    b"".join(map(bytes, case.picked["plaintext"]))).hexdigest())


async def blockers(workers, frozen):
    stop = begin("Stage 2 archived English 660", 1800)
    validation = read(checked(committed(OUT/"REGRESSION.json")))
    assert validation["status"] == "PASS" and validation["additional_repeat_proofs"] == 2
    tag = BLOCKERS[-1]
    case = read(checked(frozen["input_index"]))["cases"][tag]
    request, source = (checked(case[key]) for key in ("request", "pool"))
    job, raw, path = await workers.run("stage2-660-en1", "archived", stop, request, source, cap=1800)
    old = read(checked(case["previous"]))
    if raw.get("ranked") is not None:
        assert raw["ranked"] == old["ranked"], tag
    pick, reason = None, "unresolved"
    ranking_certified = job["status"] == "EXIT" and raw.get("status") == "COMPLETE"
    if ranking_certified:
        pick, reason, missing = resolve("en1", raw, {}, {}, frozen)
        assert not missing
    grade = baseline.exact_check(read(request)["packet"], pick, read(checked(case["answer"]))) if pick else {
        "exact": False, "correct": None, "full_replays": 0}
    silent = ranking_certified and pick is None
    passed = grade["exact"] or silent
    evidence = raw.get("ranking_progress", raw)
    if pick is not None:
        write(WORK/"keys/stage2-660-en1-selected.json", pick)
    write(OUT/"BLOCKERS.json", checkpoint("Stage 2 archived English 660", "PASS" if passed else "STOP",
          passed=passed, case=tag, supplied_letters=660, job=job,
          solver_status=raw.get("status", job["status"]), ranking_certified=ranking_certified,
          decision=reason, certified_silent=silent, top=rank_digest(raw) if ranking_certified else None,
          score_mask=raw.get("profiles", {}).get("5", {}).get("evidence"),
          raw=pin(path) if path.exists() else None, floor_proof=evidence.get("floor_proof"),
          search=evidence.get("bound_search"), domain=evidence.get("domain"),
          elapsed_seconds=raw.get("elapsed_seconds"), **grade))
    if not passed:
        write(OUT/"PANEL_STOP.json", checkpoint("Stages 3 and 4 fresh panels", "GATED_OFF",
              unresolved_cases=[tag], opened="unrun", sealed="unrun", blocker=pin(OUT/"BLOCKERS.json")))


def main():
    frozen = checked_rule()
    action = sys.argv[1]
    if action == "blockers":
        asyncio.run(blockers(Workers(), frozen))
    else:
        import rf1706_panels as panels
        handlers = {"opened":panels.opened, "draw":panels.draw_sealed,
                    "solve":panels.solve_sealed, "grade":panels.grade_sealed}
        asyncio.run(handlers[action](Workers(), frozen))


if __name__ == "__main__":
    main()
