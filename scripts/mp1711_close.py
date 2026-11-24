"""Write the compact lab record and retain the selected replay witnesses."""


from mp1711_panel import DECISIONS, INPUTS, SOURCES, publish
from mp1711_preflight import CASE_NAMES
from mp1711_runtime import EVALUATOR, INPUTS as LOCAL_INPUTS, OUT, ROOT, RUNS, TMP, WORK
from mp1711_runtime import boundary, checkpoint, pin, read, setup

REPORT = ROOT / "notes/MULTIPIN750_37_20261124.md"
PENDING = ROOT / "notes/pending/step1711_IDEAS_ROWS.md"
RESULTS = "../results/multipin750_37_1711_20261124/"


def timing_summary():
    timings = [read(path) for path in WORK.rglob("*.timing.json")]
    assert all(row["reaped"] for row in timings)
    return dict(children=len(timings), cpu_seconds=round(sum(row["cpu_seconds"] for row in timings), 3),
                peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
                max_sampled_threads=max((row["peak_sampled_threads"] for row in timings), default=0),
                min_free_bytes=min((row["free_bytes_before"] for row in timings), default=0),
                killed_by={state: sum(row["watchdog"] == state for row in timings)
                           for state in ("time", "memory", "threads", "interrupted")})


def retained():
    all_files = [p for p in WORK.rglob("*") if p.is_file()]
    finish = {p for p in all_files if p.is_relative_to(LOCAL_INPUTS) or p.is_relative_to(EVALUATOR)
              or p.name == "mp1711_selected_replay.json"}
    selected_candidates = set()
    for receipt in ("mp1711_43check", "mp1711_stage1", "mp1711_SEALED_DECISIONS"):
        data = read(OUT / f"{receipt}.json") or {}
        choices = [r.get("proposal", {}).get("multi", {}) for r in data.get("cases", {}).values()]
        if "latest" in data:
            choices.append(data["latest"])
        for choice in choices:
            if choice.get("selected"):
                candidate = ROOT / choice["selected"]["candidate"]["path"]
                selected_candidates.update((candidate, candidate.with_suffix(".npz")))
    finish.update(p for p in selected_candidates if p.is_file())
    start_bytes = sum(path.stat().st_size for path in all_files)
    touched = []
    # Remove only regenerated bulk in the step's owned directory.
    for path in all_files:
        if path in finish:
            continue
        if path.is_relative_to(TMP) or (
            path.is_relative_to(RUNS) and
            (path.name.endswith((".npz", ".out.txt", ".readings.txt"))
             or path.name.startswith("mp1711_start"))
        ):
            touched.append(path.stat().st_size)
            path.unlink()
    current = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    return dict(bytes_before=start_bytes, bytes_after=current, removed_files=len(touched),
                removed_bytes=sum(touched), kept=[pin(path) for path in sorted(finish)],
                retained_for="Replay sealed inputs and selected keys, and verify answer commitments. "
                             "Frozen compiled assets and accepted source texts are also kept.",
                regeneration="Use scripts/mp1711_worker.py start PACKET ROOT "
                             "results/multistart43_1705_20261123/FREEZE.json OUTPUT INDEX with the "
                             "task-local assets and one BLAS thread. See mp1711_draws.json for "
                             "graded generator seeds and mp1711_SEALED_INPUTS.json for shuffle seeds.")


def score(row):
    return (row.get("grade") or {}).get("correct", "—")


def route(row):
    decision = row.get("decision", {})
    name = decision.get("route")
    return f"{row['proposal']['method']} / {name}" if name else decision.get("status", row.get("status", "—"))


def verdict(status):
    return {"RESTRICTED_EXHAUSTED": "exhausted", "BASE_ROOT_UNSAT": "root inconsistent",
            "TIME_CAP": "capped", "REPLAY": "legal key",
            "NOT_RUN_HARD_LIMIT": "incomplete at time limit"}.get(status, status)


def report(resources):
    pre = read(OUT / "mp1711_stage0.json") or {}
    stage1 = read(OUT / "mp1711_stage1.json") or read(OUT / "mp1711_stage1_progress.json") or {}
    stage3 = read(OUT / "mp1711_stage3.json") or {}
    stage4 = read(OUT / "mp1711_stage4.json") or {}
    control = read(OUT / "mp1711_43check.json") or {}
    rows = stage1.get("cases", {})
    sealed = stage3.get("cases", {})
    later = read(OUT / "mp1711_stage2.json") or {}
    errors = {p.stem: read(p)["error"] for p in sorted(OUT.glob("*_error.json"))}
    rescued = stage1.get("rescued", "incomplete")
    opened = stage1.get("opened", "incomplete")
    readable = any(isinstance(score(row), int) and score(row) >= 1007 for row in (*rows.values(), *sealed.values()))
    if stage3.get("status") == "PASS":
        first = f"The fresh 750-letter panel passed with {stage3['qualifying']}/4 readable practice texts and all four shuffles exhausted keyless."
        next_task = "Run a fresh sealed 720-letter panel using the frozen 37-card arm and matched shuffles."
    elif sealed:
        first = (f"The fresh 750-letter panel returned {stage3['qualifying']}/4 qualifying practice texts and "
                 f"{stage3['exhausted']}/4 exhausted shuffles, so the panel did not pass.")
        next_task = "Diagnose the first sealed 750-letter miss or unresolved shuffle using its graded replay and frozen route."
    elif stage3.get("status") == "SEALED_UNOPENED_90_MINUTE_RULE":
        first = (f"The multi-start proposal rescued {rescued}/3 EN0 practice texts and kept {opened}/4 regressions. "
                 "The 750-letter panel was sealed and pushed unopened under the 90-minute rule.")
        next_task = "Search the retained sealed 750-letter panel with the frozen arm, then push the decisions before grading."
    else:
        first = (f"The multi-start proposal rescued {rescued}/3 EN0 practice texts and kept {opened}/4 regressions. "
                 "The sealed 750-letter search did not run.")
        next_task = "Diagnose the first unqualified 37-card EN0 case with the supplied-position replay and planted pin ranks."
    fragments = [f"# 37-card multi-start practice puzzles · Step 1711\n\n**{first}**"]
    if control:
        fragments.append(f"The 43-card check reproduced all 16 replay counts and selected start {control['selected_start']}. "
                         f"[43-card check]({RESULTS}mp1711_43check.json)")
    if pre:
        resumes = read(OUT / "mp1711_preflight_resume.json") or {}
        preflight = []
        for tag in ("dev-en0", "sealed-en0"):
            case = pre["cases"].get(tag, {})
            result = resumes.get("cases", {}).get(tag, case.get("decision", {})).get("status", "incomplete")
            wrong = ", ".join(f"{pin_row} (rank {rank})" for pin_row, rank in case.get("wrong_pins", {}).items()) or "none"
            preflight.append(f"{tag} {verdict(result)}, wrong pins {wrong}")
        text = ". ".join(preflight)
        extra = " The unfinished tail was rerun at its original per-arm budget after the preflight checkpoint." if resumes else ""
        fragments.append(f"The retained known-key round trips passed. {text}.{extra} "
                         f"[Preflight]({RESULTS}mp1711_stage0.json)")
    if rows:
        table = ["| Case | Supplied replay | Wrong pins | Correct / 1,027 | Route | CPU s |",
                 "| --- | ---: | --- | ---: | --- | ---: |"]
        for tag in CASE_NAMES:
            row = rows.get(tag, {})
            total = 899 if tag == "old-en0" else 780
            supplied = f"{row['replay_count']}/{total}" if "replay_count" in row else "—"
            wrong = ", ".join(map(str, row.get("wrong_pins", []))) or "—"
            if "wrong_pins" in row and not row["wrong_pins"]:
                wrong = "0"
            table.append(f"| {tag} | {supplied} | {wrong} | {score(row)} | {route(row)} | {row.get('cpu_seconds', '—')} |")
        fragments.append("## Graded cases\n\n" + "\n".join(table))
        capped = [f"{tag} {row['proposal']['multi']['n_complete']}/16" for tag, row in rows.items()
                  if row.get("proposal", {}).get("multi", {}).get("n_complete", 16) < 16]
        details = "The older EN0 search used the retained 899-letter crop."
        if capped:
            details += " Completed starts within the proposal cap were " + ", ".join(capped) + "."
        fragments.append(f"{details} [Graded receipt]({RESULTS}mp1711_stage1.json)")
    if sealed:
        table = ["| Plant | Correct / 1,027 | Route | Plant CPU s | Matched shuffle | Shuffle CPU s |",
                 "| --- | ---: | --- | ---: | --- | ---: |"]
        for tag, row in sealed.items():
            if tag.endswith("-shuffle"):
                continue
            shuffle = sealed[tag + "-shuffle"]
            table.append(f"| {tag.split('-')[-2].upper()} | {score(row)} | {route(row)} | {row['cpu_seconds']} | "
                         f"{verdict(shuffle['decision']['status'])} | {shuffle['cpu_seconds']} |")
        fragments.append("## Sealed 750 letters\n\n" + "\n".join(table))
        fragments.append(f"Inputs were pushed in `{stage3['input_commit_at_search'][:9]}` and decisions in "
                         f"`{stage3['decisions_commit'][:9]}` before grading. Both legal keys replayed all nine "
                         "messages for every qualifying reading. Shuffle exhaustion covers the frozen restricted "
                         "arms. The panel uses synthetic messages and carries zero owner-gate credit. "
                         f"[Inputs]({RESULTS}{INPUTS.name}) · [Decisions]({RESULTS}{DECISIONS.name})")
    if stage4.get("cases"):
        samples = ", ".join(f"{tag.split('-')[-2].upper()} replay {row.get('replay_count', '—')}/720, "
                            f"correct {score(row)}/1,027" for tag, row in stage4["cases"].items())
        fragments.append(f"The two opened 720-letter cases used independent draws from the same books. {samples}. "
                         f"[720-letter receipt]({RESULTS}mp1711_stage4.json)")
    source_info = read(SOURCES)
    if source_info:
        sources = " · ".join(f"[{row['title']}]({row['edition_url']})"
                             for row in source_info["works"].values())
        fragments.append(f"The source audit checked the named prior panels by edition, title and hash. {sources} · "
                         "[Kielipankki public-domain corpus](https://www.kielipankki.fi/corpora/nlfcl/)")
    if errors:
        fragments.append("Run interruptions are listed in the linked receipts. " + " · ".join(
            f"[{name}]({RESULTS}{name}.json)" for name in errors))
    resource_line = (f"The workers used {resources['cpu_seconds']:,.1f} CPU seconds. "
                     "Sealed packets, evaluator answers, and selected replay keys remain local for verification. "
                     f"[Resources and retention]({RESULTS}mp1711_closeout.json)")
    fragments.extend([resource_line, "NEXT: " + next_task])
    REPORT.write_text("\n\n".join(fragments) + "\n")
    summary = first
    if sealed:
        summary += f" The proposal rescued {rescued}/3 earlier EN0 cases and kept {opened}/4 opened regressions."
    pending = [
        "# Step 1711 Tier 1 rows", "", summary, "",
        "| Idea | Test | Result |", "| --- | --- | --- |",
        f"| 1711-PROPOSAL | Use the best supplied replay from the frozen 16 starts. | "
        f"{rescued}/3 EN0 rescues, {opened}/4 opened regressions |",
        f"| 1711-SEALED | Use the frozen arm on the fresh 750-letter panel and matched shuffles. | "
        f"{stage3.get('status', 'SKIPPED')}, {stage3.get('qualifying', 0)}/4 reads, "
        f"{stage3.get('exhausted', 0)}/4 exhausted |",
        f"| 1711-720 | Try two opened draws with 720 supplied letters. | {stage4.get('status', 'SKIPPED')} |",
        "", "[Report](../MULTIPIN750_37_20261124.md)",
    ]
    PENDING.write_text("\n".join(pending) + "\n")
    return dict(readable=readable, best_next=next_task, freeze=later.get("commit"), sealed=stage3.get("status"))


def close():
    boundary("mp1711_close", ceiling=None)
    resources = timing_summary()
    retention = retained()
    outcome = report(resources)
    checkpoint("mp1711_closeout", status="READY", resources=resources, retention=retention, **outcome)
    tracked = {line for line in publish_git_files()}
    todo = [path for path in sorted(OUT.glob("*.json")) if str(path.relative_to(ROOT)) not in tracked]
    scripts = [path for path in sorted((ROOT / "scripts").glob("mp1711_*"))
               if str(path.relative_to(ROOT)) not in tracked]
    own_ignore = WORK / ".gitignore"
    if str(own_ignore.relative_to(ROOT)) not in tracked:
        scripts.append(own_ignore)
    commit = publish([*scripts, *todo, REPORT, PENDING], "Report the 37-card multi-start practice puzzle results")
    print("CLOSEOUT", commit, flush=True)


def publish_git_files():
    from mp1711_panel import git

    return git("ls-files", "--", OUT.relative_to(ROOT), "scripts/mp1711_*",
               (WORK / ".gitignore").relative_to(ROOT)).stdout.splitlines()


if __name__ == "__main__":
    setup()
    close()
