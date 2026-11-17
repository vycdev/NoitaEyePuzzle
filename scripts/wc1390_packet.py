"""Serialize extended cribs and independently verify L1249 puzzle witnesses."""
from copy import deepcopy
from dataclasses import dataclass
from itertools import chain
import json

from wc1390_run import BULK, FG_RECEIPTS, LANE1, ROOT, digest, load

ALPHABET = "abcdefghijklmnopqrstuvwxyz "
CASES = ("en1", "en0", "fi0", "fi1", "null_en0")
EL = ROOT / "generated/el1378"
EL_RECEIPTS = ROOT / "results/engladder_1378_20261117"
BF_RECEIPTS = ROOT / "results/blankbest_1374_20261117"


def checked(item, path=None):
    if path is None:
        path = ROOT / item["path"]
    actual = digest(path)
    assert all(actual[k] == item[k] for k in ("bytes", "sha256")), actual
    return actual


def pinned_input(path, directory):
    item = next(x for x in load(directory / "BULK_MANIFEST.json")["files"]
                if ROOT / x["path"] == path)
    checked(item, path)
    return path


def tables():
    freeze = load(FG_RECEIPTS / "GATE_FREEZE.json")
    paths = {}
    keys = [(lang, k) for k in (4, 5) for lang in ("en", "fi")]
    for key, item in zip(keys, freeze["tables"], strict=True):
        local = ROOT / item["path"]
        paths[key] = local if local.is_file() else LANE1 / item["path"]
    return paths


def packet_path(case):
    if case == "fi1":
        return pinned_input(ROOT / "generated/bfb1374/inputs/PILOT_fi1.txt", BF_RECEIPTS)
    name = "TOY" if case == "toy" else f"DECODE_{case}"
    return pinned_input(EL / "inputs" / f"{name}.txt", EL_RECEIPTS)


@dataclass
class Packet:
    cards: int
    alphabet: int
    support: int
    seed: int
    names: list
    rows: list
    states: int
    links: list
    observations: list
    blocked: list
    cipher: list
    crib: list
    language: str

    @property
    def readers(self):
        return [self.cards * x // self.alphabet for x in range(self.alphabet)]

    def prefixes(self):
        prefixes = []
        for row in self.crib:
            end = next((i for i, x in enumerate(row) if x == -1), len(row))
            assert all(x == -1 for x in row[end:])
            prefixes.append(tuple(row[:end]))
        return prefixes

    def extended(self, boundary, suffix):
        result = deepcopy(self)
        graph = {(state, letter): child for state, child, letter in self.links}
        prefix = self.prefixes()[boundary]
        start = len(prefix)
        assert suffix and start + len(suffix) <= len(self.crib[boundary])
        state = 0
        obs = {tuple(row) for row in self.observations}
        for pos, letter in enumerate(prefix + tuple(suffix)):
            observed = (state, self.readers[letter], self.cipher[boundary][pos])
            if pos < start:
                assert observed in obs
            else:
                result.crib[boundary][pos] = letter
                if observed not in obs:
                    result.observations.append(observed)
                    obs.add(observed)
            if pos + 1 == start + len(suffix):
                break
            edge = state, letter
            if edge not in graph:
                assert pos >= start - 1
                graph[edge] = result.states
                result.links.append((state, result.states, letter))
                result.states += 1
            state = graph[edge]
        return result

    def write(self, tag, cap, *, width=20000, experiment="frequent"):
        path = BULK / f"{tag}.txt"
        lm = tables()
        lines = [[self.cards, self.alphabet, self.support, cap, 0, self.seed, 0],
                 self.names, *self.rows,
                 [self.states, len(self.links), len(self.observations)],
                 *self.links, *self.observations, [len(self.blocked), *self.blocked],
                 [len(self.cipher)]]
        lines.extend([len(ct), *ct, *cr] for ct, cr in zip(self.cipher, self.crib, strict=True))
        lines.extend([[lm[self.language, 4], 0, "-", lm[self.language, 5], width],
                      ["-", 0, experiment]])
        path.write_text("".join(" ".join(map(str, row)) + "\n" for row in lines))
        return path


def read_packet(case):
    tokens = iter(packet_path(case).read_text().split())

    def ints(count):
        return [int(next(tokens)) for _ in range(count)]

    cards, alphabet, support = ints(3)
    float(next(tokens))
    _, seed, _ = ints(3)
    names = ints(cards)
    rows = [ints(cards) for _ in range(alphabet)]
    states, edges, observations = ints(3)
    links = [ints(3) for _ in range(edges)]
    obs = [ints(3) for _ in range(observations)]
    blocked = ints(int(next(tokens)))
    cipher = []
    crib = []
    for _ in range(int(next(tokens))):
        size = int(next(tokens))
        cipher.append(ints(size))
        crib.append(ints(size))
    language = "fi" if case.startswith("fi") else "en"
    packet = Packet(cards, alphabet, support, seed, names, rows, states, links,
                    obs, blocked, cipher, crib, language)
    if case != "toy":
        framing = load(FG_RECEIPTS / "GATE_FREEZE.json")["plant_protocol"]
        assert (cards, alphabet, support) == (29, 27, 4)
        assert list(map(len, cipher)) == framing["lengths"]
        assert list(map(len, packet.prefixes())) == framing["known_prefixes"]
        assert packet.readers == framing["readers"]
        assert not blocked and all(card == -1 for card in names)
        assert all(cell == -1 for row in rows[1:] for cell in row)
    return packet


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def truth(case):
    tag = "TOY_PLANTED_ROWS" if case == "toy" else f"ROUND_{case}"
    path = pinned_input(EL / "outputs" / f"{tag}.json.texts.jsonl", EL_RECEIPTS)
    witnesses = records(path)
    assert len(witnesses) == 1
    return witnesses[0]["witness"]


def row_legal(row, letter, packet):
    n, readers = packet.cards, packet.readers
    if sorted(row) != list(range(n)) or (letter == 0 and row != list(range(n))):
        return False
    remaining = set(range(n))
    cycles = 0
    while remaining:
        r = next(iter(remaining))
        cycles += 1
        while r in remaining:
            remaining.remove(r)
            r = row[r]
    return n - cycles in (0, 2) and all((row[r] + 1) % n != readers[letter] for r in readers)


def verify(witness, packet):
    n, readers = packet.cards, packet.readers
    q, rows, text = (witness[key] for key in ("q", "T", "plaintext"))
    assert sorted(q) == list(range(n)) and len(rows) == len(readers)
    assert all(row_legal(row, x, packet) for x, row in enumerate(rows))
    for supplied, taken in zip([packet.names, *packet.rows], [q, *rows], strict=True):
        assert all(x < 0 or x == y for x, y in zip(supplied, taken, strict=True))
    pull = [[(r + 1) % n for r in row] for row in rows]
    push = [[row.index(r) for r in range(n)] for row in pull]
    for ct, cr, body in zip(packet.cipher, packet.crib, text, strict=True):
        deck = q[:]
        loc = [q.index(card) for card in range(n)]
        for g, c, x in zip(ct, cr, body, strict=True):
            assert 0 <= x < packet.alphabet
            assert c < 0 or c == x
            assert deck[readers[x]] == g and loc[g] == readers[x]
            deck = [deck[r] for r in pull[x]]
            loc = [push[x][r] for r in loc]


def packed(text):
    return bytes(chain.from_iterable(text))
