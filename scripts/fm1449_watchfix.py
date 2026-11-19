"""Recover final native logs from a macOS process-exit sampling race.

The watchdog still kills any live child lacking an RSS reading. A successful
native exit with complete and consistent final output can be reconciled from
the archived child receipt. The original launch and reap records stay intact.
"""
import argparse

from fm1449_run import WORK, checkpoint, need, output, watch
from lb1394_common import GIB, load, pin
import fm1449_trial as trial


def lines(path):
    if not path.exists():
        return 0
    with path.open("rb") as stream:
        count = 0
        for row in stream:
            need(row.endswith(b"\n"), f"Truncated native stream: {path}")
            count += 1
        return count


def reconcile(tag, call, raw):
    _, argv, cap = call
    if raw.get("returncode") == 0 and not raw.get("watchdog"):
        return raw
    need(raw.get("returncode") == 0 and raw.get("watchdog") == "live RSS unavailable",
         f"Solver failed or was stopped: {tag}: {raw}")
    native = load(output(tag))
    observation = load(output(tag, ".observation.json"))
    launch = WORK/"runs"/f"{tag}.launch.json"
    launch_record = load(launch)
    packet_cap = float(argv[1].read_text().split(maxsplit=4)[3])
    need(launch_record["argv"] == list(map(str, argv)) and launch_record["cap"] == cap,
         f"Different command at the archived launch: {tag}")
    need(native["status"] in ("CAPPED", "ALL", "UNSAT", "BEAM_EXHAUSTED") and
         native["elapsed_seconds"] <= raw["seconds"] <= cap and
         (native["status"] != "CAPPED" or native["elapsed_seconds"] >= packet_cap),
         f"Native output did not finish its scheduled run: {tag}")
    need(max(native["peak_rss_bytes"], raw["sampled_peak_rss"]) < 4*GIB,
         f"RSS exceeded the frozen ceiling: {tag}")
    records = {suffix: pin(output(tag, suffix)) for suffix in
               ("", ".observation.json", ".expansions.jsonl", ".texts.jsonl")
               if output(tag, suffix).is_file()}
    need(len(records) == 4 and observation["expanded"] == native["expanded"] and
         lines(output(tag, ".expansions.jsonl")) == native["branch_nodes"] and
         lines(output(tag, ".certificates.jsonl")) == native["distinct_texts"],
         f"Native completion streams disagree: {tag}")
    for suffix in (".certificates.jsonl", ".fm.json", ".fm.tsv"):
        if output(tag, suffix).is_file():
            records[suffix] = pin(output(tag, suffix))
    disposition = dict(raw, watchdog=None)
    checkpoint(f"EXIT_RACE_{tag}", disposition="successful native exit raced RSS sampling",
               original=pin(WORK/"runs"/f"{tag}.child.json"), launch=pin(launch),
               artifacts=records, reconciled=disposition, status=native["status"])
    return disposition


def supervise(calls, *, reuse):
    if reuse:
        receipts = {tag: load(WORK/"runs"/f"{tag}.child.json") for tag, _, _ in calls}
    else:
        receipts = watch.children(calls)
    return {call[0]: reconcile(call[0], call, receipts[call[0]]) for call in calls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("validation", "bite"))
    args = parser.parse_args()
    watch.setup()
    trial.children = lambda calls: supervise(calls, reuse=args.stage == "validation")
    getattr(trial, args.stage)()


if __name__ == "__main__":
    main()
