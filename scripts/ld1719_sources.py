"""Use the step-1714 public source route with the 43-card exclusion receipts."""
import os
import sys

import fl1714_sources as source_route
import ss1691_packets as selector
from ld1719_pipeline import archived
from ld1719_runtime import BASE, EVALUATOR, HISTORY, ROOT, WORK, pin, read, verify, write

ADDITIONAL = (
    "results/exacthit57_1708_20261123/FREEZE.json",
    "results/exacthit57_1708_20261123/PILOT_INPUTS.json",
    "results/multistart43_1705_20261123/FREEZE.json",
    "results/hiddenengine43_1699_20261123/STAGE2_OPENED.json",
    "results/floorladder37_1714_20261124/fl1714_opened_sources.json",
)
CATALOG = ROOT / "generated/pinfallback780_37_1703/sources/catalogue"
LABELS = {"opened": ("en0", "fi0"), "sealed": ("en0", "fi0", "en1", "fi1")}


def source_receipt(cohort):
    return EVALUATOR / f"ld1719_{cohort}_sources.json"


def records(cohort):
    base = read(BASE)
    prior = [(verify(spec), (ROOT / spec["path"]).read_text()) for spec in base["source_inputs"]]
    sources1710 = archived(read(HISTORY / "SEALED_INPUTS.json")["source_commitment"])
    paths = [sources1710, *(ROOT / name for name in ADDITIONAL)]
    if cohort == "sealed":
        paths.append(source_receipt("opened"))
    known = {spec["path"]: (spec, data) for spec, data in prior}
    for spec, data in [*source_route.records("opened"), *((pin(p), p.read_text()) for p in paths)]:
        known[spec["path"]] = spec, data
    return [known[key] for key in sorted(known)]


def choose(cohort):
    # Step 1714's successful process-local proxy setting, before HTTPS lookup.
    os.environ["no_proxy"] = "localhost,127.0.0.1"
    previous = records(cohort)
    selector.WORK = WORK / f"ld1719_{cohort}_prose"
    (selector.WORK / "sources").mkdir(parents=True, exist_ok=True)
    selector.CATALOG = CATALOG
    expected = {row["path"].split("/")[-1]: row for row in read(BASE)["source_catalogue"]}
    for name, spec in expected.items():
        verify(spec, CATALOG / name)
    selector.prior_records = lambda: previous
    early = []
    selector.public_english = lambda: source_route.english_editions(previous)
    selector.public_finnish = lambda: source_route.candidates(early)
    destination = source_receipt(cohort)
    selector.select_sources(LABELS[cohort], destination)
    selection = read(destination)
    assert len({w["id"] for w in selection["works"].values()}) == len(LABELS[cohort])
    write(destination, selection | dict(finnish_metadata_rejections_before_extraction=early))
    destination.chmod(0o600)


if __name__ == "__main__":
    choose(sys.argv[1])
