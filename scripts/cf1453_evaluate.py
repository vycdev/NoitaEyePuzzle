"""Independently replay, grade and select after the synthetic searches have ended."""
from collections import Counter
import sys

from cf1453_data import (
    NULL, PLANTS, SHUFFLED, WORK, answer, archive, check, decide, grade_one, opened_case, verified,
)
from cn1420_stages import load_numpy
from pf1451_pool import MINIMUM, physical_truth
from sc1409_replay_io import parse, pin, read, write


def solver_rows(name):
    receipt = read(WORK / "outputs" / f"{name}.solver.json")
    return receipt, read(verified(receipt["certificates"]))


def passed(selection):
    returned = selection["c1"]
    return bool(returned and returned["correct"] >= MINIMUM and returned["equivalent"]
                and returned["exact_messages"] == 9)


def grade_case(tag, diagnostic):
    receipt, records = solver_rows(tag)
    if diagnostic:
        case, truth = parse(verified(receipt["packet"])), answer("en0")
    else:
        case, truth = opened_case(tag), answer(tag)
    physical_truth(case, truth)
    grades = {}
    for source, rows in records.items():
        entries = [grade_one(case, row, truth) for row in rows]
        by_correct = Counter(row["correct"] for row in entries if row["correct"] is not None)
        grades[source] = dict(certificates=len(rows), unique_digests=len({r["text_sha256"] for r in entries}),
                              best_correct=max(by_correct, default=None),
                              accuracy_histogram=dict(sorted(by_correct.items())),
                              equivalent_at_98=sum(n for correct, n in by_correct.items() if correct >= MINIMUM),
                              exact_message_checks=sum(row["reencrypted"] for row in entries))
        path = WORK / "outputs" / f"{tag}.{source}.per_certificate.json"
        write(path, entries)
        grades[source]["individual_grades"] = pin(path)
    selection = decide(case, truth, list(records.items()))
    write(WORK / "outputs" / f"{tag}.grade.json", dict(
        by_stage=grades, clause_c1=selection, oracle_excluded_from_union=diagnostic,
    ))


def failure(selection, clause_selection, archive_selection):
    if passed(selection):
        return None
    if selection["equivalent_at_98"]:
        return "selection"
    if clause_selection["unique_replayed"]:
        return "repair fell short of the starting search gap"
    if archive_selection["unique_replayed"]:
        return "search fell short in the archive and clause had no leader"
    return "search produced no certificate"


def union(suffix, include_fi0):
    cases, scrambled, controls = {}, {}, {}
    tested = {"en1", "fi1"}
    if include_fi0:
        tested.add("fi0")
    for tag in PLANTS:
        case, truth = opened_case(tag), answer(tag)
        if tag in tested:
            _, new = solver_rows(tag)
            clause = list(new.items())
        else:
            clause = [("clause", []), ("TAILENC", [])]
        fg = [("fg1412", archive(tag))]
        clause_c1 = decide(case, truth, clause)
        archive_c1 = decide(case, truth, fg)
        selected = decide(case, truth, clause + fg)
        lost = [engine for engine, result in (("clause", clause_c1), ("fg1412", archive_c1))
                if passed(result) and not passed(selected)]
        cases[tag] = dict(clause=clause_c1, fg1412=archive_c1, union=selected, pass_98=passed(selected),
                          passing_engine_lost=lost, pool_caused_abstention=bool(lost and selected["c1"] is None),
                          failing_link=failure(selected, clause_c1, archive_c1))
        scrambled[tag] = decide(case, truth, clause + fg, scramble=True)

    for tag in (NULL, SHUFFLED):
        _, new = solver_rows(tag)
        groups = list(new.items())
        if tag == NULL:
            groups.append(("fg1412", archive(tag)))
        controls[tag] = decide(opened_case(tag), None, groups)
    clean = all(result["c1"] is None for result in (*scrambled.values(), *controls.values()))
    passes = sum(result["pass_98"] for result in cases.values())
    wrong = [tag for tag, result in cases.items() if result["union"]["c1"] and not result["pass_98"]]
    report = dict(status="PASS_OPENED_PRACTICE" if passes >= 3 and clean and not wrong else "BELOW_HANDOFF",
                  passes=passes, denominator=len(PLANTS), clean_controls=clean, wrong_returns=wrong,
                  cases=cases, scrambled=scrambled, controls=controls,
                  oracle_included=False, fi0_clause_included=include_fi0)
    write(WORK / "outputs" / f"union_{suffix}.json", report)


if __name__ == "__main__":
    load_numpy()
    mode, *args = sys.argv[1:]
    if mode == "union":
        union(args[0], bool(int(args[1])))
    else:
        check(mode in ("case", "oracle") and len(args) == 1, "Bad evaluator command")
        grade_case(args[0], mode == "oracle")
