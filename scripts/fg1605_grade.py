"""Verify both published seals and use the pinned 1581 grader in one pass."""
from fg1605_runtime import ORDER, OUT, ROOT, WORK, begin, cell, checkpoint, committed, pin, require_freeze, setup
from fm1577_common import read
import gp1581_runtime as legacy
from lg1603_worker import restrict


def grade():
    require_freeze()
    begin("STAGE3")
    manifest_path = OUT / "STAGE1.json"
    generator = OUT / "GENERATOR.json"
    committed(manifest_path)
    committed(generator)
    seals, outcomes = {}, {}
    labels = {cell(root, shuffle) for root in ORDER for shuffle in (False, True)}
    manifest = read(manifest_path)
    permitted = {OUT / "PLAN.md", OUT / "START.json", generator, manifest_path}
    for rung in (960, 899):
        path = OUT / f"SEAL_{rung}.json"
        committed(path)
        seal = read(path)
        assert seal["status"] == "SEALED" and set(seal["outcomes"]) == labels
        assert seal["plan_sha256"] == pin(OUT / "PLAN.md")["sha256"]
        seals[rung] = path
        permitted.add(path)
        outcomes[rung] = {}
        for label, spec in seal["outcomes"].items():
            file = ROOT / spec["path"]
            assert file.is_relative_to(WORK / "outcomes") and pin(file) == spec
            row = read(file)
            assert (row["cell"], row["known"]) == (label, rung)
            assert seal["outputs"][label] == row["selection"] and seal["statuses"][label] == row["disposition"]
            for part in (row["selection"], row["packet"], row["phase_a"]["output"], row["phase_b"]["output"]):
                if part:
                    location = ROOT / part["path"]
                    assert location.is_relative_to(WORK) and pin(location) == part
                    permitted.add(location)
            outcomes[rung][label] = row
    legacy.WORK, legacy.OUT = WORK, OUT
    from gp1581_grade import evaluate  # Use the grader's existing path configuration.

    grades = WORK / "grades"
    grades.mkdir(exist_ok=True)
    destinations = {}
    for rung in (960, 899):
        for label in labels:
            result = grades / f"{rung}-{label}.json"
            assert not result.exists()
            destinations[rung, label] = result
            permitted.update((result, result.with_suffix(".json.tmp")))
    for group in ("packets", "answers"):
        permitted.update(ROOT / spec["path"] for spec in manifest[group].values())
    report = OUT / "STAGE3.json"
    permitted.update((report, report.with_suffix(".json.tmp")))
    restrict(permitted)
    panels = {}
    for rung, sealed in seals.items():
        rows = {}
        for root in ORDER:
            for shuffle in (False, True):
                label = cell(root, shuffle)
                packet = ROOT / manifest["packets"][label]["path"]
                answer = ROOT / manifest["answers"][cell(root)]["path"]
                target = destinations[rung, label]
                evaluate(packet, answer, sealed, rung, target)
                result = read(target)
                row = outcomes[rung][label]
                rows[label] = dict(grade=result, grade_receipt=pin(target), phase_a=row["phase_a"],
                                   phase_b=row["phase_b"], legal_endings=row["legal_endings"], rule=row["rule"],
                                   seed_legal=row["seed_legal"], certified_selection=row["selection"],
                                   disposition=row["disposition"], exhausted=row["exhausted"])
        qualified = sum(rows[cell(root)]["grade"]["passed"] for root in ORDER)
        controls = [rows[cell(root, True)]["grade"] for root in ORDER]
        silent = sum(result["silent"] for result in controls)
        alarm = any(result["outcome"] == "CERTIFICATE" for result in controls)
        invalid = any(result["outcome"] == "INVALID_CERTIFICATE" for result in controls)
        verdict = ("NULL-ALARM" if alarm else "INCOMPLETE" if invalid
                   else f"FRESHGATE{rung}-{'PASS' if qualified >= 3 and silent == 4 else 'FAIL'}-{qualified}of4")
        panels[rung] = dict(verdict=verdict, qualifying=qualified, silent_shuffles=silent, cases=rows)
    # The evaluator's guard remains active through the compact report write.
    checkpoint("STAGE3", status="GRADED", panels=panels)


if __name__ == "__main__":
    setup()
    grade()
