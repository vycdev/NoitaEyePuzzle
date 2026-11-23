"""Run the frozen practice-puzzle gates, using one watched child at a time."""

import asyncio
from hashlib import sha256
import sys

from fb1701_archive import BLOCKERS, INDEX
from fb1701_bound import FLOOR
from fb1701_runtime import FREEZE, OUT, WORK, Workers, begin, checked, checkpoint, committed, pin
from fb1701_selector import resolve
from fm1577_common import awake, read, replay, write
from lf1672_run import metrics
from ore1638_checks import legal_witness
from rg1678_panel import reference_names
from tk1693_selector import decide, references
import pr1688_run as previous
import sl1685_run as baseline

previous.WORK = baseline.WORK = WORK


def checked_rule():
    rule = read(checked(committed(FREEZE)))
    for spec in (*rule["code"], *rule["inherited_code"], *rule["native"], *rule["models"],
                 rule["input_index"], rule["previous"], rule["validation"], rule["older_empty_fallback"]):
        checked(spec)
    return rule


class Pipeline(previous.Pipeline):
    async def widen(self, case, pools, *, exact=False):
        if not exact and case.row["status"] != "COMPLETE":
            return
        refs = references(case.name, pools)
        pick, reason = decide(case.raw, refs, self.rule)
        case.row["one_decision"] = dict(reason=reason, accepted=pick is not None)
        source = checked(case.row.get("one_fallback", case.row)["raw"]).with_suffix(".pool")
        request = read(checked(case.raw["request"]))
        mode = "exact-ref" if exact else "pair"
        repair, record = await self.child(case, mode, request | dict(stock_accepted=pick is not None), 900, source)
        case.repair = None if repair["status"] == "NO_PAIR" else repair
        fields = ("status", "elapsed_seconds", "cpu_seconds", "ranked", "witnessed_rows",
                  "stock_size", "domain", "variable_mask", "bound_search", "floor_proof")
        if exact:
            case.row["floor_probe"] = case.row["repair"]
        if repair["status"] == "NO_PAIR" and repair.get("floor_proof"):
            case.raw = case.raw | dict(floor_proof=repair["floor_proof"])
        case.row["repair"] = record | {field:repair[field] for field in fields if field in repair}
        if repair["status"] == "COMPLETE":
            case.row["repair"]["top"] = [{k:v for k,v in r.items() if k != "certificate"} for r in repair["top"]]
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
        effective, statuses = self.maps(cases)
        needed = set()
        for case in cases:
            if case.row["status"] == "COMPLETE":
                _, _, missing = resolve(case.name, effective[case.name], effective, statuses, self.rule)
                needed.update(missing)
        await asyncio.gather(*(self.widen(case, one, exact=True) for case in cases
                               if case.name in needed and statuses[case.name] == "FLOOR_SILENT"))
        # A failed optional reference ranking does not undo a proven silence.
        for case in cases:
            original = case.row.get("floor_probe")
            if original and case.row["status"] != "COMPLETE":
                case.row["reference_ranking"] = case.row["repair"]
                case.row["repair"] = original
                case.repair = read(checked(original["raw"]))
                case.row["status"] = "FLOOR_SILENT"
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
    stop = begin("Stage 2 700 repeat controls and archived 660 EN1", 2400)
    index = read(checked(frozen["input_index"]))["cases"]
    details = {}
    for tag in BLOCKERS:
        case = index[tag]
        request, source = (checked(case[key]) for key in ("request", "pool"))
        name = tag.replace("/", "-")
        job, raw, path = await workers.run("stage2-"+name, "blocker", stop, request, source, cap=900)
        old = read(checked(case["previous"]))
        if raw.get("ranked") is not None:
            assert raw["ranked"] == old["ranked"], tag
        proof = raw.get("floor_proof") or {}
        row = dict(job=job, result=raw.get("status", job["status"]), floor_proof=proof,
                   floor_margin_bits=FLOOR-proof["upper_bits"] if proof.get("upper_bits") is not None else None,
                   raw=pin(path) if path.exists() else None)
        details[tag] = row
        if tag.startswith("700/"):
            row["resolved_silently"] = job["status"] == "EXIT" and proof.get("status") == "FLOOR_SILENT"
        else:
            pick = None
            reason = "unresolved"
            if job["status"] == "EXIT" and raw["status"] in ("COMPLETE", "FLOOR_SILENT"):
                pick, reason, missing = resolve("en1", raw, {}, {}, frozen)
                assert not missing
            row["reason"] = reason
            row["correct_rejection"] = pick is None and reason != "unresolved"
            row.update(baseline.exact_check(read(request)["packet"], pick, read(checked(case["answer"]))))
        write(OUT/"BLOCKER_PROGRESS.json", dict(cases=details))
        checkpoint("Stage 2 "+tag, row["result"], floor_margin_bits=row["floor_margin_bits"])
    en = details[BLOCKERS[-1]]
    passed = all(details[tag]["resolved_silently"] for tag in BLOCKERS[:2]) and (
        en["exact"] or en["correct_rejection"])
    write(OUT/"BLOCKERS.json", checkpoint("Stage 2 700 repeat controls and archived 660 EN1",
          "PASS" if passed else "STOP", cases=details, passed=passed))
    if not passed:
        reason = [tag for tag in BLOCKERS[:2] if not details[tag]["resolved_silently"]]
        if not (en["exact"] or en["correct_rejection"]):
            reason.append(BLOCKERS[-1])
        write(OUT/"PANEL_STOP.json", checkpoint("Stages 3 and 4 fresh panels", "GATED_OFF",
              unresolved_cases=reason, opened="unrun", sealed="unrun", blockers=pin(OUT/"BLOCKERS.json")))


def main():
    frozen = checked_rule()
    action = sys.argv[1]
    if action == "blockers":
        asyncio.run(blockers(Workers(), frozen))
    else:
        import fb1701_panels as panels
        handlers = {"opened":panels.opened, "draw":panels.draw_sealed,
                    "solve":panels.solve_sealed, "grade":panels.grade_sealed}
        asyncio.run(handlers[action](Workers(), frozen))


if __name__ == "__main__":
    main()
