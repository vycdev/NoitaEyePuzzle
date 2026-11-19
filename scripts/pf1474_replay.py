"""Replay the opened FRONTENTRY and CLAUSELEAN C1 returns."""
from pathlib import Path

from pf1474_common import (
    ASSETS, CL, FE, LANE2, OUT, ROOT, WORK, archive_pin, checkpoint, committed,
    git, load, pin, setup, verify_key, verify_pin, write,
)
from cl1466_engine import load_case
from lb1394_common import parse_packet
from ld1460_grade import fg_entries
from lf1458_grade import select
from lr1434_score import Model, select as clause_select
from rv1454_grade import GUARDS, verify


def pin_engines():
    specs = {
        "2bdf19315": (FE / "FREEZE.json", FE / "PANEL_OUTPUTS.json", FE / "STAGE3.json",
                      ROOT / "scripts/fe1469_build.py", ROOT / "scripts/lf1458_grade.py",
                      ROOT / "scripts/ld1460_grade.py"),
        "2c8154cd2": (CL / "FREEZE.json", CL / "STAGE3_INPUTS.json", CL / "STAGE4.json",
                      *(ROOT / "scripts" / name for name in (
                          "cl1466_engine.py", "cl1466_lean.py", "sc1409_sat.py",
                          "cg1426_pool.py", "cs1464_engine.py", "sc1409_replay_sat.py",
                      ))),
    }
    pinned = {}
    for rev, files in specs.items():
        assert all(committed(path, rev) for path in files)
        pinned[rev] = dict(commit=git("rev-parse", rev).decode().strip(), files=list(map(pin, files)))
    front = load(FE / "FREEZE.json")["build"]
    for field in ("base", "binary", "source"):
        if field in front:
            verify_pin(front[field])
    root = load(CL / "STAGE2.json")["build"]
    return dict(parents=pinned, frontier=front["binary"],
                root_export=pin(archive_pin(root["binary"], ROOT, LANE2)),
                root_source=pin(archive_pin(root["source"], ROOT, LANE2)))


def frontier_return():
    expected = load(FE / "STAGE3.json")["cases"]["fi1"]
    published = load(FE / "PANEL_OUTPUTS.json")["cases"]["fi1"]
    index_path = ROOT / verify_pin(published["blind_grade"])["path"]
    index = load(index_path)
    records = index["records"]
    entries = [dict(row, rank=row["local_rank"], flat=bytes.fromhex(row["text"])) for row in records]
    picked, rule = select(entries, index["threshold"])
    assert rule == expected["grade"]["C1"]
    assert picked["text_sha256"] == published["selected_sha256"]
    for spec in published["streams"]:
        if Path(spec["path"]).name in ("native.json.alltexts.jsonl", "native.json.certificates.jsonl"):
            verify_pin(spec)
    location = WORK.parent / "fe1469/panel"
    packet = parse_packet(location / "packets/fi1.txt")
    readers = [
        int(x) for x in (location / "solver/fi1/readers.txt").read_text().split()]
    raw = location / "solver/fi1/native.json"
    meta, key = next((meta, key) for meta, key in fg_entries(raw, None)
                     if meta["rank"] == picked["local_rank"])
    assert meta["text_sha256"] == picked["text_sha256"]
    flat = verify(dict(key, readers=readers), packet, "clamped")
    planted_path = location / "evaluator/fi1.json"
    planted = verify(load(planted_path), packet, "clamped")
    correct = sum(x == y for x, y in zip(flat, planted, strict=True))
    assert correct == expected["grade"]["correct"] == 1021 and flat == picked["flat"]
    return dict(C1=rule, correct=correct, exact_messages=9, planted_messages=9,
                text_sha256=picked["text_sha256"], eligible=len(entries), blind_index=pin(index_path))


def clause_return():
    files = load(CL / "STAGE3_INPUTS.json")["cases"]["en0"]
    expected = load(CL / "STAGE4.json")["cases"]["en0_lean"]
    packet = archive_pin(files["packet"], ROOT, LANE2)
    truth = load(archive_pin(files["answer"], ROOT, LANE2))
    source = archive_pin(expected["output"], ROOT, LANE2)
    case = load_case(packet)
    case.lm, case.source_model = str(ASSETS / "lm_en.bin"), str(ASSETS / "S_en.bin")
    native = load(source)
    records = [row for row in native["certificates"]
               if row["seconds"] + native["solver_startup_seconds"] <= expected["child"]["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * (1 << 30)]
    threshold = load(GUARDS)["cutoffs"]["worst_message"]
    picks, _ = clause_select(Model(case), records, threshold)
    selected = records[picks["C1"]]
    flat, planted = verify_key(case, selected["witness"]), verify_key(case, truth)
    assert flat == planted and len(flat) == expected["C1"]["correct"] == 1027
    assert selected["text_sha256"] == expected["C1"]["text_sha256"] and len(records) == 400
    return dict(C1=expected["C1_reason"], correct=len(flat), exact_messages=9, planted_messages=9,
                text_sha256=selected["text_sha256"], eligible=len(records), output=pin(source))


if __name__ == "__main__":
    setup()
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        engines = pin_engines()
        write(OUT / "PINS.json", engines)
        frontier = frontier_return()
        clause = clause_return()
    except Exception as exc:
        checkpoint("STAGE0", status="STOP", error=repr(exc))
        raise
    checkpoint("STAGE0", status="PASS", frontier_1469_fi1=frontier, clause_1466_en0=clause)
