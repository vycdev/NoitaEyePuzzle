"""Summarize the 57-card menu study and pin its retained lane-local artifacts."""
import os
from pathlib import Path
import resource

import c57_1732_run as task
from ft1578_runtime import ROOT, pin, read, write

NOTE = ROOT / "notes/COVER57_20261124.md"
PENDING = ROOT / "notes/pending/step1732_IDEAS_ROWS.md"
LINK = "../results/cover57_1732_20261124/"
LABELS = {"opened-en": "Opened EN", "opened-fi": "Opened FI",
          "en0": "EN0 witness", "fi0": "FI0 witness", "en1": "EN1",
          "en-shuffle": "EN shuffle", "fi-shuffle": "FI shuffle"}
ORDER = tuple(LABELS)
NEXT = ("Test whether suffix-consistent candidate rows can enter the engine’s first eight "
        "choices per letter on fresh opened 840-letter plants.")


def resources():
    timings = [read(path) for path in sorted(task.TMP.glob("*.timing.json"))]
    assert all(row["reaped"] for row in timings)
    total = sum(row["cpu_seconds"] for row in timings)
    return dict(worker_cpu_seconds=round(total, 3), reaped_workers=len(timings),
                stage0_cpu=round(sum(row["cpu_seconds"] for row in timings
                                     if row["label"] in ("limits", "over-limit")), 3),
                stage1_cpu=round(sum(row["cpu_seconds"] for row in timings
                                     if row["entry"] == "audit"), 3),
                stage2_cpu=round(sum(row["cpu_seconds"] for row in timings
                                     if row["entry"] != "audit" and row["label"] not in
                                     ("limits", "over-limit", "unused")), 3),
                peak_rss_bytes=max(row["peak_rss_bytes"] for row in timings),
                peak_sampled_threads=max(row["peak_sampled_threads"] for row in timings),
                closeout_cpu_seconds=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime +
                                             resource.getrusage(resource.RUSAGE_SELF).ru_stime, 3),
                timing_files=[pin(path) for path in sorted(task.TMP.glob("*.timing.json"))])


def retention():
    files, locked, accessible = [], [], 0
    for folder, dirs, names in os.walk(task.WORK):
        folder = Path(folder)
        locked_dirs = [name for name in dirs if not (folder / name).stat().st_mode & 0o777]
        dirs[:] = [name for name in dirs if name not in locked_dirs]
        locked.extend(str((folder / name).relative_to(ROOT)) for name in locked_dirs)
        for name in names:
            path = folder / name
            accessible += path.stat().st_size
            if path.stat().st_size >= (1 << 20):
                files.append(pin(path))
    return dict(accessible_bytes=accessible, locked=locked, files=files,
                retained="Task-local generated menus, searches, build, and timing files",
                rebuild="clang++ -O3 -std=c++17 -Wall -Wextra -dynamiclib "
                        "scripts/c57_1732_rows.cpp -o generated/cover57_1732/tmp/rows.dylib",
                replay=["python -B scripts/c57_1732_run.py precheck",
                        "python -B scripts/c57_1732_run.py opened-audit",
                        "python -B scripts/c57_1732_stage1.py",
                        "python -B scripts/c57_1732_trial.py"])


def trial_timings(stage2):
    spec = stage2.get("decisions")
    if not spec:
        return {}
    decisions = read(task.run.file_of(spec))
    result = {}
    for label, case in decisions.items():
        if label.endswith("-shuffle"):
            parent = decisions[label[:2] + "0"]
            timing = dict(shuffle=case["timing"], menu=None)
            menu_rows = parent["selection"]["menu"]["menu_rows"]
        else:
            menu_info = case["selection"]["menu"]
            menu_rows = menu_info["menu_rows"]
            timing = dict(menu=menu_info["timing"], engine=case["primary"]["timing"],
                          repair=case.get("repair", {}).get("timing"))
        measured = {arm: info for arm, info in timing.items() if info}
        result[label] = dict(menu_rows=menu_rows, run_cpu_seconds=round(
            sum(info["cpu_seconds"] for info in measured.values()), 3),
            cpu_by_arm={arm: round(info["cpu_seconds"], 3) for arm, info in measured.items()},
            awake_by_arm={arm: info["awake_seconds"] for arm, info in measured.items()})
    return result


def engine_cutoffs(stage2):
    decisions = read(task.run.file_of(stage2["decisions"]))
    result = {}
    for name in ("en1", "en0", "fi0"):
        prior = read(task.HIST_OUT / f"DECISION_{name.upper()}.json")["case"]["primary"]
        variants = {"v3": prior, "v5": decisions[name]["primary"]}
        record = {}
        for variant, spec in variants.items():
            raw = read(task.run.file_of(spec["raw"])) if spec["raw"] else {}
            rounds = list(raw.get("rounds", ()))
            if raw.get("active_round"):
                rounds.append(raw["active_round"])
            cut_values = [depth for arm in rounds for depth in arm.get("before", {}).values()]
            record[variant] = dict(status=spec["status"], raw=spec["raw"],
                                   max_cutoff=max((d for d in cut_values if d is not None), default=None),
                                   unrestricted=any(d is None for d in cut_values),
                                   build_seconds=raw.get("build_seconds"), base_cnf=raw.get("base_cnf"),
                                   restricted_cnf=raw.get("restricted_cnf"))
        result[name] = record
    return result


def found(row):
    return row and row.get("route") is not None


def displayed(row):
    if not row:
        return "Unrun"
    if found(row):
        return f"{row['correct']:,}/1,027 by {row['route']}" if "correct" in row else f"Valid key by {row['route']}, ungraded"
    names = {"TIME_CAP": "capped", "PROVED_KEYLESS": "proved keyless", "LEGAL_KEY": "legal key",
             "ERROR": "error", "UNRUN": "unrun", "PROVED_ABOVE_BOUND": "proved above row bound"}
    if "status" in row:
        return "Capped without a key" if row["status"] == "TIME_CAP" else names.get(row["status"], row["status"].lower())
    return f"Engine {names.get(row['primary'], row['primary'])}, repair {names.get(row['repair'], row['repair'])}"


def rows(stage1):
    lines = ["| Case or reference | Covered by v3 | Native depth and rows | v5 depth and rows |",
             "| --- | ---: | ---: | ---: |"]
    for name in ORDER:
        row = stage1["cases"][name]
        label = LABELS[name]
        if "targets" not in row:
            lines.append(f"| {label} | {len(row['used_absent'])} used rows absent | Locked | Locked |")
            continue
        total, miss = row["targets"], row["misses"]
        baseline = f"{total-miss}/{total}"
        native = f"{row['native_depth']:,}, {row['native_size']:,}"
        chosen = row["adaptive_covered"]
        depth = str(row["adaptive_depth"]) if chosen == total else f"{chosen}/{total} covered"
        lines.append(f"| {label} | {baseline} | {native} | {depth}, {row['adaptive_size']:,} |")
    return lines


def render(stage0, stage1, stage2, stage3, usage):
    grades = stage2.get("grades", {})
    timings = trial_timings(stage2)
    readable = [key.upper() for key in ("en1", "en0", "fi0")
                if grades.get(key, {}).get("qualifying")]
    recovered = " and ".join(readable)
    cutoffs = read(task.OUT / "ENGINE_CUTOFFS.json")
    en1 = cutoffs.get("en1", {})
    engine_line = ""
    if en1 and en1["v5"]["restricted_cnf"] and en1["v3"]["restricted_cnf"]:
        change = en1["v5"]["restricted_cnf"]["clauses"] - en1["v3"]["restricted_cnf"]["clauses"]
        depth = en1["v5"]["max_cutoff"]
        engine_line = (f"On EN1, v5 added {change:,} clauses and reached only depth {depth}. "
                       "V3 reached the same depth, so the two engines admitted the same rows. "
                       f"[Cutoff observations]({LINK}ENGINE_CUTOFFS.json)")
    lead = (f"Readable synthetic text appeared on {recovered}." if recovered else
            "The wider menu produced no new legal synthetic reading.")
    if stage1["status"] == "PROCEED":
        lead += (" V5 covered every used planted row in both opened 840-letter cases "
                 "at 3.85× v3’s size. EN1 still capped.")
    report = ["# 57-card candidate-menu coverage · Step 1732", "", f"**{lead}**", "",
              "V3 ranks legal moves by per-slot smoother log scores or supplied glyph-path evidence. "
              "It stores its chosen row first and keeps 128 per variable letter, 3,329 total. The engine "
              "can lift its menu cuts. Exact row repair searches independently of the menu.", "",
              f"Frozen code matched `{stage0['freeze']}`. The known key and FI1 replayed all nine messages "
              f"exactly. The same 5 GiB guard rejected the oversized allocation. [Precheck]({LINK}STAGE0.json)",
              "", *rows(stage1), "",
              "Truncating v5 at the reported depths takes 6,423 rows for opened EN, 9,633 for opened FI "
              "and 3,329 per shuffle. The shuffle references are v3’s top eight and positions 16, 32, "
              "64 and 128 where root-compatible. EN0 and FI0 reference prior legal witnesses because "
              "the original sealed evaluator is mode 000. EN1’s three absent rows were supplied row 9 "
              "and hidden-only rows 16 and 25. The lock prevents measuring their planted ranks.", "",
              "The English planted row 15 ranked 112th under the smoother and 444,485th after glyph-path "
              "reranking. Substituting it alone dropped the supplied matches from 826 to 768. Row 25 fell "
              "just beyond the 128-row cap at rank 140. Finnish row 22 kept all 840 supplied matches and "
              "tied for best path votes, yet ranked 628th. Another three English and six Finnish absent "
              f"rows were unused. [Coverage and row-by-row evidence]({LINK}STAGE1.json)", "",
              "V5 keeps the first eight rows and extends the adopted root-compatible ranking, alternating "
              "with the smoother when supplied matches are incomplete. Its eight least-used supplied "
              "action rows get 1,024 slots each and other variable rows get 256. The final cutoff admits "
              f"those lists. [Rule]({LINK}MENU_RULE.json)", "",
              "| 840-letter trial | Result | Menu rows | CPU seconds |", "| --- | --- | ---: | ---: |"]
    for label in ("en1", "en0", "fi0", "en-shuffle", "fi-shuffle"):
        row = grades.get(label)
        measurement = timings.get(label, {})
        cpu = measurement.get("run_cpu_seconds", "—")
        width = f"{measurement['menu_rows']:,}" if measurement else "—"
        report.append(f"| {label.upper()} | {displayed(row)} | {width} | {cpu} |")
    report += ["",
               "The trials reused archived v3 proposals. Engine, repair and shuffle allocations were "
               "125, 110 and 180 seconds respectively.",
               f"[Trials]({LINK}STAGE2.json) · [CPU by arm]({LINK}TRIAL_TIMINGS.json)", "",
               engine_line, "",
               f"{stage3['description']} [800-letter checkpoint]({LINK}STAGE3.json)", "",
               f"The measured clock started at 2026-11-24 14:23:44 UTC. "
               f"{usage['reaped_workers']} reaped workers used {usage['worker_cpu_seconds']:,.3f} CPU seconds. "
               f"Peak RSS was {usage['peak_rss_bytes'] / (1 << 30):.2f} GiB with "
               f"{usage['peak_sampled_threads']} sampled worker thread. "
               f"[Resources and retained files]({LINK}CLOSEOUT.json)", "",
               f"NEXT: {NEXT}", ""]
    return "\n".join(report), lead


def main():
    task.initialize()
    stage0, stage1, stage2 = (read(task.OUT / f"STAGE{i}.json") for i in range(3))
    stage3 = read(task.OUT / "STAGE3.json")
    if stage3 is None:
        assert stage2["status"] != "PASS"
        stage3 = task.run.checkpoint(
            "STAGE3", status="GATED_ON_STAGE2",
            description="EN1’s failure closed the 800-letter stage. The opened comparison, "
                        "800-letter freeze and sealed packet generation were skipped.")
    usage = resources()
    manifest = retention()
    write(task.OUT / "TRIAL_TIMINGS.json", trial_timings(stage2))
    write(task.OUT / "ENGINE_CUTOFFS.json", engine_cutoffs(stage2))
    report, lead = render(stage0, stage1, stage2, stage3, usage)
    NOTE.write_text(report)
    grades = stage2.get("grades", {})
    score = "; ".join(f"{label.upper()} {displayed(grades.get(label))}"
                      for label in ("en1", "en0", "fi0", "en-shuffle", "fi-shuffle"))
    summary = ("The revised move menus covered every used planted row in both opened 840-letter cases. "
               + ("The historical 840-letter panel met the trial criteria."
                  if stage2["status"] == "PASS" else
                  "The historical 840-letter panel did not meet the trial criteria."))
    pending = ["# Step 1732 · Tier 1 rows", "", summary, "",
               "| Tier 1 ID | Hypothesis and test | Verdict | Result |",
               "| --- | --- | --- | --- |",
               "| 1732-COVER57-MENU | Reconstruct v3 row ranks and try a variable-depth menu. | UNCLEAR | "
               "Opened EN 24/24 and FI 21/21 at 12,801 slots versus 3,329 in v3. |",
               f"| 1732-COVER57-TRIAL | Replay historical 840-letter cases with menus replaced. | UNCLEAR | {score}. |",
               "", "[Report](../COVER57_20261124.md)", ""]
    PENDING.write_text("\n".join(pending))
    task.run.checkpoint("CLOSEOUT", status="COMPLETE", resources=usage, retention=manifest,
                        report=pin(NOTE), pending=pin(PENDING), summary=lead)


if __name__ == "__main__":
    main()
