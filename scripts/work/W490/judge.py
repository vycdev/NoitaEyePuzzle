"""Blind, list-local scoring. No corpus, labels or generator imports."""
import json
import math
import random
import sys
from collections import Counter


def fit(rows, size):
    counts = Counter(s[i:i+5] for s in rows for i in range(len(s)-4))
    den = Counter()
    for gram, n in counts.items():
        den[gram[:-1]] += n
    logs = {g: math.log((10*n+1)/(10*den[g[:-1]]+size)) for g, n in counts.items()}
    rare = {g: -math.log(10*n+size) for g, n in den.items()}
    return dict(logs=logs, rare=rare, default=-math.log(size))


def score(model, s):
    assert len(s) == 1027
    seen, rare, base = model['logs'], model['rare'], model['default']
    def term(g):
        return seen[g] if g in seen else rare.get(g[:-1], base)
    return math.fsum(term(s[i:i+5]) for i in range(1023))/1023


def select(ticket, scores, floor):
    best = max(scores)
    ties = [i for i, x in enumerate(scores) if x == best]
    return random.Random(ticket).choice(ties) if best > floor else None


if __name__ == '__main__':
    with open(sys.argv[1]) as f:
        models = json.load(f)
    for line in sys.stdin:
        ticket, lang, strings = json.loads(line)
        model = models[lang]
        scores = [score(model, s) for s in strings]
        print(json.dumps([ticket, scores, select(ticket, scores, model['floor'])]))
