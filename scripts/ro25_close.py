"""Record the preflight stop and summarize this run's reaped child evidence."""
from collections import Counter
from importlib.metadata import version
from pathlib import Path
import sys

from ro25_checks import SEED_TOYS
from ro25_inputs import LENGTHS, MINIMUM, PREFIXES, UNION
from ro25_refute import MAX_SURVIVORS
from ro25_runtime import GIB, OUT, ROOT, WORK, checkpoint, pin, read, setup, write


def record_stop():
    toy = WORK / "toys/07/floor-01"
    diagnosis = WORK / "toy07-diagnosis"
    oracle = read(OUT / "CHECKS_DIAGNOSTIC_START.json")
    lazy = read(diagnosis / "lazy.json")
    eager = read(diagnosis / "eager-worker/child.json")
    assert oracle["expected_legal_keys"] == len(lazy["certificates"]) == 0
    assert lazy["status"] == "UNSAT" and eager["reaped"] and eager["returncode"] == 1
    log = diagnosis / "eager-worker/log"
    assert "IndexError: list index out of range" in log.read_text() and not (diagnosis / "eager.json").exists()
    # The check controller finished all evens, followed by odds 1, 3 and 5.
    complete = [0, 1, 2, 3, 4, 5, 6, 8, 10]
    exact = []
    for trial in complete:
        directory = WORK / "toys" / f"{trial:02d}"
        scan = read(directory / "refute/summary.json")
        pairs = {}
        for entry in directory.glob("*/keys.json"):
            counts = {arm: len(data["keys"]) for arm, data in read(entry).items()}
            assert counts["lazy"] == counts["eager"]
            pairs[entry.parent.name] = counts["lazy"]
        exact.append(dict(toy=trial, survivors=scan["survivors"], keys_per_layout=pairs))
    supplied = read(WORK / "supplied-fi0/check.json")
    assert all(row == dict(planted="SAT", wrong_legal_row="UNSAT", exact_messages=9)
               for row in supplied["arms"].values())
    checkpoint(
        "CHECKS", status="FAILED", toy_seed=SEED_TOYS, planned_toys=12, completed_toys=exact,
        completed_pairs=sum(sum(row["keys_per_layout"].values()) for row in exact), supplied_stride_15=supplied,
        failing_toy=dict(
            trial=7, layout="floor-01", expected_keys=0, refuter_retained=True,
            initial_check_error="The exhaustive lazy helper crashed when forced to expand beyond an impossible emission.",
            production_lazy="UNSAT", production_eager="IndexError during route construction",
            eager_certificates=0, packet=pin(toy / "packet.json"), root=pin(toy / "root.json"),
            initial_log=pin(toy / "enumerate/log"), lazy_output=pin(diagnosis / "lazy.json"),
            eager_log=pin(log), eager_timing=pin(diagnosis / "eager-worker/child.json"),
            lazy_timing=pin(diagnosis / "lazy-worker/child.json"),
        ),
        unrun_toys=[9, 11],
    )
    census = read(OUT / "CENSUS.json")
    assert census["status"] == "CHECKED" and census["plants_over_cap"] == 0
    historical = read(UNION)
    order = ("null_en0", "en0", "fi0", "en1", "fi1")
    checkpoint("FREEZE", status="CANCELLED_BY_PREFLIGHT", law="L1249", cards=29, alphabet=27,
               lengths=LENGTHS, prefixes=PREFIXES, known=410, total=1027, layouts="family F withheld",
               case_order=order, survivor_order={tag: census["cases"][tag]["survivors"] for tag in order},
               max_survivors=MAX_SURVIVORS, engine_seconds=1200, engine_text_cap=400, root_seconds=90,
               worker_limit=2, memory_watchdog_bytes=4*GIB, launch_disk_bytes=6*GIB,
               engines=historical["settings"], eligibility=historical["cutoff"], c1=historical["c1"],
               union="Refuter order by layout, lazy then E+P encounter order per layout, deduplicated by text. Apply C1 once across all survivors.",
               threshold=MINIMUM, safety_stop="Any pooled plant C1 pick from a wrong layout or below 1007.",
               checks=pin(OUT / "CHECKS.json"), census=pin(OUT / "CENSUS.json"),
               source_pins=pin(OUT / "PINS.json"), synthetic_only=True,
               versions={name: version(name) for name in ("python-sat", "numpy")},
               code=[pin(path.relative_to(ROOT)) for path in sorted((ROOT / "scripts").glob("ro25_*.py"))])
    receipt = checkpoint("STAGE0", status="FAILED_CHECK_STOP", reason="E+P crashes on a retained toy layout",
                         checked_census=pin(OUT / "CENSUS.json"), correctness=pin(OUT / "CHECKS.json"),
                         planned_settings=pin(OUT / "FREEZE.json"))
    assert receipt["awake_seconds"] < 3000
    checkpoint("STAGES_1_2", status="NOT_RUN", reason="Mandatory stage-0 correctness stop",
               dev_children=0, fresh_children=0, c1_decisions=0, fresh_draws=0)


def close():
    files = sorted(WORK.rglob("child.json"))
    timings = [(path, read(path)) for path in files]
    assert all(row["reaped"] for _, row in timings)
    evidence = []
    excluded = {"cache", "tmp", "evaluator", "assets", "sources"}
    manifest = WORK / "bulk-manifest.json"
    for path in sorted(WORK.rglob("*")):
        destination = path.relative_to(WORK)
        if (path.is_file() and destination.parts[0] not in excluded and path.suffix != ".tmp"
                and path != manifest):
            evidence.append(pin(path))
    write(manifest, evidence)
    highest = max(timings, key=lambda item: item[1]["peak_rss_bytes"])
    peak = highest[1]["peak_rss_bytes"]
    checkpoint("CLOSEOUT", status="REAPED", count=len(timings), peak_rss_bytes=peak, peak_gib=peak/GIB,
               peak_child=pin(highest[0]), minimum_free_bytes_before_launch=min(row["free_bytes"] for _, row in timings),
               watchdogs=dict(Counter(row["watchdog"] for _, row in timings if row["watchdog"])),
               nonzero_children=sum(row["returncode"] != 0 for _, row in timings),
               total_child_awake_seconds=sum(row["awake_seconds"] for _, row in timings),
               bulk_files=len(evidence), bulk_bytes=sum(row["bytes"] for row in evidence),
               bulk_manifest=pin(manifest))


if __name__ == "__main__":
    setup()
    {"stop": record_stop, "resources": close}[sys.argv[1]]()
