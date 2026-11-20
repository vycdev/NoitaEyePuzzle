"""Prepare the 2/5 practice prefixes using only explicitly opened puzzle inputs."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import shutil
import subprocess

from kn25_1493_watch import Job, OUT, WORK
from lb1394_common import LENGTHS, READERS
from sc1409_replay_io import native_input, parse, pin, read, verify, write

PILOT = ("dev_EN_a", "dev_fi0")
DEV = ("dev_EN_c", "opened_fi0", "dev_en1", "opened_fi1")
NULL = "null_en"
PANEL = (*PILOT, *DEV, NULL)
PREFIXES = tuple(round(Fraction(2, 5) * n) for n in LENGTHS)
TOTAL = sum(LENGTHS)
MINIMUM = (98 * TOTAL + 99) // 100
OLD_INTAKE = Path("results/frontier38_1477_20261119/OPENED_INTAKE.json")
TYPEPROBE = Path("results/typeprobe38_1488_20261120")
DEV_ANSWERS = Path("results/pass716to38_1436_20261118/STAGE0_PRACTICE.json")
OPENED_SEEDS = Path("results/freshgate38_1438_20261118/GENERATION_FREEZE.json")
OLD_EAGER = Path("results/eplus38_1490_20261120")
LANE1 = Path.cwd().with_name("NoitaEyePuzzle")


def historical(spec):
    path = Path(spec["path"])
    if not path.is_file():
        path = LANE1 / path
    return Path(verify(dict(spec, path=str(path)))["path"])


def assets():
    ref = read(TYPEPROBE / "PINS.json")
    specs = [item for item in ref["dependencies"] if "/assets/" in item["path"]]
    assert len(specs) == 4
    folder = WORK / "assets"
    folder.mkdir(exist_ok=True)
    result = []
    for spec in specs:
        src = historical(spec)
        dest = folder / src.name
        if not dest.exists():
            shutil.copyfile(src, dest)
        result.append(verify(dict(spec, path=str(dest))))
    return result


def root_exporter():
    specs = read(TYPEPROBE / "PINS.json")
    source = historical(specs["root_source"])
    original = historical(specs["root_binary"])
    binary = WORK / "root_export"
    if not binary.exists():
        shutil.copy2(original, binary)
    verify(dict(specs["root_binary"], path=str(binary)))
    return binary, dict(source=pin(source), binary=pin(binary))


def reframe(text):
    assert tuple(map(len, text)) == LENGTHS
    return [row[:n] + [None] * (len(row) - n) for row, n in zip(text, PREFIXES, strict=True)]


def serialize(label, case, binary):
    folder = WORK / "inputs"
    packet, prefix, root = (folder / f"{label}.{suffix}" for suffix in ("txt", "root.txt", "root.json"))
    native_input(case, packet, 1200)
    assert parse(packet) == case
    trimmed = replace(case, crib=[line[:n] for line, n in zip(case.crib, PREFIXES, strict=True)],
                      ciphertext=[line[:n] for line, n in zip(case.ciphertext, PREFIXES, strict=True)])
    native_input(trimmed, prefix, 90)
    job = Job("root_" + label, 90, lambda _: [binary, prefix, root, "root"])
    return dict(packet=pin(packet), root_input=pin(prefix), root_path=str(root)), job


def adapted_answer(label, case):
    from ds1484_packets import decrypt, replay
    if label.startswith("dev_"):
        spec = read(DEV_ANSWERS)["cases"][label.removeprefix("dev_")]["witness"]
        raw = read(historical(spec))
        key = dict(raw.get("key", raw), plaintext=raw["plaintext"])
        provenance = dict(witness=spec, receipt=pin(DEV_ANSWERS))
    else:
        from lf1458_family import make_context
        row = next(row for row in read(OPENED_SEEDS)["cases"] if row["case"] == label.removeprefix("opened_"))
        key, rejected = make_context(case.readers)["keygen"](row["key_seed"], case.n)
        key["plaintext"] = decrypt(case.ciphertext, key["q"], key["T"], case.readers, case.crib)
        provenance = dict(key_seed=row["key_seed"], rejected_rows=rejected, receipt=pin(OPENED_SEEDS))
    key = {name: key[name] for name in ("q", "T", "plaintext")}
    assert len(replay(case.packet(), key)) == TOTAL
    return key, provenance


def prepare():
    from ds1484_packets import replay
    from fg1389_run import match_null

    intake = read(OLD_INTAKE)
    cases, entries, answers = {}, {}, {}
    for label in (*PILOT, *DEV):
        prior = intake[label]["input"]
        original = parse(historical(prior))
        assert (original.n, original.a, tuple(original.readers), original.names) == (29, 27, READERS, {})
        assert original.moves in ({}, {0: list(range(29))})
        language = Path(original.lm).stem.removeprefix("lm_")
        assert language in {"en", "fi"}
        key, provenance = adapted_answer(label, original)
        case = replace(original, crib=reframe(key["plaintext"]), lm=str(WORK / "assets" / f"lm_{language}.bin"),
                       source_model=str(WORK / "assets" / f"S_{language}.bin"))
        assert len(replay(case.packet(), key)) == TOTAL
        assert all(line[:sum(x is not None for x in line)] == new[:sum(x is not None for x in line)]
                   for line, new in zip(original.crib, case.crib, strict=True))
        path = WORK / "answers" / f"{label}.json"
        write(path, key)
        answers[label] = dict(answer=pin(path), provenance=provenance)
        cases[label] = case
        entries[label] = dict(previous=prior, language=language)
    parent = DEV[0]
    null, attempts = match_null(cases[parent].packet(), 1493)
    cases[NULL] = replace(cases[parent], ciphertext=null["ciphertext"])
    entries[NULL] = dict(parent=parent, language="en", seed=1493, attempts=attempts)
    return cases, entries, answers
