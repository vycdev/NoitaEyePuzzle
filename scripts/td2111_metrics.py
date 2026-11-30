"""Reduce the worker observations to small, per-sheet puzzle receipts."""

from collections import Counter, defaultdict

import td2111_run as run
from ft1578_runtime import pin, read, write

TERMINAL = {"KEY", "KEYLESS", "CAPPED"}
PHASES = ("initial_build", "extension", "search")


def sampled_conflicts(row, phase):
    progress = row["progress"]
    if progress.get("attempts"):
        last = progress["attempts"][-1]
        if last.get("role") == phase["role"] and last.get("horizon") == phase["horizon"]:
            return last.get("solver_stats", {}).get("conflicts")
    if progress.get("shape", {}).get("active_horizon") == phase["horizon"]:
        return progress.get("solver", {}).get("conflicts")
    return None


def slice_profile(row):
    phases = row["phases"]
    groups = defaultdict(float)
    conflicts = Counter()
    prior = 0
    full = 0
    horizon = 0
    lost_conflicts = 0
    segments = []
    for phase in phases:
        stage, depth = phase["phase"], phase["horizon"]
        if stage == "initial_build":
            prior = 0
        stopped = "end_cpu" not in phase
        if depth is not None and (stage != "extension" or not stopped):
            horizon = max(horizon, depth)
        if depth == run.HORIZON and ((stage == "extension" and not stopped) or stage == "search"):
            if stage == "extension" or not segments or segments[-1]["horizon"] != run.HORIZON:
                full += 1
        elapsed = max(0, phase.get("end_cpu", row["cpu_s"]) - phase["start_cpu"])
        key = stage if stage != "search" else "full_search" if depth == run.HORIZON else "early_search"
        groups[key] += elapsed
        delta = phase.get("conflicts")
        if stage == "search" and delta is None:
            current = sampled_conflicts(row, phase)
            lost_conflicts += 1
            delta = None if current is None else max(0, current - prior)
        if delta is not None:
            prior += delta
            conflicts[key] += delta
        segments.append(dict(phase=stage, horizon=depth, role=phase["role"], cpu_s=round(elapsed, 4),
                             conflicts=delta, truncated=stopped))
    for name in ("initial_build", "extension", "early_search", "full_search"):
        groups[name] = round(groups[name], 6)
    groups["other"] = round(max(0, row["cpu_s"] - sum(groups.values())), 6)
    search = groups["early_search"] + groups["full_search"]
    return dict(status=row["status"], cpu_s=row["cpu_s"], cap=row["cap"], stop=row["stop"],
                width=row.get("m"), built_to=horizon, full_branches=full, cpu_by_phase=dict(groups),
                conflicts=dict(conflicts), conflict_samples_truncated=lost_conflicts,
                conflicts_per_search_s=round(sum(conflicts.values())/search, 2) if search else None,
                last_phase=segments[-1] if segments else None, segments=segments,
                continuation_arms=sum(a["stage"] == "full" for a in row["progress"].get("attempts", [])),
                opening_witnesses=sum(a["status"] == "KEY" and a["stage"] == "prefix"
                                      for a in row["progress"].get("attempts", [])),
                selected_witness=row.get("witness"))


def case_profile(row):
    if row["status"] == "DROPPED_DOUBLES":
        return row
    parts = row.get("slices", [row])
    measured = []
    for part in parts:
        if "interrupted" in part:
            old = part["interrupted"]
            measured.append(slice_profile(old | {"m": part.get("m")}))
            part = part | {"cpu_s": part["cpu_s"] - old["cpu_s"]}
        if part.get("cap"):
            measured.append(slice_profile(part))
    totals = Counter()
    conflicts = Counter()
    for part in measured:
        totals.update(part["cpu_by_phase"])
        conflicts.update(part["conflicts"])
    searching = totals["early_search"] + totals["full_search"]
    return {key: row[key] for key in ("status", "read", "cpu_s", "correct")} | dict(
        exact=row["correct"] == 1027, reencrypted_bodies=row.get("reencrypted_bodies", 0),
        spent_by_size=row.get("spent_by_size", {}), full_branches=sum(p["full_branches"] for p in measured),
        continuation_arms=sum(p["continuation_arms"] for p in measured),
        highest_completed_horizon=max((p["built_to"] for p in measured), default=0),
        cpu_by_phase={key: round(value, 6) for key, value in totals.items()},
        full_search_cpu_s=round(totals["full_search"], 6), conflicts=dict(conflicts),
        conflicts_per_search_s=round(sum(conflicts.values())/searching, 2) if searching else None,
        first_key=row.get("certified_key") or row.get("witness"), calls=measured)


def curve(rows, inputs, index):
    data = defaultdict(lambda: dict(sheets=[], reads=0, exact=0, completed=0, cpu_s=0,
                                    full_branches=0, max_horizon=0))
    for tag, meta in inputs.items():
        row = rows.get(tag, {})
        group = data[str(meta[index])]
        group["sheets"].append(tag)
        group["reads"] += int(row.get("read", False))
        group["exact"] += int(row.get("exact", False))
        group["completed"] += int(row.get("status") in TERMINAL)
        group["cpu_s"] += row.get("cpu_s", 0)
        group["full_branches"] += row.get("full_branches", 0)
        group["max_horizon"] = max(group["max_horizon"], row.get("highest_completed_horizon", 0))
    for value in data.values():
        value["cpu_s"] = round(value["cpu_s"], 6)
    return dict(sorted(data.items(), key=lambda item: int(item[0])))


def publish_profile(stage):
    source = run.OUT / f"{stage}.json"
    head = read(source)
    rows = {tag: case_profile(row) for tag, row in read(run.WORK / f"{stage.lower()}-raw.json").items()}
    summaries = {}
    for tag, row in rows.items():
        calls = row.pop("calls", [])
        if calls:
            path = run.OUT / f"{stage}_{tag}.json"
            write(path, dict(case=tag, calls=calls))
            row["per_call"] = pin(path)
        summaries[tag] = row
    info = dict(checkpoint=pin(source), rows=summaries, cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))
    old = read(run.OUT / "PREREG.json")["opened"]
    if stage == "STAGE1":
        t, s = ({tag: rows.get(f"{arm}-{tag}", {}) for tag in old} for arm in ("T", "S"))
        kept = [tag for tag, case in old.items() if not case["twin_doubles"]]
        missing_twins = [tag for tag in kept if t[tag].get("status") not in TERMINAL]
        twin_reads, ladder_reads = head["twin_reads"], head["ladder_reads"]
        a, b, c = twin_reads >= 4, not missing_twins and twin_reads <= 2, ladder_reads >= 4
        decision = "c" if c else "a" if a else "b" if b else "profile"
        info.update(twin_reads=twin_reads, ladder_reads=ladder_reads, kept_twins=kept, missing_twins=missing_twins,
                    decision=decision, fired=[key for key, true in zip(("a", "b", "c"), (a, b, c)) if true],
                    arms={label: dict(cpu_s=round(sum(r.get("cpu_s", 0) for r in part.values()), 6),
                                      full_branches=sum(r.get("full_branches", 0) for r in part.values()),
                                      full_search_cpu_s=round(sum(r.get("full_search_cpu_s", 0)
                                                                 for r in part.values()), 6),
                                      continuation_arms=sum(r.get("continuation_arms", 0) for r in part.values()))
                          for label, part in (("twins", t), ("ladder", s))})
    else:
        fresh = read(run.OUT / "FRESH_SHEETS.json")["cases"]
        cohort = old | fresh
        info.update(cost_curves={field: curve(rows, cohort, field)
                                 for field in ("unique_firings", "space_size", "extra_size")})
    target = run.OUT / f"{stage}_PROFILE.json"
    write(target, info)
    return info
