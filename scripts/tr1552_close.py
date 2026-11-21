"""Record timed child use and retain the practice packets and replayable pools."""
from collections import Counter
from pathlib import Path
import shutil

import ro25b_roots
import ro25b_runtime as runtime
from ro25_inputs import menu
from ro25b_runtime import checked, checkpoint, pin, read
from sc1409_replay_io import Case
from tr1552_run import OUT, WORK, begin, setup


def manifest():
    return sorted(path for path in WORK.rglob("*") if path.is_file())


def audit_withheld_roots(end):
    if not (OUT / "STAGE2.json").is_file():
        return []
    packets = read(OUT / "PACKETS.json")["cases"]
    survivors = read(OUT / "STAGE1.json")["retained"]
    layouts = {row["id"]: row for row in menu()}
    tasks = iter((label, layout) for label, names in survivors.items() for layout in names)

    def lane():
        comparisons = []
        for label, layout in tasks:
            receipt = OUT / f"CELL_360_tied_{label}_{layout}.json"
            if not receipt.is_file():
                continue
            original = read(receipt)["root"]
            if original["root_state"] != "ROOT_COMPLETE":
                continue
            raw = read(checked(packets[label]["packet"]))
            case = Case(**(raw | {field: dict(raw[field]) for field in ("names", "moves")}))
            folder = WORK / "inputs" / "withheld-audit" / label / layout
            regenerated = yield from ro25b_roots.prepare(case, layouts[layout], folder, deadline=end)
            assert regenerated["root_state"] == "ROOT_COMPLETE"
            assert checked(regenerated["packet"]).read_bytes() == checked(original["packet"]).read_bytes()
            domains, previous = (read(checked(spec["root"]))["root_domains"]
                                 for spec in (regenerated, original))
            assert domains == previous
            comparisons.append(dict(plant=label, layout=layout, same_packet=True, same_root_masks=len(domains)))
        return comparisons

    return sorted(sum(runtime.supervise(lane(), lane()), []), key=lambda row: (row["plant"], row["layout"]))


def close():
    setup()
    end = begin("CLOSEOUT")
    roots = audit_withheld_roots(end)
    before = manifest()
    children = [read(path) for path in before if path.name == "child.json"]
    assert children and all(row["reaped"] for row in children)
    before_bytes = sum(path.stat().st_size for path in before)
    scratch = {"assets", "build", "cache", "checks", "fixture-precheck", "inputs",
               "outputs", "refute-360", "refute-400", "tmp"}
    for name in sorted(scratch):
        path = WORK / name
        if path.is_dir():
            shutil.rmtree(path)
    for folder in ("true", "roots", "pools"):
        for child_receipt in list((WORK / folder).rglob("child.json")):
            # Solver and root receipts are recorded in the tracked checkpoints.
            shutil.rmtree(child_receipt.parent)
    retained = [pin(path.relative_to(Path.cwd())) for path in manifest()]
    checkpoint("RETENTION", status="COMPLETE", peak_child_rss_bytes=max(row["peak_rss_bytes"] for row in children),
               timed_and_reaped=len(children), child_awake_sum_seconds=sum(row["awake_seconds"] for row in children),
               watchdogs=dict(Counter(row["watchdog"] or "none" for row in children)),
               independent_withheld_root_reexports=roots,
               free_min_launch_bytes=min(row["free_bytes"] for row in children),
               before_bytes=before_bytes, retained_bytes=sum(row["bytes"] for row in retained),
               kept=retained,
               reason="Retain fresh practice packets and their keys, clause roots, candidate snapshots and C1 decisions for replay.")


if __name__ == "__main__":
    close()
