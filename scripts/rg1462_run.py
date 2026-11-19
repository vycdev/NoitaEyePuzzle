"""Bounded stage controller and compact research checkpoints."""
import sys

from er1459_inputs import DEVELOPMENT, OPENED
from er1459_panel import CONTROLS, LABELS
from rg1462_common import OUT, check_time, checkpoint, child, output, setup, watchdog
from sc1409_replay_io import pin, read


def batch(jobs):
    def lane(queue):
        receipts = {}
        for item in queue:
            receipts[item.name] = yield item
            print(item.name, receipts[item.name]["watchdog"],
                  round(receipts[item.name]["awake_seconds"], 1), flush=True)
        return receipts

    if not jobs:
        return {}
    return {key: value for group in watchdog.supervise(
        **{str(i): lane(jobs[i::2]) for i in range(min(2, len(jobs)))}
    ).values() for key, value in group.items()}


def stage0():
    check_time("0")
    checkpoint("STAGE0_START", status="VERIFYING")
    jobs = [child("pins", 120, "pins"), child("opened_archive", 300, "opened"),
            child("dev_archive", 180, "dev")]
    jobs += [child(f"replay_{label}", 240, "replay", label) for label in LABELS]
    timings = batch(jobs)
    assert all(x["returncode"] == 0 and x["watchdog"] is None for x in timings.values())
    rows = {label: read(output(f"replay_{label}")) for label in LABELS}
    assert sum(rows[label]["pass_98"] for label in OPENED) == 2
    assert all(rows[label]["pass_98"] for label in DEVELOPMENT)
    assert all(rows[label]["c1"] is None for label in CONTROLS)
    checkpoint("STAGE0", status="PASS", opened=2, dev=4, controls_clean=4,
               round_trip=rows["dev_EN_a"]["known_key_round_trip"],
               cases={label: {key: row[key] for key in ("c1", "pass_98", "message_checks")}
                      for label, row in rows.items()},
               dependencies=read(output("dependencies")), sources={
                   "opened_lane3": read(output("opened_archive")), "development_lane1": read(output("dev_archive")),
               }, timings=timings)


def arm_jobs(arm, mode, tags):
    from rg1462_bench import spec_path

    return [child(f"{arm}_{tag}", 600, "solve", f"{arm}_{tag}", mode, spec_path(tag)) for tag in tags]


def diagnostic_baseline():
    from rg1462_bench import BENCHMARK, name_for

    check_time("1 baseline")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="BENCHMARK_BASELINE")
    jobs = [child("prepare_benchmark", 120, "prepare")]
    prepare = batch(jobs)
    assert prepare["prepare_benchmark"]["returncode"] == 0
    tags = [name_for(*row) for row in BENCHMARK]
    # Reserve the fixed pilot, fi1 record and closeout even if every arm caps.
    if check_time("1 after prepare") < 8 * 600 + 1200 + 600:
        tags = tags[:6]
    runs = batch(arm_jobs("baseline", "baseline", tags))
    outputs = {tag: pin(output(f"baseline_{tag}")) for tag in tags}
    checkpoint("BASELINE_SEAL", status="SEALED_BEFORE_COMPARISON", tags=tags,
               inputs=read(output("bench_prepare")), outputs=outputs, timings=runs,
               prepare=prepare["prepare_benchmark"])


if __name__ == "__main__":
    setup()
    {"stage0": stage0, "baseline": diagnostic_baseline}[sys.argv[1]]()
