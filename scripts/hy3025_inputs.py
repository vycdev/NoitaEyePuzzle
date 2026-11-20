"""Pin the opened 30-card packets and the published 1501 comparison pools."""
from pathlib import Path
import shutil

from hy1497_case import load_case
from hy1497_io import read, verify
from hy1497_packets import graph
from kn25_1493_inputs import MINIMUM, PREFIXES, TOTAL
from lb1394_common import LENGTHS

WORK = Path("generated/hy3025_1509")
OUT = Path("results/hybrid30_25_1509_20261120")
PRIOR = Path("results/union30_25_1501_20261120")
HYBRID = Path("results/hybrid38_1497_20261120")
ARCHIVE = Path("results/eagersuffix30_1487_20261120")
FRESH = Path("results/fresh25_1498_20261120")
LANE2 = Path.cwd().with_name("NoitaEyePuzzle-lane2")
LANE3 = Path.cwd().with_name("NoitaEyePuzzle-lane3")
DECK = 30
READERS = [DECK * x // 27 for x in range(27)]
PLANTS = ("en0", "en1", "fi0", "fi1")
PILOT = ("pilot_en0", "pilot_fi1")
SHUFFLE = "shuffle"
ORDER = ("en0", "fi0", "en1", "fi1", SHUFFLE)


def relocated(item, clone, prefix):
    path = Path(item["path"])
    assert path.is_relative_to(prefix) and ".." not in path.parts
    return verify(dict(item, path=str(clone / path)))


def lane2(item):
    return relocated(item, LANE2, "generated/u3025_1501")


def lane3(item):
    return relocated(item, LANE3, ARCHIVE / "generated")


def validate(case):
    assert (case.n, case.a, case.readers, case.names, case.moves) == (
        DECK, 27, READERS, {}, {0: list(range(DECK))})
    assert tuple(map(len, case.ciphertext)) == tuple(map(len, case.crib)) == LENGTHS
    for cipher, crib, size in zip(case.ciphertext, case.crib, PREFIXES, strict=True):
        assert all(0 <= x < DECK for x in cipher)
        assert all(x != y for x, y in zip(cipher, cipher[1:]))
        assert all(0 <= x < case.a for x in crib[:size]) and all(x is None for x in crib[size:])


def intake():
    control = read(PRIOR / "CONTROL_INPUTS.json")
    old = read(PRIOR / "FREEZE.json")
    assert (old["cards"], old["known"], old["total"], old["prefixes"]) == (DECK, 410, TOTAL, list(PREFIXES))
    opened = read(ARCHIVE / "GATE_INPUTS.json")["cases"]
    entries, archives = {}, {}
    for stage, tags in (("DEV", ORDER), ("PILOT", PILOT)):
        sealed = read(PRIOR / f"{stage}_SEAL.json")
        for tag in tags:
            row = control["cases"][tag]
            entry = dict(clause=lane2(row["packet"]), root=lane2(row["root"]))
            case = load_case(entry["clause"]["path"])
            validate(case)
            root = read(entry["root"]["path"])
            assert root["status"] == "ROOT_COMPLETE"
            assert len(root["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
            if tag in PLANTS:
                assert row["archived_packet"] == opened[tag]["clause"]
                assert row["archived_answer"] == opened[tag]["answer"]
                original = load_case(lane3(row["archived_packet"])["path"])
                assert case.ciphertext == original.ciphertext
                entry["answer"] = lane3(row["archived_answer"])
            elif tag in PILOT:
                entry["answer"] = lane2(control["pilot_answers"][tag]["answer"])
            entries[tag] = entry
            archives[tag] = {}
            for arm in ("lazy", "eager"):
                full = sealed["cases"][tag][arm]
                union = sealed["union_inputs"][tag][arm]
                assert union["output"] in (None, full["output"])
                archives[tag][arm] = dict(output=lane2(full["output"]) if full["output"] else None,
                                          admitted=union["output"] is not None,
                                          budget_seconds=full["timing"]["budget_seconds"])
    from fg1389_run import match_null

    parent = load_case(entries["en0"]["clause"]["path"])
    null_case = load_case(entries[SHUFFLE]["clause"]["path"])
    null, attempts = match_null(parent.packet(), control["cases"][SHUFFLE]["seed"])
    assert null == null_case.packet() and attempts == control["cases"][SHUFFLE]["attempts"]

    assets, binary = [], None
    original_assets = {Path(x["path"]).name: x for x in read(HYBRID / "FREEZE.json")["selector_files"]}
    for item in control["assets"]:
        source = Path(lane2(item)["path"])
        if source.suffix == ".bin":
            assert item["sha256"] == original_assets[source.name]["sha256"]
            dest = WORK / "assets" / source.name
        else:
            assert source.name == "root_export"
            dest = WORK / source.name
        shutil.copy2(source, dest)
        observed = verify(dict(item, path=str(dest)))
        if source.suffix == ".bin":
            assets.append(observed)
        else:
            binary = observed
    assert len(assets) == 4 and binary
    return dict(cases=entries, archives=archives, assets=assets, root_exporter=binary,
                count_order=list(ORDER), shuffle_seed=control["cases"][SHUFFLE]["seed"])


def answer(item):
    raw = read(verify(item)["path"])
    return {field: raw[field] if field in raw else raw["key"][field] for field in ("q", "T", "plaintext")}
