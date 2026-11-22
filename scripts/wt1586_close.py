"""Summarize the frozen W4 restart experiment and retain replayable witnesses."""
import shutil

from fm1577_common import GIB, replay
from wt1586_pins import PRIOR
from wt1586_run import PORTFOLIO, RUNS
from wt1586_runtime import HARD_LIMIT, OUT, ROOT, WORK, awake, checkpoint, pin, read, write

NOTE = ROOT / "notes/W4TAIL33_20261122.md"
ROWS = ROOT / "notes/pending/step1586_IDEAS_ROWS.md"
BLOB = "../results/w4tail33_1586_20261122"


def stage(number):
    path = OUT / f"STAGE{number}.json"
    return read(path) if path.exists() else {}


def runs(selected):
    return [read(OUT / f"RUN_{name}.json") for name in selected if name]


def found(rows):
    return next((row for row in rows if row["status"] == "SAT"), None)


def retain(rows):
    records = {}
    for row in rows:
        if row.get("status") != "SAT" or row.get("role") != "plant":
            continue
        record = row["output"]
        path = ROOT / record["path"]
        assert pin(path) == record
        assert replay(read(ROOT / row["input"]["path"]), read(path)["certificate"], "W4") == 9
        records[path] = record
    deleted = 0
    removed_snapshots = 0
    for path in RUNS.iterdir():
        if path in records:
            continue
        assert path.is_file(), path
        deleted += path.stat().st_size
        removed_snapshots += int(path.suffix == ".json")
        path.unlink()
    # These locations were created by the stage runner inside the lane's
    # own ignored work directory.
    for subdir in (WORK / "cache", WORK / "tmp"):
        if subdir.exists():
            deleted += sum(path.stat().st_size for path in subdir.rglob("*") if path.is_file())
            shutil.rmtree(subdir)
    (WORK / "controller.lock").unlink(missing_ok=True)
    write(OUT / "RETENTION.json", dict(
        kept=list(records.values()), retained_bytes=sum(rec["bytes"] for rec in records.values()),
        deleted_bytes=deleted, removed_snapshots=removed_snapshots,
        reason="Certificates for later physical replay. Timing and cap data are in RUN receipts."))


def job_proposal(stage3, stage4, en, fi, en37):
    if not en or stage3["status"] != "TAIL-READS-33":
        return
    original = read(PRIOR / "RUN_W4-33-EN-search.json")
    if (stage3["english_first_certificate_stage_seconds"] >= original["cap_seconds"]
            or stage3["english_cpu_seconds"] >= original["cpu_seconds"]
            or stage4.get("status") not in {"TAIL-READS-33", "TAIL-READS-37"}):
        return
    original_job = read(PRIOR / "JOB.json")
    certificates = {(33, "EN"): en, (33, "FI"): fi, (37, "EN"): en37}
    controls = {(33, "EN"): stage3.get("shuffle"), (37, "EN"): stage4.get("shuffle")}
    proposals = []
    for case in original_job["cases"]:
        n, lang = case["cards"], case["language"]
        winner = certificates.get((n, lang))
        control = runs([controls.get((n, lang))])
        status = control[0]["status"] if control else None
        remaining = 0 if winner else case["plant_budget_seconds"]
        short_cap = 600 if n == 33 else 900
        order = (en["variant"], *(v for v in PORTFOLIO if v != en["variant"]))
        # Four diverse starts fit inside the earlier plant budget, with
        # remaining time left for one sustained restart.
        short = [dict(variant=variant, awake_seconds=short_cap)
                 for variant in order[:4] if remaining]
        tail = remaining - sum(run["awake_seconds"] for run in short)
        fallback = [dict(variant=order[0], awake_seconds=tail)] if tail else []
        proposals.append(dict(
            id=case["id"], inputs=case["inputs"], attempts=short + fallback,
            retained_certificate=winner["output"] if winner else None, prior_shuffle=status,
            shuffle_awake_seconds=0 if status in {"UNSAT", "UNSAT_ROOT"} else case["shuffle_budget_seconds"]))
    write(OUT / "PROPOSED_JOB.json", dict(
        status="PROPOSED_ONLY", requested=False, invoked=False,
        earliest="After FULLTEXTLONG, with later owner direction",
        previous=pin(PRIOR / "JOB.json"), restart_plan=pin(OUT / "PLAN.md"),
        worker_pins=pin(OUT / "PINS.json"), workers=1, threads=1,
        minimum_disk_gib=6, minimum_free_plus_inactive_gib=7, maximum_rss_gib=6,
        max_awake_seconds=original_job["max_awake_seconds"], cases=proposals,
        stop="Stop each plant on a fully graded certificate. Prove the matched shuffle UNSAT before advancing. "
             "A shuffle key triggers a soundness alarm. A capped case leaves the ladder unresolved."))


def fmt(value, places=2):
    return "—" if value is None else f"{value:,.{places}f}"


def table(rows):
    lines = ["| Plant / test | Variant | Status | Awake s | CPU s | Decisions | Peak GiB |",
             "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for row in rows:
        if "cards" not in row:
            label = "5–7 toys"
        else:
            label = f"{row['cards']} {row['language']}"
            label += {"assumed": " assumed", "shuffle": " shuffle", "plant": ""}[row["role"]]
        decision = fmt(row.get("decisions"), 0)
        if row.get("decisions") is not None and row["decision_count_lower_bound"]:
            decision = f"≥{decision}"
        rss = row.get("peak_rss_bytes")
        lines.append(f"| {label} | {row.get('variant', 'all')} | {row['status']} | "
                     f"{fmt(row.get('elapsed_awake_seconds'))} | {fmt(row.get('cpu_seconds'))} | "
                     f"{decision} | {fmt(rss / GIB if rss is not None else None)} |")
    return "\n".join(lines)


def main():
    started = read(OUT / "START.json")
    t0 = started["start_awake"]
    assert awake() < t0 + HARD_LIMIT
    s0, s1, s2, s3, s4 = map(stage, range(5))
    final = OUT / "FINISH.json"
    verdict = read(final)["status"] if final.exists() else (
        s3.get("status") if s3.get("status") not in {None, "SKIPPED"} else
        s2.get("status") or ("STAGE1-INCOMPLETE" if s1 else s0["status"]))
    precheck = runs([s1.get("toys"), *s1.get("assumed", [])])
    pilot = runs(s2.get("run_ids", []))
    english, control, finnish = (runs(s3.get("english", [])), runs([s3.get("shuffle")]),
                                 runs(s3.get("finnish", [])))
    later, later_control = runs(s4.get("english", [])), runs([s4.get("shuffle")])
    en, fi, en37 = found(english), found(finnish), found(later)
    rows = precheck + pilot + english + control + finnish + later + later_control
    assert all(row.get("reaped") or not row["launched"] for row in rows)
    retain(rows)
    job_proposal(s3, s4, en, fi, en37)

    def outcome(row, label, attempts):
        if row:
            grade = row["grade"]
            return (f"{label} replayed all nine messages and matched "
                    f"{grade['agreed_entries']}/{grade['observed_entries']} emission-relevant entries.")
        if attempts:
            statuses = ", ".join(r["status"] for r in attempts)
            return f"{label} returned {len(attempts)} outcomes ({statuses}) with zero certificates."
        return f"{label} was skipped under the frozen branch and time rules."

    spread = s2.get("spread")
    if spread:
        pilot_text = (f"The 29-card pilot was {s2['status']} at {spread['ratio']:.2f}× CPU. "
                      f"It ranged from {spread['fastest_cpu_seconds']:.2f} to {spread['slowest_cpu_seconds']:.2f} CPU s "
                      f"over {len(pilot)} arms, including clause construction and any caps.")
    else:
        pilot_text = f"The 29-card pilot status was {s2.get('status', 'unrun')}."
    prior = read(PRIOR / "RUN_W4-33-EN-search.json")
    if en:
        timing = (f"The 33-card English certificate arrived after "
                  f"{s3['english_first_certificate_stage_seconds']:.2f} awake s from Stage 3 start, "
                  f"with {s3['english_cpu_seconds']:.2f} CPU s across the English attempts.")
    elif english:
        child_awake = sum(r.get("elapsed_awake_seconds", 0) for r in english)
        timing = (f"The 33-card English attempts used {child_awake:.2f} awake s and "
                  f"{s3['english_cpu_seconds']:.2f} CPU s with zero certificates.")
    else:
        timing = "The 33-card English search was skipped."
    timing += f" Step 1584 capped at {prior['cap_seconds']:.0f} awake s and {prior['cpu_seconds']:.2f} CPU s."
    opening = (f"**{verdict}.** {outcome(en, '33-card English', english)} "
               f"{outcome(fi, '33-card Finnish', finnish)} {outcome(en37, '37-card English', later)} "
               "The text supplied to each search was synthetic practice prose. No withheld text appeared.")
    stage_lines = ", ".join(f"{value['elapsed_awake_seconds']:.1f}"
                            for value in [s0, s1, s2, s3, s4] if value)
    controls = " ".join(f"The {row['cards']}-card matched shuffle returned {row['status']}."
                        for row in control + later_control)
    cuts = ""
    if s3.get("skip_reason"):
        cuts = (" The 4,800 s stage limit reserved the matched shuffle, leaving "
                f"{len(s3['variants_not_run'])} English arms unrun.")
    retained = read(OUT / "RETENTION.json")
    proposal = (" The proposed update to the long-job schedule is unrequested and unlaunched."
                if (OUT / "PROPOSED_JOB.json").exists() else "")
    preflight = ""
    if s0.get("status") == s1.get("status") == "PASS":
        toy = read(OUT / "TOYS.json")
        preflight = (f"The precheck replayed 9/9 messages and 735/735 entries. The exact toys passed "
                     f"{toy['comparisons']}/{toy['comparisons']} projected key-set comparisons, "
                     f"and {s1['required']}/{s1['required']} variants accepted the planted 29-card key as assumptions. ")
    record = (f"**Tracked numbers** W4 · floor · 33/37 cards · Eye geometry · untied · full text "
              f"· 8×600 s at 33 EN, 4×600 s at 33 FI, and 4×900 s at 37 EN maximum portfolio budgets.")
    NOTE.write_text("\n\n".join([
        "# W4TAIL33 · Step 1586 · November 22, 2026", opening, pilot_text + " " + timing,
        table(rows),
        preflight + controls + cuts + " Decisions marked ≥ come from the last snapshot before watchdog termination.",
        (f"Start {started['start_utc']} with {started['initial_disk_free_bytes'] / GIB:.2f} GiB disk and "
         f"{started['initial_free_plus_inactive_bytes'] / GIB:.2f} GiB free plus inactive. "
         f"Stage checkpoints were at {stage_lines} awake seconds. "
         f"Retained {len(retained['kept'])} certificate snapshots ({retained['retained_bytes']:,} bytes) for replay. "
         f"Actual-input runs and recovery-gate credit were both zero.{proposal}"),
        record,
        f"[Frozen plan]({BLOB}/PLAN.md) · [Run receipts]({BLOB}/) · [Retention]({BLOB}/RETENTION.json)",
    ]) + "\n")

    ROWS.parent.mkdir(parents=True, exist_ok=True)
    ROWS.write_text(f"""# Step 1586 · W4 exact restarts · 2026-11-22

{pilot_text} {timing}

| Tier 1 hypothesis | Expected observation | Test and result |
| --- | --- | --- |
| Exact W4 restarts spread on the same 29-card known-text case | At least 3× ratio in maximum to minimum CPU | UNCLEAR for cipher identification. {pilot_text} |
| A bounded restart portfolio crosses the 33-card W4 English frontier | All nine messages replay with every used planted move entry | UNCLEAR for cipher identification. {verdict}. {outcome(en, "33 English", english)} {controls} |
| The same restart menu reaches larger or Finnish W4 plants | Matched physical certificate under the same law | UNCLEAR for cipher identification. {outcome(fi, "33 Finnish", finnish)} {outcome(en37, "37 English", later)} |

[Report](../W4TAIL33_20261122.md)
""")
    checkpoint("CLOSEOUT", t0, status=verdict, timed_children=len(rows), retained=len(retained["kept"]),
               files=[pin(NOTE), pin(ROWS)])


if __name__ == "__main__":
    main()
