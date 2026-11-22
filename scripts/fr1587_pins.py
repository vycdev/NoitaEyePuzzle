"""Rebuild and replay the three requested step 1585 pins."""
import argparse

from fm1577_common import awake, read, replay, utc, write
from fr1587_runtime import (INPUT, OUT, PRIOR, REFUTER, WORK, Job, checkpoint, disk, elapsed,
                            initialize, pin, run_jobs, setup)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-utc", help="UTC timestamp from the initial resource snapshot")
    parser.add_argument("--free-kib", type=int, help="Free KiB from the same snapshot")
    args = parser.parse_args()
    setup()
    initialize(args.start_utc or utc(), args.free_kib or disk()//1024)
    checkpoint("STAGE0_START", status="RUNNING")
    disk()
    layouts = {row["id"]: row["readers"] for row in read(REFUTER / "LAYOUTS.json")}
    jobs = []
    for plant, arm, cap in (("en0", "R1-COUNT", 180), ("en1", "R1", 600)):
        packet = WORK / "packets" / f"pin-{plant}.json"
        write(packet, read(INPUT / f"{plant}.json") | {"sites": layouts["stride-01"]})
        jobs.append(Job(f"pin-{plant}", arm, cap, packet))
    certificate = PRIOR / "CERT_panel-fi0.json"
    cert = read(certificate)
    fi0 = read(INPUT / "fi0.json") | {"sites": cert["readers"]}
    count = replay(fi0, cert, "W4")
    assert count == 9
    prior_refutation = PRIOR / "WRONG_LAYOUTS.json"
    baseline = read(prior_refutation)["runs"]["wrong-en1-stride-01"]
    assert baseline["timing"]["status"] == "UNSAT"
    prior_count = PRIOR / "STAGE2.json"
    en0, en1 = run_jobs(jobs, awake()+900-elapsed())
    actual = en0["solver"].get("initial_cnf", {})
    expected = 7_981_906
    ok = (en0["status"] == "PASS" and actual.get("clauses") == expected
          and en1["status"] == "UNSAT"
          and en1["solver"]["initial_cnf"] == baseline["solver"]["initial_cnf"]
          and elapsed() <= 900)
    checkpoint("STAGE0", status="PASS" if ok else "STAGE0-FAIL", en0=en0, en1=en1,
               fi0=dict(source=pin(certificate), replayed_messages=count),
               expected_en0_clauses=expected, archived_r1=pin(prior_count),
               archived_en1=pin(prior_refutation))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
