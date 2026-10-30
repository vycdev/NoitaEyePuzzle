"""Second, direct finite oracle. No imports from replay or primary tiny oracle."""
import itertools
from collections import Counter
from fractions import Fraction


def known_positions(c, P):
    rows = []
    must = set()
    for i, source in enumerate(c['S']):
        row = {t: value for t, value in enumerate(source) if t <= c['OPEN'][i]}
        for h in c['H']:
            for body, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
                if body == i:
                    for t in range(start, start+h['length']):
                        if t <= c['OPEN'][i]:
                            must.add(source[t])
                        else:
                            row[t] = P[source[t]]
        rows.append(row)
    return rows, must


def full_body_words(c):
    """Cartesian whole-body enumeration, never residual filling or shuffling."""
    return [tuple(word for word in itertools.product(range(c['N']), repeat=len(s))
                  if Counter(word) == Counter(s) and all(x != y for x, y in zip(word, word[1:])))
            for s in c['S']]


def enumerate_carrier(c):
    words = full_body_words(c)
    result = {}
    for P in itertools.permutations(range(c['N'])):
        rows, must = known_positions(c, P)
        if any(P[x] != x for x in must):
            continue
        feasible = True
        for source, row in zip(c['S'], rows):
            counts = Counter(row.values())
            hist = Counter(source)
            if any(counts[x] > hist[x] for x in counts):
                feasible = False
            if any(t+1 in row and value == row[t+1] for t, value in row.items()):
                feasible = False
        if feasible:
            result[P] = [tuple(w for w in body if all(w[t] == value for t, value in row.items()))
                         for body, row in zip(words, rows)]
    return result


def direct_stationary(result, reachable):
    """Enumerate every annotated packet and independently aggregate by packet."""
    packet_origins = {}
    for P, bodies in result.items():
        for packet in itertools.product(*bodies):
            packet_origins.setdefault(packet, []).append(P)
    success = [P for P in reachable if all(result[P])]
    law = {}
    for P in success:
        packets = list(itertools.product(*result[P]))
        for packet in packets:
            law[packet] = law.get(packet, Fraction(0)) + Fraction(1, len(success)*len(packets))
    return packet_origins, law
