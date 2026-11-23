"""Record the canonical-prefix comparison and retain compact replay receipts."""


from ft1578_runtime import pin, read, verify
from pc1675_profile import ARCHIVE, LANE1, OUT, ROOT, WORK, checkpoint

PILOT = "pilot-en-960"
FRESH = "fresh-en-960"
FREN = "fresh-en-960-shuffle"
FISH = "fi0-960-shuffle"
NEXT = ("Benchmark unused-row units and exact on-demand class blocking on the same "
        "opened English pilot within the 5 GiB limit.")
STAGES = {FRESH: "STAGE3_PLANT", FREN: "STAGE3_SHUFFLE", FISH: "STAGE4"}


def old_pilot():
    decisions = read(ARCHIVE / "STAGE1_DECISIONS.json")
    row = decisions["decisions"][PILOT]
    snapshot = read(LANE1 / row["search_seal"]["path"])
    verify(row["search_seal"], LANE1 / row["search_seal"]["path"])
    verify(row["log"], LANE1 / row["log"]["path"])
    keys = ("elapsed", "partition_finished_s", "root_total", "initial_root_closed",
            "root_closed", "root_open", "prefix_models", "sat")
    return {key: snapshot[key] for key in keys} | dict(
        plan=snapshot["plans"][""], timing=row["timing"], log_bytes=row["log"]["bytes"],
        snapshot=row["search_seal"])


def closure_rate(closed, initial, elapsed, complete):
    return 60 * (closed-initial) / (elapsed-complete) if elapsed > complete else None


def compare(pilot):
    old = old_pilot()
    now = pilot["counters"]
    assert old["plan"] == now["root_plan"]
    old_time, new_time = old["elapsed"], now["elapsed"]
    equal = (next((r for r in reversed(now["history"]) if r["seconds"] <= old_time), None)
             if new_time >= old_time else None)
    old_rate = closure_rate(old["root_closed"], old["initial_root_closed"], old_time, old["partition_finished_s"])
    new_rate = closure_rate(now["root_closed"], now["initial_root_closed"], new_time, now["partition_finished_s"])
    same_rate = closure_rate(equal["root_closed"], now["initial_root_closed"], old_time,
                             now["partition_finished_s"]) if equal and new_time >= old_time else None
    checkpoint("PILOT_COMPARISON", status="COMPARED", historical=old, same_initial_root_cubes=True,
               current=pilot["timing"], same_awake_cutoff_s=old_time,
               current_latest_closure_by_historical_cutoff=equal,
               root_closures_per_minute_after_partition=dict(historical=old_rate, current_full=new_rate,
                                                            current_at_historical_cutoff=same_rate),
               historical_intermediate_coverage="Archived snapshot gives initial and final counts; worker log is empty.")


def tracked_case(row, control=False):
    grade, timing, counters = ((row.get(key) or {}) for key in ("grade", "timing", "counters"))
    status = "MEMORY_CAP" if timing.get("watchdog") == "memory" else row["status"]
    if grade:
        status = "READ" if grade["correct"] >= 1007 else "REPLAY_BELOW_1668_READ_THRESHOLD"
    return dict(status=status, known_letters=960, letters_correct=grade.get("correct"),
                hidden_correct=grade.get("hidden_correct"),
                ciphertext_equivalent=grade.get("ciphertext_equivalent"),
                messages_replayed=grade.get("messages", 9 if status == "REPLAY" else None),
                root_open=counters.get("root_open"), leaf_open=counters.get("leaf_open"),
                peak_rss_bytes=timing.get("peak_rss_bytes"),
                cpu_seconds=timing.get("cpu_seconds"), seconds=timing.get("awake_seconds"),
                witness_seconds=row.get("witness_seconds"),
                c1_rule=(row.get("c1") or {}).get("rule"),
                silent=(True if status in {"C1_ABSTAIN", "PREFIX_EXHAUSTED"} else
                        False if status == "C1_PICK" else None) if control else None,
                prefix_models=counters.get("prefix_models"), prefix_models_unit="canonical classes",
                unreadable_prefix_models=counters.get("unreadable_prefix_models"))


def main():
    pilot = read(OUT / "STAGE2.json")
    compare(pilot)
    pilot_row = tracked_case(pilot)
    if not pilot["gate_pass"]:
        checkpoint("STAGE3", status="SKIPPED_PILOT_GATE", plant_budget_s=2400, shuffle_budget_s=1800)
        checkpoint("STAGE4", status="SKIPPED_PILOT_GATE", planned_budget_s=1800)
    elif not (OUT / "STAGE3.json").exists():
        checkpoint("STAGE3", status="DONE", plant=pin(OUT / "STAGE3_PLANT.json"),
                   shuffle=pin(OUT / "STAGE3_SHUFFLE.json"))
    cases = {tag: tracked_case(read(OUT / (stage + ".json")) or {"status": "SKIPPED_PILOT_GATE"},
                               tag.endswith("-shuffle"))
             for tag, stage in STAGES.items()}
    old = read(ARCHIVE / "TRACKED_ROW.json")
    old_controls = {FISH: old["cases"][FISH]["prefix_models"],
                    "fi1-960-shuffle": old["cases"]["fi1-960-shuffle"]["prefix_models"]}
    checkpoint("TRACKED_ROW", step=1675, date="2026-11-23", version="L1249", cards=37,
               readers=old["readers"], total_letters=1027, letters_supplied=960, eye_runs=0,
               solver="Frozen 1665 stock root split with canonical prefix classes and lazy legal move replay",
               status="PREFIXCLASS37-PILOT-" + pilot_row["status"], owner_gate_credit=0,
               equivalence_required=True, minimum_correct=1007, qualified=False,
               pilot_gate_pass=pilot["gate_pass"], pilot_awake_budget_s=2400,
               plant_and_shuffle_awake_budget_s=1800, fresh_plant_awake_budget_s=2400,
               all_four_plants_required=False, sealed_panel_plants_scheduled=0, sealed_panel_reads=0,
               sealed_panel_shuffles_scheduled=0, sealed_panel_shuffles_silent=0,
               extension=dict(status="SKIPPED", cases=None, reads=None, silent=None),
               pilot=pilot_row, cases=cases, historical_1668_shuffles_raw_keys=old_controls,
               next=NEXT)

    # The ignored work tree contains only files owned by this step.
    files = [path for path in sorted(WORK.rglob("*")) if path.is_file() and path.name != ".gitignore"]
    items = list(map(pin, files))
    total = sum(row["bytes"] for row in items)
    assert total < 1 << 30, "Remove bulk scratch before finalizing the retention receipt"
    checkpoint("RETENTION", status="RETAINED", bytes=total, files=items,
               reason="Pinned inputs, timer, search snapshots and any witnesses reproduce the exact comparison.",
               reproduce=[
                   "export PYTHONDONTWRITEBYTECODE=1",
                   "mkdir -p generated/prefixclass37_1675/{tmp,inputs,solver} results/prefixclass37_1675_20261123",
                   "python -B -c 'import json; from pathlib import Path; from datetime import datetime, timezone; from time import clock_gettime, CLOCK_UPTIME_RAW; Path(\"results/prefixclass37_1675_20261123/START.json\").write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), awake_clock=clock_gettime(CLOCK_UPTIME_RAW), limit_seconds=14400, workers=1)))'",
                   "python -B scripts/pc1675_profile.py",
                   "python -B scripts/pc1675_checks.py",
                   "python -B scripts/pc1675_run.py freeze",
                   "python -B scripts/pc1675_run.py pilot-en-960",
                   "python -B scripts/pc1675_close.py"],
               replay_environment="Preserve the existing run directories before reproducing in a separate checkout. "
               "Use zsh, Python 3.12 and the pinned CaDiCaL and Mac timer, with lane 1 at the same sibling path.")


if __name__ == "__main__":
    main()
