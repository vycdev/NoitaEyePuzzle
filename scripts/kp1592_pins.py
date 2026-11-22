"""Regenerate only the allowlisted open English practice fixture and count its CNF."""
from pathlib import Path
import sys

from cl1466_engine import load_case
from fm1577_common import ROOT, awake, read, write
from fm1577_worker import limit_reads
from gp1581_runtime import pin, same_bytes
from kp1592_arms import grade, information, symmetry_audit
from sc1409_sat import CountOnly
from sl1588_encoding import SlotEncoding
from ws1584_plants import pack, plant

WORK = ROOT / "generated/kp1592"
OUT = ROOT / "results/keypart33_1592_20261122"
SLOT = ROOT / "results/w4slot33_1588_20261122"
SCALE = ROOT / "results/w4scale2_1584_20261122"
SOURCE = ROOT / "results/w4gatepack_1581_20261122/SOURCE_RESERVATION.json"
ROLES = ("plant", "key", "shuffle")


def rebuild(n, expected, deadline):
    book = read(SOURCE)["books"]["ENdev"]
    assert book["title"].casefold() == "the moral pirates"
    source_body = ROOT / book["body"]["path"]
    assert source_body.is_relative_to(ROOT / "generated/gp1581/sources")
    assert same_bytes(pin(source_body), book["body"])
    master_path = SCALE / "OPEN_MASTER.hex"
    master = bytes.fromhex(master_path.read_text())
    assert len(master) == 32
    geo, branches = pack.read_geometry()
    source = pack.root_text("WS1584/ENdev", book, geo, branches, master, deadline)
    files, checks = plant(n, "EN", source, geo, pack.masks(), master, deadline)
    records = {}
    for role in ROLES:
        filename = Path(expected[role]["path"]).name
        target = WORK / "plants" / filename
        write(target, files[filename])
        record = pin(target)
        assert same_bytes(record, expected[role]), (role, record, expected[role])
        records[role] = record
    return records, checks, dict(text=pin(source_body), open_master=pin(master_path))


def stage0(output, start, cap):
    manifest = read(SLOT / "STAGE0.json")["pins"]
    keep = {row["path"]: row for row in read(SLOT / "RETENTION.json")["kept"]}
    scale = read(SCALE / "STAGE1.json")["plants"]
    expected_33 = manifest["W4-33-EN"]
    expected_1584 = {row["path"]: row for row in scale["W4-33-EN"]["files"]}
    assert all(expected_1584[r["path"]] == r for r in expected_33.values())
    job = {case["cards"]: case["inputs"] for case in read(SLOT / "JOB.json")["cases"]
           if case["language"] == "EN"}
    for n in (43, 57, 83):
        assert job[n] == manifest[f"W4-{n}-EN"]
    book = read(SOURCE)["books"]["ENdev"]
    open_inputs = [ROOT / book["body"]["path"], SOURCE, SCALE / "OPEN_MASTER.hex",
                   pack.GEOMETRY, pack.CONTRACT, pack.BRANCH_PIN, pack.DETECTOR,
                   ROOT / "results/freemove29_1577_20261122/STAGE0.json", output,
                   output.with_suffix(".json.tmp")]
    for role in ROLES:
        target = WORK / "plants" / Path(expected_33[role]["path"]).name
        open_inputs.extend((target, target.with_suffix(".json.tmp")))
    for lang in ("EN", "FI"):
        open_inputs.extend(ROOT / manifest[f"W4-29-{lang}"][role]["path"] for role in ("plant", "key"))
        open_inputs.append(WORK.parent / "sl1588/runs" / f"s2-29-{lang}-route.json")
    limit_reads(open_inputs)
    replays = {}
    for lang in ("EN", "FI"):
        replay_path = WORK.parent / "sl1588/runs" / f"s2-29-{lang}-route.json"
        record = pin(replay_path)
        assert record == keep[record["path"]]
        old = manifest[f"W4-29-{lang}"]
        plant_path, key_path = (ROOT / old[role]["path"] for role in ("plant", "key"))
        assert pin(plant_path) == old["plant"] and pin(key_path) == old["key"]
        raw = read(replay_path)
        assert raw["status"] == "SAT"
        replays[lang] = dict(certificate=record, plant=old["plant"], key=old["key"],
                             replay=grade(read(plant_path), read(key_path), raw["certificate"]))
    records, checks, sources = rebuild(33, expected_33, start + cap)
    plant_path = ROOT / records["plant"]["path"]
    answer = read(ROOT / records["key"]["path"])
    case = load_case(plant_path)
    route = SlotEncoding(CountOnly(), case, "route")
    counts = route.formula.counts()
    assert counts == dict(clauses=3_363_505, variables=237_333, literals=9_981_896), counts
    write(output, dict(status="PASS", initial_cnf=counts, replays=replays, rebuild=checks,
                       inputs=records, transfer_pins=job, sources=sources,
                       symmetry=symmetry_audit(read(plant_path), case, answer),
                       oracle_bits=information(case.n, answer["T"]), elapsed=awake()-start))


def regenerate(n, output, start, cap):
    expected = read(OUT / "STAGE0.json")["transfer_pins"][str(n)]
    book = read(SOURCE)["books"]["ENdev"]
    targets = [WORK / "plants" / Path(record["path"]).name for record in expected.values()]
    limit_reads([SOURCE, ROOT / book["body"]["path"], SCALE / "OPEN_MASTER.hex",
                 pack.GEOMETRY, pack.CONTRACT, pack.BRANCH_PIN, pack.DETECTOR,
                 ROOT / "results/freemove29_1577_20261122/STAGE0.json", output,
                 output.with_suffix(".json.tmp"), *targets,
                 *(path.with_suffix(".json.tmp") for path in targets)])
    records, checks, _ = rebuild(n, expected, start + cap)
    write(output, dict(status="PASS", inputs=records, checks=checks, elapsed=awake()-start))


if __name__ == "__main__":
    import ctypes

    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    *mode, output, start, cap = sys.argv[1:]
    if not mode:
        stage0(Path(output), float(start), float(cap))
    else:
        command, n = mode
        assert command == "regen"
        regenerate(int(n), Path(output), float(start), float(cap))
