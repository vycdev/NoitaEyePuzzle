"""Verify the frozen practice deck handoffs and record the step clock."""
from collections import Counter
from resource import RUSAGE_CHILDREN, getrusage
from time import process_time
from unittest.mock import patch

from cg1914_intake import LANE2, LANE3, WD, WR, load
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from lw1780_layout import physical

OUT = ROOT / "results/sparseframe_1919_20261127"
WORK = ROOT / "generated/sparseframe_1919"
CG = ROOT / "results/coreguide_1914_20261127"
JM = LANE2 / "results/jointmenu_1896_20261127"
LIMIT = 12600
RESERVE = 180
CPU_LIMIT = 6000
INVOCATION_START = process_time()
ROUND_ONE = (16, 25, 2, 15)
ROUND_TWO = (23, 9, 21, 6)


def receipt(name):
    return OUT / f"sf1919_{name}.json"


def setup():
    environment(WORK / "tmp")
    for directory in (OUT, WORK / "solve", WORK / "logs"):
        directory.mkdir(parents=True, exist_ok=True)


def deadline():
    return read(receipt("START"))["awake_start"] + LIMIT


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() - INVOCATION_START + children.ru_utime + children.ru_stime


def checkpoint(name, **fields):
    remaining = deadline() - awake()
    row = dict(utc=utc(), awake_s=round(LIMIT - remaining, 3), awake_remaining_s=round(remaining, 3),
               invocation_cpu_s=round(cpu(), 6), **fields)
    write(receipt(name), row)
    print(name, row.get("status"), f"{row['awake_s']:.3f} awake s", flush=True)
    return row


def begin(name, **fields):
    if awake() >= deadline() - RESERVE:
        raise TimeoutError(f"Awake closeout reserve before {name}")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk(), **fields)


def grade(entry, key):
    from fl1887_intake import certify

    packet = load(entry["packet"])
    if "truth" not in entry:
        return dict(replay=physical(packet, key, frozen_law=False))
    with patch("fl1887_intake.remaining", lambda: deadline() - awake()):
        return certify(packet, load(entry["truth"]), key)


def intake():
    begin("STAGE0")
    pushes = read(CG / "cg1914_FREEZE_PUSHED.json")
    cg = load(pushes["freeze"])
    wr = read(WR / "wr1910_FREEZE.json")
    for spec in [*cg["code"], *wr["code"], *wr["inherited_code"], cg["backend"],
                 cg["deadline_bridge"], cg["prior_replay"], cg["toys"], wr["inputs"]]:
        verify(spec)
    archived = load(cg["intake"])["decks"]
    retained = {entry["path"]: entry for entry in read(CG / "cg1914_RETENTION.json")["files"]}
    jm = read(JM / "jm1896_FREEZE.json")
    wd = read(WD / "wd1909_STAGE0.json")
    wr_input = load(wr["inputs"])
    wr_shuffle = read(WR / "wr1910_SHUFFLE_EN1_MENUS.json")
    seal_pins = []
    schedules = {}
    for tag in ("EN1-600", "shuffle-600"):
        seal = CG / f"cg1914_SEALED_{tag}.json"
        sealed = read(seal)
        raw = load(sealed["raw"])
        verify(retained[sealed["raw"]["path"]])
        assert raw["status"] == sealed["status"] == "CAPPED"
        assert raw["released"] == sealed["released"]
        schedule = [r["released"] for r in raw["rounds"] if r["released"]]
        schedules[tag] = schedule
        seal_pins.extend((pin(seal), verify(sealed["raw"])))
        compact = read(CG / f"cg1914_DECK_{tag}.json")
        assert compact["search"]["rounds"] == raw["rounds"]
        seal_pins.append(pin(CG / f"cg1914_DECK_{tag}.json"))
    assert schedules["EN1-600"] == [list(ROUND_ONE), list(ROUND_TWO)]

    decks = {}
    for tag, entry in archived.items():
        copies = {}
        for name in ("packet", "mask", "menu", "truth"):
            if name not in entry:
                continue
            spec = entry[name]
            item = verify(spec)
            verify(retained[item["path"]])
            verify(spec, ROOT / spec["source"])
            if name != "truth":
                verify(cg["decks"][tag][name])
            copies[name] = item
        if tag in ("EN1-600", "FA-480", "FA-360", "FB-360"):
            suffix = "FA" if tag == "FA-480" else tag
            menu = read(JM / f"jm1896_{suffix}_MENUS.json")["domains"]["arms"]["A"]["input"]
            for name, source in (("packet", jm["data"][tag]["packet"]),
                                 ("mask", jm["data"][tag]["mask"]), ("menu", menu)):
                verify(copies[name], LANE2 / source["path"])
        if tag in ("FA-360", "FB-360", "shuffle-360"):
            previous = wd["shuffle"] if tag == "shuffle-360" else wd["decks"][tag]
            verify(copies["packet"], LANE3 / previous["packet"]["path"])
            verify(copies["menu"], LANE3 / previous["menus"]["A"]["path"])
        if tag == "shuffle-600":
            verify(wr_shuffle["packet"])
            verify(copies["packet"], ROOT / wr_shuffle["packet"]["path"])
            verify(copies["menu"], ROOT / wr_shuffle["entry"]["original_arm"]["path"])
        packet, mask = load(copies["packet"]), load(copies["mask"])["mask"]
        assert sum(c == 1 for body in mask for c in body) == entry["supplied"]
        assert sum(x is not None for body in packet["crib"] for x in body) == entry["effective"]
        assert all((x is not None) == bool(c) for body, codes in zip(packet["crib"], mask, strict=True)
                   for x, c in zip(body, codes, strict=True))
        decks[tag] = copies | {k: entry[k] for k in ("supplied", "effective", "parent") if k in entry}

    replay = {}
    for tag, entry in decks.items():
        packet = load(entry["packet"])
        if tag in ("EN1-600", "FA-480"):
            for name in ("packet", "mask", "menu"):
                verify(entry[name], ROOT / wr_input["decks"][tag][name]["path"])
            verify(entry["truth"], ROOT / wr_input["evaluators"][tag.split("-")[0]]["truth"]["path"])
            proof = physical(packet, load(entry["truth"]), frozen_law=False)
            assert proof == dict(messages=9, letters=1027, forward=True, reverse=True, decoded=True)
            replay[tag] = proof
        if "parent" in entry:
            original = load(decks[entry["parent"]]["packet"])
            assert all(original[k] == packet[k] for k in packet if k != "ciphertext")
            changed = 0
            for crib, a, b in zip(packet["crib"], original["ciphertext"], packet["ciphertext"], strict=True):
                assert Counter(a) == Counter(b)
                assert all(left != right for left, right in zip(b, b[1:]))
                assert all(x is None or left == right for x, left, right in zip(crib, a, b, strict=True))
                changed += sum(left != right for left, right in zip(a, b, strict=True))
            assert changed
            replay[tag] = dict(matched_control=True, changed_glyphs=changed)
    previous_fa = read(WR / "wr1910_FA-480_W2.json")
    loaded_fa = load(previous_fa["witness"])
    reading = grade(decks["FA-480"], loaded_fa)
    assert reading["read"] and reading["correct"] == 1025
    replay["FA-480-archived-W2"] = dict(witness=previous_fa["witness"], correct=reading["correct"],
                                       total=reading["replay"]["letters"])
    checkpoint("STAGE0", status="PASS", decks=decks, replays=replay, prior_release_schedules=schedules,
               archived_seals=seal_pins, prior_freeze=pushes["freeze"],
               closest_prior=dict(ledger="1914-EXACT / 1914-EN, November 27",
                                  map_node="failed-assumption-w4-widening-1914",
                                  sparse_predecessor="native-rare-row-w4-1910",
                                  other="SWAPCEGAR1255 uses lazy cuts in another card model."))


if __name__ == "__main__":
    setup()
    intake()
