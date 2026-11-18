"""Run the frozen chronological one-suffix search in a supervised Python child."""
import ctypes
from pathlib import Path
from random import Random
import sys

from lr1434_score import Model
from nm1399_run import physical
from sc1409_replay_io import parse, pin, read, text_hash, write
from ts1437_pins import WORK, supervisor

LIBRARY = WORK / "stock/tail.dylib"
WIDTHS = (16, 32)
MESSAGES = 3
SEED = 1437
SPAN_SECONDS = 120
FILLINGS = 2000
PILOT_SECONDS = 300
REPAIR_SECONDS = 1200
POOL_SECONDS = 1800
awake = supervisor.awake


def hidden_start(crib):
    start = crib.index(None) if None in crib else len(crib)
    assert all(value is None for value in crib[start:]), "a known letter interrupts the hidden suffix"
    return start


def key_domains(case, root=None):
    size = case.n
    if root is None:
        masks = [(1 << size) - 1] * ((case.a + 1) * size)
    else:
        assert root["status"] == "ROOT_COMPLETE"
        masks = root["root_domains"][:(case.a + 1) * size]
        assert len(masks) == (case.a + 1) * size
    for letter, reader in enumerate(case.readers):
        for next_reader in case.readers:
            masks[letter * size + next_reader] &= ~(1 << reader)
    for letter, row in case.moves.items():
        for site, previous in enumerate(row):
            masks[letter * size + site] &= 1 << ((previous + 1) % size)
    for slot, glyph in case.names.items():
        masks[case.a * size + slot] &= 1 << glyph
    assert all(masks)
    return masks


class Search:
    def __init__(self, case, model, root=None):
        self.case = case
        self.model = model
        self.masks = key_domains(case, root)
        self.library = ctypes.CDLL(str(LIBRARY.resolve()))
        self.native = self.library.ts1437_fill
        self.native.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
                                ctypes.c_void_p, ctypes.c_double, ctypes.c_int]
        self.native.restype = ctypes.c_int

    def span(self, key, message, start, stem, deadline, masks=None, forced_tail=()):
        case, text = self.case, key["plaintext"]
        assert hidden_start(case.crib[message]) <= start < len(text[message])
        data = [case.n, case.a, len(text), message, start, *case.readers, *key["q"]]
        for row in key["T"]:
            data.extend(row)
        for cipher, plain, hidden in zip(case.ciphertext, text, self.model.hidden, strict=True):
            positions = set(hidden)
            data.extend([len(cipher), *cipher, *plain,
                         *(int(i in positions) for i in range(len(cipher)))])
        input_file, output, fills = (stem.with_suffix(suffix)
                                     for suffix in (".input", ".native.json", ".fillings"))
        data.extend((len(forced_tail), *forced_tail))
        data.extend(self.masks if masks is None else masks)
        input_file.write_text(" ".join(map(str, data)))
        seconds = min(deadline, awake() + SPAN_SECONDS)
        ret = self.native(bytes(input_file), bytes(output), bytes(fills),
                          self.model.tables[5].ctypes.data, seconds, FILLINGS)
        if ret:
            raise RuntimeError(f"native span returned {ret}: {output.read_text()}")
        summary = read(output)
        rows = summary.pop("T")
        names = summary.pop("q")
        line = summary.pop("line")
        assert summary["elapsed"] >= 0
        assert line[:start] == text[message][:start]
        updated = list(text)
        updated[message] = line
        witness = dict(q=names, T=rows, plaintext=updated)
        physical(case.packet(), witness, updated, case.names, case.moves)
        assert self.model.score(updated) == summary["best_S"], "R2 score differs from native"
        summary.update(log=pin(fills), native=pin(output), input=pin(input_file))
        return witness, summary

    def ranking(self, key, random=None):
        rows = []
        for message, (line, hidden) in enumerate(zip(key["plaintext"], self.model.hidden, strict=True)):
            if hidden:
                terms = self.model.terms(line, 5)
                rows.append((sum(terms[i] for i in hidden) / len(hidden), message))
        if random is not None:
            return random.sample([message for _, message in rows], min(MESSAGES, len(rows)))
        return [message for _, message in sorted(rows)[:MESSAGES]]


def run_case(packet, root_file, seed_file, mode, tag, deadline):
    case = parse(packet)
    start_key = read(seed_file)["witness"]
    physical(case.packet(), start_key, start_key["plaintext"], case.names, case.moves)
    model = Model(case)
    search = Search(case, model, read(root_file))
    started = awake()
    score = model.score(start_key["plaintext"])
    incumbent = start_key
    rng = Random(SEED) if mode == "RANDOM" else None
    output = WORK / "outputs" / f"{tag}.json"
    logs = WORK / "outputs" / tag
    logs.mkdir(exist_ok=True)
    row = dict(status="RUNNING", mode=mode, tag=tag, start_S=score,
               start_sha256=text_hash(start_key["plaintext"]), spans=[], passes=[])
    active = None

    def snapshot():
        write(output, row | dict(witness=incumbent, final_S=score,
                                 active=active, elapsed=awake()-started))

    snapshot()
    while awake() < deadline:
        previous = score
        order = search.ranking(incumbent, rng)
        row["passes"].append([m+1 for m in order])
        for message in order:
            line = incumbent["plaintext"][message]
            hidden = hidden_start(case.crib[message])
            starts = dict.fromkeys([*(max(hidden, len(line)-width) for width in WIDTHS), hidden])
            for start in starts:
                if awake() >= deadline:
                    break
                active = dict(number=len(row["spans"])+1, sweep=len(row["passes"]),
                              message=message+1, start_index=start, size=len(line)-start,
                              whole=start == hidden, start_S=score)
                snapshot()
                stem = logs / f"span_{active['number']:03d}"
                candidate, stats = search.span(incumbent, message, start, stem, deadline)
                assert stats["stop"] != "INCONSISTENT_FIXED", "legal incumbent vanished from fixed scope"
                accepted = stats["best_S"] > score
                if accepted:
                    incumbent = candidate
                    score = stats["best_S"]
                row["spans"].append(active | stats | {"accepted": accepted})
                active = None
                snapshot()
            if awake() >= deadline:
                break
        if score == previous:
            row["status"] = "CASE_TIME" if awake() >= deadline else "NO_IMPROVEMENT"
            break
    if row["status"] == "RUNNING":
        row["status"] = "CASE_TIME"
    snapshot()


if __name__ == "__main__":
    packet, root, seed, mode, tag, end = sys.argv[1:]
    run_case(packet, root, seed, mode, tag, float(end))
