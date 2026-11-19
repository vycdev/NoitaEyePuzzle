"""Publish the tie-order settings, exactness receipts, and required panel stop."""
from pathlib import Path

from tt1443_checks import BINARY
from tt1443_pins import BASE, FREEZE, OLD_COMMIT, status
from tt1443_runtime import OUT, checkpoint, git, load, pin, publish

SOURCES = tuple(Path("scripts") / name for name in (
    "tt1443_checks.py", "tt1443_closeout.py", "tt1443_freeze.py", "tt1443_gate.py",
    "tt1443_monitor.py", "tt1443_packets.py", "tt1443_pins.py", "tt1443_runtime.py",
    "tt1443_ties.patch"))
CHECKS = ("START", "STAGE0_START", "STAGE0", "STAGE1_START", "STAGE1", "STAGE2_START",
          "CHECK_OFF", "CHECK_TINY", "CHECK_WIDE", "STAGE2")


def freeze():
    historical = load(FREEZE)
    audit = load(OUT / "STAGE1.json")
    checks = load(OUT / "STAGE2.json")
    assert checks["status"] == "PASS"
    assert audit["skip_panel"] and audit["tied_choice_product"] > 10**6
    pin_path = OUT / "RUN_FREEZE.json"
    if not pin_path.is_file():
        checkpoint(
            "RUN_FREEZE", status="FROZEN", runner=status(), sources=[pin(path) for path in SOURCES],
            solver=pin(BINARY), base_commit=OLD_COMMIT, base_freeze=pin(FREEZE),
            historical_build_pins=pin(BASE / "CHECK_PINS_BUILD.json"),
            exactness=[pin(OUT / f"{name}.json") for name in CHECKS],
            tie_modes={
                "OFF": "Frozen priority, decoded count, deeper node, oldest serial.",
                "RR": "Only the maximum exact-priority group is eligible. Cycle over eligible "
                      "depth-6 ancestor serials in creation order, with the oldest enqueued node "
                      "first inside each ancestor. At depths below six, use the node's own serial. "
                      "Maintain an independent last-served ancestor per exact priority.",
                "RAND": "Uniform draw from the maximum exact-priority group using mt19937 seed 1443.",
            },
            invariant="The queue still evicts by the historical full comparator. Branching, "
                      "priority calculation, propagation, scoring, and certificates are unchanged.",
            beam_width=historical["beam_width"], beam_limit_bytes=historical["beam_limit_bytes"],
            disk_floor_bytes=historical["disk_floor_bytes"], rss_limit_bytes=historical["rss_limit_bytes"],
            selection=historical["selection"], success_rule=historical["success_rule"] +
            " RR must also reach deeper than RAND on the English plant.",
            panel=[dict(mode=mode, case=case, **historical["inputs"][case])
                   for mode, case in (("RR", "1315001_90"), ("RR", "1315004_90"),
                                      ("RR", "null_90"), ("RAND", "1315001_90"))],
            stage3_stop_rule="Stop if the product of one plus the other tied sibling count "
                             "on each path edge through the first informative depth exceeds 10^6.")
    existing = git("show", f"origin/main:{pin_path}", check=False)
    if existing.returncode:
        commit = publish("Freeze exact-priority puzzle tie modes and check controls",
                         [*SOURCES, *(OUT / f"{name}.json" for name in CHECKS), pin_path])
    else:
        assert existing.stdout == pin_path.read_text()
        commit = git("log", "-1", "--format=%H", "origin/main", "--", pin_path).stdout.strip()
    assert git("show", f"origin/main:{pin_path}").stdout == pin_path.read_text()
    checkpoint("PUBLICATION", status="PUSHED", commit=commit, freeze=pin(pin_path), runner=status())
    checkpoint("STAGE3", status="STOP_RULE", runner=status(),
               product=audit["tied_choice_product"], cap=10**6, panel_runs=0, null="not run",
               detail="The multiplicative tie estimate exceeds the frozen 12,715-node "
                      "1800-second throughput by orders of magnitude. This diagnostic "
                      "estimates coverage of the tied choices along the observed path.")


if __name__ == "__main__":
    freeze()
