"""Single-child stages for the frozen 33-card W4 practice run."""

import csv
import sys

from fm1577_common import ROOT, awake, read, write
from kp1592_arms import grade, physical
from lr1600_pins import BUDGET, CLOSEOUT, OUT, WORK, checkpoint, path_of, pin, setup, start, watchdog
from lr1600_worker import COLUMNS

WORKER = ROOT / "scripts/lr1600_worker.py"
REFUTED = {"UNSAT", "UNSAT_ROOT"}
UNSOUND = {"SAT", "SOUNDNESS_ALARM"}


def run(tag, packet, cap, deadline, key=None, csv_path=None, grade_key=None):
    path = path_of(packet)
    pin(path, packet)
    key_path = path_of(key) if key else None
    if key_path:
        pin(key_path, key)
    output = WORK / "runs" / f"{tag}.json"
    args = [WORKER, path, key_path or "-", output, csv_path or "-", "{start}", "{cap}"]
    timing = watchdog.run_child(args, output, cap, deadline)
    raw = read(output) if output.exists() else {}
    stats = raw.get("stats")
    if csv_path and csv_path.exists() and stats:
        with csv_path.open(newline="") as stream:
            samples = list(csv.DictReader(stream))
        if not samples or samples[-1]["sample"] != "terminal":
            with csv_path.open("a", newline="") as stream:
                csv.DictWriter(stream, fieldnames=COLUMNS).writerow(
                    dict(stats, sample="last_snapshot_before_reap"))
    receipt = dict(timing, input=packet, assumption_key=key, stats=stats,
                   counters_are_lower_bounds=bool(stats and timing.get("watchdog")),
                   replay=raw.get("replay"), diagnostic=raw.get("diagnostic"))
    for field in ("build_seconds", "load_rss_bytes", "family_counts", "topology", "assumptions"):
        if field in raw:
            receipt[field] = raw[field]
    if timing["status"] == "ERROR" and output.with_suffix(".log").exists():
        receipt["error_log"] = output.with_suffix(".log").read_text()[-4000:]
    if raw.get("certificate"):
        cert = raw["certificate"]
        cert_path = OUT / f"CERT_{tag}.json"
        write(cert_path, cert)
        receipt["certificate"] = pin(cert_path)
        if grade_key:
            expected = path_of(grade_key)
            pin(expected, grade_key)
            planted = read(expected)
            try:
                physical(read(path), planted)
                comparison = grade(read(path), planted, cert)
                comparison.update(key_exact=all(cert[k] == planted[k] for k in ("q", "T")),
                                  changed_move_entries=sum(
                                      a != b for row_a, row_b in zip(planted["T"], cert["T"], strict=True)
                                      for a, b in zip(row_a, row_b, strict=True)),
                                  ciphertext_equivalent=True)
                receipt["comparison"] = comparison
            except (AssertionError, KeyError, TypeError, ValueError) as error:
                receipt.update(status="SOUNDNESS_ALARM", diagnostic=repr(error))
    write(OUT / f"RUN_{tag}.json", receipt)
    print(tag, receipt["status"], receipt.get("elapsed_awake_seconds"), flush=True)
    return receipt


def sanity():
    deadline = min(awake()+1800, start()+BUDGET-CLOSEOUT)
    checkpoint("STAGE1_START", status="RUNNING", deadline_awake=deadline)
    pins = read(OUT / "STAGE0.json")
    case = pins["en33"]
    pilot = run("29_EN", pins["en29"], 600, deadline)
    keyed = run("33_EN_keyed", case["plant"], 600, deadline, key=case["key"])
    shuffle = run("33_EN_sanity_shuffle", case["shuffle"], 600, deadline)
    statuses = [row["status"] for row in (pilot, keyed, shuffle)]
    if shuffle["status"] in UNSOUND or "SOUNDNESS_ALARM" in statuses:
        verdict = "LONG33-UNSOUND"
    elif pilot["status"] == keyed["status"] == "SAT" and shuffle["status"] in REFUTED | {"TIME_CAP"}:
        verdict = "PASS"
    else:
        verdict = "STAGE1-BLOCKED"
    checkpoint("STAGE1", status=verdict, sanity_statuses=statuses,
               route_pilot_count=pilot.get("initial_cnf"),
               route_33_count=keyed.get("initial_cnf"))


def long_run():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert (OUT / "PLAN.md").is_file()
    pins = read(OUT / "STAGE0.json")
    case = pins["en33"]
    deadline = start() + BUDGET - CLOSEOUT
    cap = min(9000, deadline-awake()-1)
    assert cap > 0
    checkpoint("STAGE2_START", status="RUNNING", requested_cap_seconds=9000,
               available_cap_seconds=cap, deadline_awake=deadline)
    main = run("33_EN_long", case["plant"], cap, deadline,
               csv_path=OUT / "STATS_33_EN.csv", grade_key=case["key"])
    verdict = "LONG33-CAPS"
    follow = {}
    if main["status"] == "SOUNDNESS_ALARM":
        verdict = "LONG33-UNSOUND"
    elif main["status"] == "SAT":
        verdict = "LONG33-READS"
        shuffle = run("33_EN_long_shuffle", case["shuffle"], 1800, deadline)
        follow["EN_shuffle"] = shuffle["status"]
        if shuffle["status"] in UNSOUND:
            verdict = "LONG33-UNSOUND"
        elif pins["fi33"] and awake() < deadline-1:
            fi = pins["fi33"]
            finnish = run("33_FI", fi["plant"], deadline-awake()-1, deadline,
                          csv_path=OUT / "STATS_33_FI.csv", grade_key=fi["key"])
            follow["FI"] = finnish["status"]
            if finnish["status"] == "SOUNDNESS_ALARM":
                verdict = "LONG33-UNSOUND"
        else:
            follow["FI"] = "TIME_BLOCK" if pins["fi33"] else "MISSING_PINNED_INPUT"
    elif main["status"] not in {"TIME_CAP", "MEMORY_CAP"}:
        verdict = "STAGE2-BLOCKED"
    checkpoint("STAGE2", status=verdict, main_status=main["status"], followups=follow)


if __name__ == "__main__":
    setup()
    {"sanity": sanity, "long": long_run}[sys.argv[1]]()
