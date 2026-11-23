"""Summarize the sealed pilot decision and retain the practice evidence."""

from shutil import copyfile

from ft1578_runtime import ROOT, pin, read, verify, write
from hr1677_common import ARCHIVE, LANE1, OUT, PILOT, WORK, checkpoint
from hr1677_run import grade_replay

NEXT = "Test exact propagation of row 4’s swap partners from repeated supplied reads in the planted English cube."


def history():
    archive_1674 = LANE1 / "results/suffixnogood37_1674_20261123"
    prior = {"1668": (ARCHIVE, "STAGE1_DECISIONS.json", "1668-pilot.snapshot.json"),
             "1674": (archive_1674, "STAGE2B_DECISIONS.json", "1674-pilot-latest.snapshot.json")}
    comparison = {}
    for key, (directory, receipt, filename) in prior.items():
        unit = read(directory / receipt)["decisions"][PILOT]
        local = WORK / "solver" / filename
        if not local.exists():
            copyfile(LANE1 / unit["search_seal"]["path"], local)
        sealed = verify(unit["search_seal"], local)
        snapshot = read(local)
        assert unit["packet"]["sha256"] == read(OUT / "RULE.json")["input_960"]["sha256"]
        comparison[key] = dict(status=unit["status"], timing=unit["timing"], snapshot=sealed,
                               root_closed=snapshot["root_closed"], initial_root_closed=snapshot.get("initial_root_closed"),
                               root_open=snapshot["root_open"], sat=snapshot["sat"], prefix_models=snapshot["prefix_models"],
                               open_paths=[piece["path"] for piece in snapshot["open_frontier"]])
    sample = WORK / "solver/1674-pilot.snapshot.json"
    verify(read(OUT / "STAGE0_PINS.json")["historical_1674"], sample)
    early = read(sample)
    comparison["1674"]["earlier_sample"] = dict(elapsed=early["elapsed"], root_closed=early["root_closed"],
                                               sat=early["sat"], snapshot=pin(sample))
    return comparison


def seal_summary():
    sealed = OUT / "STAGE3_DECISION.json"
    row = read(sealed)["decision"]
    snapshot = read(ROOT / verify(row["snapshot"])["path"])
    assert snapshot["formula_sha256"] == read(OUT / "RULE.json")["pilot_formula_sha256"]
    probes = [p for p in read(OUT / "STAGE2_ACTIVITY.json")["probes"].values()]
    probe_times = [p["timing"] for p in probes]
    timing = row["timing"]
    charged = dict(awake_seconds=timing["awake_seconds"]+sum(x["awake_seconds"] for x in probe_times),
                   cpu_seconds=timing["cpu_seconds"]+sum(x["cpu_seconds"] for x in probe_times),
                   probe_awake_seconds=sum(x["awake_seconds"] for x in probe_times),
                   probe_cpu_seconds=sum(x["cpu_seconds"] for x in probe_times),
                   probe_conflicts=sum(p["sat"]["conflicts"] for p in probes))
    oracle = read(OUT / "STAGE1.json")["oracle_minima"]
    overlap = {}
    for split in row["ranked_splits"]:
        letter = split["row"]
        overlap[":".join(map(str, split["path"]))] = {
            order: {kind: [letter] if letter in result[kind]["rows"] else []
                    for kind in ("used", "raw")}
            for order, result in oracle.items()
        }
    timeline = []
    for t in row["history"]:
        counts = [(part["path"], part["open"], part["solved"]) for part in t["target_subtrees"]]
        if not timeline or counts != timeline[-1]["targets"]:
            timeline.append(dict(solve_seconds=t["elapsed"], charged_seconds=t["elapsed"]+charged["probe_awake_seconds"],
                                 targets=counts, root_closed=t["root_closed"], conflicts=t["sat"]["conflicts"]))
    grader = grade_replay(row)
    checkpoint("STAGE3", status="PASS" if grader else row["status"], decision=pin(sealed), grade=grader,
               historical=history(), charged_pilot=charged, overlap=overlap, closure_timeline=timeline,
               root_closed=row["root_closed"], prefix_models=row["prefix_models"], target_subtrees=row["target_subtrees"],
               reporting_correction="Read the sealed result after the runner's comparison assumed a field absent in 1674.")
    if grader is None:
        checkpoint("STAGE4", status="SKIPPED_PILOT_GATE")


def case(decision=None, grade=None, charged=None, skipped="SKIPPED_PILOT_GATE", shuffle=False):
    d = decision or {}
    g = grade or {}
    t, charged = d.get("timing", {}), charged or {}
    state = d.get("status", skipped)
    if shuffle and state == "REPLAY":
        state = "KEY_FOUND"
    return dict(status="READ" if grade else state, seconds=charged.get("awake_seconds", t.get("awake_seconds")),
                cpu_seconds=charged.get("cpu_seconds", t.get("cpu_seconds")), peak_rss_bytes=t.get("peak_rss_bytes"),
                letters_correct=g.get("correct"), hidden_correct=g.get("hidden_correct"),
                messages_replayed=g.get("messages"), known_letters=960, ciphertext_equivalent=g.get("ciphertext_equivalent"),
                root_open=d.get("root_open"), leaf_open=d.get("leaf_open"), prefix_models=d.get("prefix_models"),
                unreadable_prefix_models=d.get("unreadable_prefix_models"), c1_rule=None,
                silent=(state == "PREFIX_EXHAUSTED") if shuffle and state in {"PREFIX_EXHAUSTED", "KEY_FOUND"} else None,
                witness_seconds=g.get("witness_seconds"))


def finish():
    if not (OUT / "STAGE3.json").exists():
        seal_summary()
    pilot, fresh = (read(OUT / f"STAGE{i}.json") for i in (3, 4))
    final = read(OUT / "STAGE3_DECISION.json")["decision"]
    tracked = checkpoint("TRACKED_ROW", status=f"HARDROWS37-PILOT-{pilot['status']}", step=1677,
                         date="2026-11-23", version="L1249", cards=37, readers="floor(37*x/27) for x=0..26",
                         solver="Frozen 1665 stock formula and first-touched partitions ranked by native learned literals",
                         letters_supplied=960, total_letters=1027, minimum_correct=None, equivalence_required=True,
                         python_tiny_exactness=read(OUT / "STAGE2.json")["soundness"]["totals"],
                         pilot_awake_budget_s=2400, plant_and_shuffle_awake_budget_s=1800,
                         fresh_plant_awake_budget_s=2400, all_four_plants_required=False,
                         pilot_gate_pass=pilot["status"] == "PASS", qualified=fresh["status"] == "PASS",
                         pilot=case(final, pilot["grade"], pilot["charged_pilot"]),
                         cases={"fresh-en-960": case(fresh.get("decision"), fresh.get("grade"), skipped=fresh["status"]),
                                "fresh-en-960-shuffle": case(fresh.get("shuffle"), skipped=fresh["status"], shuffle=True)},
                         extension=dict(status="SKIPPED", cases=None, reads=None, silent=None),
                         sealed_panel_plants_scheduled=0, sealed_panel_reads=0, sealed_panel_shuffles_scheduled=0,
                         sealed_panel_shuffles_silent=0, eye_runs=0, owner_gate_credit=0, next=NEXT)
    assert tracked["remaining_awake_seconds"] > 0
    removed, retained = [], []
    for path in sorted(WORK.rglob("*")):
        if not path.is_file():
            continue
        spec = pin(path)
        if path.stat().st_size > 2**30 and path.is_relative_to(WORK / "tmp"):
            removed.append(spec)
            path.unlink()
        else:
            retained.append(spec)
    assert not any(item["bytes"] > 2**30 and "/tmp/" in item["path"] for item in retained)
    checkpoint("RETENTION", status="COMPLETE", retained=retained, removed=removed,
               retained_bytes=sum(x["bytes"] for x in retained),
               purpose="Verify and replay the pinned formula, oracle witnesses and unresolved answer-free frontier.")


if __name__ == "__main__":
    finish()
