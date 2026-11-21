"""Copy only named, public synthetic practice inputs into this lane."""
from pathlib import Path
import shutil

from me1566_runtime import OUT, WORK, pin, read, verify, write

LANE1 = Path("/Users/vycdev/code/NoitaEyePuzzle")
LANE3 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane3")
GATE = Path("results/untiedgate330_1560_20261121")
GEO = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
DEVELOPMENT = ("en0", "en1")
ARCHIVED_POOLS = ("en0", "en1", "en1-rerun-tied")


def copy(lane, record, target):
    assert not target.exists(), target
    source = lane / record["path"]
    verify(dict(record, path=str(source)))
    shutil.copyfile(source, target)
    return verify(dict(record, path=str(target)))


def from_1560(label, cohort):
    spec = cohort["null"] if label == "en0-shuffle" else cohort["plants"][label]
    dest = WORK / "inputs" / label
    dest.mkdir()
    case = {field: copy(LANE1, spec[field], dest / name)
            for field, name in (("packet", "full.txt"), ("root", "root.json"))}
    if "answer_commitment" in spec:
        case["answer"] = copy(LANE1, spec["answer_commitment"], WORK / "answers" / f"{label}.json")
    return case


def prepare_development():
    frozen = read(GATE / "PINS.json")
    cohort = read(GATE / "COHORT.json")
    dependencies = {name: verify(record) for name, record in frozen["frozen"].items()}
    anchors = {str(path): pin(path) for path in (GEO, GATE / "PINS.json", GATE / "COHORT.json",
              GATE / "STAGE4.json", GATE / "STAGE5.json")}
    cases = {label: from_1560(label, cohort) for label in DEVELOPMENT}
    assets = {name: copy(LANE1, record, WORK / "assets" / name)
              for name, record in frozen["assets"].items() if name.endswith("_en.bin")}
    pools = {}
    for label in ARCHIVED_POOLS:
        path = GATE / f"{label.upper()}_SEAL.json"
        anchors[str(path)] = pin(path)
        seal = read(path)
        pools[label] = copy(LANE1, seal["certificate_file"], WORK / "archive" / f"{label}.jsonl")
        if label in cases:
            cases[label]["archived"] = copy(LANE1, seal["solver_snapshot"], WORK / "archive" / f"{label}.json")
            keyed = LANE1 / "generated/ug1560/outputs" / f"{label}-keyed.json"
            cases[label]["keyed"] = copy(LANE1, pin(keyed), WORK / "archive" / f"{label}-keyed.json")
    result = dict(pinned_dependencies=dependencies, receipts=anchors, cases=cases, assets=assets, pools=pools)
    write(OUT / "INPUTS.json", result)
    return result
