"""Apply the pinned 1458 root tests in order to withheld puzzle packets."""
from dataclasses import replace
from pathlib import Path
import sys

from lf1458_refute import CLAUSE_CAP, PROP_CAP, format_rows, prop_packet, retain
from ro25_inputs import LAYOUTS, NULL, OLD, ORDER, PROP, menu, opened_inputs, verify_and_copy
from ro25_runtime import Job, OUT, PYTHON, ROOT, WORK, awake, checkpoint, pin, read, setup, supervise, write

REFUTER = ROOT / "scripts/lf1458_refute.py"
MAX_SURVIVORS = 4


def prefix_case(case):
    sizes = [next((i for i, x in enumerate(row) if x is None), len(row)) for row in case.crib]
    return replace(case, ciphertext=[row[:n] for row, n in zip(case.ciphertext, sizes, strict=True)],
                   crib=[row[:n] for row, n in zip(case.crib, sizes, strict=True)])


def verdict(path, timing):
    if timing["watchdog"]:
        return "CAPPED"
    status = read(path)["status"]
    assert status in ("UNSAT", "ROOT_COMPLETE", "CAPPED"), status
    return status


def refute(case, layouts, directory, *, deadline=None):
    began = awake()
    directory.mkdir(parents=True, exist_ok=False)
    prefix = prefix_case(case)
    packet = directory / "prefix.txt"
    prop_packet(prefix, packet)
    rows = []
    for layout in layouts:
        row = dict(id=layout["id"], status="UNSAT", layer="identity", depth=0)
        rows.append(row)
        if not layout["row_zero_legal"]:
            continue
        folder = directory / layout["id"]
        folder.mkdir()
        readers, prop, candidate, clause = (folder / f for f in
                                             ("readers.txt", "prop.json", "case.json", "clause.json"))
        readers.write_text(format_rows([layout["readers"]]))
        argv = [PROP, packet, prop, "--rd-free", "--rv-prop", "--rv-root-only", "--reader-layout", readers]
        timing = yield Job(folder / "prop", PROP_CAP, lambda _: argv, deadline)
        row.update(status=verdict(prop, timing), layer="PROP", depth=1, prop_seconds=timing["awake_seconds"])
        if row["status"] != "ROOT_COMPLETE":
            continue
        write(candidate, dict(vars(prefix), sites=layout["readers"]))
        argv = [PYTHON, "-B", REFUTER, "clause", candidate, prop, clause]
        timing = yield Job(folder / "clause", CLAUSE_CAP, lambda _: argv, deadline)
        row.update(status=verdict(clause, timing), layer="clauses", depth=2,
                   clause_seconds=timing["awake_seconds"])
    survivors = sorted((row for row in rows if retain(row["status"])), key=lambda row: -row["depth"])
    receipt = dict(survivors=[row["id"] for row in survivors], rows=rows, awake_seconds=awake() - began)
    write(directory / "summary.json", receipt)
    return receipt


def stage0():
    deadline = read(OUT / "START.json")["stage0_deadline_awake"]
    checkpoint("STAGE0_START", status="VERIFYING")
    write(OUT / "PINS.json", verify_and_copy())
    cases, inputs = opened_inputs()
    write(OUT / "CENSUS_INPUTS.json", dict(cases=inputs, inherited_shuffle=True, known=410))
    layouts = menu()

    def scan(labels):
        rows = {}
        for label in labels:
            original, shortened = cases[label]
            archive = read(OLD / f"FRESH_REFUTE_{label.upper()}.json")
            repeat = yield from refute(original, layouts, WORK / "repeat716" / label, deadline=deadline)
            same = repeat["survivors"] == archive["survivors"]
            assert same, (label, repeat["survivors"], archive["survivors"])
            census = yield from refute(shortened, layouts, WORK / "census" / label, deadline=deadline)
            true = LAYOUTS.get(label)
            rows[label] = dict(replayed_7_16=repeat["survivors"], replay_seconds=repeat["awake_seconds"],
                               survivors=census["survivors"], seconds=census["awake_seconds"],
                               true_layout=true, true_survived=true in census["survivors"] if true else None,
                               scan=pin(WORK / "census" / label / "summary.json"))
            checkpoint(f"CENSUS_{label.upper()}", **rows[label])
        return rows

    left, right = supervise(scan((NULL, "en0", "fi0")), scan(("en1", "fi1")))
    rows = {label: (left | right)[label] for label in ORDER}
    assert all(row["true_survived"] is not False for row in rows.values()), "Refuter unsound at 2/5"
    count = sum(len(rows[label]["survivors"]) > MAX_SURVIVORS for label in LAYOUTS)
    checkpoint("CENSUS", status="TOO_WEAK" if count >= 2 else "CHECKED", cases=rows, plants_over_cap=count)


if __name__ == "__main__":
    setup()
    stage0()
