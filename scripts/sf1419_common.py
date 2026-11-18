"""Replay and select from saved Noita practice certificates."""
import ast
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import cache
import gzip
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/selectfi_1419_20261118"
WORK = ROOT / "generated/sf1419"
ARCHIVE = ROOT / "generated/g38r1411/lb1394"
ASSETS = ARCHIVE / "generated/lb1394/assets"
GUARD = ROOT / "results/guard38_1404_20261118"
SELECT = ROOT / "results/select38_1403_20261118"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
LANE2 = ROOT.parent / "NoitaEyePuzzle-lane2"
FLOOR = -2.46
MARGIN = .00533242767891994
MIN_CORRECT = 1007
TOTAL = 1027
UNAVAILABLE = "unavailable"
RULES = ("R2", "C1", "C2", "C3")

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
for variable in ("TMPDIR", "TEMP", "TMP", "XDG_CACHE_HOME"):
    os.environ[variable] = str(WORK / "tmp")

import numpy as np

from lb1394_common import evaluate_witness, select_r2


def load(path):
    return json.loads(path.read_bytes())


def save(path, value):
    pending = WORK / (path.name + ".tmp")
    pending.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    pending.replace(path)


def checkpoint(label):
    start = load(RESULT / "START.json")["begin"]
    elapsed = (time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["uptime_raw"]
               + start["conservative_awake_seconds"])
    free = shutil.disk_usage(ROOT).free
    row = dict(label=label, utc=datetime.now(timezone.utc).isoformat(),
               conservative_awake_seconds=elapsed, free_bytes=free)
    with (WORK / "clock.jsonl").open("a") as log:
        log.write(json.dumps(row) + "\n")
    if elapsed >= 10800 or free < 6 * 2**30:
        raise RuntimeError(row)
    return row


@cache
def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(spec, path):
    assert (path.stat().st_size, digest(path)) == (spec["bytes"], spec["sha256"]), path
    return path


def records(path):
    with (gzip.open(path, "rb") if path.suffix == ".gz" else path.open("rb")) as stream:
        for line in stream:
            yield json.loads(line)


def definitions(filename, names, namespace):
    path = ROOT / "scripts" / filename
    tree = ast.parse(path.read_bytes(), str(path))
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names), filename
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


@cache
def model(language, order):
    name = f"{'lm' if order == 4 else 'S'}_{language}.bin"
    spec = next(s for s in load(SELECT / "SELECTION_FREEZE.json")["model_tables"]
                if Path(s["path"]).name == name)
    threshold = load(GUARD / "GUARD_THRESHOLDS.json")
    design = load(verify(threshold["design"], GUARD / "GUARD_DESIGNS.json"))
    guard_spec = next(item for item in design["model_pins"] if Path(item["path"]).name == name)
    assert spec == guard_spec, name
    return np.memmap(verify(spec, ASSETS / name), dtype="<f8", mode="r")


guard = definitions("gd1404_guard.py", {"features", "gram_indices", "allows"},
                    dict(np=np, ALPHABET=27, table=model, CANDIDATES=("worst_message",)))
w4_replay = definitions("w4x1414_common.py", {"physical"}, {})["physical"]
copy_check = definitions("cr1413_common.py", {"classes_match"}, {})["classes_match"]
bp_score = definitions("bp1400_run.py", {"scores"}, dict(np=np))["scores"]
legacy_parse = definitions("mc1383_run.py", {"parse"}, dict(P=Path))["parse"]
legacy_decrypt = definitions("tq1283_common.py", {"decrypt", "readers", "inverse"}, {})["decrypt"]


@cache
def floors():
    return load(verify(load(GUARD / "SELECTION.json")["thresholds"],
                       GUARD / "GUARD_THRESHOLDS.json"))["cutoffs"]["worst_message"]


def flat(witness):
    return bytes(itertools.chain.from_iterable(witness["plaintext"]))


def normalize(packet, language=None):
    return dict(packet, language=language or packet["language"],
                crib=[[None if x is None or x < 0 else x for x in line] for line in packet["crib"]])


def parse(path, bank=False):
    packet = legacy_parse(path)
    model_path = path.read_text().splitlines()[-5 if bank else -6]
    lang = Path(model_path).stem.removeprefix("lm_")
    assert lang in ("en", "fi"), (path, model_path)
    return normalize(packet, lang)


def replay(witness, packet, family, groups=()):
    if len(packet["ciphertext"]) != 9:
        raise ValueError("Use only full-size saved puzzle messages")
    if "q" in packet:
        assert all(known is None or known < 0 or known == actual
                   for known, actual in zip(packet["q"], witness["q"], strict=True))
    if "T" in packet:
        for supplied, actual in zip(packet["T"], witness["T"], strict=True):
            assert all(known is None or known < 0 or known == value
                       for known, value in zip(supplied, actual, strict=True))
    if family == "W4":
        text = w4_replay(witness, packet)
    else:
        old = dict(packet, crib=[[-1 if x is None else x for x in msg] for msg in packet["crib"]])
        text = evaluate_witness(witness, old)
        if groups:
            assert copy_check(witness["plaintext"], groups)
    assert len(text) == TOTAL
    return text


@dataclass
class Candidate:
    rank: int
    five: float
    four: float
    text_sha256: str
    witness: dict | None = field(repr=False)
    seconds: float | None = None
    text: bytes | None = field(init=False, repr=False)
    correct: int | None = None

    def __post_init__(self):
        self.text = flat(self.witness) if self.witness is not None else None
        if self.text is not None:
            assert hashlib.sha256(self.text).hexdigest() == self.text_sha256

    def meta(self):
        return dict(rank=self.rank, S=self.five, old4=self.four, text_sha256=self.text_sha256,
                    seconds=self.seconds)


def with_meta(meta, witness_rows):
    for row in meta:
        entry = witness_rows.get(row["rank"])
        witness = entry["witness"] if entry is not None else None
        if entry is not None:
            assert witness["S_unknown_mean"] == row["S"]
            assert entry["seconds"] == row["seconds"]
        yield Candidate(row["rank"], row["S"], row["old4"], row["text_sha256"], witness, row["seconds"])


def bp_candidates(entries, packet):
    texts = [flat(entry["witness"]) for entry in entries]
    matrix = np.frombuffer(b"".join(texts), np.uint8).reshape(-1, TOTAL)
    packet = dict(packet, lm_path=str(model(packet["language"], 4).filename))
    four = bp_score(matrix, packet, 4)
    return [Candidate(i, entry["witness"]["S_unknown_mean"], float(score),
                      hashlib.sha256(text).hexdigest(), entry["witness"], entry.get("seconds"))
            for i, (entry, text, score) in enumerate(zip(entries, texts, four, strict=True), 1)]


def features(candidate, packet):
    known = [[x is not None for x in line] for line in packet["crib"]]
    values = guard["features"](np.frombuffer(candidate.text, np.uint8), known,
                               packet["language"], ("worst_message",))
    assert math.isclose(values["four_gram"], candidate.four, rel_tol=0, abs_tol=1e-10)
    return values["worst_message"]


def diagnose(top):
    texts = [row.text for row in top]
    if not texts or any(text is None for text in texts):
        return None
    from collections import Counter
    consensus = [Counter(column).most_common(1)[0][0] for column in zip(*texts, strict=True)]
    distances = [sum(x != y for x, y in zip(text, consensus, strict=True)) for text in texts]
    index = distances.index(min(distances))
    chosen = top[index]
    spread = max(sum(x != y for x, y in zip(chosen.text, text, strict=True)) for text in texts)
    return dict(rank=chosen.rank, spread=spread, old4=chosen.four, spread_limit=20,
                spread_excess=max(0, spread - 20), floor_shortfall=max(0, FLOOR - chosen.four),
                consensus_ties=distances.count(distances[index]), top_rank=top[0].rank,
                top4=top[0].four, score_gap=top[0].five-top[1].five if len(top) > 1 else None)


def decide(rows, packet, *, first=True):
    if not rows:
        return dict.fromkeys(("R0", *RULES)), None
    ranked = sorted(rows, key=lambda row: (-row.five, row.rank))
    top = ranked[:20]
    r2 = None
    if all(row.text is not None for row in top):
        selected = select_r2([(row.meta(), row.text) for row in top])
        if selected is not None:
            r2 = next(row for row in top if row.rank == selected["rank"])
    elif any(row.four >= FLOOR for row in top):
        r2 = UNAVAILABLE
    r0 = ranked[0] if (ranked[0].four >= FLOOR and
                       (len(ranked) == 1 or ranked[0].five-ranked[1].five > MARGIN)) else None

    def guarded(candidate):
        if candidate is None or candidate.four < FLOOR:
            return None
        if candidate.text is None:
            return UNAVAILABLE
        worst = features(candidate, packet)
        return candidate if worst >= floors()[packet["language"]] else None

    c2 = guarded(r0)
    choices = dict(R2=r2, R0=r0, C1=c2 if r2 is None else r2, C2=c2)
    if first:
        choices["C3"] = guarded(min(rows, key=lambda row: row.rank))
    return choices, diagnose(top)


def returns(choices, packet, family, groups=()):
    verified = {}
    result = {}
    for rule, choice in choices.items():
        if choice is None or choice == UNAVAILABLE:
            result[rule] = dict(status="abstain" if choice is None else UNAVAILABLE)
            continue
        if choice.witness is None:
            result[rule] = dict(status=UNAVAILABLE, rank=choice.rank)
            continue
        if choice.rank not in verified:
            try:
                valid = replay(choice.witness, packet, family, groups) == choice.text
            except (AssertionError, ValueError):
                valid = False
            verified[choice.rank] = dict(status="return", rank=choice.rank,
                                         correct=choice.correct, reencrypted=valid,
                                         text_sha256=choice.text_sha256,
                                         false_accept=not valid or (choice.correct or 0) < MIN_CORRECT)
        result[rule] = verified[choice.rank]
    return result
