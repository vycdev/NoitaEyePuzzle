"""Apply the pinned 1458 root tests in order to withheld puzzle packets."""
from dataclasses import replace

from lf1458_refute import CLAUSE_CAP, PROP_CAP, format_rows, prop_packet, retain
from ro25_inputs import PROP
from ro25b_runtime import Job, PYTHON, ROOT, awake, read, write

REFUTER = ROOT / "scripts/lf1458_refute.py"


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
