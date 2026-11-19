"""Resume the 1458 refuter after a receipt field collision, preserving completed work."""
import lf1458_refute as refuter
import sg1470_refute as original

from sg1470_common import (
    LF, OUT, PLANTS, WORK, awake, checked, checkpoint, ensure, load, pin, remaining, setup,
)
from sg1470_gate import child
from sg1470_packets import SEAL
from sg1470_refute import known_only


def replay_finished(layout, directory):
    if not layout["row_zero_legal"]:
        return dict(id=layout["id"], status="UNSAT", layer="identity")
    prop_worker = load(directory / "prop/child.json")
    prop = refuter.finish(prop_worker, directory / "prop.json")
    row = dict(id=layout["id"], prop=dict(status=prop["status"], timing=prop_worker,
                                         operations=prop.get("operations")))
    if prop["status"] != "ROOT_COMPLETE":
        return dict(row, status=prop["status"], layer="PROP", depth=1)
    clause_worker = load(directory / "clause/child.json")
    clause = refuter.finish(clause_worker, directory / "clause.json")
    return dict(row, clause=dict(**clause, timing=clause_worker), status=clause["status"],
                layer="clauses", depth=2)


def checkpoint_scan(name, **data):
    if "awake_seconds" in data:
        data["scan_awake_seconds"] = data.pop("awake_seconds")
    return checkpoint(name, **data)


def run():
    ensure((OUT / "STAGE3_START.json").is_file() and remaining() >= 1800, "Stage 3 resume window unavailable")
    ensure(not (OUT / "STAGE3_RESUME.json").exists(), "Preserve existing resume receipt")
    checkpoint("STAGE3_RESUME", status="RESUMING",
               reason="The en0 scan completed, then its checkpoint reused the global awake_seconds field. "
                      "Recover the existing en0 child outputs and use a distinct scan_awake_seconds field.")
    build = WORK / "build"
    binary, source = build / "prop1458", build / "prop1458.cpp"
    published = load(LF / "STAGE0.json")["adapters"]["builds"][0]["source"]
    checked({**published, "path": str(source)})
    toolchain = dict(binary=pin(binary), source=pin(source),
                     compile=load(build / "prop1458_compile/child.json"),
                     link=load(build / "prop1458_link/child.json"))
    refuter.PROP = binary
    original_finish = refuter.finish
    refuter.guard.child = child
    refuter.finish = lambda timing, path: (
        {"status": "CAPPED"} if timing["watchdog"] == "RSS_4_GiB" else original_finish(timing, path))
    layouts = load(LF / "FAMILY.json")["29"]
    selections = {}
    for label in PLANTS:
        started = awake()
        directory = WORK / "refuter" / label
        prefix = directory / "prefix.txt"
        if label == PLANTS[0]:
            evidence = [replay_finished(layout, directory / layout["id"]) for layout in layouts]
            scan_seconds = None
        else:
            directory.mkdir(parents=True)
            case = known_only(label)
            refuter.prop_packet(case, prefix)
            evidence = [refuter.one_layout(case, prefix, layout, directory / layout["id"]) for layout in layouts]
            scan_seconds = awake() - started
        survivors = [row["id"] for row in evidence if refuter.retain(row["status"])]
        selections[label] = survivors
        checkpoint(f"REFUTE_{label.upper()}", prefix=pin(prefix), rows=evidence, survivors=survivors,
                   scan_awake_seconds=scan_seconds, recovered_from_existing_outputs=label == PLANTS[0])
    truth = load(SEAL)["cases"]
    results = {label: dict(survivors=survivors, true_layout=truth[label]["layout"],
                           true_retained=truth[label]["layout"] in survivors,
                           unique_true_layout=survivors == [truth[label]["layout"]])
               for label, survivors in selections.items()}
    ensure(all(row["true_retained"] for row in results.values()), "Refuter rejected a legal planted layout")
    checkpoint("STAGE3", status="COMPLETE", candidates=len(layouts), build=toolchain, cases=results,
               all_true_unique=all(row["unique_true_layout"] for row in results.values()),
               error_recovered="Receipt field collision after en0; its solver results were reused.")


if __name__ == "__main__":
    setup()
    if (OUT / "STAGE3_START.json").exists():
        run()
    else:
        original.checkpoint = checkpoint_scan
        original.run()
