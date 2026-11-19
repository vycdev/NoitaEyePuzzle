"""Audit the stopped synthetic TIEDCRIB panel and its retained inputs."""

from collections import Counter
import sys

from tc1481_packets import OLD, REPEAT, pilot_packets
from tc1481_run import OUT, WORK, pin, read, write
from tc1481_stages import ARMS, GROUPS, plan_panel, summarize


def audit():
    config = read(OUT/"PROTOCOL.json")
    pilot = read(OUT/"PILOT.json")
    stage0 = read(OUT/"STAGE0.json")
    contrast = read(OUT/"PREFIX_CONTRAST.json")
    assert stage0["toy_checks"] == 108 and not stage0["toy_mismatches"]
    assert len(stage0["full_size_cases"]) == 10 and len(stage0["full_checks"]) == 20
    assert all(row["verdict"] == "NOT REFUTED" for row in stage0["full_checks"].values())
    for stamp in config["scripts"] + config["predecessors"] + [config["inputs"], config["preflight"]]:
        assert pin(stamp["path"]) == stamp
    assert pilot["protocol"] == pin(OUT/"PROTOCOL.json")
    assert pilot["inputs"] == config["inputs"]
    cases = read(config["inputs"]["path"])
    planned, metadata = plan_panel(cases, ARMS, config, GROUPS, "pilot")
    rows = {r["label"]: r for r in pilot["rows"]}
    recomputed, _ = summarize(metadata, rows, ARMS)
    assert recomputed == pilot["totals"] and len(rows) == len(pilot["rows"])
    for label, payload in planned:
        if label not in rows:
            continue
        assert set(payload) == {"messages", "known", "n", "alphabet", "profile"}
        assert read(WORK/"jobs"/f"{label}.json") == payload
        assert sum(a is not None for line in payload["known"] for a in line) == 2*metadata[label]["length"]
        assert rows[label]["timing"]["reaped"]
        assert rows[label]["timing"]["peak_rss_bytes"] < config["watchdog_rss_bytes"] or (
            rows[label]["verdict"] == "TIMEOUT" and rows[label]["timing"]["watchdog"] == "memory")
    grouped = {(r["case"], r["group"], r["index"], r["arm"]): r for r in rows.values()}
    paired = Counter()
    for key, row in grouped.items():
        if row["arm"] == "T2" and (other := grouped.get((*key[:3], "T9"))):
            assert (row["verdict"], other["verdict"]) != ("REFUTED", "NOT REFUTED")
            paired[(row["group"], row["verdict"], other["verdict"])] += 1
    previous = read(f"{OLD}/PILOT.json")
    matched = {(r["case"], r["category"], r["sha256"]): r["verdict"]
               for r in previous["rows"] if r["arm"] == "L1249"}
    crossover = {arm: Counter() for arm in ARMS}
    for row in rows.values():
        old = matched[row["case"], row["group"], row["sha256"]]
        crossover[row["arm"]][(row["group"], old, row["verdict"])] += 1
    stage2 = read(OUT/"STAGE2.json")
    stage3 = read(OUT/"STAGE3.json")
    if not pilot["pass_gate"]:
        assert not stage2["ran"] and not stage3["ran"] and stage3["raw_eye_reads"] == 0
        assert not any((WORK/"jobs").glob("eye_*.json"))
    files = ["STAGE0.json", "PREFIX_CONTRAST.json", "PREFLIGHT.json", "PROTOCOL.json",
             "PILOT.json", "STAGE2.json", "STAGE3.json"]
    expanded = OUT/"PREFIX_OPENINGS.json"
    if expanded.is_file():
        files.append(expanded.name)
        assert read(expanded)["same_cases_and_candidates"] == pin(OUT/"PREFIX_CONTRAST.json")
    per_arm = {}
    for arm in ARMS:
        trials = [r for r in rows.values() if r["arm"] == arm]
        per_arm[arm] = dict(
            proofs=dict(Counter(r.get("proof") or "external watchdog" for r in trials
                                if r["verdict"] == "REFUTED")),
            timeouts_by_source=dict(Counter(r["timing"]["watchdog"] or r.get("proof", "unknown")
                                            for r in trials if r["verdict"] == "TIMEOUT")),
            cp_completed_with_branches=sum(r.get("branches", 0) > 0 for r in trials),
            peak_rss_bytes=max(r["timing"]["peak_rss_bytes"] for r in trials),
            max_reap_seconds=max(r["timing"]["awake_seconds"] for r in trials),
            charged_worker_seconds=round(sum(r["timing"]["awake_seconds"] for r in trials), 4),
        )
    write(OUT/"AUDIT.json", dict(
        pilot_payloads_verified=len(rows), stage0_toys_verified=stage0["toy_checks"],
        known_key_replay_characters=sum(r["key_replay_characters"] for r in stage0["full_size_cases"]),
        prefix_contrast=contrast["supplied_wrong"],
        matched_1479={a: {" | ".join(k): v for k, v in c.items()} for a, c in crossover.items()},
        paired_arms={" | ".join(k): v for k, v in paired.items()},
        per_arm=per_arm, eye_verdicts=stage3.get("verdicts", len(stage3.get("rows", []))),
    ))
    write(OUT/"MANIFEST.json", dict(
        receipts=[pin(OUT/name) for name in (*files, "AUDIT.json")],
        generated=[pin(WORK/name) for name in ("PILOT_INPUTS.json", "oracle.txt", "oracle",
                                              "prefix_progress.json") if (WORK/name).is_file()],
        regenerate={
            "pilot_inputs": "/Users/vycdev/eyeloop/venv/bin/python -B scripts/tc1481_audit.py inputs",
            "stage0_and_pilot": "/Users/vycdev/eyeloop/venv/bin/python -B scripts/tc1481_run.py run",
            "timed_run_setup": "In a fresh clone create the task generated/tmp folder and a first CLOCK.jsonl "
                               "row with current UTC, CLOCK_UPTIME_RAW in awake_clock, awake_seconds=0 and "
                               "current free_bytes. Use preserved frozen public source/cache files in the "
                               "1479 SOURCES and MANIFEST and the frozen protocol for the scores.",
            "expanded_prefix_contrast": "/Users/vycdev/eyeloop/venv/bin/python -B scripts/tc1481_prefix_openings.py",
            "audit": "/Users/vycdev/eyeloop/venv/bin/python -B scripts/tc1481_audit.py",
        },
        readonly_predecessors=[OLD, REPEAT],
        storage="Job files and rebuilt synthetic payloads remain in the task's ignored generated directory.",
    ))


if __name__ == "__main__":
    if sys.argv[1:] == ["inputs"]:
        output = WORK/"tmp"
        output.mkdir(parents=True, exist_ok=True)
        cases, recovery, receipt = pilot_packets()
        print(len(cases), recovery, receipt)
    else:
        audit()
