"""Run and grade the archived ranked-release panel after oracle feasibility."""

from rl1819_rank import BASELINE_SECONDS, BRANCH_SECONDS, MAX_ALTERNATIVES, MAX_CHANGES, MAX_EQUAL_MOVES
from rl1819_run import (BUDGET, CPU_RESERVE, MISSES, OUT, REGRESSIONS, ROOT, SHUFFLES, answer, checked,
                        checkpoint, config, grade, pin, read, run_panel, start_stage)


def ranked_config(case):
    return config(case, checked(case["guess"]), case["common"]) | {"ranked": True}


def stage2():
    from rl1819_checks import checks

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = start_stage(2)
    cases = read(OUT / "INPUTS.json")["cases"]
    # Fill the two slots with the hardest prior English misses first.
    order = (MISSES[0], MISSES[2], MISSES[1], *SHUFFLES, *REGRESSIONS)
    jobs = {tag: (ranked_config(cases[tag]), BUDGET) for tag in order}
    checkpoint("RANKED_RULE", status="FROZEN_BEFORE_BLIND_SEARCH", reference="d5bb811a8",
               max_changed_rows=MAX_CHANGES, max_alternative_scopes=MAX_ALTERNATIVES,
               reader_cpu_budget=BUDGET, launcher_cpu_seconds=BUDGET - CPU_RESERVE,
               branch_awake_seconds=BRANCH_SECONDS,
               initial_awake_seconds=BASELINE_SECONDS, short_path_horizon=24,
               max_equal_path_moves=MAX_EQUAL_MOVES, cases=order,
               tie_break="Maximize the number of distinct contradicted short paths opened by the release. "
                         "Then prefer individual ranks from conflict membership, short paths, and row ID.",
               conflicts="Distinct exact route and path witnesses, and UNSAT full scopes shrunk "
                         "only by proved segment contradictions. Timeouts supply no core.",
               continuation="First timed-out scope still hitting every conflict gets remaining budget.",
               code=[pin(path) for path in sorted((ROOT / "scripts").glob("rl1819_*.py"))])
    evidence = checks(end)
    checkpoint("RANK_CHECKS", status="PASS", **evidence)

    raw = run_panel({f"rank-{tag}": value for tag, value in jobs.items()}, end)
    checkpoint("RANKED_DECISIONS", status="FROZEN_BEFORE_GRADING",
               decisions={tag: pin(OUT / f"CASE_rank-{tag}.json")
                          for tag in order if (OUT / f"CASE_rank-{tag}.json").exists()})
    summary = {}
    for tag in order:
        case = cases[tag]
        row = raw[f"rank-{tag}"]
        status, timing = row["status"], row["timing"]
        record = dict(status=status, cpu_seconds=timing["cpu_seconds"] if timing else None)
        if tag in SHUFFLES:
            if row["candidate"]:
                verdict = "LEGAL_KEY_FOUND"
            elif row.get("reader", {}).get("global_unsat"):
                verdict = "PROVED_KEYLESS"
            elif status in {"CPU_CAP", "RANKED_BUDGET", "RANKED_SCOPES_EXHAUSTED"}:
                verdict = "KEYLESS_IN_BOUNDED_SEARCH"
            else:
                verdict = "UNRESOLVED"
            record["shuffle"] = verdict
        else:
            record["grade"] = grade(tag, row, case)
            _, truth = answer(tag)
            guess = read(checked(case["guess"]))
            wrong = [x for x in case["common"] if guess["T"][x] != truth["T"][x]]
            ranks = {r["row"]: r for r in row.get("reader", {}).get("ranks", ())}
            record["wrong_common_rows"] = wrong
            record["wrong_row_ranks"] = [ranks.get(x, {"row": x, "rank": None}) for x in wrong]
            record["winning_release"] = row.get("reader", {}).get("winning_release")
        summary[tag] = record

    misses = sum(summary[tag]["grade"]["read"] for tag in MISSES)
    regressions = sum(summary[tag]["grade"]["read"] for tag in REGRESSIONS)
    shuffles = sum(summary[tag]["shuffle"] in {"PROVED_KEYLESS", "KEYLESS_IN_BOUNDED_SEARCH"}
                   for tag in SHUFFLES)
    passed = misses >= 2 and regressions == 2 and shuffles == 2
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", misses=misses,
               regressions=regressions, shuffles_keyless=shuffles, cases=summary,
               evaluator_knowledge="Read archived answers after sealing decisions to grade and report ranks.")
    if not passed:
        checkpoint("STAGE3", status="GATED", searches=0,
                   blocker="Stage 2 did not meet its archived-miss, regression, and shuffle gate.")


if __name__ == "__main__":
    from ft1578_runtime import environment, interruptible
    from rl1819_run import WORK

    environment(WORK / "tmp")
    interruptible()
    stage2()
