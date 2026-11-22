"""Verify the frozen C1 files and replay one archived practice certificate."""
import sys
from importlib.metadata import version

from cf1583_worker import prefix_packet
from fg1605_runtime import CUTS, OUT, ROOT, begin, checkpoint, pin, setup, timed
from fm1577_common import read, replay, write
from lg1603_runtime import assert_pin


def main():
    setup()
    begin("STAGE0")
    development = ROOT / "results/legalfirst29_1603_20261122"
    baseline = read(development / "STAGE2.json")
    versions = baseline["versions"]
    assert (version("numpy"), version("python-sat"), sys.version) == (
        versions["numpy"], versions["sat"], versions["python"])
    comparison = ROOT / "results/steerfour29_1593_20261122"
    frozen_sources = read(comparison / "STAGE1.json")["source"]
    specs = [*baseline["tables"], *baseline["c1"], baseline["plan"],
             *frozen_sources, versions["native"]]
    for spec in specs:
        assert_pin(ROOT / spec["path"], spec)
    required = sorted((ROOT / "scripts").glob("lg1603_*")) + [ROOT / name for name in (
        "scripts/gp1581_pack.py", "scripts/gp1581_sources.py", "scripts/gp1581_grade.py",
        "scripts/sg1601_crib_export.py", "scripts/sg1601_grade.py", "scripts/tk1310_detect.cpp",
        "scripts/fg1605_runtime.py", "scripts/fg1605_preflight.py",
        "results/w4gatepack_1581_20261122/PLAN.md", "results/w4gate960b_1601_20261122/PLAN.md",
        "results/steerfour29_1593_20261122/PLAN.md")]
    files = {spec["path"]: spec for spec in (*specs, *map(pin, required))}
    write(OUT / "PINS.json", dict(files=[files[name] for name in sorted(files)], versions=versions))
    history = read(development / "STAGE0.json")["cases"]["W4-29-FI0-floor"]
    selected = read(development / "SEAL_960-FI0.json")["selection"]
    for spec in (history["input"], history["prefix"], selected):
        assert_pin(ROOT / spec["path"], spec)
    packet = read(ROOT / history["input"]["path"])
    prefix_key = read(ROOT / history["prefix"]["path"])["certificate"]
    certificate = read(ROOT / selected["path"])["certificate"]
    assert replay(prefix_packet(packet), prefix_key, "W4") == replay(packet, certificate, "W4") == 9
    assert {k: certificate[k] for k in ("q", "T")} == {k: prefix_key[k] for k in ("q", "T")}
    assert tuple(map(len, prefix_packet(packet)["crib"])) == CUTS[960]
    assert tuple(read(ROOT / "results/freemove29_1577_20261122/STAGE0.json")["crib_limits"]) == CUTS[899]
    run, toys = timed("remedy-toys", 600, "lg1603_toys.py")
    assert (run["status"], toys["cases"], toys["impossible"]) == ("PASS", 84, 34)
    grader_run, grader = timed("grader-toy", 120, "lg1603_preflight.py", "toy")
    assert grader_run["status"] == "PASS" and grader["text_queries"] == 64
    checkpoint("STAGE0", status="PASS", pinned_files=len(files),
               certificate=selected, prefix=history["prefix"], messages_replayed=9,
               toys={field: toys[field] for field in ("cases", "impossible", "keys", "endings", "seeds")},
               grader_toys=grader["text_queries"])


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=str(error))
        raise
