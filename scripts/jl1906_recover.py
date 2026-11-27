"""Preserve the original cap and resume with a tested kernel CPU guard."""

import signal
import sys
from time import sleep

from ft1578_runtime import Child, ROOT, awake, pin, read
from jl1906_intake import OUT, WORK, answers, begin, checkpoint, cpu, deadline, setup
import jl1906_run as run
from se1731_panel import checked, confirm_pushed

PARTIAL_CPU_CHARGE = 1300


def guarded(entry, packet, menu, label, allowance):
    output = WORK / "solve" / f"{label}.json"
    log = WORK / "logs" / f"{label}.log"
    child = Child("jl1906_guard.py", (ROOT / "scripts" / entry, packet, menu, output, deadline(), allowance),
                  log, deadline() - awake())
    try:
        while child.poll() is None:
            sleep(.15)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result
    assert timing["cpu_seconds"] <= allowance and timing["peak_sampled_threads"] <= 1, timing
    if timing["returncode"] == -signal.SIGPROF or timing["watchdog"]:
        reason = "cpu watchdog" if timing["returncode"] == -signal.SIGPROF else timing["watchdog"] + " watchdog"
        raw = read(output.with_suffix(".progress.json")) or {}
        return raw | {"status": "CAPPED", "reason": reason}, timing, output
    assert timing["returncode"] == 0, timing
    raw = read(output)
    assert raw["status"] in {"PROVED_KEYLESS", "CAPPED", "LEGAL_KEY"}
    return raw, timing, output


def prepare():
    begin("cap_correction")
    child = Child("jl1906_guard.py", ("probe", 2), WORK / "logs" / "cpu-guard-probe.log", 8)
    probe = child.wait()
    assert probe["returncode"] == -signal.SIGPROF and 1.9 <= probe["cpu_seconds"] <= 2.15, probe
    checkpoint(
        "cap_correction", status="WATCHDOG_CORRECTED", probe=probe,
        frozen=pin(OUT / "freeze.json"),
        code=[pin(ROOT / "scripts" / name) for name in ("jl1906_guard.py", "jl1906_recover.py")],
        interrupted_panel_cpu_charge=PARTIAL_CPU_CHARGE,
        original_timing=dict(returncode=0, watchdog=None, reaped=True, pid=41185, peak_sampled_threads=1,
                             launched_utc="2026-11-27T08:06:37.450+00:00",
                             finished_utc="2026-11-27T08:27:41.548+00:00", awake_seconds=1264.09314,
                             cpu_seconds=1253.607106, peak_rss_bytes=2334654464),
        explanation="The parent CPU sampler did not stop S3 B. A native SAT batch returned late. "
                    "Preserve the run as capped, with no candidate, and charge all measured CPU. "
                    "Add a kernel profiling timer with two CPU seconds of delivery margin for "
                    "subsequent arms. Keep the solver, ranks, menus, order and nominal ceiling.",
    )


def recovered_cap(protocol, timing):
    loc = OUT / "decision-600-S3-B.json"
    if not loc.exists():
        out = WORK / "solve" / "600-S3-B.json"
        raw = read(out)
        assert raw["status"] == "CAPPED" and raw.get("candidates") == 0 and "key" not in raw
        spec = protocol["decks"]["S3"]["arms"]["B"]
        checkpoint("decision-600-S3-B", status="CAPPED", case="S3", arm="B", supply=600,
                   domain_product=spec["product"], solver_cpu_seconds=timing["cpu_seconds"],
                   timing=timing, search=raw, output=pin(out),
                   cap_overrun_cpu_seconds=timing["cpu_seconds"] - run.ARM_CPU)
    source = read(loc)
    entry = protocol["decks"]["S3"]
    arm = entry["arms"]["B"]
    oracle = run.membership(read(checked(entry["packet"])), answers()["S3"]["answer"],
                            read(checked(arm["menu"])), arm["flags"])
    return checkpoint("grade-600-S3-B", status="CAPPED", decision=pin(loc),
                      reads=False, grade=None, witness=oracle,
                      solver_cpu_seconds=source["solver_cpu_seconds"], domain_product=arm["product"])


def resume():
    begin("stage3_resume")
    started, before = cpu(), run.previous_cpu() + PARTIAL_CPU_CHARGE
    protocol = run.verified_freeze()
    amendment = OUT / "cap_correction.json"
    confirm_pushed(amendment)
    correction = read(amendment)
    for spec in correction["code"]:
        checked(spec)
    prior = read(OUT / "stage2.json")
    outcomes = prior["outcomes"].copy()
    s3_a = read(OUT / "grade-600-S3-A.json")
    assert s3_a["status"] == "PROVED_KEYLESS"
    outcomes["S3"] = {"A": s3_a, "B": recovered_cap(protocol, correction["original_timing"])}
    run.invoke = guarded
    for tag in ("S1", "S4", "shuffle"):
        outcomes[tag] = run.run_case(tag, 600, protocol["decks"][tag], started, before)
    run.summary("stage3", outcomes, started, baseline=2,
                interrupted_cpu_charge=PARTIAL_CPU_CHARGE, correction=pin(amendment),
                lower_ladder_closed_by_pilot=prior["lower_ladder_closed_by_pilot"])


if __name__ == "__main__":
    setup()
    {"prepare": prepare, "resume": resume}[sys.argv[1]]()
