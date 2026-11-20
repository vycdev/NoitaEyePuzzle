"""Report the distinct union with earlier lazy pools after the hybrid panel."""
from pathlib import Path

from hy1497_case import load_case
from hy1497_grade import answers, decide, eligible, score, solution_pool, solver_output
from hy1497_io import pin, read, verify
from hy1497_run import DEV, LANE2, SOLVE_CAP, TYPEPROBE, relocate, verify_freeze
from hy1497_watch import OUT, checkpoint, remaining, setup

TAIL = Path("results/tailenc_1444_20261119/FREEZE.json")
ARCHIVED = dict(dev_EN_a="EN_a", dev_EN_c="EN_c", dev_en1="cr_en1", dev_fi0="cr_fi0")


def historical(item):
    return verify(item) if Path(item["path"]).is_file() else relocate(item, LANE2)


def archive_pins(entries):
    earlier = read(TAIL)["cases"]
    jobs = {}
    for label in DEV:
        jobs[label] = []
        entry = earlier[ARCHIVED[label]]
        source = historical(entry["solver_input"])
        case, other = (load_case(item["path"]) for item in (entries[label]["clause"], source))
        assert (other.ciphertext, other.crib, other.readers) == (case.ciphertext, case.crib, case.readers)
        jobs[label].append(dict(step=1426, output=historical(entry["pool"]), cap=SOLVE_CAP, input=source))
        path = TYPEPROBE / f"STAGE1_{label}_SEALED.json"
        if path.is_file():
            row = read(path)["rows"]["B"]
            jobs[label].append(dict(step=1488, output=historical(row["output"]), cap=600, receipt=pin(path)))
    return dict(index=pin(TAIL), jobs=jobs)


def union():
    frozen = verify_freeze()
    if read(OUT / "STAGE1.json")["status"] != "CONTINUE":
        return checkpoint("UNION", status="CLOSED_BY_PILOT")
    checkpoint("UNION_START", status="RUNNING")
    if remaining() < 240:
        return checkpoint("UNION", status="TIME_LIMIT")
    entries = read(OUT / "INPUTS.json")["cases"]
    seals = read(OUT / "PANEL_SEAL.json")["cases"]
    keys = answers({label: entries[label] for label in DEV})
    verify(frozen["union_sources"]["index"])
    results = {}
    for label in DEV:
        rows = {}
        for archive in frozen["union_sources"]["jobs"][label]:
            raw = read(verify(archive["output"])["path"])
            rows[str(archive["step"])] = eligible(raw, archive["cap"])
        rows["hybrid"] = eligible(solver_output(seals[label]), SOLVE_CAP)
        # Keep older lazy rows first, then the hybrid encounter order.
        merged = [row for group in rows.values() for row in group]
        pool = solution_pool(entries[label], {}, SOLVE_CAP, archives=merged)
        decision, file = decide("union", label, pool)
        results[label] = dict(score(pool, decision, keys[label]), decision=file,
                              certificates={name: len(group) for name, group in rows.items()})
    return checkpoint("UNION", status="REPORT_ONLY", cases=results)


if __name__ == "__main__":
    setup()
    union()
