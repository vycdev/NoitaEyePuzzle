"""Replay the two frozen practice baselines without a key search."""
from dataclasses import asdict
from pathlib import Path
import shutil
import subprocess

from cg1426_pool import CountOnly, MeteredFormula
from cl1466_engine import load_case
from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from fm1577_encoding import MovePool, opening_root
from lf1458_family import family
import lf1458_refute as old_refuter
from sc1409_replay_io import pin

WORK = ROOT / "generated/wr1580"
OUT = ROOT / "results/w4readers29_1580_20261122"
LANE1 = ROOT.with_name("NoitaEyePuzzle")


def stamp(name, **data):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    remaining = start["hard_awake_seconds"] - elapsed
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=elapsed,
                                    remaining_seconds=remaining,
                                    free_bytes=shutil.disk_usage(WORK).free, **data))
    print(name, data.get("status", ""), round(elapsed, 2), flush=True)
    return remaining


def copied(source, name, expected):
    target = WORK / "pins" / name
    shutil.copyfile(source, target)
    actual = pin(target.relative_to(ROOT))
    assert all(actual[k] == expected[k] for k in ("bytes", "sha256")), source
    return target, dict(source=str(source), local=actual)


def w4():
    archive = ROOT / "results/freemove29_1577_20261122"
    label = "W4-en-full"
    source_packet = f"generated/fm1577/inputs/{label}.json"
    expected = next(row["local"] for row in read(archive / "STAGE0.json")["pins"]
                    if row["local"]["path"] == source_packet)
    packet, p = copied(LANE1 / source_packet, "1577-english.json", expected)
    pins = [p]
    for mode in ("partial", "null"):
        relative = f"generated/fm1577/inputs/W4-en-{mode}.json"
        expected = next(row["local"] for row in read(archive / "STAGE0.json")["pins"]
                        if row["local"]["path"] == relative)
        _, item = copied(LANE1 / relative, f"1577-english-{mode}.json", expected)
        pins.append(item)
    baseline = read(archive / f"RUN_{label}.json")
    cert, c = copied(ROOT / baseline["certificate"]["path"], "1577-cert.json",
                     baseline["certificate"])
    case = load_case(packet)
    if shutil.disk_usage(WORK).free < 6 * GIB:
        raise OSError("Disk below the six GiB launch floor")
    root = opening_root(case, "W4")
    pool = MovePool(MeteredFormula(CountOnly()), case, root, "W4")
    counts = pool.formula.counts()
    assert counts == baseline["solver"]["initial_cnf"]
    assert pool.formula.family_counts() == baseline["solver"]["initial_families"]
    assert dict(pool.topology) == baseline["solver"]["topology"]
    assert replay(read(packet), read(cert), "W4") == 9
    return dict(pins=[*pins, c], formula=counts, replayed_messages=9,
                clause_families_matched=True, topology_matched=True)


def l1249():
    archive = ROOT / "results/layoutfam_1458_20261119"
    layouts = family(29, 27)
    assert len(layouts) == 82 and sum(x["row_zero_legal"] for x in layouts) == 6
    assert [row | {"readers": list(row["readers"])} for row in layouts] == read(archive / "FAMILY.json")["29"]
    manifest = read(archive / "BULK_MANIFEST.json")["files"]
    specs = {p["path"]: p for rows in manifest.values() for p in rows}
    prop_spec = specs["generated/lf1458/prop"]
    prop, p = copied(LANE1 / prop_spec["path"], "1458-prop", prop_spec)
    prop.chmod(0o755)
    label = "family_fi0"
    packet_spec = specs[f"generated/lf1458/packets/{label}.txt"]
    _, q = copied(LANE1 / packet_spec["path"], f"{label}.txt", packet_spec)
    old_refuter.PACKETS = WORK / "pins"
    case = old_refuter.pack_case(label, "7/16")
    prefix = WORK / "pins" / "1458-prefix.txt"
    old_refuter.prop_packet(case, prefix)
    expected = read(archive / f"REFUTE_{label}.json")
    assert sum(len(line) for line in case.crib) == expected["known"]
    rows = []
    for layout, archived in zip(layouts, expected["rows"], strict=True):
        name = layout["id"]
        started = awake()
        assert name == archived["id"]
        summary = dict(id=name, layer="identity", status="UNSAT")
        if layout["row_zero_legal"]:
            sites = WORK / "tmp" / f"archive-{name}.txt"
            sites.write_text(old_refuter.format_rows([layout["readers"]]))
            result = WORK / "tmp" / f"archive-{name}.json"
            if shutil.disk_usage(WORK).free < 6 * GIB:
                raise OSError("Disk below the six GiB launch floor")
            subprocess.run([prop, prefix, result, "--rd-free", "--rv-prop", "--rv-root-only",
                            "--reader-layout", sites], check=True, timeout=12)
            root = read(result)
            assert root["status"] == archived["prop"]["status"]
            assert root["operations"] == archived["prop"]["operations"]
            summary.update(layer="PROP", status=root["status"], operations=root["operations"])
            if root["status"] == "ROOT_COMPLETE":
                clamped = old_refuter.ClampedCase(**asdict(case), sites=layout["readers"])
                output = WORK / "tmp" / f"archive-{name}-clauses.json"
                old_refuter.clause_child(clamped, result, output)
                receipt = read(output)
                assert receipt["counts"] == archived["clause"]["counts"]
                assert receipt["policy"] == archived["clause"]["policy"]
                summary.update(layer="clauses", status=receipt["status"], counts=receipt["counts"])
        assert (summary["status"], summary["layer"]) == (archived["status"], archived["layer"])
        rows.append(summary | {"seconds": awake() - started})
    survivors = [row["id"] for row in rows if row["status"] != "UNSAT"]
    assert survivors == expected["survivors"]
    return dict(archived_case=label, known=expected["known"], layouts=len(layouts), identity_legal=6,
                matched_status_and_layer=len(rows), survivors=survivors, rows=rows, pins=[p, q])


if __name__ == "__main__":
    stamp("STAGE0_START", status="RUNNING")
    try:
        stage = w4()
        result = l1249()
    except Exception as exc:
        stamp("STAGE0", status="FAIL", error=repr(exc))
        raise
    stamp("STAGE0", status="PASS", W4=stage, L1249=result)
