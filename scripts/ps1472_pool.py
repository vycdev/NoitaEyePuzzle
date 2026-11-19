"""Physical replay, language scoring and the unchanged C1 decision."""
from collections import Counter
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import islice
from pathlib import Path

import numpy as np

from lb1394_common import FLOOR, LENGTHS, select_r2
from ps1472_runtime import ROOT, ensure, load
from sc1409_replay_io import parse
from se1468_grade import MARGIN
from se1468_packets import replay
from sg1470_common import ASSETS

TOTAL = 1027
MINIMUM = 1007
GUARDS = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"


def packet_from(path, readers=None):
    if path.suffix == ".txt":
        case = parse(path)
        packet = case.packet()
        lm = case.lm
        for name in ("names", "moves"):
            ensure(not getattr(case, name) or (name == "moves" and getattr(case, name) == {0: list(range(29))}),
                   f"Unexpected supplied key component: {path}")
    else:
        row = load(path)
        packet = {key: row[key] for key in ("n", "a", "ciphertext", "crib")}
        packet["readers"] = row["sites"]
        lm = row["lm"]
        ensure(row["names"] == [] and row["moves"] == [[0, list(range(29))]],
               f"Unexpected supplied key component: {path}")
    if readers is not None:
        packet["readers"] = readers
    packet["language"] = Path(lm).stem.removeprefix("lm_")
    validate_packet(packet)
    return packet


def validate_packet(packet):
    crib, ciphertext = packet["crib"], packet["ciphertext"]
    ensure((packet["n"], packet["a"]) == (29, 27)
           and len(set(packet["readers"])) == len(packet["readers"]) == 27
           and all(0 <= value < 29 for value in packet["readers"])
           and tuple(map(len, ciphertext)) == tuple(map(len, crib)) == LENGTHS
           and all(0 <= x < 29 for line in ciphertext for x in line)
           and all(x is None or 0 <= x < 27 for line in crib for x in line),
           "Unexpected puzzle framing or alphabet")


def physical_batch(packet, witnesses):
    """Push the physical deck through each message and check every recorded read."""
    n, a = packet["n"], packet["a"]
    sites = np.arange(n)
    readers = np.asarray(packet["readers"])
    reset = np.array([key["q"] for key in witnesses], dtype=np.int64)
    moves = np.array([key["T"] for key in witnesses], dtype=np.int64)
    indices = np.arange(len(witnesses))
    ensure(reset.shape == (len(witnesses), n) and moves.shape == (len(witnesses), a, n)
           and np.all(np.sort(reset, axis=-1) == sites)
           and np.all(np.sort(moves, axis=-1) == sites)
           and np.all(moves[:, 0] == sites), "Illegal key permutation")
    support = np.count_nonzero(moves != sites, axis=-1)
    squared = np.take_along_axis(moves, moves, axis=-1)
    ensure(np.all(np.isin(support, [0, 3, 4]))
           and np.all((support != 4) | np.all(squared == sites, axis=-1)), "Illegal move support")
    source_slots = (moves + 1) % n
    targets = np.full(n, -1)
    targets[readers] = np.arange(a)
    ensure(np.all(targets[source_slots[:, :, readers]] != np.arange(a)[None, :, None]),
           "Illegal adjacent-repeat move")
    text = np.asarray([[x for line in key["plaintext"] for x in line] for key in witnesses], dtype=np.int64)
    ensure(text.shape == (len(witnesses), TOTAL) and np.all((0 <= text) & (text < a))
           and all(tuple(map(len, key["plaintext"])) == LENGTHS for key in witnesses),
           "Unexpected certificate plaintext dimensions")
    offset = 0
    for cipher, known in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = reset
        for column, (symbol, given) in enumerate(zip(cipher, known, strict=True), offset):
            letters = text[:, column]
            ensure((given is None or np.all(letters == given))
                   and np.all(deck[indices, readers[letters]] == symbol), "Nine-message replay failed")
            deck = deck[indices[:, None], source_slots[indices, letters]]
        offset += len(cipher)
    return text.astype(np.uint8)


@cache
def table(language, order):
    stem = "lm" if order == 4 else "S"
    return np.memmap(ASSETS / f"{stem}_{language}.bin", dtype="<f8", mode="r")


def scores(packet, texts, order):
    """Sum left to right in the frozen score's addition order."""
    values = table(packet["language"], order)
    n = len(texts)
    score = np.zeros(n)
    means = []
    offset = count = 0
    carry = 27 ** order
    prefixes = [sum(27 ** j for j in range(1, i + 1)) for i in range(order)]
    for crib in packet["crib"]:
        code = np.zeros(n, dtype=np.int64)
        total = np.zeros(n)
        size = 0
        for i, known in enumerate(crib):
            code = (code * 27 + texts[:, offset + i]) % carry
            if known is None:
                terms = values[prefixes[min(i, order - 1)] + code]
                score += terms
                total += terms
                size += 1
        ensure(size > 0, "Every message needs at least one concealed letter")
        means.append(total / size)
        offset += len(crib)
        count += size
    return score / count, np.column_stack(means)


@dataclass
class Pool:
    packet: dict
    texts: np.ndarray
    old4: np.ndarray
    message4: np.ndarray
    s5: np.ndarray
    records: list

    def subset(self, mask):
        return Pool(self.packet, self.texts[mask], self.old4[mask], self.message4[mask], self.s5[mask],
                    [row for row, keep in zip(self.records, mask, strict=True) if keep])

    def c1(self):
        if not self.records:
            return None, None
        order = np.argsort(-self.s5, kind="stable")[:20]
        entries = [(dict(index=int(i), old4=float(self.old4[i])), bytes(self.texts[i])) for i in order]
        r2 = select_r2(entries)
        if r2 is not None:
            return r2["index"], "R2"
        first = int(order[0])
        floor = load(GUARDS)["cutoffs"]["worst_message"][self.packet["language"]]
        if (self.old4[first] >= FLOOR and self.message4[first].min() >= floor
                and (len(order) == 1 or self.s5[first] - self.s5[order[1]] > MARGIN)):
            return first, "guarded R0"
        return None, None

    def grade(self, index, truth):
        if index is None:
            return None
        record = self.records[index]
        residuals = None if truth is None else np.flatnonzero(self.texts[index] != truth).tolist()
        return dict(record, correct=None if residuals is None else TOTAL - len(residuals),
                    residual_positions=residuals, reencrypted_messages=9)


def build_pool(packet, records, truth=None):
    """Store answer-free arrays by encounter order, preserving recorded score bytes."""
    all_texts, log = [], []
    group = iter(records)
    physical_replays = 0
    while block := list(islice(group, 256)):
        keys = [record["witness"] for record in block]
        text = physical_batch(packet, keys)
        physical_replays += len(keys)
        if not all_texts:
            ensure(bytes(text[0]) == replay(packet, keys[0]), "Independent physical replayers disagree")
        for index, record in enumerate(block):
            digest = sha256(bytes(text[index])).hexdigest()
            ensure(digest == record["text_sha256"], f"Certificate hash changed at {len(log)+index+1}")
        all_texts.append(text)
        log.extend({k: value for k, value in record.items() if k != "witness"} for record in block)
    text = np.concatenate(all_texts) if all_texts else np.empty((0, TOTAL), dtype=np.uint8)
    old4, message4 = scores(packet, text, 4)
    s5, _ = scores(packet, text, 5)
    if log and "worst" in log[0]:
        ensure(all(abs(record["worst"] - computed) < 1e-10
                   for record, computed in zip(log, message4.min(axis=1), strict=True)),
               "Archived worst-message score differs")
    for key, computed in (("old4", old4), ("S", s5)):
        for i, record in enumerate(log):
            if key in record:
                ensure(abs(record[key] - computed[i]) < 1e-10, f"Archived {key} differs at ordinal {i+1}")
                computed[i] = record[key]
            else:
                record[key] = float(computed[i])
    decoded = None if truth is None else np.frombuffer(replay(packet, truth), dtype=np.uint8)
    ensure(len({row["text_sha256"] for row in log}) == len(log), "Pool contains duplicate text")
    return Pool(packet, text, old4, message4, s5, log), decoded, physical_replays


def union_entries(groups):
    """Give the first sighting precedence and retain the sources in encounter order."""
    distinct = {}
    replayable = {}
    metadata_only = set()
    for name, entries in groups:
        for entry in entries:
            digest = entry["text_sha256"]
            sources = distinct.setdefault(digest, [])
            if name not in sources:
                sources.append(name)
            if entry["witness"] is not None:
                replayable.setdefault(digest, entry)
            else:
                metadata_only.add(digest)
    missing = len(metadata_only - replayable.keys())
    return [
        dict(replayable[digest], rank=i, sources=sources)
        for i, (digest, sources) in enumerate(distinct.items(), 1) if digest in replayable
    ], missing


def counts_by_accuracy(pool, truth):
    return np.count_nonzero(pool.texts == truth, axis=1) if truth is not None else np.zeros(len(pool.records), dtype=int)
