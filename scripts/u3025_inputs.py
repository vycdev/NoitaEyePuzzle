"""Read the named step-1487 synthetic packets and prepare their two-fifths cribs."""
from dataclasses import replace
from pathlib import Path
import shutil

from cl1466_engine import load_case
from ds1484_packets import replay
from fg1389_run import match_null
from kn25_1493_inputs import PREFIXES, TOTAL
from lb1394_common import LENGTHS
from sc1409_replay_io import Case, pin, read, verify, write

WORK = Path("generated/u3025_1501")
OUT = Path("results/union30_25_1501_20261120")
LANE3 = Path.cwd().with_name("NoitaEyePuzzle-lane3")
ARCHIVE = Path("results/eagersuffix30_1487_20261120")
DECK = Path("results/deckstep30_1484_20261119/INPUTS.json")
PREVIOUS = Path("results/known25_1493_20261120")
PILOT = ("pilot_en0", "pilot_fi1")
PLANTS = ("en0", "en1", "fi0", "fi1")
NULL = "shuffle"
DEV = (NULL, "en0", "fi0", "en1", "fi1")
CARDS = 30
READERS = [CARDS * x // 27 for x in range(27)]
SHUFFLE_SEED = 1501


def archive_path(spec):
    path = LANE3 / spec["path"]
    return Path(verify(dict(spec, path=str(path)))["path"])


def runtime_assets():
    old = read(PREVIOUS / "CONTROL_INPUTS.json")
    files = [*old["assets"], old["root_exporter"]["binary"]]
    assets = WORK / "assets"
    assets.mkdir(exist_ok=True)
    pins = []
    for spec in files:
        source = Path(verify(spec)["path"])
        dest = (assets if source.suffix == ".bin" else WORK) / source.name
        if not dest.exists():
            shutil.copy2(source, dest)
        pins.append(verify(dict(spec, path=str(dest))))
    return pins


def frame(case, language):
    assert (case.n, case.a, list(case.readers), case.names) == (CARDS, 27, READERS, {})
    assert case.moves in ({}, {0: list(range(CARDS))})
    assert tuple(map(len, case.ciphertext)) == tuple(map(len, case.crib)) == LENGTHS
    crib = []
    for row, k in zip(case.crib, PREFIXES, strict=True):
        assert all(isinstance(x, int) and 0 <= x < 27 for x in row[:k])
        crib.append(row[:k] + [None] * (len(row) - k))
    return Case(CARDS, 27, {}, {0: list(range(CARDS))}, case.ciphertext, crib,
                str(WORK / "assets" / f"lm_{language}.bin"), str(WORK / "assets" / f"S_{language}.bin"))


def prepare():
    dev = read(DECK)["cases"]
    dev_seal = read(ARCHIVE / "DEV_SEAL.json")
    opened = read(ARCHIVE / "GATE_INPUTS.json")["cases"]
    cases, entries, pilot_answers, archived = {}, {}, {}, {}
    for label in (*PILOT, *PLANTS):
        is_pilot = label in PILOT
        tag = label.removeprefix("pilot_")
        source = dev[tag] if is_pilot else opened[tag]
        if is_pilot:
            assert dev_seal["timing"]["dev_" + tag]["command"][3] == source["clause"]["path"]
        case = frame(load_case(archive_path(source["clause"])), tag[:2])
        cases[label] = case
        entries[label] = dict(language=tag[:2], archived_packet=source["clause"],
                              archived_answer=source["answer"])
        if is_pilot:
            raw = read(archive_path(source["answer"]))
            key = {field: raw[field] if field in raw else raw["key"][field]
                   for field in ("q", "T", "plaintext")}
            assert len(replay(case.packet(), key)) == TOTAL
            path = WORK / "answers" / f"{label}.json"
            write(path, key)
            pilot_answers[label] = dict(answer=pin(path))
            archived[label] = dev_seal["outputs"]["dev_" + tag]
    shuffled, attempts = match_null(cases["en0"].packet(), SHUFFLE_SEED)
    cases[NULL] = replace(cases["en0"], ciphertext=shuffled["ciphertext"])
    entries[NULL] = dict(language="en", parent="en0", seed=SHUFFLE_SEED, attempts=attempts)
    return cases, entries, pilot_answers, archived


def answers(control, labels, stage):
    result = {}
    for label in labels:
        if label == NULL:
            continue
        if stage == "pilot":
            spec = control["pilot_answers"][label]["answer"]
            where = verify(spec)["path"]
        else:
            where = archive_path(control["cases"][label]["archived_answer"])
        raw = read(where)
        result[label] = {field: raw[field] if field in raw else raw["key"][field]
                         for field in ("q", "T", "plaintext")}
    return result
