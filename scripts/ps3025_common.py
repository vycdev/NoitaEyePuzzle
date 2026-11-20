"""Resources and input seals for the 30-card pinned puzzle experiment."""
from pathlib import Path
import shutil

import hy1497_run as hybrid
import hy1497_watch as watch
from hy1497_io import pin, read, verify
from ag1502_common import commit_bytes
from hy3025_inputs import ORDER, PLANTS, SHUFFLE, lane2, validate
from hy1497_case import load_case
from hy1497_packets import graph
from hy3025_eval import replay_key
import pf1474_select as c1

OUT = Path("results/pinsolve30_25_1514_20261120")
WORK = Path("generated/ps3025_1514")
PREVIOUS = Path("results/pinsolve38_1503_20261120")
HYBRID = Path("results/hybrid30_25b_1511_20261120")
PRIOR = Path("results/union30_25_1501_20261120")
INPUTS = Path("results/hybrid30_25_1509_20261120/INPUTS.json")
RULE = "whole-minus-six"
MINIMUM = 1007
CAP = 900
TEXTS = 2000
PYTHON = watch.PYTHON


def remaining():
    start = read(OUT / "START.json")
    return start["awake_clock"] + start["limit_seconds"] - watch.awake()


def setup():
    watch.WORK, watch.OUT, watch.remaining = WORK, OUT, remaining
    hybrid.WORK, hybrid.OUT, hybrid.remaining = WORK, OUT, remaining
    watch.setup()
    c1.ASSETS = Path("generated/hy3025b_1511/assets")
    # The original C1 I/O validator hard-codes 29 cards. Use the already
    # published 1511 verifier for 30-card witnesses. C1 ranking stays frozen.
    c1.verify_key = replay_key


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def stage(name, need=0):
    checkpoint(name + "_START", status="RUNNING", required_seconds=need)
    if remaining() < need or shutil.disk_usage(WORK).free < 6 * watch.GIB:
        raise RuntimeError(f"{name}: insufficient awake time or free disk")


def output(name):
    return hybrid.output(name)


def immutable(revision, path):
    assert path.read_bytes() == commit_bytes(revision, path), path
    return pin(path)


def publish(names, message):
    paths = [OUT / f"{name}.json" for name in names]
    extras = [Path("scripts") / name for name in ("ps3025_common.py", "ps3025_checks.py", "ps3025_run.py")]
    hybrid.publish([*paths, *extras], message)
    for path in paths:
        hybrid.published(path)


def input_plan():
    base = read(INPUTS)
    current = read(HYBRID / "DEV_SEAL.json")["cases"]
    archived = read(PRIOR / "DEV_SEAL.json")
    cases = {}
    for tag in ORDER:
        entry = base["cases"][tag]
        packet, root = (verify(entry[name]) for name in ("clause", "root"))
        case = load_case(packet["path"])
        validate(case)
        masks = read(root["path"])
        assert masks["status"] == "ROOT_COMPLETE"
        assert len(masks["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
        archives = {}
        for arm in ("lazy", "eager"):
            source = archived["cases"][tag][arm]
            spec = base["archives"][tag][arm]
            if source["output"]:
                assert lane2(source["output"]) == spec["output"]
            else:
                assert spec["output"] is None
            admitted = archived["union_inputs"][tag][arm]["output"]
            assert spec["admitted"] == (admitted is not None)
            assert spec["budget_seconds"] == source["timing"]["budget_seconds"]
            archives[arm] = dict(source, output=spec["output"] if spec["admitted"] else None)
        cases[tag] = dict(packet=packet, root=root, pools=current[tag] | archives)
    return cases


def verify_inputs():
    import pin1503_common as frozen

    records = [
        immutable("14c89a98b", PREVIOUS / "FREEZE.json"),
        immutable("c27a03ec1", HYBRID / "DEV_SEAL.json"),
        immutable("09ccc8715", HYBRID / "DEV_DECISIONS.json"),
        immutable("e11ebd12d", INPUTS),
    ]
    freeze = frozen.verify_freeze()
    for record in records[:3]:
        hybrid.published(Path(record["path"]))
    assert (freeze["rule"], freeze["tail"], freeze["pin_cap"], freeze["pin_text_cap"], freeze["minimum"]) == (
        RULE, 6, CAP, TEXTS, MINIMUM)
    assert freeze["extra_selector"] is None
    verify(freeze["pinned_engine_patch"])
    decisions = read(HYBRID / "DEV_DECISIONS.json")
    for tag, rows in read(HYBRID / "DEV_SEAL.json")["cases"].items():
        pair = HYBRID / f"DEV_{tag}_PAIR.json"
        hybrid.published(pair)
        assert rows == read(pair)["arms"]
        for row in rows.values():
            verify(row["output"])
            verify(row["timing"]["rss_trace"])
            verify(row["timing"]["log"])
        for decision in decisions["cases"][tag].values():
            if decision["C1"]:
                verify(decision["C1"]["witness"])
        for file in decisions["files"][tag].values():
            verify(file)
    assets = [verify(dict(row, path=str(c1.ASSETS / Path(row["path"]).name)))
              for row in read(INPUTS)["assets"]]
    return records, assets
