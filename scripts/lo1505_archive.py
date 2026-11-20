"""Read the published, already graded synthetic archive by its exact pins."""
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from ag1502_select import choose as agree_choose
from lo1505_common import (
    FLOOR, LANE1, LANE2, ROOT, agreement, case_at, checked_read, decoded,
    eligible, language, LanguageScore, locate, merge, physical, pin, read, same, summary,
)
from pf1474_archives import json_hash

RESULTS = Path("results")
KNOWN = "known25_1493"
FRESH = "fresh25_1498"
UNION = "union30_25_1501"
EAGER = "eagersuffix30_1487"
FINISH = "epfin30_1495"
SEED = "seedtail_1500"
HYBRID = "hybrid38_1497"
AGREE = "agree38_1502"


@cache
def receipt(panel, name):
    return read(RESULTS / f"{panel}_20261120" / f"{name}.json")


def cases(panel, name):
    return receipt(panel, name)["cases"]


@cache
def archive_case(path):
    return case_at(path)


@cache
def engine_rows(packet, item, budget, bases):
    return decoded(archive_case(packet), eligible(checked_read(dict(item), *bases), budget))


def tuple_pin(output):
    return tuple(output.items())


def rows_for(packet, seals, *bases):
    return {arm: engine_rows(packet, tuple_pin(seal["output"]), seal["timing"]["budget_seconds"], bases)
            if seal["output"] else [] for arm, seal in seals.items()}


@dataclass
class View:
    label: str
    packet: Path
    answer: dict | None
    arms: dict
    published: dict
    style: str = "pf"
    watchdog: tuple = ()
    admission_checks: dict | None = None

    @property
    def case(self):
        return archive_case(self.packet)

    @property
    def truth(self):
        return physical(self.case, self.answer) if self.answer else None


@cache
def fresh_answers():
    from fg1389_run import model_source
    from lf1458_family import make_context

    plan = receipt(KNOWN, "FRESH_PLAN")
    grade = receipt(FRESH, "FRESH_GRADE")
    same(grade["status"], "PASS", "already graded 1498 panel")
    seeds = grade["revealed_seeds"]
    same(json_hash(seeds), plan["seeds_sha256"], "1498 revealed seed digest")
    source = model_source(plan["framing"])["source"]
    keygen = make_context(plan["readers"])["keygen"]
    answers = {}
    for label, book in plan["cases"].items():
        body = locate(book["body"], LANE2).read_text()
        text, _ = source(body, seeds[label]["source_seed"])
        key, _ = keygen(seeds[label]["key_seed"], 29)
        answer = dict(key, plaintext=text)
        same(json_hash(answer), grade["answer_sha256"][label], label)
        answers[label] = answer | {"source_id": book["id"]}
    return answers


def opened(spec, *bases):
    if not spec:
        return None
    result = checked_read(spec, *bases)
    if "key" in result:
        result = result | result["key"]
    return result


def unions():
    for panel, phases in ((KNOWN, ("PILOT", "DEV")), (FRESH, ("FRESH",)), (UNION, ("PILOT", "DEV"))):
        control = receipt(KNOWN if panel == FRESH else panel, "CONTROL_INPUTS")
        entries = cases(FRESH, "FRESH_ROOTS") if panel == FRESH else control["cases"]
        for phase in phases:
            seal = receipt(panel, f"{phase}_SEAL")
            expected = cases(panel, f"{phase}_DECISIONS")
            grade = cases(panel, {"PILOT": "STAGE1", "DEV": "STAGE2", "FRESH": "FRESH_GRADE"}[phase])
            for label, arms in seal["cases"].items():
                entry = entries[label]
                packet = locate(entry["packet"], LANE2)
                if panel == FRESH:
                    answer = fresh_answers().get(label)
                elif panel == KNOWN:
                    answer = opened(control["answers"].get(label, {}).get("answer"), LANE2)
                else:
                    answer = opened(entry.get("archived_answer"), ROOT)
                watched = tuple(name for name, row in arms.items()
                                if "union_inputs" in seal and row["timing"]["watchdog"] is not None)
                checks = seal.get("watchdog_checks", {}).get(label, {})
                admitted = seal.get("union_inputs", {}).get(label, arms)
                assert set(watched) == set(checks)
                assert all(bool(admitted[name]["output"]) == info["admitted"] for name, info in checks.items())
                ordered = {arm: arms[arm] for arm in ("lazy", "eager") if arm in arms}
                published = expected[label] | {"grade": grade[label]}
                yield View(f"{panel}/{phase.lower()}/{label}", packet, answer,
                           rows_for(packet, ordered, LANE2), published, watchdog=watched, admission_checks=checks)


def eagers():
    phases = (("STAGE1", "PINS"), ("OPTIONAL", "PINS"), ("STAGE2", "PINS"), ("STAGE3", "GATE_INPUTS"),
              ("DECK31", "DECK31_INPUTS"))
    for phase, inputs in phases:
        for label, old in cases(EAGER, phase).items():
            entry = cases(EAGER, inputs)[label]
            packet = locate(entry["clause"], ROOT)
            answer = opened(entry["answer"], ROOT)
            arm = old["timing"]["command"][-1]
            rows = rows_for(packet, {arm: old}, ROOT)
            yield View(f"1487/{phase.lower()}/{label}", packet, answer, rows, old, "score")
    for label, old in receipt(EAGER, "STAGE2")["baseline_1484"].items():
        entry = cases(EAGER, "PINS")[label]
        packet = locate(entry["clause"], ROOT)
        answer = opened(entry["answer"], ROOT)
        rows = engine_rows(packet, tuple_pin(entry["archived_output"]), 1200, (ROOT,))
        yield View(f"1487/baseline1484/{label}", packet, answer, {"lazy": rows}, old, "score")


def hybrids():
    entries = cases(HYBRID, "INPUTS")
    for phase in ("PILOT", "PANEL"):
        seals = cases(HYBRID, f"{phase}_SEAL")
        old = cases(HYBRID, "STAGE1" if phase == "PILOT" else "STAGE2")
        for tag, seal in seals.items():
            entry = entries[seal["case"]]
            packet = locate(entry["clause"], LANE1, ROOT)
            answer = opened(entry.get("answer"), LANE1, ROOT)
            for name, cap in (("full", seal["timing"]["budget_seconds"]), ("600", 600)):
                if name not in old[tag]:
                    continue
                rows = engine_rows(packet, tuple_pin(seal["output"]), cap, (LANE1, ROOT))
                yield View(f"1497/{phase.lower()}/{tag}/{name}", packet, answer, {seal["arm"]: rows}, old[tag][name])


    old_union = cases(HYBRID, "UNION")
    source = receipt(HYBRID, "FREEZE")["union_sources"]
    locate(source["index"], ROOT, LANE1, LANE2)
    panel = cases(HYBRID, "PANEL_SEAL")
    for tag, grading in old_union.items():
        entry = entries[tag]
        packet = locate(entry["clause"], LANE1, ROOT)
        answer = opened(entry["answer"], LANE1, ROOT)
        archive = {str(row["step"]): engine_rows(packet, tuple_pin(row["output"]), row["cap"],
                                                  (LANE1, LANE2, ROOT))
                   for row in source["jobs"][tag]}
        arms = archive | rows_for(packet, {"hybrid": panel[tag]}, LANE1, ROOT)
        same({arm: len(rows) for arm, rows in arms.items()}, grading["certificates"], tag)
        yield View(f"1497/union/{tag}", packet, answer, arms,
                   {k: v for k, v in grading.items() if k != "certificates"})


def agree_pairs():
    entries = receipt(AGREE, "DEV_INPUTS")
    other = cases(AGREE, "AG1502DEV_SEAL")
    old = cases(AGREE, "DEV_DECISIONS")
    grade = cases(AGREE, "STAGE1")
    for tag, entry in entries.items():
        packet = locate(entry["clause"], LANE1, ROOT)
        answer = opened(entry.get("answer"), LANE1, ROOT)
        arm = {"H59": entry["H59"], "H14": entry.get("H14") or other[tag]}
        yield View(f"1502/dev/{tag}", packet, answer, rows_for(packet, arm, LANE1, ROOT),
                   old[tag] | {"grade": grade[tag]}, "agreement")
    for tag, old in cases(AGREE, "STAGE0").items():
        packet = locate(old["packet"], LANE1, LANE2, ROOT)
        answer = (fresh_answers().get(tag.split("/")[1]) if tag.startswith("1498/")
                  else opened(old.get("answer"), LANE1, LANE2, ROOT))
        if tag.startswith("1485/"):
            for item in (old["native"], *old["witnesses"]):
                locate(item, LANE1)
        locate(old["source"], ROOT, LANE1, LANE2)
        arms = {}
        for arm, output in old.get("pools", {}).items():
            cap = 600 if tag.startswith(("1488/", "1490+")) else 1200
            if tag.startswith("1493/"):
                phase = "PILOT" if tag.split("/")[1] in ("dev_EN_a", "dev_fi0") else "DEV"
                cap = cases(KNOWN, f"{phase}_SEAL")[tag.split("/")[1]][arm]["timing"]["budget_seconds"]
            arms[arm] = engine_rows(packet, tuple_pin(output), cap, (LANE1, LANE2, ROOT)) if output else []
        yield View(f"1502/calibration/{tag}", packet, answer, arms, old, "agreement_calibration")


def finishers():
    entries = cases(FINISH, "PINS")
    for label, runs in receipt(FINISH, "STAGE2_SEAL")["outputs"].items():
        old = cases(FINISH, "STAGE2")[label]
        entry = entries[label]
        packet = locate(entry["clause"], ROOT)
        answer = opened(entry["answer"], ROOT)
        records = {}
        slots = 400
        seen = set()
        for run in runs:
            raw = engine_rows(packet, tuple_pin(run["output"]), run["cap"], (ROOT,))
            new = [row for row in raw if row["flat"] not in seen][:slots]
            seen.update(row["flat"] for row in new)
            slots -= len(new)
            records[run["arm"]] = new
        yield View(f"1495/portfolio/{label}", packet, answer, records, old, "score")


def seeded():
    entries = cases(SEED, "INPUTS")
    stage = receipt(SEED, "STAGE1")
    for label, seeds in stage["results"].items():
        entry = entries[label]
        packet = locate(entry["clause"], ROOT)
        answer = opened(entry["answer"], ROOT)
        for seed, old in seeds.items():
            artifact = stage["artifacts"][f"pilot_{label}_s{seed}"]
            records = []
            if artifact["journal"]:
                with locate(artifact["journal"], ROOT).open() as stream:
                    from json import loads
                    for line in stream:
                        if not line.endswith("\n"):
                            assert artifact["timing"]["watchdog"] in {"time", "memory"}
                            break
                        record = loads(line)
                        if record["seconds"] <= 300:
                            records.append(record)
            rows = decoded(archive_case(packet), records)
            yield View(f"1500/{label}/seed{seed}", packet, answer, {"E+P": rows}, old, "score")


def views():
    yield from unions()
    yield from eagers()
    yield from hybrids()
    yield from agree_pairs()
    yield from finishers()
    yield from seeded()


def admission(view, scorer, arms, *, audit=False):
    result = {}
    for arm, rows in arms.items():
        if arm in view.watchdog:
            pick, rule = scorer.c1(scorer.scores(merge({arm: rows})))
            if audit:
                same(dict(rule=rule, eligible_certificates=len(rows), admitted=pick is not None),
                     view.admission_checks[arm], f"{view.label}/{arm} admission")
            if not pick:
                continue
        result[arm] = rows
    return result


def expected_pick(pick, rule, old, truth, label):
    same(pick is not None, old is not None, label)
    if old is None:
        return
    observed = summary(pick, rule, truth)
    fields = dict(sha256="text_sha256", text_sha256="text_sha256", rank="rank", S="S",
                  fivegram="S", old4="old4", fourgram="old4", worst_message="worst", correct="correct",
                  engines="engines", arm="arm")
    for previous, current in fields.items():
        if previous in old:
            same(observed[current], old[previous], f"{label} {previous}")


def audit_one(view, scorer):
    truth = view.truth
    old = view.published
    arms = admission(view, scorer, view.arms, audit=True)
    ranked = scorer.scores(merge(arms))
    picked, rule = scorer.c1(ranked)
    if view.style == "score" and ranked:
        records = [{"witness": row["witness"]} for row in ranked]
        indices, scores = scorer.score_select(records)
        index = indices["C1"]
        standalone = {k: ranked[i]["text_sha256"] if i is not None else None for k, i in indices.items()}
        same(picked["text_sha256"] if picked else None, standalone["C1"], f"{view.label} C1 implementations")
        if index is not None and "worst_message" in scores[index]:
            picked = picked | {"worst": scores[index]["worst_message"]}
    else:
        standalone = None
    if view.style in {"agreement", "agreement_calibration"}:
        # Previous arms had local ranks; exact agreement can return a local leader.
        scored_arms = tuple(scorer.scores(merge({arm: rows})) for arm, rows in arms.items())
        if view.style == "agreement":
            picked, rule = agree_choose("shared", scored_arms, (picked, rule))
        else:
            compare_agreement_calibration(view, scorer, scored_arms, truth, picked, rule)
            return summary(picked, rule, truth) | {"certificates": len(ranked)}

    count = len(ranked)
    best = max((agreement(row, truth) for row in ranked), default=None) if truth else None
    readable = sum(row["old4"] >= FLOOR for row in ranked)
    for field in ("certificates", "distinct", "readable", "readable_by_old4", "best_correct"):
        if field in old:
            same({"certificates": count, "distinct": count, "readable": readable,
                  "readable_by_old4": readable, "best_correct": best}[field], old[field], f"{view.label} {field}")
    if "C1_rule" in old or "rule" in old:
        same(rule, old.get("C1_rule", old.get("rule")), f"{view.label} decision")
    expected_pick(picked, rule, old.get("C1", old.get("selected")), truth, view.label)
    if "grade" in old:
        grade = old["grade"]
        expected_pick(picked, rule, grade.get("C1", grade.get("selected")), truth, f"{view.label} grade")
        for arm, expected in grade["arms"].items():
            measured = scorer.scores(merge({arm: view.arms[arm]}))
            same(len(measured), expected["certificates"], f"{view.label} {arm} count")
            measured_best = max((agreement(row, truth) for row in measured), default=None) if truth else None
            same(measured_best, expected["best_correct"], f"{view.label} {arm} best")
            same(sum(row["old4"] >= FLOOR for row in measured), expected["readable"], f"{view.label} {arm} readable")
    return summary(picked, rule, truth) | dict(certificates=count, best_correct=best, readable=readable,
                                               standalone_picks=standalone)


def compare_agreement_calibration(view, scorer, arms, truth, picked, rule):
    old = view.published
    same(list(map(len, arms)) or [0], old["certificate_counts"], view.label)
    comparisons = [("full" if truth else "shuffle", arms, (picked, rule))]
    if truth:
        from lo1505_common import MINIMUM
        reduced = tuple([row for row in arm if agreement(row, truth) < MINIMUM] for arm in arms)
        pool = merge({str(i): rows for i, rows in enumerate(reduced)})
        primary = scorer.c1(scorer.scores(pool))
        comparisons.append(("truth_removed", reduced, primary))
        same(list(map(len, reduced)), old["retained_counts"], view.label)
        same([max((agreement(row, truth) for row in arm), default=None) for arm in arms],
             old["best_correct"], view.label)
    for name, rows, primary in comparisons:
        for method in ("C1", "shared", "close-leaders", "consensus"):
            pick, rule = primary if method == "C1" else agree_choose(method, rows or ([], []), primary)
            actual = dict(rule=rule, returned=bool(pick), correct=agreement(pick, truth),
                          text_sha256=pick["text_sha256"] if pick else None)
            expected = old[name][method]
            same({k: actual[k] for k in expected}, expected, f"{view.label}/{name}/{method}")
