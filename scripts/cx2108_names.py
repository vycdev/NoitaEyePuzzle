"""Name the crib's unseen readers with fixed public-book character models."""

from collections import Counter
from itertools import permutations
from math import log
from random import Random

from ft1578_runtime import read, write

BASE = 27


def index(a, b, c):
    return (a * BASE + b) * BASE + c


def train(books, output):
    from wc2048_sheets import Lexicon

    tables = {}
    for language, sources in books.items():
        counts = Counter()
        for path, limit in sources:
            tokens = Lexicon(path, limit).corpus
            counts.update(index(a, b, c) for a, b, c in zip(tokens, tokens[1:], tokens[2:]))
        smooth = .25
        total = sum(counts.values()) + smooth * BASE ** 3
        tables[language] = [round(log((counts[i] + smooth) / total), 8) for i in range(BASE ** 3)]
    write(output, tables)


def name(key, packet, model_path, tick):
    seen = {a for prefix in packet["prefixes"] for a in prefix} | {BASE - 1}
    missing = sorted(set(range(BASE)) - seen)
    if not missing:
        return key
    tables = read(model_path)
    crib = Counter((a, b, c) for line in packet["prefixes"] for a, b, c in zip(line, line[1:], line[2:]))
    table = max(tables.values(), key=lambda v: sum(v[index(*w)] * count for w, count in crib.items()))
    patterns = Counter((a, b, c) for line in key["plaintext"] for a, b, c in zip(line, line[1:], line[2:])
                       if a not in seen or b not in seen or c not in seen)
    weights = [(*letters, weight) for letters, weight in patterns.items()]

    def score(candidate):
        for a, b in zip(missing, candidate, strict=True):
            mapping[a] = b
        return sum(table[index(mapping[a], mapping[b], mapping[c])] * weight
                   for a, b, c, weight in weights)

    mapping = list(range(BASE))
    best = tuple(missing)
    best_score = score(best)
    if len(missing) <= 7:
        for i, names in enumerate(permutations(missing)):
            if i % 64 == 0 and not tick():
                break
            value = score(names)
            if value > best_score:
                best, best_score = names, value
    else:
        rng = Random(2108)
        for _ in range(8):
            current = rng.sample(missing, len(missing))
            value = score(current)
            if not tick():
                break
            for _ in range(4):
                earlier = value
                for i, j in permutations(range(len(current)), 2):
                    if i >= j:
                        continue
                    current[i], current[j] = current[j], current[i]
                    trial = score(current)
                    if trial > value:
                        value = trial
                    else:
                        current[i], current[j] = current[j], current[i]
                if earlier == value or not tick():
                    break
            if value > best_score:
                best, best_score = tuple(current), value
    for a, b in zip(missing, best, strict=True):
        mapping[a] = b
    sites = key["sites"][:]
    for a, b in enumerate(mapping):
        sites[b] = key["sites"][a]
    return key | dict(sites=sites, movers=[mapping[a] for a in key["movers"]],
                      plaintext=[[mapping[a] for a in body] for body in key["plaintext"]])
