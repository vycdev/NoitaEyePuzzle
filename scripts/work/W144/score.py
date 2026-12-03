"""Score the fixed anonymous packets without loading their evaluator file."""

import argparse
from collections import Counter
from functools import lru_cache
import itertools
import math
import time

from packets import ALPHABETS, BULK, ROOT, bodies, dump, encoding, load, pin, read_book


TOLERANCE = 1e-10
ARMS = ("partial", "full")


class Tetragrams:
    def __init__(self, texts, alphabet):
        names = encoding(alphabet)
        self.size = len(alphabet)
        self.joint = Counter()
        for text in texts:
            data = bytes(names[letter] for letter in text)
            self.joint.update(data[i:i + 4] for i in range(len(data) - 3))
        self.prefix = Counter()
        for gram, count in self.joint.items():
            self.prefix[gram[:3]] += count

    @lru_cache(maxsize=131072)
    def log(self, gram):
        return math.log((self.joint[gram] + 1) / (self.prefix[gram[:3]] + self.size))


def tables_for(packet):
    size = len(ALPHABETS[packet["language"]])
    mapping = packet["mapping"]
    hidden_names = packet["hidden_names"]
    seen = {name for name in mapping if name >= 0}
    assert sorted(set(range(size)) - seen) == hidden_names
    # Infer the anonymous bank from an explicit site list, including unused names.
    anonymous = [site for site in packet["sites"] if mapping[site] < 0]
    assert len(anonymous) == len(hidden_names)
    result = []
    for perm in itertools.permutations(hidden_names):
        values = bytearray([255] * 256)
        for site, name in enumerate(mapping):
            if name >= 0:
                values[site] = name
        for site, name in zip(anonymous, perm):
            values[site] = name
        result.append(bytes(values))
    return anonymous, result


def vector_scores(vector, anonymous, tables, model):
    counts = Counter(gram for body in bodies(vector)
                     for gram in (body[i:i + 4] for i in range(len(body) - 3)))
    fixed, one, multiple = [], [], []
    for gram, count in counts.items():
        amount = sum(site in anonymous for site in gram)
        group = fixed if amount == 0 else one if amount == 1 else multiple
        group.append((gram, count))
    partial_n = sum(count for _, count in fixed + one)
    full_n = partial_n + sum(count for _, count in multiple)
    constant = math.fsum(count * model.log(gram.translate(tables[0])) for gram, count in fixed)
    scores = []
    for names in tables:
        partial_sum = constant + math.fsum(count * model.log(gram.translate(names)) for gram, count in one)
        full_sum = partial_sum + math.fsum(count * model.log(gram.translate(names)) for gram, count in multiple)
        scores.append((partial_sum / partial_n if partial_n else None, full_sum / full_n))
    return scores, partial_n, full_n


def select(cube, column):
    ranked = sorted(
        ((pair[column], i, j) for i, scores in enumerate(cube) for j, pair in enumerate(scores)
         if pair[column] is not None),
        key=lambda row: (-row[0], row[1], row[2]),
    )
    if not ranked:
        return dict(best=None, lead=None, winners=[])
    best = ranked[0][0]
    winners = [[i, j] for score, i, j in ranked if best - score <= TOLERANCE]
    lead = None if len(ranked) < 2 else max(0.0, best - ranked[1][0])
    if lead is not None and lead <= TOLERANCE:
        lead = 0.0
    return dict(best=best, lead=lead, winners=winners)


def run(stage):
    started = time.monotonic()
    for frozen in load(BULK / "freeze.json"):
        assert pin(ROOT / frozen["path"]) == frozen
    source = BULK / f"{stage}.input.json"
    payload = load(source)
    models = {
        language: Tetragrams(read_book(language)[0], alphabet)
        for language, alphabet in ALPHABETS.items()
    }
    results = []
    cache = {}
    for packet in payload["packets"]:
        anonymous, tables = tables_for(packet)
        mask_sites = packet["mask_sites"]
        assert not anonymous or anonymous == mask_sites
        cube, sizes = [], []
        key = (packet["language"], tuple(packet["mapping"]), tuple(packet["hidden_names"]), tuple(mask_sites))
        for vector in packet["vectors"]:
            identity = (key, vector)
            if identity not in cache:
                cache[identity] = vector_scores(bytes.fromhex(vector), set(mask_sites), tables, models[packet["language"]])
            scores, partial_n, full_n = cache[identity]
            cube.append(scores)
            sizes.append((partial_n, full_n))
        results.append(dict(
            case=packet["case"], menu=packet["menu"], scores=cube, sizes=sizes,
            picks={arm: select(cube, column) for column, arm in enumerate(ARMS)},
        ))
    dump(BULK / f"{stage}.seal.json", dict(
        input=pin(source), elapsed_seconds=time.monotonic() - started, results=results,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "wrong", "oracle"))
    run(parser.parse_args().stage)
