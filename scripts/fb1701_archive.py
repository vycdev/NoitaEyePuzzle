"""Copy the named practice replay inputs and verify their archived hashes."""

from pathlib import Path
import shutil

from fb1701_runtime import OUT, ROOT, WORK, begin, checked, checkpoint, committed, pin
from fm1577_common import GIB, read, write

PREVIOUS = ROOT/"results/topkpair660_1693_20261123"
INDEX = OUT/"INPUTS.json"
LANE1 = ROOT.parent/"NoitaEyePuzzle"
BLOCKERS = ("700/en0-null1-repeat", "700/en0-null0-repeat", "660/en1")


def prepare():
    begin("Stage 0 archived inputs", 1200)
    assert shutil.disk_usage(WORK).free >= 6*GIB
    prior = read(checked(committed(PREVIOUS/"FREEZE.json")))
    regression = read(checked(committed(PREVIOUS/"REGRESSION.json")))["rungs"]
    stock_archive = ROOT/"results/poolstream660_1690_20261123/RETENTION.json"
    stock_pins = {r["path"]:r for r in read(checked(committed(stock_archive)))["kept"]}
    answers = read(checked(committed(ROOT/"results/smoothladder29_1685_20261123/INPUT_SEAL.json")))["packets"]
    opened = read(checked(committed(ROOT/"results/smoothladder29_1685_20261123/OPENED.json")))["rungs"]
    copies = {}

    def copy(spec):
        name = spec["path"]
        if name not in copies:
            source = checked(spec, LANE1/name)
            path = WORK/"inputs"/name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, path)
            local = pin(checked(spec, path))
            copies[name] = dict(archive=spec, local=local)
        return copies[name]["local"]

    cases = {}
    for rung, rows in regression.items():
        for name, row in rows.items():
            label = f"{rung}/{name}"
            if rung == "660" and label not in BLOCKERS:
                continue
            repair = row["repair"]
            item = dict(request=copy(repair["request"]), previous=copy(repair["raw"]),
                        stock=copy(row["raw"]), status=row["status"], exact=row.get("exact"),
                        references=row.get("references"), silent=row.get("silent"))
            if label in BLOCKERS or label == "700/en0":
                path = str(Path(row["raw"]["path"]).with_suffix(".pool"))
                item["pool"] = copy(stock_pins[path])
            if label == "660/en1":
                item["answer"] = copy(opened[rung]["plants"][name]["answer"])
            if label == "700/en0":
                item.update(packet=copy(row["packet"]), answer=copy(answers[name]["answer"]),
                            selection=copy(row["decision"]["selection"]))
            cases[label] = item
    for spec in prior["native"]:
        local = checked(copy(spec))
        if local.name != "top.dylib":
            shutil.copyfile(local, WORK/"tmp"/local.name)
    for spec in prior["models"]:
        copy(spec)

    write(INDEX, dict(previous=committed(PREVIOUS/"REGRESSION.json"), cases=cases,
                      copied=list(copies.values()), total_bytes=sum(r["local"]["bytes"] for r in copies.values())))
    checkpoint("Stage 0 archived inputs", "COPIED", files=len(copies), cases=len(cases))


if __name__ == "__main__":
    prepare()
