"""Pin and replay the archived development material before searching new packets."""

from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
import sys

from fm1577_common import replay
from hr1604_runtime import (ASSETS, COORD, CUTS, FULL, OLD, OUT, PLANTS, REF, ROOT, WORK, before,
                            checked, checkpoint, pin, read, setup, start, timed)


def archive_pins():
    inputs = []
    for path in (FULL / "PLAN.md", COORD / "PANEL_PAIR.json", FULL / "CLOSED_EN0.json",
                 FULL / "CLOSED_FI1.json", REF / "PLANTS.json", REF / "LAYOUTS.json",
                 *(REF / f"REFUTE_{p}.json" for p in PLANTS)):
        relative = path.relative_to(ROOT)
        assert path.read_bytes() == subprocess.check_output(["git", "show", f"HEAD:{relative}"])
        inputs.append(pin(path))
    return inputs


def archive_replays():
    prior = read(COORD / "PANEL_PAIR.json")["runs"]["panel-fi0"]
    sources = {"fi0": prior}
    for plant in ("en0", "fi1"):
        rows = read(FULL / f"CLOSED_{plant.upper()}.json")["runs"]
        sources[plant], = (row for tries in rows.values() for row in tries if "certificate" in row)

    receipts = {}
    for plant, entry in sources.items():
        pins = {field: checked(ROOT / entry[field]["path"], entry[field])
                for field in ("packet", "certificate")}
        path = (ROOT / entry["sealed_output"]["path"] if plant == "fi0"
                else ROOT / "generated/fr1587/runs" / f"{entry['tag']}.json")
        if plant == "fi0":
            checked(path, entry["sealed_output"])
        pins["archived_worker"] = pin(path)
        packet, cert, worker = (read(ROOT / pins[key]["path"])
                                for key in ("packet", "certificate", "archived_worker"))
        assert worker["status"] == "SAT"
        assert all(worker["certificate"][field] == cert[field] for field in ("q", "T", "plaintext"))
        assert packet["sites"] == cert["readers"]
        base = OLD / "inputs" / f"{plant}.json"
        assert packet["ciphertext"] == read(base)["ciphertext"]
        assert replay(packet, cert, "W4") == 9
        receipts[plant] = dict(inputs=pins, messages=9)
    return receipts


def scores():
    c1 = read(ROOT / "results/cribpool29_1589_20261122/STAGE0.json")["c1"]
    refs = [checked(ROOT / row["path"], row) for row in [*c1["code"], c1["guards"], c1["freeze"]]]
    source_dir = ROOT.with_name("NoitaEyePuzzle") / "generated/sf1593"
    scorer = ROOT / "results/cribsteer29_1590_20261122/SCORER_1520.json"
    tables = {}
    for spec in read(scorer)["score_tables"]:
        name = Path(spec["path"]).name
        path = source_dir / "assets" / name
        source = checked(path, spec)
        destination = ASSETS / name
        if not destination.exists():
            shutil.copyfile(path, destination)
        tables[name] = dict(source=source, local=checked(destination, spec))
    masks = source_dir / "pins/open_masks.json"
    assert read(masks)["899"] == list(CUTS[899])
    for path in (scorer, ROOT / "results/steerfour29_1593_20261122/PLAN.md"):
        refs.append(pin(path))
    return dict(references=refs, tables=tables, mask=pin(masks))


def main():
    setup()
    start()
    before("STAGE0")
    try:
        pins = archive_pins()
        replays = archive_replays()
        score = scores()
        timing, packets = timed("export", 60, "export")
        assert timing["status"] == packets["status"] == "PASS"
        checkpoint("STAGE0", status="PASS", pins=pins, previous_replays=replays,
                   scorer=score, exporter=timing, packets=packets,
                   python=sys.version, python_sat=version("python-sat"), numpy=version("numpy"))
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=str(error))
        raise


if __name__ == "__main__":
    main()
