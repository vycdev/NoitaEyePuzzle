"""Exact practice-pool projection and bounded-batch evaluation of the frozen selector."""

from collections.abc import Iterable
from hashlib import sha256
from itertools import islice
from pathlib import Path
import pickle
from struct import Struct

import numpy as np

from fm1577_common import awake
from ore1638_checks import legal_witness
from ps1648_selector import ALPHABET, ORDERS, Profile
from sr1652_rule import candidate_score, suffix_scores

BATCH = 8192


class PoolTimeout(TimeoutError):
    pass


def check_time(stop):
    if awake() >= stop:
        raise PoolTimeout


class Readings:
    """Intern exact body tails. A sequence of body IDs is an injective reading key.

    Python dictionaries resolve hash collisions by comparing the actual bytes.
    Store supplied prefixes once and only one copy of a shared body tail. Each
    row witness records at most four changed sites per free move. The score
    pass takes bounded batches from this index without enumerating keys again.
    """

    def __init__(self, packet):
        self.prefixes = tuple(bytes(line[:line.index(None)] if None in line else line)
                              for line in packet["crib"])
        self.lengths = tuple(map(len, packet["crib"]))
        self.bodies = [{} for _ in self.lengths]
        self.entries = {}
        self.other_witnesses = {}
        self.indices = Struct("<" + "I" * len(self.bodies))
        self.stock_size = None
        self.scoring_fixed = None

    def __getstate__(self):
        return {key: value for key, value in vars(self).items() if key != "indices"}

    def __setstate__(self, state):
        vars(self).update(state)
        self.indices = Struct("<" + "I" * len(self.bodies))

    def __len__(self):
        return len(self.entries)

    def signature(self, reading, add=False):
        codes = []
        for line, prefix, length, table in zip(reading, self.prefixes, self.lengths,
                                               self.bodies, strict=True):
            if len(line) != length or not line.startswith(prefix):
                if not add:
                    return None
                raise ValueError("Reading violates the supplied crop")
            tail = line[len(prefix):]
            code = table.setdefault(tail, len(table)) if add else table.get(tail)
            if code is None:
                return None
            codes.append(code)
        return self.indices.pack(*codes)

    def __contains__(self, reading):
        return self.signature(reading) in self.entries

    @staticmethod
    def encode(moves):
        code = bytearray()
        for row, replacement in moves:
            arcs = bytes(value for dest, src in enumerate(replacement) if dest != src
                         for value in (dest, src))
            code.extend((row, len(arcs)))
            code.extend(arcs)
        return bytes(code)

    def __setitem__(self, reading, moves):
        self.add(reading, self.encode(moves))

    def add(self, reading, code, *, latest=False):
        signature = self.signature(reading, add=True)
        if signature not in self.entries:
            self.entries[signature] = code
            return True
        if latest:
            if self.entries[signature] == code:
                self.other_witnesses.pop(signature, None)
            else:
                self.other_witnesses[signature] = code
        return False

    def candidate(self, packet, key, signature, tails, latest):
        code = self.other_witnesses.get(signature, self.entries[signature]) if latest else self.entries[signature]
        rows = key["T"].copy()
        cursor = 0
        while cursor < len(code):
            row, width = code[cursor:cursor + 2]
            cursor += 2
            changed = list(range(packet["n"]))
            for dest, src in zip(code[cursor:cursor+width:2], code[cursor+1:cursor+width:2], strict=True):
                changed[dest] = src
            rows[row] = changed
            cursor += width
        text = [list(prefix + tails[b][value]) for b, (prefix, value)
                in enumerate(zip(self.prefixes, self.indices.unpack(signature), strict=True))]
        candidate = dict(q=key["q"], T=rows, plaintext=text)
        assert legal_witness(packet, candidate) == len(self.lengths)
        return candidate

    def save(self, path):
        with path.open("wb") as stream:
            pickle.dump(self, stream, protocol=5)

    @classmethod
    def load(cls, path):
        # Only run-local indexes written by save() are loaded.
        with path.open("rb") as stream:
            pool = pickle.load(stream)
        assert isinstance(pool, cls)
        return pool


def score_pool(pool, model, packet, key, fixed, stop, *, latest=False):
    count = len(pool)
    if not count:
        empty = Profile(0, 0, 0, None, None, None, None, None, None, 0)
        return ({str(o): dict(evidence=empty.evidence(), best=None, sha256=None) for o in ORDERS},
                dict(best_score=None, eligible=None))
    tails = [list(table) for table in pool.bodies]
    layouts = []
    opened = [b for b, line in enumerate(fixed) if None in line]
    for prefix, length, options, crib in zip(pool.prefixes, pool.lengths, tails, packet["crib"], strict=True):
        check_time(stop)
        matrix = np.frombuffer(b"".join(options), dtype=np.uint8).reshape(len(options), length - len(prefix))
        variable = np.zeros(length, dtype=bool)
        # Compare each interned body once, independent of how many full readings use it.
        for start in range(0, len(matrix), BATCH):
            check_time(stop)
            variable[len(prefix):] |= (matrix[start:start + BATCH] != matrix[0]).any(axis=0)
        known = np.array([x is not None for x in crib])
        positions = {}
        for order in ORDERS:
            effects = np.zeros(length, dtype=bool)
            for delta in range(min(order, length)):
                effects[delta:] |= variable[:length-delta]
            positions[order] = [int(i) for i in np.flatnonzero(effects & ~known) if i >= order - 1]
        layouts.append((prefix, matrix, variable, positions))
    variable = sum(int(body[2].sum()) for body in layouts)
    scored = {o: sum(len(body[3][o]) for body in layouts) for o in ORDERS}
    values = {o: np.empty(count, dtype=np.float64) for o in ORDERS if scored[o] and count > 1}
    best = {o: (-np.inf, None) for o in values}
    absolute_best = -np.inf
    iterator = iter(pool.entries)
    position = 0
    while signatures := list(islice(iterator, BATCH)):
        check_time(stop)
        size = len(signatures)
        ids = np.frombuffer(b"".join(signatures), dtype="<u4").reshape(size, len(layouts))
        totals = {o: np.zeros(size, dtype=np.float64) for o in values}
        minima = np.full(size, np.inf)
        for body, (prefix, variants, _, ends) in enumerate(layouts):
            if body not in opened and not any(ends.values()):
                continue
            # Constant bodies are broadcast for the absolute score.
            selected = variants[ids[:, body]] if len(variants) > 1 else variants[:1]
            letters = np.empty((len(selected), len(prefix) + selected.shape[1]), dtype=np.uint8)
            letters[:, :len(prefix)] = np.frombuffer(prefix, dtype=np.uint8)
            letters[:, len(prefix):] = selected
            if np.any(letters >= ALPHABET):
                raise ValueError("Reading is outside the model alphabet")
            for order, total in totals.items():
                for end in ends[order]:
                    codes = np.zeros(size, dtype=np.int32)
                    for column in range(end - order + 1, end + 1):
                        codes *= ALPHABET
                        codes += letters[:, column]
                    # Add in the same body/column order as ps1648_selector.profiles.
                    total += model[order][codes]
            if body in opened:
                minima = np.minimum(minima, suffix_scores(model[5], letters, packet["crib"][body]))
        absolute_best = max(absolute_best, float(minima.max()))
        for order, total in totals.items():
            scores = total / scored[order]
            values[order][position:position+size] = scores
            leader = int(scores.argmax())
            if scores[leader] > best[order][0]:
                best[order] = (float(scores[leader]), signatures[leader])
        position += size
    assert position == count
    result = {}
    eligible = pool.candidate(packet, key, next(iter(pool.entries)), tails, latest) if count == 1 else None
    for order in ORDERS:
        check_time(stop)
        winner = None
        if order in values:
            scores = values.pop(order)
            score, signature = best[order]
            ties = int(np.count_nonzero(scores == score))
            median, q95 = map(float, np.quantile(scores, (0.5, 0.95)))
            second = float(np.partition(scores, -2)[-2])
            evidence = Profile(count, variable, scored[order], score, median, q95,
                               score - q95, score - second, None, ties)
            if ties == 1:
                winner = pool.candidate(packet, key, signature, tails, latest)
                if order == 5:
                    eligible = winner
        else:
            evidence = Profile(count, variable, scored[order], None, None, None, None, None, None, 0)
        result[str(order)] = dict(evidence=evidence.evidence(), best=winner,
                                  sha256=sha256(b"".join(map(bytes, winner["plaintext"]))).hexdigest()
                                  if winner else None)
    absolute = dict(best_score=absolute_best, eligible=None)
    if eligible is not None:
        absolute["eligible"] = dict(certificate=eligible, **candidate_score(model[5], packet, eligible, opened))
    check_time(stop)
    return result, absolute


def stock_records(request, raw, stream) -> Iterable:
    """Read an explicitly pinned historical stock or fallback stream once."""
    from ore1638_search import native_records
    from sr1652_pool import opens_more_bodies, reopen_codec

    packet, key, fixed, weak = (request[k] for k in ("packet", "key", "fixed", "weak"))
    n = packet["n"]
    if raw.get("stored_fallback"):
        size = 1 + n + sum(map(len, fixed))
        with Path(stream).open("rb") as source:
            while record := source.read(size):
                assert len(record) == size
                cursor = 1 + n
                reading = []
                for line in fixed:
                    reading.append(record[cursor:cursor+len(line)])
                    cursor += len(line)
                moves = ((record[0], record[1:1+n]),) if record[0] != 255 else ()
                yield tuple(reading), moves
        return
    partial = opens_more_bodies(fixed, weak)
    decode = reopen_codec(packet, key) if partial else None
    static = tuple(bytes(line) if b != weak and not partial else None for b, line in enumerate(fixed))
    for row, replacement, text in native_records(Path(stream), n):
        reading = (decode(row, replacement) if partial else
                   (*static[:weak], bytes(text), *static[weak+1:]))
        yield reading, ((row, bytes(replacement)),) if row >= 0 else ()
