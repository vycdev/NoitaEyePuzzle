"""Archived synthetic W4 suffix-ranking pilot."""

from collections import Counter
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from rl1819_run import ARCHIVES, FREEZE, MISSES, REGRESSIONS, SHUFFLES

WORK = ROOT / "generated/langrank_1821"
OUT = ROOT / "results/langrank_1821_20261126"
PRIOR = ROOT / "results/release720_1819_20261126"
TAGS = (*MISSES, *REGRESSIONS)
BOOK_TAGS = {
    "en600-floor": ("w4low_1796", 29219),
    "fi600-floor": ("w4low_1796", 79174),
    "en720-floor": ("sealw4na2_1791", 35930),
    "en720-nonadj": ("sealw4na720_1801", 78660),
    "fi720-nonadj": ("sealw4na720_1801", 49578),
}
PROPOSAL_LOG = {
    "w4low_1796": "proposals-opened",
    "sealw4na2_1791": "proposals-720",
    "sealw4na720_1801": "proposals-pilot",
}
CAPS = (1500, 2400, 4500, 3600)


def initialize():
    start = OUT / "START.json"
    if start.exists():
        raise FileExistsError(start)
    OUT.mkdir(parents=True, exist_ok=True)
    beginning = awake()
    started = utc()
    write(start, dict(utc=started, start_awake=beginning, hard_awake_seconds=12600,
                      free_disk_bytes=free_disk(), workers=2, clock="CLOCK_UPTIME_RAW"))
    write(OUT / "STAGE0_START.json",
          dict(utc=started, deadline_awake=beginning + CAPS[0], cap_awake_seconds=CAPS[0]))


def checked(spec):
    return ROOT / verify(spec)["path"]


def checkpoint(name, **values):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    write(OUT / f"{name}.json",
          dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3), **values))
    print(name, values.get("status"), round(elapsed, 3), flush=True)


def begin(stage):
    start = read(OUT / "START.json")
    path = OUT / f"STAGE{stage}_START.json"
    now = awake()
    earlier = read(path)
    if earlier:
        end = earlier["deadline_awake"]
    else:
        end = min(now + CAPS[stage], start["start_awake"] + start["hard_awake_seconds"])
        checkpoint(path.stem, status="RUNNING", deadline_awake=end,
                   cap_awake_seconds=CAPS[stage], free_disk_bytes=free_disk())
    check_clock(end)
    return end


def check_clock(end):
    if awake() >= end:
        raise TimeoutError("Stage awake deadline reached")


def precheck():
    from lw1780_layout import physical
    from wr1784_rule import bans, row_legal

    end = begin(0)
    inherited = read(PRIOR / "INPUTS.json")
    checked(inherited["reader_freeze"])
    frozen = read(FREEZE)
    code = {spec["path"]: spec for spec in frozen["code"] + frozen["inherited_code"]}
    release = read(PRIOR / "RANKED_RULE.json")["code"]
    for spec in (*code.values(), *release):
        checked(spec)
    assets = {}
    for spec in inherited["reader_assets"]:
        archived = ROOT / spec["path"]
        restored = ROOT / "generated/lazysuffix_1812/assets" / archived.name
        assets[archived.name] = verify(spec, archived if archived.exists() else restored)

    cases = inherited["cases"]
    books, replay, proposals = {}, {}, {}
    for tag in (*TAGS, *SHUFFLES):
        check_clock(end)
        item = cases[tag]
        packet, _, guess = [read(checked(item[k])) for k in ("packet", "root", "guess")]
        assert sorted(guess["q"]) == list(range(packet["n"]))
        known_bans = bans(packet["crib"], packet["ciphertext"], packet["a"])
        assert all(row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
                   for x, row in enumerate(guess["T"]))
        if tag in SHUFFLES:
            original = read(checked(cases[SHUFFLES[tag]]["packet"]))
            assert packet["crib"] == original["crib"] and packet["sites"] == original["sites"]
            assert packet["ciphertext"] != original["ciphertext"]
            for crib, left, right in zip(packet["crib"], packet["ciphertext"],
                                         original["ciphertext"], strict=True):
                cut = sum(x is not None for x in crib)
                assert left[:cut] == right[:cut] and Counter(left[cut:]) == Counter(right[cut:])
            continue
        archive, column, label = ARCHIVES[tag]
        seal_path = ROOT / f"results/{archive}.json"
        seal = read(seal_path)
        assert seal[column][label] == item["answer"]
        answer = read(checked(item["answer"]))
        assert all(row_legal(row, x, packet["sites"], packet["n"], known_bans[x])
                   for x, row in enumerate(answer["T"]))
        replay[tag] = physical(packet, answer, frozen_law=False)
        directory, number = BOOK_TAGS[tag]
        assert seal["draw_evidence"][label]["book"] == number
        base = ROOT / "generated" / directory
        metadata = base / "sources" / f"pg{number}.json"
        books[tag] = read(metadata) | {"metadata": pin(metadata), "draw": pin(seal_path)}
        checked(books[tag]["raw"])
        menu_log = base / "solve" / f"{PROPOSAL_LOG[directory]}.json"
        entries = read(menu_log)[label]
        assert len(entries) == 19
        proposals[tag] = [verify(entries[str(i)]["proposal"]) for i in range(19)]

    checkpoint("PINS", status="PASS", upstream="45972d175", frozen_reader="5abe84da8",
               inherited_inputs=pin(PRIOR / "INPUTS.json"), reader_freeze=pin(FREEZE),
               frozen_code_count=len(code), release_code=release, assets=assets, books=books,
               replay=replay, archived_proposals=proposals)


def make_decoder():
    target = WORK / "decode.dylib"
    source = ROOT / "scripts/lr1821_decode.cpp"
    free_disk()
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(source), "-o", str(target)], check=True, timeout=60)
    return target


if __name__ == "__main__":
    # Pin a single module instance for the two stage helpers.
    sys.modules["lr1821_run"] = sys.modules[__name__]
    environment(WORK / "tmp")
    stage = sys.argv[1]
    if stage == "init":
        initialize()
    elif stage == "pin":
        precheck()
    elif stage == "models":
        from lr1821_sources import build

        build(begin(0))
    elif stage == "check":
        from lr1821_rank import make_known_controls

        end = begin(0)
        make_known_controls(end, make_decoder())
    elif stage == "pilot":
        from lr1821_rank import stage1

        stage1()
    else:
        raise ValueError(stage)
