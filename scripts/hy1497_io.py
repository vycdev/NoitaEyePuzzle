"""Input parsing and independent physical replay for synthetic SATMOVE83."""
from dataclasses import dataclass
from hashlib import file_digest, sha256
import json
from pathlib import Path

from hy1497_physical import decrypt, physical, read_jsonl

WORK = Path("generated/sc1409")
OUT = Path("results/clause716_1409_20261118")
MV = Path("generated/mv1401")
MB = Path("generated/mb1405")
MR = Path("results/move83_1401_20261118")
BR = Path("results/move83b_1405_20261118")
SOURCE = {"toy": MB / "inputs/toy.txt",
          "en": MB / "inputs/pilot_en9.txt",
          "fi": MB / "inputs/check_fi9.txt",
          "deranged": MB / "inputs/deranged.txt",
          "prefix29": MV / "inputs/prefix29.txt"}


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    path = Path(path)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n")
    temp.replace(path)


def pin(path):
    original = Path(path)
    with original.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return dict(path=str(original), bytes=original.stat().st_size, sha256=digest)


def verify(item):
    observed = pin(item["path"])
    assert all(observed[field] == item[field] for field in ("bytes", "sha256")), item
    return observed


@dataclass
class Case:
    n: int
    a: int
    names: dict
    moves: dict
    ciphertext: list
    crib: list
    lm: str
    source_model: str

    @property
    def readers(self):
        if (self.n, self.a) == (83, 27):
            return [3 * x for x in range(self.a)]
        return [self.n * x // self.a for x in range(self.a)]

    def packet(self):
        return dict(n=self.n, a=self.a, readers=self.readers, ciphertext=self.ciphertext,
                    crib=self.crib)


def parse(path):
    tokens = iter(Path(path).read_text().split())

    def take(count):
        return [int(next(tokens)) for _ in range(count)]

    n, a, support, *_ = take(7)
    assert support == 4
    names = {i: g for i, g in enumerate(take(n)) if g >= 0}
    moves = {}
    for x in range(a):
        row = take(n)
        if min(row) >= 0:
            moves[x] = row
        else:
            assert max(row) == -1
    _, edges, observations = take(3)
    take(3 * (edges + observations))
    take(take(1)[0])
    ciphertext, crib = [], []
    for _ in range(take(1)[0]):
        size = take(1)[0]
        ciphertext.append(take(size))
        crib.append([x if x >= 0 else None for x in take(size)])
    lm, _, bank, source_model, _, _, _, mode = [next(tokens) for _ in range(8)]
    assert bank == "-" and mode == "frequent"
    if next(tokens, None) == "names":
        for _ in range(take(1)[0]):
            slot, glyph = take(2)
            assert slot not in names
            names[slot] = glyph
    assert next(tokens, None) is None
    return Case(n, a, names, moves, ciphertext, crib, lm, source_model)


def native_input(case, path, cap, stop_first=True):
    """Serialize the MOVE83 full-text trie without any answer annotations."""
    prefixes = {(): 0}
    edges, observations = [], []
    for cipher, text in zip(case.ciphertext, case.crib, strict=True):
        prefix = ()
        for time, (glyph, letter) in enumerate(zip(cipher, text, strict=True)):
            if letter is None:
                break
            observations.append((prefixes[prefix], case.readers[letter], glyph))
            if time + 1 < len(text):
                child = prefix + (letter,)
                if child not in prefixes:
                    prefixes[child] = len(prefixes)
                    edges.append((prefixes[prefix], prefixes[child], letter))
                prefix = child
    rows = [[case.n, case.a, 4, cap, int(stop_first), 1350, 0], [-1] * case.n]
    rows += [case.moves.get(x, [-1] * case.n) for x in range(case.a)]
    rows += [[len(prefixes), len(edges), len(observations)], *edges, *observations,
             [0], [len(case.ciphertext)]]
    for cipher, text in zip(case.ciphertext, case.crib, strict=True):
        rows.append([len(cipher), *cipher, *[-1 if x is None else x for x in text]])
    lines = [" ".join(map(str, row)) for row in rows]
    lines += [case.lm, "0", "-", case.source_model, "20000", "- 0 frequent",
              f"names {len(case.names)}"]
    lines += [f"{slot} {glyph}" for slot, glyph in sorted(case.names.items())]
    Path(path).write_text("\n".join(lines) + "\n")


def text_hash(text):
    return sha256(bytes(x for row in text for x in row)).hexdigest()


def grade(case, key, truth=None):
    text = decrypt(case.packet(), key["q"], key["T"])
    if "plaintext" in key:
        assert key["plaintext"] == text
    physical(case.packet(), key, text, case.names, case.moves)
    total = sum(map(len, case.ciphertext))
    correct = None
    if truth is not None:
        correct = sum(x == y for body, target in zip(text, truth, strict=True)
                      for x, y in zip(body, target, strict=True))
    return dict(correct=correct, total=total, reencrypted=len(text), text_sha256=text_hash(text))


def native_keys(path):
    return [row["witness"] for row in read_jsonl(Path(str(path) + ".texts.jsonl"))]
